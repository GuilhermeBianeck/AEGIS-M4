"""Offline-capable disk-backed dense vector embedding & SQLite BLOB indexer (Phase 2/3)."""

from __future__ import annotations

import hashlib
import re
import unicodedata
from datetime import datetime, timezone

import numpy as np

from edge_runtime.storage.db import AegisStorage

DEFAULT_VECTOR_DIM = 384
DEFAULT_EMBEDDING_MODEL_ID = "aegis-multilingual-charword-hash-384-v1"

# Multilingual EN <-> PT survival domain synonym folding for cross-lingual dense recall
_SYNONYM_GROUPS: tuple[tuple[str, ...], ...] = (
    ("water", "agua", "potable", "drinking", "well", "poco", "bleach", "lixivia", "chlorine", "cloro"),
    ("fire", "fogo", "incendio", "wildfire", "smoke", "fumo", "carbon", "monoxide", "monoxido"),
    ("flood", "cheia", "inundacao", "floodwater", "basement", "cave", "submerged"),
    ("earthquake", "sismo", "terramoto", "aftershock", "replica", "structural", "estrutural", "crack", "fissura"),
    ("bleeding", "hemorragia", "tourniquet", "torniquete", "wound", "ferida", "pressure", "pressao"),
    ("solar", "pv", "fotovoltaico", "inverter", "inversor", "voc", "mppt", "battery", "bateria", "lifepo4", "bms"),
    ("generator", "gerador", "backfeed", "transfer", "comutador", "outlet", "tomada", "blackout", "apagao"),
    ("canning", "conserva", "botulism", "botulismo", "beans", "feijao", "tomatoes", "tomate", "altitude"),
    ("hydraulic", "hidraulico", "pressure", "pressao", "cylinder", "cilindro", "cribbing", "lockout"),
    ("welding", "soldadura", "soldar", "polarity", "polaridade", "dcen", "dcep", "electrode", "eletrodo"),
    ("medicine", "medicamento", "medication", "dose", "dosagem", "interaction", "interacao", "expired", "expirado"),
    ("radio", "pmr446", "anacom", "vhf", "uhf", "frequency", "frequencia", "antenna", "antena"),
    ("cold", "frio", "hypothermia", "hipotermia", "heat", "calor", "heatstroke", "fridge", "frigorifico"),
    ("igbt", "mosfet", "pinout", "semiconductor", "capacitor", "gate", "driver"),
    ("potato", "batata", "batatas", "blight", "mildio", "phytophthora", "fungus", "fungo", "fungicida", "folhas", "bolor", "bordeaux", "bordalesa", "cavalinha", "horsetail", "crop", "horta"),
    ("zoe", "renault", "ze40", "ze50", "lbc", "soh", "bms", "obd", "canze", "ddt4all", "chameleon", "ev", "eletrico", "tracao"),
    ("fallout", "nuclear", "radiation", "radiacao", "shelter", "abrigo", "ventilation", "ventilacao"),
    ("soap", "sabao", "lye", "soda", "potash", "cinza", "ash", "sodis", "rainwater", "chuva", "saline", "soro", "ors", "ferment", "fermentacao"),
    ("burn", "burns", "queimadura", "queimaduras", "blister", "blisters", "bolha", "bolhas", "butter", "manteiga", "scald", "fervente"),
    ("can", "cans", "canned", "lata", "latas", "estufada", "bulging", "swollen", "mold", "mofo", "bolor", "spoilage", "repolho", "cabbage"),
    ("insulin", "insulina", "coldchain", "geladeira", "frigorifico", "freezer", "congelado", "gelo", "vaccine", "vacina"),
    ("lightning", "trovoada", "raio", "raios", "thunderstorm", "pinheiro", "arvore", "tree", "gruta", "cave", "ridge", "crista"),
    ("fatigue", "fadiga", "sleep", "dormir", "sono", "deprivation", "rest", "descanso", "chainsaw", "motosserra"),
    ("rigging", "jack", "macaco", "cribbing", "cavalete", "cavaletes", "preguica", "sling", "cinta", "rope", "corda", "pulley", "polia", "hoist"),
    ("fuel", "combustivel", "gasoline", "gasolina", "diesel", "gasoleo", "drum", "bidao", "garrafao", "garrafoes", "esquentador", "ignition"),
    ("smps", "fonte", "lampada", "bulb", "incandescente", "led", "resistor", "diode", "diodo", "rectifier", "retificadora"),
    ("chimney", "chamine", "salamandra", "stove", "creosote", "flue", "lenha", "wood"),
    ("pump", "bomba", "furo", "balao", "hidropressor", "bladder", "membrana", "pressostato"),
    ("choking", "engasgamento", "engasgou", "cpr", "rcp", "cardiac", "cardiaca", "anaphylaxis", "anafilaxia", "epipen", "adrenalina"),
)

_TOKEN_CANONICAL: dict[str, str] = {}
for _grp in _SYNONYM_GROUPS:
    _canon = _grp[0]
    for _term in _grp:
        _TOKEN_CANONICAL[_term] = _canon


def _fold_text(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def embed_text_deterministic(text: str, dim: int = DEFAULT_VECTOR_DIM) -> np.ndarray:
    """Deterministic multilingual word + char-trigram + concept-folded dense float32 unit vector.

    Requires zero external downloads, <1 MB RAM, and runs identically across air-gapped hosts.
    """
    vec = np.zeros(dim, dtype=np.float32)
    folded = _fold_text(text)
    tokens = re.findall(r"[a-z0-9_]+", folded)
    if not tokens:
        return vec

    features: list[tuple[str, float]] = []
    for tok in tokens:
        features.append((f"w:{tok}", 1.5))
        if tok in _TOKEN_CANONICAL:
            features.append((f"c:{_TOKEN_CANONICAL[tok]}", 2.2))
        if len(tok) >= 4:
            for i in range(len(tok) - 2):
                features.append((f"g:{tok[i:i+3]}", 0.45))

    # Bigrams for technical compound terms (e.g., "free chlorine", "dc bus", "gate driver")
    for a, b in zip(tokens, tokens[1:]):
        features.append((f"b:{a}_{b}", 1.2))

    for feat, weight in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        idx = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[idx] += sign * weight

    norm = float(np.linalg.norm(vec))
    if norm > 0.0:
        vec /= norm
    return vec


def build_embeddings_index(
    storage: AegisStorage,
    dim: int = DEFAULT_VECTOR_DIM,
    model_id: str = DEFAULT_EMBEDDING_MODEL_ID,
) -> int:
    """Index all trusted non-fixture atomic_evidence rows into SQLite evidence_embeddings."""
    rows = storage.conn.execute(
        """
        SELECT ae.record_id, ae.title, ae.body_text
        FROM atomic_evidence ae
        JOIN source_documents sd ON ae.doc_id = sd.doc_id
        WHERE ae.is_test_fixture = 0
          AND sd.is_test_fixture = 0
          AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
          AND sd.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        """
    ).fetchall()

    now = datetime.now(timezone.utc).isoformat()
    with storage.conn:
        storage.conn.execute("DELETE FROM evidence_embeddings")
        for r in rows:
            ids = [
                x["identifier_key"]
                for x in storage.conn.execute(
                    "SELECT identifier_key FROM evidence_identifiers WHERE record_id = ?", (r["record_id"],)
                ).fetchall()
            ]
            combined = f"{r['title']}\n{' '.join(ids)}\n{r['body_text']}"
            vec = embed_text_deterministic(combined, dim=dim)
            storage.conn.execute(
                """
                INSERT INTO evidence_embeddings (record_id, model_id, dim, vector_blob, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (r["record_id"], model_id, dim, vec.astype("<f4").tobytes(), now),
            )
    return len(rows)
