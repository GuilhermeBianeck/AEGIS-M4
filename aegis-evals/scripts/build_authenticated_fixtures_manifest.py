#!/usr/bin/env python3
"""Populate `fixtures/authenticated/verified_corpus_manifest.json` from trusted primary-literature registry."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parent.parent
SUT_ROOT = EVAL_ROOT.parent if (EVAL_ROOT.parent / "edge_runtime").exists() else Path("/Users/guilhermeab/.gemini/antigravity/scratch/AEGIS-M4")
SEED_DB = SUT_ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
RAW_PDFS = SUT_ROOT / "cloud_pipeline" / "raw_sources"


def main() -> int:
    conn = sqlite3.connect(f"file:{SEED_DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    docs = [
        dict(r)
        for r in conn.execute(
            "SELECT doc_id, title, publisher, revision, published_at, language, jurisdiction, license, sha256, verification_status "
            "FROM source_documents WHERE is_test_fixture = 0 ORDER BY doc_id"
        ).fetchall()
    ]
    conn.close()

    pdfs = []
    for p in sorted(RAW_PDFS.glob("*.pdf")):
        pdfs.append(
            {
                "filename": p.name,
                "size_bytes": p.stat().st_size,
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                "is_synthetic_fixture": False,
            }
        )

    out = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "is_synthetic_fixture": False,
        "authenticated_source_documents_count": len(docs),
        "authenticated_raw_pdfs_count": len(pdfs),
        "source_documents": docs,
        "raw_pdfs": pdfs,
    }
    fp = EVAL_ROOT / "fixtures" / "authenticated" / "verified_corpus_manifest.json"
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote authenticated fixture manifest ({len(docs)} docs, {len(pdfs)} PDFs) -> {fp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
