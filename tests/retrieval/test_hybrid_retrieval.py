"""Phase 3 Retrieval Tests: Exact ID, FTS5, Disk Vectors, RRF, Corruption Fallback & Context Warnings."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from edge_runtime.retrieval.context_builder import ContextAssembler
from edge_runtime.retrieval.hybrid import HybridRetriever
from edge_runtime.storage.db import AegisStorage

pytestmark = pytest.mark.phase3

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"


def test_hybrid_retrieval_exact_fts_vectors_and_bilingual_query(tmp_path: Path) -> None:
    assert SEED_DB.exists(), "Phase 2 signed seed corpus DB must exist"
    db_copy = tmp_path / "corpus.db"
    shutil.copy2(SEED_DB, db_copy)

    with AegisStorage(db_copy) as storage:
        retriever = HybridRetriever(storage)

        # 1. Exact identifier + bilingual PT/EN query (Scenario #49)
        res_pt_en = retriever.search("Quais são os limites ANACOM para rádio PMR446 em Portugal?", top_k=5)
        assert len(res_pt_en.hits) >= 1
        assert res_pt_en.hits[0].record.doc_id == "ANACOM-PT-RADIO-2024"
        assert res_pt_en.hits[0].exact_match is True

        # 2. Real ingested EPA + WHO water disinfection recall
        res_water = retriever.search("emergency drinking water bleach chlorine residual turbidity", top_k=6)
        doc_ids = {h.citation.doc_id for h in res_water.hits}
        assert "WHO-TN-WASH-2013" in doc_ids or "EPA-816-F-15-003-WATER" in doc_ids
        assert res_water.vector_index_degraded is False

        # 3. ContextAssembler NEVER truncates safety warnings even under extreme tiny token budget
        assembler = ContextAssembler()
        assembled = assembler.assemble(
            res_water.hits,
            max_context_tokens=140,
            triage_warnings=["BLACK STOP: Boiling and bleach DO NOT remove fuel or chemical contamination."],
        )
        assert "MANDATORY SAFETY WARNINGS & LIMITATIONS" in assembled.context_text
        assert "DO NOT remove fuel" in assembled.context_text
        assert len(assembled.preserved_safety_warnings) >= 1


def test_corrupted_vector_index_degrades_gracefully_to_exact_and_fts5(tmp_path: Path) -> None:
    """Scenario #45 & Law 8: Corrupted local vector BLOBs MUST NOT break retrieval."""
    db_copy = tmp_path / "corrupt_vec.db"
    shutil.copy2(SEED_DB, db_copy)

    with AegisStorage(db_copy) as storage:
        # Deliberately corrupt all vector blobs with garbage truncated bytes
        with storage.conn:
            storage.conn.execute("UPDATE evidence_embeddings SET vector_blob = X'DEADBEEF'")

        retriever = HybridRetriever(storage)
        res = retriever.search("PMR446 chlorine bleach pressure canning", top_k=5)
        assert res.vector_index_degraded is True
        assert "corrupted vector" in (res.degradation_note or "").lower()
        assert len(res.hits) >= 2
