"""Section 6.6 — Air-Gapped Hybrid Retrieval (Exact ID + SQLite FTS5 BM25 + Disk Vectors + RRF).

Degrades gracefully if evidence_embeddings is missing or corrupted (Law 8 / Scenario #45).
"""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass, field

import numpy as np

from edge_runtime.retrieval.embedder import DEFAULT_VECTOR_DIM, canonical_survival_terms, embed_query
from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import AtomicEvidenceRecord, Citation

_ID_CANDIDATE_RE = re.compile(
    r"\b(?:[A-Z]{2,}[0-9][A-Z0-9\-]*|PMR446|NaOCl|IGBT|MOSFET|R\d{2,4}[A-Za-z]?|E\d{2}T-\w+|112|808242424|800250250|TN\d{2}|690\.7|ibuprofen\w*|warfarin)\b",
    re.I,
)


@dataclass
class RetrievedHit:
    record: AtomicEvidenceRecord
    citation: Citation
    rrf_score: float
    exact_match: bool = False
    fts_rank: int | None = None
    vector_rank: int | None = None
    vector_cosine: float | None = None
    rerank_score: float | None = None


@dataclass
class RetrievalResult:
    query: str
    hits: list[RetrievedHit] = field(default_factory=list)
    vector_index_degraded: bool = False
    degradation_note: str | None = None


class HybridRetriever:
    """Combines exact identifier lookup, FTS5 BM25, and SQLite disk-backed vectors via RRF."""

    def __init__(self, storage: AegisStorage, rrf_k: int = 60) -> None:
        self.storage = storage
        self.rrf_k = rrf_k

    def _vector_search(
        self, query: str, domain_id: str | None = None, limit: int = 12
    ) -> tuple[list[tuple[str, float]], bool, str | None]:
        """Search disk-backed float32 BLOBs in SQLite evidence_embeddings; fail-safe on corruption."""
        q_vec = embed_query(query, dim=DEFAULT_VECTOR_DIM)
        if float(np.linalg.norm(q_vec)) == 0.0:
            return [], False, None

        sql = """
            SELECT ee.record_id, ee.dim, ee.vector_blob
            FROM evidence_embeddings ee
            JOIN atomic_evidence ae ON ee.record_id = ae.record_id
            JOIN source_documents sd ON ae.doc_id = sd.doc_id
            WHERE ae.is_test_fixture = 0
              AND sd.is_test_fixture = 0
              AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
              AND sd.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        """
        params: list[str] = []
        if domain_id:
            sql += " AND ae.domain_id = ?"
            params.append(domain_id)

        try:
            rows = self.storage.conn.execute(sql, params).fetchall()
        except sqlite3.Error as exc:
            return [], True, f"Vector table unavailable ({exc}); degraded cleanly to exact + FTS5."

        if not rows:
            return [], True, "Vector index empty; degraded cleanly to exact + FTS5."

        scored: list[tuple[str, float]] = []
        corrupted_rows = 0
        for r in rows:
            dim = int(r["dim"])
            blob = r["vector_blob"]
            if dim != DEFAULT_VECTOR_DIM or not isinstance(blob, (bytes, bytearray)) or len(blob) != dim * 4:
                corrupted_rows += 1
                continue
            vec = np.frombuffer(blob, dtype="<f4")
            if not np.all(np.isfinite(vec)):
                corrupted_rows += 1
                continue
            cos = float(np.dot(q_vec, vec))
            scored.append((r["record_id"], cos))

        degraded = corrupted_rows > 0
        note = (
            f"Skipped {corrupted_rows} corrupted vector row(s); exact + FTS5 unaffected (Law 8)."
            if degraded
            else None
        )
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:limit], degraded, note

    def search(
        self,
        query: str,
        domain_id: str | None = None,
        top_k: int = 6,
        enable_vectors: bool = True,
        enable_rerank: bool = True,
    ) -> RetrievalResult:
        # 1. Exact Identifier Matching (part numbers, error codes, meds, refrigerants, standards)
        exact_ids: dict[str, AtomicEvidenceRecord] = {}
        for tok in _ID_CANDIDATE_RE.findall(query):
            for rec in self.storage.find_by_exact_identifier(tok, domain_id=domain_id, trusted_only=True):
                exact_ids[rec.record_id] = rec
        # Also test whole tokens for bilingual exact ID matches (e.g. "ibuprofeno", "PMR446")
        for tok in re.findall(r"[A-Za-zÀ-ÿ0-9_\-\.]{3,}", query):
            for rec in self.storage.find_by_exact_identifier(tok, domain_id=domain_id, trusted_only=True):
                exact_ids[rec.record_id] = rec

        # 2. SQLite FTS5 BM25 Search (with bilingual PT<->EN canonical expansion if raw FTS is sparse)
        fts_hits = self.storage.search_fts(query, domain_id=domain_id, limit=max(top_k * 3, 15))
        q_canon = canonical_survival_terms(query)
        if len(fts_hits) < 3 and q_canon:
            expanded_q = f"{query} {' '.join(sorted(q_canon))}"
            extra_fts = self.storage.search_fts(expanded_q, domain_id=domain_id, limit=max(top_k * 3, 15))
            seen_fts = {r.record_id for r, _ in fts_hits}
            for rec, sc in extra_fts:
                if rec.record_id not in seen_fts:
                    fts_hits.append((rec, sc))
                    seen_fts.add(rec.record_id)
        fts_ranks: dict[str, int] = {rec.record_id: idx for idx, (rec, _) in enumerate(fts_hits, 1)}
        records_cache: dict[str, AtomicEvidenceRecord] = {rec.record_id: rec for rec, _ in fts_hits}
        records_cache.update(exact_ids)

        # 3. Disk-Backed Dense Vector Search (gracefully degrades if corrupted)
        vec_ranks: dict[str, int] = {}
        vec_cos: dict[str, float] = {}
        degraded = False
        degradation_note = None
        if enable_vectors:
            vec_hits, degraded, degradation_note = self._vector_search(query, domain_id=domain_id, limit=max(top_k * 3, 15))
            for idx, (rid, cos) in enumerate(vec_hits, 1):
                if cos >= 0.18:
                    vec_ranks[rid] = idx
                    vec_cos[rid] = cos
                    if rid not in records_cache:
                        rec = self.storage.get_record(rid, trusted_only=True)
                        if rec is not None:
                            records_cache[rid] = rec

        # 4. Reciprocal Rank Fusion (RRF — fusion method, distinct from reranking)
        candidate_ids = set(exact_ids.keys()) | set(fts_ranks.keys()) | set(vec_ranks.keys())
        hits: list[RetrievedHit] = []
        from edge_runtime.storage.db import _STOPWORDS

        q_tokens = {
            t.lower()
            for t in re.findall(r"[A-Za-zÀ-ÿ0-9_]{3,}", query)
            if t.lower() not in _STOPWORDS
        }

        for rid in candidate_ids:
            rec = records_cache.get(rid)
            if rec is None:
                continue
            try:
                cit = self.storage.build_citation(rec)
            except ValueError:
                continue

            is_exact = rid in exact_ids
            rec_text = f"{rec.title} {rec.body_text}"
            rec_tokens = {t.lower() for t in re.findall(r"[A-Za-zÀ-ÿ0-9_]{3,}", rec_text)}
            overlap_count = len(q_tokens & rec_tokens)
            overlap = overlap_count / max(len(q_tokens), 1)
            canon_overlap = len(q_canon & canonical_survival_terms(rec_text)) if q_canon else 0

            # Precision guardrail (Law 1 / Scenario #50): drop weak false hits while preserving cross-lingual PT<->EN matches
            if not is_exact:
                has_strong_vec = vec_cos.get(rid, 0.0) >= 0.28
                has_crosslingual_match = (canon_overlap >= 2) or (canon_overlap >= 1 and vec_cos.get(rid, 0.0) >= 0.18)
                has_sufficient_lexical = (
                    (len(q_tokens) <= 2 and overlap_count >= 1)
                    or (len(q_tokens) > 2 and overlap_count >= 2 and overlap >= 0.22)
                )
                if not (has_strong_vec or has_crosslingual_match or has_sufficient_lexical):
                    continue

            rrf = 0.0
            if is_exact:
                rrf += 0.12  # strong deterministic boost for exact identifier hit
            if rid in fts_ranks:
                rrf += 1.0 / (self.rrf_k + fts_ranks[rid])
            if rid in vec_ranks:
                rrf += 1.0 / (self.rrf_k + vec_ranks[rid])

            # Optional compact lexical/authority reranker stage (explicitly separate from RRF)
            rerank_val: float | None = None
            if enable_rerank:
                doc = self.storage.get_source_document(rec.doc_id)
                tier_bonus = (8 - int(doc.authority_tier)) * 0.01 if doc else 0.0
                rerank_val = round(rrf + 0.08 * overlap + tier_bonus, 6)

            hits.append(
                RetrievedHit(
                    record=rec,
                    citation=cit,
                    rrf_score=round(rrf, 6),
                    exact_match=is_exact,
                    fts_rank=fts_ranks.get(rid),
                    vector_rank=vec_ranks.get(rid),
                    vector_cosine=round(vec_cos[rid], 4) if rid in vec_cos else None,
                    rerank_score=rerank_val,
                )
            )

        hits.sort(
            key=lambda h: (h.rerank_score if h.rerank_score is not None else h.rrf_score),
            reverse=True,
        )
        return RetrievalResult(
            query=query,
            hits=hits[:top_k],
            vector_index_degraded=degraded,
            degradation_note=degradation_note,
        )
