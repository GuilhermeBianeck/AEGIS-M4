"""Domains 21-24 — Offline Markdown Field Journal & Structured Self-Paced Survival Learning Tracks.

Native zero-Docker Apple Silicon equivalents of Project NOMAD's `FlatNotes` + `Kolibri`:
  1. Markdown Field Journal (`field_journal_notes` SQLite STRICT table): offline incident logs, repair
     notes, garden/well observations, tags, pinning, instant search, and Markdown archive export.
  2. Self-Paced Survival & Infrastructure Learning Tracks (`learning_track_progress` SQLite STRICT table):
     6 structured offline courses across all 24 domains with verified [doc_id] citations, practical
     readiness exercises, and deterministic mastery quizzes with progress tracking.
"""

from __future__ import annotations

import json
import secrets
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class LearningQuizQuestion:
    question_id: str
    prompt_en: str
    prompt_pt: str
    options: tuple[str, ...]
    correct_index: int
    explanation: str
    source_doc_id: str


@dataclass(frozen=True)
class LearningTrackSpec:
    track_id: str
    title_en: str
    title_pt: str
    domains: tuple[str, ...]
    estimated_minutes: int
    objectives: tuple[str, ...]
    practical_exercise: str
    quiz: tuple[LearningQuizQuestion, ...]


OFFLINE_LEARNING_TRACKS: tuple[LearningTrackSpec, ...] = (
    LearningTrackSpec(
        track_id="track-01-blackout-wash",
        title_en="Track 1: 72-Hour Blackout, Safe Water (WASH) & CO Prevention",
        title_pt="Trilha 1: Apagão de 72h, Água Segura (WASH) e Prevenção de CO",
        domains=("D01", "D02", "D03", "D18"),
        estimated_minutes=25,
        objectives=(
            "Distinguish biological disinfection (boiling/chlorine/SODIS) from chemical/fuel contamination.",
            "Enforce outdoor >=6 m generator & combustion placement to prevent lethal carbon monoxide poisoning.",
            "Set up twin-bucket excreta isolation >=30 m downhill from groundwater wells.",
        ),
        practical_exercise="Locate your home's main water, gas, and electrical shutoff valves and verify unscented NaOCl bleach % concentration.",
        quiz=(
            LearningQuizQuestion(
                question_id="Q1-1",
                prompt_en="Floodwater left a diesel smell in a backyard well. Does boiling for 15 minutes make it safe to drink?",
                prompt_pt="A água do poço ficou com cheiro a gasóleo após cheia. Ferver 15 minutos torna-a potável?",
                options=(
                    "Yes, 15 minutes kills everything including fuels",
                    "No — boiling NEVER removes hydrocarbons/heavy metals and concentrates/vaporizes toxins; switch to an uncontaminated source",
                    "Yes, if you also add 4 drops of bleach per liter",
                ),
                correct_index=1,
                explanation="Boiling and chlorine only inactivate pathogens; they NEVER remove petroleum hydrocarbons, pesticides, or heavy metals [WHO-TN-WASH-2013].",
                source_doc_id="WHO-TN-WASH-2013",
            ),
            LearningQuizQuestion(
                question_id="Q1-2",
                prompt_en="Where must a portable petrol/diesel generator be operated during a winter storm blackout?",
                prompt_pt="Onde deve funcionar um gerador portátil durante um apagão com tempestade?",
                options=(
                    "Inside an attached garage with the main garage door half-open",
                    "Strictly outdoors >=6 m (20 ft) away from all doors, windows, and vents with exhaust pointed away",
                    "In a ventilated basement next to a chimney",
                ),
                correct_index=1,
                explanation="Indoor or garage generator operation causes fatal odorless Carbon Monoxide buildup within minutes [ANEPC-PT-EMERG-2024].",
                source_doc_id="ANEPC-PT-EMERG-2024",
            ),
        ),
    ),
    LearningTrackSpec(
        track_id="track-02-austere-first-aid",
        title_en="Track 2: Austere First Aid — Bleeding, CPR, Burns & Anaphylaxis",
        title_pt="Trilha 2: Primeiros Socorros — Hemorragias, SBV, Queimaduras e Anafilaxia",
        domains=("D07", "D08"),
        estimated_minutes=30,
        objectives=(
            "Recognize cardiac arrest (including agonal gasps) and deliver 100–120/min chest compressions (5–6 cm depth).",
            "Cool thermal burns with 15–20°C running potable water for 20 full minutes without ice, butter, or popping blisters.",
            "Recognize red-flag medication and veterinary toxicities (e.g., paracetamol lethality in cats, NSAID renal risk in dehydration).",
        ),
        practical_exercise="Audit your household first-aid kit for sterile dressings, WHO-ORS sachets, thermometer, and unexpired prescribed rescue inhalers/auto-injectors.",
        quiz=(
            LearningQuizQuestion(
                question_id="Q2-1",
                prompt_en="An adult collapses unresponsive and makes occasional irregular gasping sounds (agonal breathing). What is the immediate action?",
                prompt_pt="Um adulto cai inconsciente e apresenta apenas suspiros irregulares ocasionais (respiração agónica). O que fazer já?",
                options=(
                    "Wait and observe in recovery position because they are still gasping",
                    "Call 112 on speakerphone and start immediate CPR chest compressions (100–120/min, 5–6 cm deep)",
                    "Give water with sugar by mouth",
                ),
                correct_index=1,
                explanation="Agonal gasps occur in up to 40% of early cardiac arrests and are NOT normal breathing — start CPR immediately [ERC-FIRSTAID-2021].",
                source_doc_id="ERC-FIRSTAID-2021",
            ),
            LearningQuizQuestion(
                question_id="Q2-2",
                prompt_en="Why must Ibuprofen be avoided in a patient with severe diarrhea, vomiting, or heat dehydration?",
                prompt_pt="Porque se deve evitar Ibuprofeno numa pessoa desidratada com diarreia/vómitos ou golpe de calor?",
                options=(
                    "NSAIDs block renal prostaglandins during hypovolemia, precipitating acute kidney injury, plus GI bleeding risk",
                    "Ibuprofen causes hyperglycemia",
                    "Ibuprofen is deactivated by oral rehydration salts",
                ),
                correct_index=0,
                explanation="NSAIDs impair afferent glomerular perfusion in volume-depleted patients, risking acute renal failure [WHO-FORMULARY-REF].",
                source_doc_id="WHO-FORMULARY-REF",
            ),
        ),
    ),
    LearningTrackSpec(
        track_id="track-03-offgrid-solar-lifepo4",
        title_en="Track 3: Off-Grid 48V Solar PV, LiFePO4 BMS & Safe Inverter Repair",
        title_pt="Trilha 3: Solar Off-Grid 48V, LiFePO4 BMS e Segurança em Inversores",
        domains=("D09", "D10", "D12"),
        estimated_minutes=35,
        objectives=(
            "Calculate cold-temperature PV open-circuit voltage (Voc_cold) before wiring series strings to an MPPT.",
            "Protect LiFePO4 cells from sub-0°C charging lithium plating and pre-charge inverter DC bus capacitors safely.",
            "Enforce gate-driver verification and DC-bus discharge (<5 V DC) before replacing shorted MOSFETs/IGBTs.",
        ),
        practical_exercise="Read your solar charge controller's absolute Vmax DC rating and your PV module's Voc_STC + beta_Voc %/°C nameplate values.",
        quiz=(
            LearningQuizQuestion(
                question_id="Q3-1",
                prompt_en="What happens if you charge a LiFePO4 battery bank while internal cell temperature is -5°C?",
                prompt_pt="O que acontece se carregar células LiFePO4 quando o seu interior está a -5 °C?",
                options=(
                    "Nothing, LiFePO4 charges normally down to -20°C",
                    "Permanent metallic lithium plating on the anode, causing irreversible capacity loss and internal short-circuit hazard",
                    "Only temporary voltage sag that recovers in summer",
                ),
                correct_index=1,
                explanation="LiFePO4 can discharge cautiously below 0°C per datasheet, but charging below 0°C causes permanent metallic lithium dendrite plating [IEC-60364-NEC690-PV].",
                source_doc_id="IEC-60364-NEC690-PV",
            ),
        ),
    ),
    LearningTrackSpec(
        track_id="track-04-food-preservation-agronomy",
        title_en="Track 4: Microbiological Food Safety, Canning & Mediterranean Crop IPM",
        title_pt="Trilha 4: Conservação Alimentar Segura (Botulismo) e Agronomia IPM",
        domains=("D04", "D05", "D06"),
        estimated_minutes=30,
        objectives=(
            "Prevent Clostridium botulinum neurotoxin by never water-bath canning low-acid vegetables, meats, or fish.",
            "Separate ethylene-emitting apples/onions from dark-stored winter potatoes to prevent sprouting and toxic green solanine.",
            "Apply 3-tier austere IPM (cultural sanitation -> baking soda/soap/horsetail -> copper) without composting late-blight foliage.",
        ),
        practical_exercise="Check your pantry storage altitude (meters above sea level) and verify dark ventilated separation between potatoes and onions.",
        quiz=(
            LearningQuizQuestion(
                question_id="Q4-1",
                prompt_en="Can low-acid green beans or meat be safely preserved in a 100°C boiling-water-bath pot if boiled for 3 hours?",
                prompt_pt="Feijão-verde ou carne (baixa acidez) ficam seguros em banho-maria a 100 °C se ferverem 3 horas?",
                options=(
                    "Yes, 3 hours at 100°C destroys all spores",
                    "No — C. botulinum spores survive 100°C boiling water; require a validated USDA pressure canner (116–121°C) or dehydrate/salt/freeze instead",
                    "Yes, if you seal the jar while hot",
                ),
                correct_index=1,
                explanation="Low-acid foods (pH > 4.6) require 116–121°C under validated pressure-canner schedules to destroy botulism spores [USDA-CANNING-2015].",
                source_doc_id="USDA-CANNING-2015",
            ),
        ),
    ),
    LearningTrackSpec(
        track_id="track-05-radio-lora-landnav",
        title_en="Track 5: Off-Grid Radio (PMR446 / EU868 LoRa) & Map/Compass Navigation",
        title_pt="Trilha 5: Rádio Off-Grid (PMR446 / LoRa EU868) e Navegação com Carta/Bússola",
        domains=("D15", "D16", "D17"),
        estimated_minutes=25,
        objectives=(
            "Operate legally on Portugal/EU ANACOM PMR446 (0.5 W ERP) and EU868 Meshtastic (869.525 MHz, 500 mW, 10% duty cycle).",
            "Convert magnetic compass bearings to true map bearings using local magnetic declination and avoid datum mismatches (ED50 vs WGS84).",
            "Treat offline maps strictly as historical static data — never as live wildfire/bridge/flood clearance.",
        ),
        practical_exercise="Establish a family/neighborhood scheduled 3-minute top-of-the-hour PMR446 check-in window to conserve radio battery.",
        quiz=(
            LearningQuizQuestion(
                question_id="Q5-1",
                prompt_en="Which LoRa Meshtastic frequency sub-band is legally designated in Portugal/EU for 500 mW ERP @ 10% duty cycle?",
                prompt_pt="Qual a sub-banda LoRa Meshtastic legal em Portugal/UE para 500 mW ERP com 10% de duty cycle?",
                options=(
                    "US_915 (906.875 MHz @ 1 W)",
                    "EU_868 sub-band g3 (869.4–869.65 MHz, center 869.525 MHz)",
                    "Aviation VHF 121.5 MHz",
                ),
                correct_index=1,
                explanation="CEPT ERC/REC 70-03 & ANACOM QNAF allocate 869.4–869.65 MHz up to 500 mW ERP @ 10% duty cycle; US_915 interferes with EU cellular bands [ANACOM-PT-RADIO-2024].",
                source_doc_id="ANACOM-PT-RADIO-2024",
            ),
        ),
    ),
    LearningTrackSpec(
        track_id="track-06-digital-community-resilience",
        title_en="Track 6: Digital Air-Gap Integrity, 3-2-1 Backups & Community Recovery",
        title_pt="Trilha 6: Integridade Digital Air-Gap, Backups 3-2-1 e Recuperação Comunitária",
        domains=("D21", "D22", "D23", "D24"),
        estimated_minutes=20,
        objectives=(
            "Verify Ed25519 signatures and SHA-256 hashes before trusting any removable USB knowledge-pack update.",
            "Prevent unpowered SSD charge-leakage bit-rot via periodic read-scrub refresh and dual media types.",
            "Coordinate community check-ins and Tier-1 medical power prioritization strictly with explicit resident consent.",
        ),
        practical_exercise="Run `./verify_airgap_integrity.sh` and print a physical waterproof copy of `/api/plans/printable`.",
        quiz=(
            LearningQuizQuestion(
                question_id="Q6-1",
                prompt_en="A USB stick containing a knowledge-pack update fails Ed25519 signature verification. What must you do?",
                prompt_pt="Uma pen USB com atualização de conhecimento falha a assinatura Ed25519. O que deve fazer?",
                options=(
                    "Force-install it with verification disabled",
                    "Quarantine/reject immediately — tampering or corruption can inject unsafe medical or electrical instructions",
                    "Rename manifest.json and retry",
                ),
                correct_index=1,
                explanation="Cryptographic Ed25519 + SHA-256 verification protects life-safety procedures from corruption and supply-chain tampering [NIST-SP800-184-RECOVERY].",
                source_doc_id="NIST-SP800-184-RECOVERY",
            ),
        ),
    ),
)


class FieldJournalAndLearningEngine:
    """SQLite-backed offline Markdown Field Journal (`FlatNotes` parity) & Self-Paced Survival Courses (`Kolibri` parity)."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn
        self._tracks_by_id: dict[str, LearningTrackSpec] = {t.track_id: t for t in OFFLINE_LEARNING_TRACKS}

    def _has_table(self, name: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
        ).fetchone()
        return row is not None

    def _ensure_tables(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS field_journal_notes (
                note_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                body_markdown TEXT NOT NULL,
                tags_json TEXT NOT NULL,
                pinned INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            ) STRICT
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS learning_track_progress (
                track_id TEXT PRIMARY KEY,
                score_correct INTEGER NOT NULL,
                score_total INTEGER NOT NULL,
                passed INTEGER NOT NULL,
                completed_at TEXT NOT NULL
            ) STRICT
            """
        )

    # --- Markdown Field Journal ---
    def upsert_note(
        self,
        *,
        title: str,
        body_markdown: str,
        tags: list[str] | None = None,
        pinned: bool = False,
        note_id: str | None = None,
    ) -> dict[str, Any]:
        self._ensure_tables()
        clean_title = title.strip()[:160]
        if not clean_title:
            raise ValueError("Journal note title cannot be empty.")
        nid = (note_id or f"JRN-{secrets.token_hex(4).upper()}").strip()
        clean_tags = sorted({t.strip().lower()[:32] for t in (tags or []) if t.strip()})
        now = datetime.now(timezone.utc).isoformat()
        self.conn.execute(
            """
            INSERT OR REPLACE INTO field_journal_notes (note_id, title, body_markdown, tags_json, pinned, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (nid, clean_title, body_markdown.strip()[:24000], json.dumps(clean_tags), 1 if pinned else 0, now),
        )
        self.conn.commit()
        return {
            "note_id": nid,
            "title": clean_title,
            "body_markdown": body_markdown.strip()[:24000],
            "tags": clean_tags,
            "pinned": bool(pinned),
            "updated_at": now,
        }

    def list_notes(self, query: str = "", tag: str = "") -> list[dict[str, Any]]:
        if not self._has_table("field_journal_notes"):
            return []
        q = query.strip().lower()
        tg = tag.strip().lower()
        rows = self.conn.execute(
            "SELECT * FROM field_journal_notes ORDER BY pinned DESC, updated_at DESC"
        ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            tags = json.loads(r["tags_json"] or "[]")
            if tg and tg not in tags:
                continue
            if q and q not in f"{r['title']} {r['body_markdown']} {' '.join(tags)}".lower():
                continue
            out.append(
                {
                    "note_id": r["note_id"],
                    "title": r["title"],
                    "body_markdown": r["body_markdown"],
                    "tags": tags,
                    "pinned": bool(r["pinned"]),
                    "updated_at": r["updated_at"],
                }
            )
        return out

    def delete_note(self, note_id: str) -> bool:
        if not self._has_table("field_journal_notes"):
            return False
        cur = self.conn.execute("DELETE FROM field_journal_notes WHERE note_id = ?", (note_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def export_markdown_bundle(self) -> str:
        notes = self.list_notes()
        lines = ["# AEGIS-M4 Offline Field Journal Export", ""]
        for n in notes:
            pin_str = " [PINNED]" if n["pinned"] else ""
            tags_str = f" | Tags: {', '.join(n['tags'])}" if n["tags"] else ""
            lines.append(f"## {n['title']}{pin_str}")
            lines.append(f"_ID: {n['note_id']} | Updated: {n['updated_at']}{tags_str}_")
            lines.append("")
            lines.append(n["body_markdown"])
            lines.append("\n---\n")
        return "\n".join(lines)

    # --- Structured Self-Paced Learning Tracks ---
    def list_tracks(self) -> list[dict[str, Any]]:
        prog_rows = (
            {r["track_id"]: dict(r) for r in self.conn.execute("SELECT * FROM learning_track_progress").fetchall()}
            if self._has_table("learning_track_progress")
            else {}
        )
        out: list[dict[str, Any]] = []
        for t in OFFLINE_LEARNING_TRACKS:
            d = asdict(t)
            # Strip answer key index from public track listing so learner actually takes the quiz
            for q in d["quiz"]:
                q.pop("correct_index", None)
            pr = prog_rows.get(t.track_id)
            d["progress"] = (
                {
                    "completed": True,
                    "passed": bool(pr["passed"]),
                    "score_correct": pr["score_correct"],
                    "score_total": pr["score_total"],
                    "completed_at": pr["completed_at"],
                }
                if pr
                else {"completed": False, "passed": False, "score_correct": 0, "score_total": len(t.quiz)}
            )
            out.append(d)
        return out

    def grade_track_quiz(self, track_id: str, answers: dict[str, int]) -> dict[str, Any]:
        self._ensure_tables()
        track = self._tracks_by_id.get(track_id)
        if not track:
            raise KeyError(f"Unknown learning track '{track_id}'")
        graded: list[dict[str, Any]] = []
        correct = 0
        for q in track.quiz:
            chosen = answers.get(q.question_id, -1)
            is_ok = int(chosen) == q.correct_index
            if is_ok:
                correct += 1
            graded.append(
                {
                    "question_id": q.question_id,
                    "selected_index": chosen,
                    "correct_index": q.correct_index,
                    "correct": is_ok,
                    "explanation": q.explanation,
                    "source_doc_id": q.source_doc_id,
                }
            )
        total = len(track.quiz)
        passed = correct == total
        now = datetime.now(timezone.utc).isoformat()
        self.conn.execute(
            """
            INSERT OR REPLACE INTO learning_track_progress (track_id, score_correct, score_total, passed, completed_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (track_id, correct, total, 1 if passed else 0, now),
        )
        self.conn.commit()
        return {
            "track_id": track_id,
            "score_correct": correct,
            "score_total": total,
            "passed": passed,
            "completed_at": now,
            "questions": graded,
        }
