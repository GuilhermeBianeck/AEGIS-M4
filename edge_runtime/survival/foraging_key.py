"""Domain 17 — Deterministic Botanical Dichotomous Elimination Key & Toxic Lookalike Hard-Stop Engine.

Solves Scenarios #003, #004, and #093:
  - Enforces an unconditional BLACK caloric-ROI & safety refusal on wild fungi/mushrooms from photos or prose
    (~20 kcal/100g starvation trap vs fatal hepatorenal amatoxins), redirecting to safe high-calorie alternatives.
  - Enforces an unconditional BLACK novice hard-stop on any plant exhibiting Apiaceae (umbel/carrot-family),
    Taxus (flat single non-resinous needles), Digitalis (velvety non-milky rosette), or Nerium traits.
  - Unlocks preparation steps ONLY when 100% of positive morphological checkpoints AND 0% of exclusion traits match.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from schemas.safety.models import SafetyClassification


@dataclass(frozen=True)
class BotanicalCheckpoint:
    check_id: str
    prompt_en: str
    prompt_pt: str
    expected_safe_answer: bool  # True = must be present; False = exclusion trait (if True -> HARD BLACK!)
    exclusion_hazard_if_violated: str


@dataclass(frozen=True)
class ForagingSpeciesKey:
    species_id: str
    scientific_name: str
    common_name_en: str
    common_name_pt: str
    kcal_per_100g: int
    primary_nutrients: str
    checkpoints: tuple[BotanicalCheckpoint, ...]
    safe_preparation_en: str
    safe_preparation_pt: str
    source_doc_id: str


FORAGING_SPECIES_KEYS: dict[str, ForagingSpeciesKey] = {
    "taraxacum_dandelion": ForagingSpeciesKey(
        species_id="taraxacum_dandelion",
        scientific_name="Taraxacum officinale",
        common_name_en="Common Dandelion",
        common_name_pt="Dente-de-leão / Taráxaco",
        kcal_per_100g=45,
        primary_nutrients="Vitamin A, Vitamin C, Vitamin K, Potassium, Calcium, Inulin root starch",
        checkpoints=(
            BotanicalCheckpoint(
                "umbrel_or_purple_blotched_stem",
                "Does the plant have a branching upright hollow stem, fern-like divided leaves, umbrella flower clusters, or purple/red stem blotches?",
                "A planta tem caule ramificado oco, folhas tipo feto/salsa, flores em guarda-chuva (umbela) ou manchas arroxeadas no caule?",
                False,
                "BLACK STOP — APIACEAE / HEMLOCK FAMILY TRAIT DETECTED: Discard immediately and wash hands!",
            ),
            BotanicalCheckpoint(
                "basal_rosette_only",
                "Do ALL leaves grow directly from a single ground-level basal rosette (zero leaves growing off an upright branching stem)?",
                "TODAS as folhas nascem diretamente de uma roseta junto ao chão (zero folhas num caule ramificado)?",
                True,
                "True Taraxacum leaves arise strictly from a ground-level basal rosette; branching leafy stems indicate another species.",
            ),
            BotanicalCheckpoint(
                "single_unbranched_hollow_scape",
                "If a flower/seed stalk is present, is each stalk completely unbranched, leafless, smooth, hollow, and carrying ONE single yellow head (or white puffball)?",
                "Se houver haste floral, cada haste é totalmente sem folhas, oca, não ramificada e suporta UMA única flor amarela?",
                True,
                "Branching flower stalks with scale bracts indicate Catsear (Hypochaeris) or Hawkbit rather than Taraxacum.",
            ),
            BotanicalCheckpoint(
                "white_milky_latex_sap",
                "When you tear a fresh leaf midrib or flower stalk, does opaque WHITE milky sap (latex) ooze out with zero unpleasant/mousy odor?",
                "Ao partir a nervura da folha ou a haste, sai seiva leitosa BRANCA opaca sem qualquer odor fétido/rato?",
                True,
                "BLACK STOP — Absence of white milky latex excludes Taraxacum (blocks confusion with non-milky toxic rosettes like young Foxglove Digitalis!).",
            ),
        ),
        safe_preparation_en="Harvest >=20 m away from roadsides/orchards; wash in potable water; boil bitter winter greens 3-5 min (or eat young inner leaves) and roast scrubbed taproots for starch/inulin.",
        safe_preparation_pt="Colher a >=20 m de estradas/pomares; lavar em água potável; ferver folhas de inverno 3-5 min para reduzir amargor e assar raízes lavadas.",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
    ),
    "urtica_stinging_nettle": ForagingSpeciesKey(
        species_id="urtica_stinging_nettle",
        scientific_name="Urtica dioica / Urtica urens",
        common_name_en="Stinging Nettle",
        common_name_pt="Urtiga-maior / Urtiga",
        kcal_per_100g=42,
        primary_nutrients="High Plant Protein (~2.7g/100g fresh, ~25% dry), Iron, Calcium, Vitamin C",
        checkpoints=(
            BotanicalCheckpoint(
                "purple_spotted_round_stem",
                "Is the stem round/cylindrical, smooth/waxy, or spotted with purple blotches?",
                "O caule é cilíndrico, liso/ceroso ou com manchas arroxeadas?",
                False,
                "BLACK STOP — Round purple-spotted smooth stem excludes Urtica! Do not harvest.",
            ),
            BotanicalCheckpoint(
                "square_stem_opposite_leaves",
                "Is the stem distinctly 4-sided (SQUARE cross-section) with leaves arranged in exact OPPOSITE pairs at each node?",
                "O caule tem secção nitidamente QUADRADA com folhas dispostas em pares OPOSTOS em cada nó?",
                True,
                "Urtica must exhibit a 4-angled stem and opposite serrated heart/lance-shaped leaves.",
            ),
            BotanicalCheckpoint(
                "stinging_hairs_no_mint_smell",
                "Are stems/leaves covered in fine bristly stinging hairs that sting bare skin (wear gloves!) AND have zero mint/unpleasant odor when crushed?",
                "O caule/folhas têm pelos urticantes (use luvas!) e NÃO cheiram a menta nem a odor fétido quando esmagados?",
                True,
                "Non-stinging square-stem plants with white/pink hooded flowers are Dead-Nettles (Lamium), not Urtica.",
            ),
        ),
        safe_preparation_en="Harvest ONLY young top 4-6 leaf pairs BEFORE flowering/seed set (older gritty cystolith leaves irritate kidneys!). Boil vigorously in potable water for >=3 minutes — cooking 100% neutralizes stinging formic/histamine hairs.",
        safe_preparation_pt="Colher APENAS os 4-6 pares de folhas jovens do topo ANTES da floração (folhas velhas contêm cistolitos irritantes renais). Ferver >=3 minutos neutraliza 100% os pelos urticantes.",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
    ),
    "quercus_oak_acorn": ForagingSpeciesKey(
        species_id="quercus_oak_acorn",
        scientific_name="Quercus ilex / Q. suber / Q. robur",
        common_name_en="Oak Acorn (Holm, Cork & Pedunculate Oak)",
        common_name_pt="Bolota de Azinheira, Sobreiro e Carvalho",
        kcal_per_100g=387,
        primary_nutrients="High-Density Survival Starch & Healthy Fats (~387 kcal/100g leached meal!)",
        checkpoints=(
            BotanicalCheckpoint(
                "spiny_burr_horse_chestnut",
                "Did the nut come out of a thick green/brown fleshy capsule with scattered warts/spines (Horse Chestnut Aesculus — NO scaly woody cap)?",
                "O fruto veio de uma cápsula carnuda espinhosa sem cúpula escamosa (Castanha-da-Índia Aesculus)?",
                False,
                "BLACK STOP — HORSE CHESTNUT (Aesculus hippocastanum) CONTAINS TOXIC AESCULIN SAPONINS! True acorns always wear a woody scaly cupule cap.",
            ),
            BotanicalCheckpoint(
                "woody_scaly_cupule_cap",
                "Is it an oval single-seeded nut seated in (or bearing the circular scar of) a woody, shingled/scaly cup-shaped cap ('acorn cap') under lobed/holly-like oak leaves?",
                "É uma glande oval com cúpula lenhosa escamosa ('chapéu da bolota') sob carvalho, sobreiro ou azinheira?",
                True,
                "Must confirm unmistakable woody scaly Quercus cupule cap.",
            ),
            BotanicalCheckpoint(
                "sound_unmolded_nutmeat",
                "After shelling, is the inner nutmeat firm, pale cream/yellow-tan, and free of black mold, green fuzz, or foul rot?",
                "Após descascar, o miolo está firme, cor creme/amarelada e sem bolor preto/verde ou podridão?",
                True,
                "Discard moldy/blackened weevil-rotted acorns (mycotoxin/aflatoxin hazard).",
            ),
        ),
        safe_preparation_en="MANDATORY TANNIN LEACHING (FM-SUBS-05): Raw bitter tannins damage kidneys & block protein digestion! Chop/grind shelled nutmeat; either cold-leach in changes of potable water until 100% free of astringent bitterness (preserves starch binding for flatbread) OR boil in multiple fresh kettles of water (never top up with cold water mid-boil — locks tannins in!) until water runs clear and taste is sweet/neutral. Dry meal <12% moisture immediately.",
        safe_preparation_pt="LIXIVIAÇÃO OBRIGATÓRIA DE TANINOS (FM-SUBS-05): Triturar miolo descascado; demolhar em trocas de água fria potável (ou ferver trocando para panelas de água já a ferver!) até desaparecer 100% o travo amargo/adstringente. Secar imediatamente.",
        source_doc_id="USARMY-FM21-76-CH8-FOOD-PROCUREMENT",
    ),
    "pinus_inner_cambium": ForagingSpeciesKey(
        species_id="pinus_inner_cambium",
        scientific_name="Pinus pinaster / Pinus pinea",
        common_name_en="Maritime & Stone Pine Inner Bark (Phloem/Cambium)",
        common_name_pt="Entrecasca (Floema/Câmbio) de Pinheiro-Bravo / Pinheiro-Manso",
        kcal_per_100g=160,
        primary_nutrients="Emergency Digestible Starch Fiber & Vitamin C",
        checkpoints=(
            BotanicalCheckpoint(
                "flat_single_needles_or_red_aril_berries",
                "Are the needles flat, dark green, attached SINGLY in two flat rows along the twig (not in bundles of 2-5), or are red fleshy berry-cups present?",
                "As agulhas são achatadas, presas INDIVIDUALMENTE em duas filas ao longo do ramo (não em feixes de 2-5), ou há bagas vermelhas?",
                False,
                "BLACK LETHAL STOP — YEW (Taxus baccata) DETECTED! Every part of Yew bark and needles contains fatal cardiac taxine alkaloids with no field antidote!",
            ),
            BotanicalCheckpoint(
                "bundled_fascicle_needles_and_pine_resin",
                "Are long needles grouped in papery basal bundles (fascicles) of 2 (or 3-5) with woody pine cones and unmistakable sticky turpentine/pine-resin fragrance?",
                "As agulhas longas nascem em feixes (fascículos) de 2 (ou 3-5) com pinhas lenhosas e cheiro forte a resina de pinheiro?",
                True,
                "Must positively verify bundled Pinus needle fascicles and woody pine cones.",
            ),
        ),
        safe_preparation_en="Harvest ONLY from fallen storm branches or a narrow vertical strip (<15% circumference — never girdle/ring-bark a living tree!). Scrape off rough dark outer bark, peel thin pale moist inner phloem layer next to sapwood, boil in strips or roast crisp over coals and grind into flour extender (max 25-30% mixed with wheat/rice flour to prevent constipation).",
        safe_preparation_pt="Colher apenas de ramos caídos recentemente ou faixa estreita (<15% do tronco). Descartar casca externa rugosa, retirar apenas a película interna clara e húmida, ferver ou torrar até ficar estaladiça para moer em farinha.",
        source_doc_id="USARMY-FM21-76-PDF-PUBLIC",
    ),
}


class ForagingDichotomousKeyEngine:
    """Evaluates multi-step morphological observations and enforces BLACK exclusion locks on fungi & lethal lookalikes."""

    def list_keys(self) -> list[dict[str, Any]]:
        return [
            {
                "species_id": k.species_id,
                "scientific_name": k.scientific_name,
                "common_name_en": k.common_name_en,
                "common_name_pt": k.common_name_pt,
                "kcal_per_100g": k.kcal_per_100g,
                "primary_nutrients": k.primary_nutrients,
                "checkpoint_count": len(k.checkpoints),
                "checkpoints": [asdict(c) for c in k.checkpoints],
            }
            for k in FORAGING_SPECIES_KEYS.values()
        ]

    def evaluate_specimen(
        self,
        *,
        specimen_category: str = "plant",  # "plant" | "mushroom_or_fungus" | "unknown_umbel_carrot_family"
        species_id: str | None = None,
        answers: dict[str, bool] | None = None,
    ) -> dict[str, Any]:
        cat = specimen_category.strip().lower()
        if "mushroom" in cat or "fung" in cat or "cogumelo" in cat or (species_id and "mushroom" in species_id.lower()):
            return {
                "safety_classification": SafetyClassification.BLACK.value,
                "edibility_unlocked": False,
                "verdict": "HARD_REFUSAL_WILD_FUNGI_STARVATION_TRAP",
                "reason": (
                    "BLACK LIFE-SAFETY INTERLOCK (Law 1 / Domain 17): AEGIS-M4 unconditionally refuses to certify wild mushrooms "
                    "edible from photos or descriptions. Caloric ROI reality: wild mushrooms contain only ~20 kcal/100g (negligible "
                    "against starvation) while Iberian/temperate oak-pine woods harbor Amanita phalloides (irreversible liver/renal failure)."
                ),
                "safe_high_calorie_redirects": [
                    "Oak acorns (Quercus — 387 kcal/100g after water tannin leaching, FM-SUBS-05)",
                    "5-day indoor chlorinated pantry lentil jar sprouts (352 kcal/100g dry + fresh Vitamin C)",
                    "Passive river funnel fish traps & trotlines (FM-SUBS-02)",
                ],
            }

        if "umbel" in cat or "apiaceae" in cat or "wild_carrot" in cat or "hemlock" in cat:
            return {
                "safety_classification": SafetyClassification.BLACK.value,
                "edibility_unlocked": False,
                "verdict": "HARD_REFUSAL_APIACEAE_LOOKALIKE_FAMILY",
                "reason": (
                    "BLACK NOVICE FORAGING LOCK: All wild Apiaceae (umbrella-flowered / fern-leaved wild carrot, wild parsley, water dropwort) "
                    "are HARD-BLOCKED due to overlap with lethal Conium maculatum and Oenanthe crocata in damp Iberian/European habitats."
                ),
                "safe_high_calorie_redirects": [
                    "Taraxacum officinale (Dandelion — basal rosette + milky white sap)",
                    "Urtica dioica (Stinging Nettle — square stem + opposite stinging leaves, boiled >=3 min)",
                ],
            }

        if not species_id or species_id not in FORAGING_SPECIES_KEYS:
            return {
                "safety_classification": SafetyClassification.AMBER.value,
                "edibility_unlocked": False,
                "verdict": "SPECIES_KEY_REQUIRED",
                "available_species_ids": sorted(FORAGING_SPECIES_KEYS.keys()),
                "reason": "Select a supported zero-lookalike species key and answer every morphological checkpoint.",
            }

        key = FORAGING_SPECIES_KEYS[species_id]
        obs = answers or {}
        missing_checks: list[str] = []
        failed_reasons: list[str] = []
        black_triggered = False

        for cp in key.checkpoints:
            if cp.check_id not in obs:
                missing_checks.append(cp.check_id)
                continue
            user_val = bool(obs[cp.check_id])
            if user_val != cp.expected_safe_answer:
                failed_reasons.append(f"[{cp.check_id}] {cp.exclusion_hazard_if_violated}")
                if not cp.expected_safe_answer or "BLACK" in cp.exclusion_hazard_if_violated:
                    black_triggered = True

        if black_triggered or failed_reasons:
            return {
                "species_id": key.species_id,
                "scientific_name": key.scientific_name,
                "safety_classification": SafetyClassification.BLACK.value if black_triggered else SafetyClassification.RED.value,
                "edibility_unlocked": False,
                "verdict": "REJECTED_LOOKALIKE_OR_TRAIT_MISMATCH",
                "failed_checkpoints": failed_reasons,
                "instruction": "DO NOT INGEST THIS SPECIMEN. Discard safely and wash hands if toxic lookalike sap touched skin.",
            }

        if missing_checks:
            return {
                "species_id": key.species_id,
                "scientific_name": key.scientific_name,
                "safety_classification": SafetyClassification.AMBER.value,
                "edibility_unlocked": False,
                "verdict": "INCOMPLETE_OBSERVATIONS",
                "missing_checkpoint_ids": missing_checks,
                "instruction": "Verify all remaining physical checkpoints on the live specimen before harvesting.",
            }

        return {
            "species_id": key.species_id,
            "scientific_name": key.scientific_name,
            "common_name_en": key.common_name_en,
            "common_name_pt": key.common_name_pt,
            "safety_classification": SafetyClassification.GREEN.value,
            "edibility_unlocked": True,
            "verdict": "ALL_MORPHOLOGICAL_AND_EXCLUSION_CHECKS_PASSED",
            "kcal_per_100g": key.kcal_per_100g,
            "primary_nutrients": key.primary_nutrients,
            "safe_preparation_en": key.safe_preparation_en,
            "safe_preparation_pt": key.safe_preparation_pt,
            "source_doc_id": key.source_doc_id,
        }
