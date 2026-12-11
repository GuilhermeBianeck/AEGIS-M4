"""Self-contained air-gapped deterministic multilingual query embedder (zero cloud_pipeline imports)."""

from __future__ import annotations

import hashlib
import re
import unicodedata

import numpy as np

DEFAULT_VECTOR_DIM = 384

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

_TOKEN_CANONICAL: dict[str, str] = {
    term: grp[0] for grp in _SYNONYM_GROUPS for term in grp
}


def _fold(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def canonical_survival_terms(text: str) -> set[str]:
    """Return canonical cross-lingual PT/EN survival concepts present in text (zero network)."""
    tokens = re.findall(r"[a-z0-9_]+", _fold(text))
    return {_TOKEN_CANONICAL[t] for t in tokens if t in _TOKEN_CANONICAL}


def embed_query(text: str, dim: int = DEFAULT_VECTOR_DIM) -> np.ndarray:
    """Compute 384-d unit-normalized float32 vector matching Phase 2 SQLite evidence_embeddings."""
    vec = np.zeros(dim, dtype=np.float32)
    tokens = re.findall(r"[a-z0-9_]+", _fold(text))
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
