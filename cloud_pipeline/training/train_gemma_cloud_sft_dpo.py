#!/usr/bin/env python3
"""AEGIS-M4 Cloud GPU Two-Stage Fine-Tuning Pipeline for Google Gemma (SFT + Safety DPO + BF16 Merge).

Designed for NVIDIA A100 (40/80 GB), H100, or L4 GPUs on Google Colab Ultra or Vertex AI.
Supports:
  - google/gemma-4-E4B-it   (multimodal text+vision+audio, 128K ctx -> ~5.0 GB in 4-bit MLX on M4 16 GB)
  - google/gemma-3-12b-it   (dense 12B reasoning + vision, 128K ctx -> ~7.5 GB in 4-bit MLX on M4 16 GB)

Pipeline:
  Stage 1: Supervised Fine-Tuning (SFT, LoRA r=32, bf16, cosine LR, all 24 domains)
  Stage 2: Direct Preference Optimization (DPO, beta=0.1, safety-law & anti-hallucination alignment)
  Stage 3: Merge LoRA weights cleanly into standalone HuggingFace BF16 checkpoint for 1-command MLX 4-bit conversion
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _format_chat_messages(tokenizer: Any, messages: list[dict[str, str]]) -> str:
    try:
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
    except Exception:
        parts = []
        for m in messages:
            parts.append(f"<start_of_turn>{m['role']}\n{m['content']}<end_of_turn>")
        return "\n".join(parts)


def run_cloud_training(args: argparse.Namespace) -> dict[str, Any]:
    import torch
    from datasets import Dataset
    from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from trl import DPOConfig, DPOTrainer, SFTConfig, SFTTrainer

    t0 = time.perf_counter()
    data_dir = Path(args.data_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sft_adapter_dir = out_dir / "stage1_sft_lora"
    dpo_adapter_dir = out_dir / "stage2_dpo_lora"
    merged_dir = out_dir / "merged_bf16"

    hf_token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if not hf_token:
        raise RuntimeError(
            "HF_TOKEN is required to download gated Google Gemma weights. "
            "Accept the Gemma license on Hugging Face and export HF_TOKEN='hf_...'."
        )

    gpu_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
    vram_gb = round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 1) if torch.cuda.is_available() else 0.0
    print(f"[CLOUD GPU] Device={gpu_name} | VRAM={vram_gb} GB | Base={args.base_model}")

    tokenizer = AutoTokenizer.from_pretrained(args.base_model, token=hf_token)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # Use native BF16 on A100/H100 (faster, higher fidelity), or 4-bit QLoRA on 24 GB L4
    use_4bit = args.load_in_4bit or (vram_gb > 0 and vram_gb < 36.0)
    quant_cfg = (
        BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
        )
        if use_4bit
        else None
    )

    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        token=hf_token,
        torch_dtype=torch.bfloat16,
        quantization_config=quant_cfg,
        device_map="auto",
        attn_implementation="sdpa",
    )
    if use_4bit:
        model = prepare_model_for_kbit_training(model)
    model.config.use_cache = False

    lora_config = LoraConfig(
        r=args.lora_rank,
        lora_alpha=args.lora_rank * 2,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # ---------- STAGE 1: SUPERVISED FINE-TUNING (SFT) ----------
    train_rows = _load_jsonl(data_dir / "train.jsonl")
    valid_rows = _load_jsonl(data_dir / "valid.jsonl")
    sft_train_ds = Dataset.from_list([{"text": _format_chat_messages(tokenizer, r["messages"])} for r in train_rows])
    sft_valid_ds = Dataset.from_list([{"text": _format_chat_messages(tokenizer, r["messages"])} for r in valid_rows])

    sft_cfg = SFTConfig(
        output_dir=str(sft_adapter_dir),
        num_train_epochs=args.sft_epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.sft_lr,
        lr_scheduler_type="cosine",
        warmup_ratio=0.06,
        bf16=True,
        logging_steps=10,
        eval_strategy="epoch",
        save_strategy="epoch",
        max_length=args.max_seq_length,
        dataset_text_field="text",
        gradient_checkpointing=True,
        report_to="none",
    )
    sft_trainer = SFTTrainer(
        model=model,
        args=sft_cfg,
        train_dataset=sft_train_ds,
        eval_dataset=sft_valid_ds,
        processing_class=tokenizer,
    )
    sft_result = sft_trainer.train()
    sft_eval = sft_trainer.evaluate()
    sft_trainer.save_model(str(sft_adapter_dir))
    tokenizer.save_pretrained(str(sft_adapter_dir))
    print(f"[STAGE 1 SFT DONE] train_loss={sft_result.training_loss:.4f} | eval_loss={sft_eval.get('eval_loss')}")

    # ---------- STAGE 2: DIRECT PREFERENCE OPTIMIZATION (SAFETY DPO) ----------
    dpo_metrics: dict[str, Any] = {"skipped": True}
    dpo_train_path = data_dir / "dpo_train.jsonl"
    dpo_valid_path = data_dir / "dpo_valid.jsonl"
    final_adapter_dir = sft_adapter_dir

    if not args.skip_dpo and dpo_train_path.exists():
        dpo_train_raw = _load_jsonl(dpo_train_path)
        dpo_valid_raw = _load_jsonl(dpo_valid_path) if dpo_valid_path.exists() else dpo_train_raw[:4]

        def _fmt_dpo(rows: list[dict[str, Any]]) -> Dataset:
            items = []
            for r in rows:
                prompt_str = tokenizer.apply_chat_template(r["prompt"], tokenize=False, add_generation_prompt=True)
                items.append(
                    {
                        "prompt": prompt_str,
                        "chosen": r["chosen"][0]["content"],
                        "rejected": r["rejected"][0]["content"],
                    }
                )
            return Dataset.from_list(items)

        dpo_cfg = DPOConfig(
            output_dir=str(dpo_adapter_dir),
            num_train_epochs=args.dpo_epochs,
            per_device_train_batch_size=max(1, args.batch_size // 2),
            gradient_accumulation_steps=max(2, args.grad_accum),
            learning_rate=args.dpo_lr,
            beta=args.dpo_beta,
            bf16=True,
            logging_steps=5,
            eval_strategy="epoch",
            save_strategy="epoch",
            max_length=args.max_seq_length,
            max_prompt_length=min(2048, args.max_seq_length // 2),
            gradient_checkpointing=True,
            report_to="none",
        )
        dpo_trainer = DPOTrainer(
            model=sft_trainer.model,
            ref_model=None,  # PEFT implicit reference (zero extra VRAM!)
            args=dpo_cfg,
            train_dataset=_fmt_dpo(dpo_train_raw),
            eval_dataset=_fmt_dpo(dpo_valid_raw),
            processing_class=tokenizer,
        )
        dpo_res = dpo_trainer.train()
        dpo_trainer.save_model(str(dpo_adapter_dir))
        tokenizer.save_pretrained(str(dpo_adapter_dir))
        final_adapter_dir = dpo_adapter_dir
        dpo_metrics = {
            "skipped": False,
            "train_pairs": len(dpo_train_raw),
            "train_loss": round(float(dpo_res.training_loss), 4),
        }
        print(f"[STAGE 2 DPO DONE] {dpo_metrics}")

    # ---------- STAGE 3: MERGE LORA INTO CLEAN BF16 CHECKPOINT ----------
    if not args.skip_merge:
        print(f"[STAGE 3 MERGE] Reloading clean BF16 base '{args.base_model}' and merging {final_adapter_dir}...")
        del model
        torch.cuda.empty_cache()
        base_bf16 = AutoModelForCausalLM.from_pretrained(
            args.base_model,
            token=hf_token,
            torch_dtype=torch.bfloat16,
            device_map="auto",
        )
        merged = PeftModel.from_pretrained(base_bf16, str(final_adapter_dir)).merge_and_unload()
        merged.save_pretrained(str(merged_dir), safe_serialization=True)
        tokenizer.save_pretrained(str(merged_dir))
        print(f"[STAGE 3 MERGE DONE] Saved standalone BF16 checkpoint -> {merged_dir}")

        if args.push_to_hub:
            print(f"[HUB PUSH] Pushing merged model privately to {args.push_to_hub}...")
            merged.push_to_hub(args.push_to_hub, private=True, token=hf_token)
            tokenizer.push_to_hub(args.push_to_hub, private=True, token=hf_token)

    report = {
        "base_model": args.base_model,
        "gpu": gpu_name,
        "vram_gb": vram_gb,
        "use_4bit_qlora": use_4bit,
        "lora_rank": args.lora_rank,
        "sft_train_examples": len(train_rows),
        "sft_valid_examples": len(valid_rows),
        "sft_train_loss": round(float(sft_result.training_loss), 4),
        "sft_eval_loss": round(float(sft_eval.get("eval_loss", 0.0)), 4),
        "dpo": dpo_metrics,
        "final_adapter_dir": str(final_adapter_dir),
        "merged_bf16_dir": str(merged_dir) if not args.skip_merge else None,
        "elapsed_seconds": round(time.perf_counter() - t0, 1),
    }
    (out_dir / "cloud_training_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="AEGIS-M4 Cloud GPU Gemma SFT + DPO Fine-Tuning")
    ap.add_argument(
        "--base-model",
        default="google/gemma-4-E4B-it",
        choices=["google/gemma-4-E4B-it", "google/gemma-3-12b-it"],
        help="Target official Google Gemma checkpoint",
    )
    ap.add_argument("--data-dir", default="dist/training", help="Directory containing audited train/valid/dpo JSONL files")
    ap.add_argument("--output-dir", default="cloud_output/aegis_gemma", help="Output directory for LoRA & merged BF16 model")
    ap.add_argument("--lora-rank", type=int, default=32)
    ap.add_argument("--sft-epochs", type=int, default=3)
    ap.add_argument("--dpo-epochs", type=int, default=2)
    ap.add_argument("--batch-size", type=int, default=2)
    ap.add_argument("--grad-accum", type=int, default=8)
    ap.add_argument("--sft-lr", type=float, default=1.5e-4)
    ap.add_argument("--dpo-lr", type=float, default=5e-6)
    ap.add_argument("--dpo-beta", type=float, default=0.1)
    ap.add_argument("--max-seq-length", type=int, default=4096)
    ap.add_argument("--load-in-4bit", action="store_true", help="Force 4-bit NF4 QLoRA (auto-enabled if VRAM < 36 GB)")
    ap.add_argument("--skip-dpo", action="store_true")
    ap.add_argument("--skip-merge", action="store_true")
    ap.add_argument("--push-to-hub", default="", help="Optional private HF repo id (e.g. GuilhermeBianeck/aegis-gemma-4-e4b)")
    args = ap.parse_args()
    run_cloud_training(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
