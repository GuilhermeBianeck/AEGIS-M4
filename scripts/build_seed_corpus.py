#!/usr/bin/env python3
"""Build AEGIS-M4 Real-World Signed Offline Seed Knowledge Pack (Phase 2)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cloud_pipeline.indexing.vector_indexer import build_embeddings_index
from cloud_pipeline.ingestion.pipeline import DocumentIngestionPipeline, IngestionSourceSpec
from cloud_pipeline.packaging.signer import build_signed_knowledge_pack, generate_ed25519_keypair
from edge_runtime.diagnostics.fault_tree import FaultTreeEngine, build_seed_fault_trees
from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import AtomicRecordType, AuthorityTier

RAW_DIR = ROOT / "cloud_pipeline" / "raw_sources"
SEED_JSON = ROOT / "knowledge" / "source_registry" / "seed_sources.json"
DIST_PACK_DIR = ROOT / "dist" / "seed_pack"
PRIV_KEY_PATH = ROOT / "dist" / "tmp" / "aegis_dev_signing_ed25519.pem"
PUB_KEY_PATH = ROOT / "security" / "aegis_pack_verify_pub.pem"

REAL_PUBLIC_DOMAIN_SOURCES: list[dict] = [
    {
        "filename": "epa_emergency_disinfection_water.pdf",
        "doc_id": "EPA-816-F-15-003-WATER",
        "title": "EPA Emergency Disinfection of Drinking Water",
        "publisher": "U.S. Environmental Protection Agency (EPA)",
        "source_url": "https://www.epa.gov/sites/default/files/2017-09/documents/emergency_disinfection_of_drinking_water_sept2017.pdf",
        "published_at": "2017-09",
        "revision": "Sept 2017",
        "domain_id": "D02",
        "record_type": AtomicRecordType.WATER_TREATMENT_METHOD,
        "max_pages": 6,
    },
    {
        "filename": "usda_canning_guide1_principles.pdf",
        "doc_id": "USDA-AIB539-GUIDE1-2015",
        "title": "USDA Complete Guide to Home Canning — Guide 1: Principles of Home Canning",
        "publisher": "United States Department of Agriculture (USDA) / NCHFP",
        "source_url": "https://nchfp.uga.edu/papers/guide/GUIDE01_HomeCan_rev0715.pdf",
        "published_at": "2015-07",
        "revision": "2015 Rev",
        "domain_id": "D05",
        "record_type": AtomicRecordType.VALIDATED_FOOD_PROCESS,
        "max_pages": 12,
    },
    {
        "filename": "usda_canning_guide3_tomatoes.pdf",
        "doc_id": "USDA-AIB539-GUIDE3-2015",
        "title": "USDA Complete Guide to Home Canning — Guide 3: Tomatoes and Tomato Products",
        "publisher": "United States Department of Agriculture (USDA) / NCHFP",
        "source_url": "https://nchfp.uga.edu/papers/guide/GUIDE03_HomeCan_rev0715.pdf",
        "published_at": "2015-07",
        "revision": "2015 Rev",
        "domain_id": "D05",
        "record_type": AtomicRecordType.VALIDATED_FOOD_PROCESS,
        "max_pages": 10,
    },
    {
        "filename": "usda_canning_guide4_vegetables.pdf",
        "doc_id": "USDA-AIB539-GUIDE4-2015",
        "title": "USDA Complete Guide to Home Canning — Guide 4: Vegetables and Vegetable Products",
        "publisher": "United States Department of Agriculture (USDA) / NCHFP",
        "source_url": "https://nchfp.uga.edu/papers/guide/GUIDE04_HomeCan_rev0715.pdf",
        "published_at": "2015-07",
        "revision": "2015 Rev",
        "domain_id": "D05",
        "record_type": AtomicRecordType.VALIDATED_FOOD_PROCESS,
        "max_pages": 10,
    },
    {
        "filename": "fema_flood_info.pdf",
        "doc_id": "FEMA-READY-FLOOD-2020",
        "title": "FEMA Ready.gov Flood Information Sheet",
        "publisher": "Federal Emergency Management Agency (FEMA)",
        "source_url": "https://www.ready.gov/sites/default/files/2020-03/flood_information-sheet.pdf",
        "published_at": "2020-03",
        "revision": "2020-03",
        "domain_id": "D01",
        "record_type": AtomicRecordType.EMERGENCY_ACTION,
        "max_pages": 6,
    },
    {
        "filename": "fema_power_outage_info.pdf",
        "doc_id": "FEMA-READY-OUTAGE-2020",
        "title": "FEMA Ready.gov Power Outage Information Sheet",
        "publisher": "Federal Emergency Management Agency (FEMA)",
        "source_url": "https://www.ready.gov/sites/default/files/2020-03/power-outage_information-sheet.pdf",
        "published_at": "2020-03",
        "revision": "2020-03",
        "domain_id": "D09",
        "record_type": AtomicRecordType.EMERGENCY_ACTION,
        "max_pages": 6,
    },
    {
        "filename": "fema_extreme_heat_info.pdf",
        "doc_id": "FEMA-READY-HEAT-2020",
        "title": "FEMA Ready.gov Extreme Heat Information Sheet",
        "publisher": "Federal Emergency Management Agency (FEMA)",
        "source_url": "https://www.ready.gov/sites/default/files/2020-03/extreme-heat_information-sheet.pdf",
        "published_at": "2020-03",
        "revision": "2020-03",
        "domain_id": "D07",
        "record_type": AtomicRecordType.EMERGENCY_ACTION,
        "max_pages": 6,
    },
    {
        "filename": "fema_are_you_ready_supply_checklist.pdf",
        "doc_id": "FEMA-READY-CHECKLIST-2021",
        "title": "FEMA Ready.gov Emergency Supply List",
        "publisher": "Federal Emergency Management Agency (FEMA)",
        "source_url": "https://www.ready.gov/sites/default/files/2021-02/ready_checklist.pdf",
        "published_at": "2021-02",
        "revision": "2021-02",
        "domain_id": "D22",
        "record_type": AtomicRecordType.RESOURCE_REQUIREMENT,
        "max_pages": 6,
    },
]


def main() -> int:
    if not PRIV_KEY_PATH.exists() or not PUB_KEY_PATH.exists():
        generate_ed25519_keypair(PRIV_KEY_PATH, PUB_KEY_PATH)

    DIST_PACK_DIR.mkdir(parents=True, exist_ok=True)
    db_path = DIST_PACK_DIR / "aegis_seed_corpus.db"
    if db_path.exists():
        db_path.unlink()

    storage = AegisStorage(db_path)
    seed_docs, seed_recs = storage.load_seed_registry(SEED_JSON)

    ft_engine = FaultTreeEngine(storage)
    for tree in build_seed_fault_trees():
        ft_engine.register_tree(tree)

    pipeline = DocumentIngestionPipeline(storage)
    reports = []
    source_ids: list[str] = []
    licenses: dict[str, str] = {}

    for item in REAL_PUBLIC_DOMAIN_SOURCES:
        pdf_file = RAW_DIR / item["filename"]
        if not pdf_file.exists():
            print(f"[WARN] Skipping missing raw PDF: {pdf_file}")
            continue
        spec = IngestionSourceSpec(
            doc_id=item["doc_id"],
            pdf_path=pdf_file,
            title=item["title"],
            publisher=item["publisher"],
            source_url=item["source_url"],
            published_at=item["published_at"],
            revision=item["revision"],
            language="en",
            jurisdiction="US",
            license="U.S. Government Public Domain",
            authority_tier=AuthorityTier.OFFICIAL_EMERGENCY_PUBLIC_HEALTH,
            domain_id=item["domain_id"],
            record_type=item["record_type"],
            max_pages=item["max_pages"],
        )
        rep = pipeline.ingest_pdf(spec)
        reports.append(
            {
                "doc_id": rep.doc_id,
                "pages": rep.pages_processed,
                "candidates": rep.total_candidates,
                "accepted": rep.accepted_records,
                "quarantined": rep.quarantined_records,
                "tables": rep.tables_extracted,
                "diagrams": rep.diagrams_extracted,
                "schema_valid_rate": rep.schema_valid_rate,
            }
        )
        source_ids.append(rep.doc_id)
        licenses[rep.doc_id] = "U.S. Government Public Domain"

    fts_count = storage.rebuild_fts_index()
    vec_count = build_embeddings_index(storage)
    # Checkpoint WAL cleanly before hashing the SQLite file
    storage.conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
    storage.close()

    total_candidates = sum(r["candidates"] for r in reports)
    total_accepted = sum(r["accepted"] for r in reports)
    total_quarantined = sum(r["quarantined"] for r in reports)
    overall_schema_valid = (
        sum(r["candidates"] * r["schema_valid_rate"] for r in reports) / max(total_candidates, 1)
    )

    val_report = {
        "seed_documents_loaded": seed_docs,
        "seed_records_loaded": seed_recs,
        "real_pdfs_ingested": len(reports),
        "pdf_candidates_extracted": total_candidates,
        "pdf_records_accepted": total_accepted,
        "pdf_records_quarantined": total_quarantined,
        "schema_valid_rate": round(overall_schema_valid, 4),
        "fts5_indexed_records": fts_count,
        "vector_indexed_records": vec_count,
        "per_document": reports,
    }
    report_path = DIST_PACK_DIR / "validation_report.json"
    report_path.write_text(json.dumps(val_report, indent=2), encoding="utf-8")

    manifest, tar_path = build_signed_knowledge_pack(
        pack_id="aegis-seed-essentials",
        domain_group="Emergency, Water, Food Preservation, Electrical & Preparedness Essentials",
        version="1.0.0",
        security_epoch=1,
        schema_version="001_initial_schema.sql",
        payload_files={
            "aegis_seed_corpus.db": db_path,
            "validation_report.json": report_path,
        },
        private_key_path=PRIV_KEY_PATH,
        public_key_id="aegis-ed25519-pub-v1",
        output_dir=DIST_PACK_DIR,
        source_manifest=source_ids,
        license_manifest=licenses,
        validation_report=val_report,
        known_limitations=[
            "Ingested federal PDFs reflect U.S. federal public-domain agencies (USDA/EPA/FEMA); Portugal/EU jurisdiction rules take precedence for emergency numbers (112/SNS24/CIAV), electrical codes (RTIEBT), and radio bands (ANACOM).",
            "Quarantined records with missing table headers or ambiguous units are excluded from trusted retrieval.",
        ],
    )
    print(
        f"[CORPUS BUILD OK] pack={manifest.pack_id}@{manifest.version} | pdfs={len(reports)} | "
        f"accepted={total_accepted} | quarantined={total_quarantined} | fts5={fts_count} | vectors={vec_count} | "
        f"bundle={tar_path.name}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
