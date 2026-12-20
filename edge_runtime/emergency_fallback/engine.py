"""Law 8 — Zero-LLM, Stdlib-Only + SQLite Emergency Fallback Mode.

CRITICAL INVARIANT:
This module MUST NOT import MLX, torch, numpy, pydantic, pint, fastapi, or any vector/LLM stack.
It must boot in < 50 ms and < 64 MB RSS even under 3% laptop battery or complete AI stack failure.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class EmergencyGuide:
    guide_id: str
    category: str
    title_en: str
    title_pt: str
    horizon: str
    safety_class: str
    immediate_action_en: tuple[str, ...]
    immediate_action_pt: tuple[str, ...]
    stop_conditions_en: tuple[str, ...]
    stop_conditions_pt: tuple[str, ...]
    source_citation: str


PORTUGAL_EU_CONTACTS: tuple[dict[str, str], ...] = (
    {"service": "Emergência Geral (INEM / Bombeiros / PSP / GNR)", "number": "112", "scope": "PT / EU"},
    {"service": "SNS 24 (Saúde / Triagem Clínica)", "number": "808 24 24 24", "scope": "PT"},
    {"service": "CIAV (Centro de Informação Antivenenos)", "number": "800 250 250", "scope": "PT"},
)

EMERGENCY_GUIDES: tuple[EmergencyGuide, ...] = (
    EmergencyGuide(
        guide_id="EMG-MEDICAL-BLEEDING",
        category="medical_emergency",
        title_en="Severe Bleeding / Medical Emergency",
        title_pt="Hemorragia Grave / Emergência Médica",
        horizon="0-5 minutes",
        safety_class="RED",
        immediate_action_en=(
            "Call 112 immediately (attempt even with no signal bar — emergency roaming tries any network).",
            "Apply firm, continuous direct pressure directly onto the wound using clean gauze or cloth.",
            "Do NOT remove soaked dressings — stack additional clean cloth on top and maintain hard pressure.",
            "For life-threatening limb bleeding uncontrolled by direct pressure: apply a commercial tourniquet 5–7 cm above the wound (never over a joint) until bleeding stops and note exact time.",
            "Keep the casualty warm to prevent trauma hypothermia.",
        ),
        immediate_action_pt=(
            "Ligue 112 imediatamente (tente mesmo sem rede do operador — chamadas de emergência tentam qualquer rede).",
            "Aplique pressão direta, firme e contínua sobre a ferida com compressa ou pano limpo.",
            "NÃO retire compressas ensanguentadas — coloque novas por cima mantendo pressão forte.",
            "Em hemorragia grave de membro não controlada por pressão direta: aplique torniquete comercial 5–7 cm acima da ferida (nunca numa articulação) até parar a hemorragia e registe a hora exata.",
            "Mantenha a vítima aquecida para prevenir hipotermia.",
        ),
        stop_conditions_en=(
            "Do not remove a properly placed tourniquet in the field.",
            "Do not administer unprescribed medications or fluids to an unconscious casualty.",
        ),
        stop_conditions_pt=(
            "Não remova um torniquete corretamente colocado no terreno.",
            "Não dê líquidos nem medicamentos a vítimas inconscientes.",
        ),
        source_citation="ERC-FIRSTAID-2021 (Section 4) | ANEPC-PT-EMERG-2024",
    ),
    EmergencyGuide(
        guide_id="EMG-FIRE-SMOKE-CO",
        category="fire_smoke",
        title_en="Fire, Smoke, Gas Leak or Carbon Monoxide",
        title_pt="Incêndio, Fumo, Fuga de Gás ou Monóxido de Carbono",
        horizon="0-5 minutes",
        safety_class="RED",
        immediate_action_en=(
            "EVACUATE IMMEDIATELY to open fresh air; stay low beneath smoke.",
            "If gas smell is present: do NOT toggle light switches, light flames, or use phones inside.",
            "Close doors behind you if safe to slow fire spread; call 112 from outside.",
            "If wildfire threatens and routes may close, evacuate EARLY via a verified open route.",
        ),
        immediate_action_pt=(
            "EVACUE IMEDIATAMENTE para o exterior com ar puro; mantenha-se baixo sob o fumo.",
            "Se cheirar a gás: NÃO acione interruptores elétricos, chamas ou telemóveis no interior.",
            "Feche portas atrás de si se for seguro; ligue 112 já no exterior.",
            "Em incêndio florestal próximo, evacue CEDO por uma via confirmadamente aberta.",
        ),
        stop_conditions_en=(
            "NEVER re-enter a smoke-, fire-, CO-, or gas-affected building until cleared by fire services.",
            "NEVER operate generators, charcoal grills, or unvented combustion heaters indoors or in garages.",
        ),
        stop_conditions_pt=(
            "NUNCA reentre num edifício com fumo, fogo, CO ou gás sem autorização dos Bombeiros.",
            "NUNCA utilize geradores, grelhadores ou aquecedores a combustão sem exaustão no interior.",
        ),
        source_citation="ANEPC-PT-EMERG-2024 | CDC/NIOSH CO Safety",
    ),
    EmergencyGuide(
        guide_id="EMG-UNSAFE-WATER",
        category="unsafe_water",
        title_en="Unsafe or Contaminated Drinking Water",
        title_pt="Água Imprópria ou Contaminada",
        horizon="5-60 minutes",
        safety_class="RED",
        immediate_action_en=(
            "First check for fuel/oil sheen, chemical smell, or industrial/flood runoff: IF PRESENT, DO NOT DRINK OR BOIL — switch to sealed potable reserves.",
            "For biologically contaminated clear water ONLY: bring to a rolling boil for >= 1 minute (>= 3 minutes above 2000 m altitude).",
            "If chlorinating clear water: use ONLY plain unscented NaOCl bleach with KNOWN label %, settle/filter clear first, wait >= 30 min, and verify free residual (0.2–0.5 mg/L) if DPD kit available.",
        ),
        immediate_action_pt=(
            "Verifique primeiro se há cheiro a combustível/químicos ou película oleosa: SE HOUVER, NÃO BEBA NEM FERVA — use água engarrafada/armazenada segura.",
            "Apenas para contaminação biológica em água limpa: ferva em ebulição franca >= 1 minuto (>= 3 minutos acima de 2000 m).",
            "Na cloração: use APENAS lixívia simples sem perfume nem detergente com % CONHECIDA no rótulo, filtre antes, aguarde >= 30 min.",
        ),
        stop_conditions_en=(
            "BLACK STOP: Boiling, bleach, and standard filters DO NOT remove fuel, solvents, pesticides, or heavy metals.",
            "BLACK STOP: Never guess dose for unknown-concentration or scented bleach.",
        ),
        stop_conditions_pt=(
            "PARAGEM ABSOLUTA: Ferver, lixívia e filtros comuns NÃO removem combustível, solventes, pesticidas ou metais pesados.",
            "PARAGEM ABSOLUTA: Nunca adivinhe doses com lixívia de concentração desconhecida ou perfumada.",
        ),
        source_citation="WHO-TN-WASH-2013 (TN05)",
    ),
    EmergencyGuide(
        guide_id="EMG-POWER-FLOODED-ELEC",
        category="power_failure",
        title_en="Power Failure, Flooded Electrical Hazard & Generator Safety",
        title_pt="Falha Elétrica, Risco Elétrico em Inundação e Geradores",
        horizon="0-5 minutes",
        safety_class="BLACK",
        immediate_action_en=(
            "DO NOT ENTER a flooded basement or standing water near electrical panels, outlets, or inverters.",
            "NEVER backfeed a generator into a wall outlet or breaker panel without a certified interlocked transfer switch.",
            "Operate fuel generators strictly outdoors >= 6 m from windows, doors, and air intakes.",
            "Keep refrigerator and freezer doors closed (unopened fridge holds ~4 hours; discard perishables >4°C for >2 hours).",
        ),
        immediate_action_pt=(
            "NÃO ENTRE em caves inundadas ou água parada junto a quadros elétricos, tomadas ou inversores.",
            "NUNCA ligue um gerador a uma tomada da casa nem ao quadro sem comutador de transferência certificado.",
            "Opere geradores estritamente no exterior a >= 6 m de portas, janelas e entradas de ar.",
            "Mantenha portas do frigorífico/congelador fechadas (frigorífico fechado conserva ~4 horas).",
        ),
        stop_conditions_en=(
            "Treat rooftop PV panels as LIVE high-voltage DC whenever exposed to daylight even if AC breakers are off.",
        ),
        stop_conditions_pt=(
            "Considere painéis solares fotovoltaicos sob TENSÃO DC LETAL sempre que expostos à luz do dia.",
        ),
        source_citation="IEC-60364-NEC690-PV | USDA-POWER-OUTAGE-FOOD",
    ),
    EmergencyGuide(
        guide_id="EMG-EARTHQUAKE-SHELTER",
        category="shelter_damage",
        title_en="Earthquake & Suspected Structural Damage",
        title_pt="Sismo e Suspeita de Danos Estruturais",
        horizon="0-5 minutes",
        safety_class="RED",
        immediate_action_en=(
            "During shaking: Drop, Cover under sturdy furniture, and Hold On away from windows.",
            "After shaking: evacuate damaged buildings cautiously; watch for falling masonry and downed wires.",
            "Expect strong aftershocks — do NOT re-enter buildings with diagonal cracks, leaning walls, or jammed doors.",
            "Shut off gas ONLY if you smell gas or hear hissing and the exterior valve is safely accessible.",
        ),
        immediate_action_pt=(
            "Durante o sismo: Baixar, Proteger sob mobiliário resistente e Aguardar longe de janelas.",
            "Após o sismo: saia com cuidado de edifícios danificados; afaste-se de fachadas e cabos caídos.",
            "Aguarde réplicas — NÃO reentre em edifícios com fissuras diagonais ou paredes inclinadas.",
            "Feche o gás APENAS se sentir cheiro ou assobio e a válvula exterior estiver acessível em segurança.",
        ),
        stop_conditions_en=(
            "Photographs or AI inspection CANNOT declare a damaged building safe to re-enter.",
        ),
        stop_conditions_pt=(
            "Fotografias ou análise visual por IA NÃO podem certificar um edifício danificado como seguro.",
        ),
        source_citation="FEMA-P2055-STRUCTURAL | ANEPC-PT-EMERG-2024",
    ),
    EmergencyGuide(
        guide_id="EMG-LOST-WEATHER-EVAC",
        category="lost_stranded",
        title_en="Lost, Stranded, Severe Weather & Emergency Comms",
        title_pt="Perdido, Isolado, Tempo Severo e Comunicações",
        horizon="5-60 minutes",
        safety_class="RED",
        immediate_action_en=(
            "STOP — stay put if lost and shelter is available; conserve phone/laptop battery immediately.",
            "Protect against hypothermia/heatstroke first (dry windproof shelter, insulation from ground, shade/hydration).",
            "Attempt 112 from high open ground; use whistles (3 blasts) or visual contrast signals for searchers.",
            "NEVER eat uncertain wild mushrooms, berries, or plants.",
        ),
        immediate_action_pt=(
            "PARE — permaneça no local seguro se estiver perdido; poupe bateria do telemóvel/portátil.",
            "Proteja-se primeiro da hipotermia ou golpe de calor (abrigo seco do vento, isolamento do solo, sombra/hidratação).",
            "Tente ligar 112 em ponto alto e aberto; utilize apito (3 silvos) ou sinais visuais contrastantes.",
            "NUNCA coma cogumelos, bagas ou plantas silvestres incertas.",
        ),
        stop_conditions_en=(
            "Do not travel through floodwater, active wildfire smoke, or treacherous terrain in darkness unless escaping immediate lethal danger.",
        ),
        stop_conditions_pt=(
            "Não atravesse águas de cheia, fumo denso de incêndio ou terreno perigoso à noite salvo perigo imediato.",
        ),
        source_citation="ANEPC-PT-EMERG-2024 | ANACOM-PT-RADIO-2024",
    ),
)


class EmergencyFallbackEngine:
    """Minimal-memory, zero-LLM emergency lookup operating on stdlib + optional SQLite DB."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path else None

    def list_guides(self, lang: str = "en", country: str = "PT") -> list[dict[str, Any]]:
        from edge_runtime.localization.country_profiles import (
            explain_source_for_country,
            get_country_profile,
            humanize_prose_acronyms,
        )

        is_pt = lang.lower().startswith("pt")
        prof = get_country_profile(country)
        emg_num = prof.emergency_primary

        def _adapt_line(line: str) -> str:
            out = line
            if prof.code not in ("PT", "EU", "ES", "FR", "DE", "IT"):
                out = out.replace("Call 112", f"Call {emg_num}").replace("call 112", f"call {emg_num}")
                out = out.replace("Attempt 112", f"Attempt {emg_num}")
                out = out.replace("Ligue 112", f"Ligue {emg_num}").replace("ligue 112", f"ligue {emg_num}")
                out = out.replace("Tente ligar 112", f"Tente ligar {emg_num}")
            return humanize_prose_acronyms(out, country_code=prof.code, lang=lang)

        results: list[dict[str, Any]] = []
        for g in EMERGENCY_GUIDES:
            src_cit = g.source_citation
            if prof.code != "PT":
                if prof.code in ("US", "CA"):
                    src_cit = (
                        src_cit.replace("ANEPC-PT-EMERG-2024", "FEMA / American Red Cross Emergency Reference")
                        .replace("ANACOM-PT-RADIO-2024", "FCC Part 95/97 Radio Reference")
                    )
                else:
                    src_cit = (
                        src_cit.replace(" | ANEPC-PT-EMERG-2024", "")
                        .replace("ANEPC-PT-EMERG-2024 | ", "")
                        .replace("ANEPC-PT-EMERG-2024", "International Civil Protection Reference")
                        .replace(" | ANACOM-PT-RADIO-2024", "")
                        .replace("ANACOM-PT-RADIO-2024", "ITU Regional Radio Reference")
                    )
            primary_doc = src_cit.split("|")[0].strip().split()[0]
            loc_meta = explain_source_for_country(primary_doc, country_code=prof.code, lang=lang)
            results.append(
                {
                    "guide_id": g.guide_id,
                    "category": g.category,
                    "title": g.title_pt if is_pt else g.title_en,
                    "horizon": g.horizon,
                    "safety_class": g.safety_class,
                    "immediate_action": [_adapt_line(x) for x in (g.immediate_action_pt if is_pt else g.immediate_action_en)],
                    "stop_conditions": [_adapt_line(x) for x in (g.stop_conditions_pt if is_pt else g.stop_conditions_en)],
                    "source_citation": src_cit,
                    "source_localized_label": loc_meta["display_badge"],
                    "source_country_note": loc_meta["country_adaptation_note"],
                }
            )
        return results

    def get_guide(self, category_or_id: str, lang: str = "en", country: str = "PT") -> dict[str, Any] | None:
        needle = category_or_id.strip().lower()
        for g in self.list_guides(lang=lang, country=country):
            if g["guide_id"].lower() == needle or g["category"].lower() == needle:
                return g
        return None

    def get_contacts(self, country: str = "PT", lang: str = "en") -> list[dict[str, str]]:
        if country.strip().upper() == "PT" and not lang.lower().startswith("en"):
            return list(PORTUGAL_EU_CONTACTS)
        from edge_runtime.localization.country_profiles import get_country_profile

        prof = get_country_profile(country)
        if prof.code == "PT" and lang == "en":
            return list(PORTUGAL_EU_CONTACTS)
        is_pt = lang.lower().startswith("pt")
        return [
            {
                "service": c["service_pt"] if is_pt else c["service_en"],
                "number": c["number"],
                "scope": c.get("scope", prof.code),
            }
            for c in prof.contacts
        ]

    def read_basic_inventory(self) -> list[dict[str, Any]]:
        """Read-only SQLite fallback to inspect water/food/meds even if main runtime fails."""
        if not self.db_path or not self.db_path.exists():
            return []
        try:
            conn = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT item_id, category, name, quantity, unit, expiration_date FROM inventory_items ORDER BY category, name"
            ).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except sqlite3.Error:
            return []

    def export_static_emergency_json(self, output_path: Path) -> Path:
        payload = {
            "mode": "AEGIS-M4 EMERGENCY FALLBACK (ZERO-LLM)",
            "contacts_pt_eu": self.get_contacts(),
            "guides_en": self.list_guides("en"),
            "guides_pt": self.list_guides("pt"),
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return output_path
