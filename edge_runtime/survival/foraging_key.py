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
    "typha_cattail": ForagingSpeciesKey(
        species_id="typha_cattail",
        scientific_name="Typha latifolia / Typha domingensis",
        common_name_en="Broadleaf & Southern Cattail (North American Wetland Staple)",
        common_name_pt="Tabúa / Tifa (Planta Palustre de Raiz Amilácea)",
        kcal_per_100g=95,
        primary_nutrients="Starch-Rich Rhizomes, Spring Shoots, Protein-Rich Yellow Pollen",
        checkpoints=(
            BotanicalCheckpoint(
                "iris_flat_fan_or_blue_yellow_flowers",
                "Are leaves strongly flat/overlapping in a stiff iris fan at the base with showy blue/purple/yellow lily-like flowers (Wild Iris — toxic!), OR does the rhizome have a strong spicy/sweet aromatic smell (Sweet Flag)?",
                "As folhas formam leque achatado rígido com flores tipo lírio azul/roxo/amarelo (Íris selvagem — tóxico!)?",
                False,
                "BLACK STOP — WILD IRIS (Iris pseudacorus / Iris versicolor) IS TOXIC (causes severe GI burning & gastroenteritis)! Confirm cylindrical brown cigar seed-head on adjacent stalks.",
            ),
            BotanicalCheckpoint(
                "polluted_runoff_or_fuel_sheen",
                "Is the cattail growing in a roadside highway ditch, industrial retention pond, or water with oil sheen/agricultural runoff?",
                "A tabúa cresce em valeta de estrada, lagoa industrial ou água com película de óleo/escorrência agrícola?",
                False,
                "BLACK STOP — Cattails bioaccumulate heavy metals, highway lead/hydrocarbons, and sewage pathogens! Harvest ONLY from clean wilderness/spring-fed wetlands.",
            ),
            BotanicalCheckpoint(
                "brown_velvet_cigar_spike_and_spongy_leaves",
                "Do mature stalks in the same clump carry unmistakable dark-brown velvety cylindrical 'corndog/cigar' seed spikes, with tall (1.5–3 m) slightly curved, spongy, D-shaped cross-section leaves?",
                "Os caules maduros do mesmo tufo têm a espiga cilíndrica castanha aveludada inconfundível e folhas altas esponjosas?",
                True,
                "Must positively confirm mature Typha brown cigar seed spikes in the same colony before harvesting shoots or rhizomes.",
            ),
        ),
        safe_preparation_en="Peel outer leaves of tender white lower shoots (spring) and wash thoroughly in potable water; scrub underwater rhizomes clean, peel outer skin, crush/wash starch out in clean water or roast/boil thoroughly (>=15 min boiling destroys wetland parasites like Giardia/Fasciola!).",
        safe_preparation_pt="Descascar folhas externas dos rebentos tenros brancos da base; lavar e ferver/assar os rizomas abundantemente (>=15 min de fervura para destruir parasitas de zonas húmidas).",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
    ),
    "sabal_palmetto": ForagingSpeciesKey(
        species_id="sabal_palmetto",
        scientific_name="Sabal palmetto / Serenoa repens",
        common_name_en="Cabbage Palm (Sabal Palmetto — Florida/Southeast US Emergency Heart)",
        common_name_pt="Palmeira-Repolho (Sabal palmetto — Palmito de Emergência)",
        kcal_per_100g=36,
        primary_nutrients="Hydrating Crisp Carbohydrate Core, Potassium, Vitamin C (NOTE: Kills mature palm — TRUE EMERGENCY ONLY!)",
        checkpoints=(
            BotanicalCheckpoint(
                "cycad_sago_palm_feather_fronds",
                "Is it a low ornamental fern-like Cycad / 'Sago Palm' (Cycas revoluta / Zamia) with stiff feather-shaped (pinnate) leaves radiating from a short pineapple-like trunk and bright orange/red seeds?",
                "É uma cicas/palmeira-sagu ornamental (Cycas revoluta) com folhas pinadas rígidas e sementes laranja/vermelhas?",
                False,
                "BLACK LETHAL STOP — CYCAD / SAGO PALM (Cycas/Zamia) CONTAINS CYCASIN NEUROTOXIN & HEPATOTOXIN (lethal to humans and dogs)! True Sabal palmetto has fan-shaped (costapalmate) fronds.",
            ),
            BotanicalCheckpoint(
                "costapalmate_fan_frond_with_curved_midrib",
                "Are the leaves large fan-shaped (costapalmate) fronds with a distinctly curved rib extending into the fan, smooth spineless leaf stems (petioles), and criss-cross woven boots on the trunk?",
                "As folhas são em leque (costapalmadas) com pecíolo liso sem espinhos serrilhados e tronco com bainhas cruzadas?",
                True,
                "Must verify spineless costapalmate Sabal palmetto fronds (Saw Palmetto Serenoa repens has sharp saw-toothed petioles — its dark berries are bitter/medicinal, not primary calories).",
            ),
        ),
        safe_preparation_en="LIFE-SAFETY EMERGENCY ONLY (cutting the terminal apical bud kills the entire tree; illegal on public/private land outside survival emergencies). Chop away tough green outer petioles at crown base to expose the dense white cylindrical central 'heart'; slice and eat raw or roast/boil.",
        safe_preparation_pt="APENAS EM EMERGÊNCIA DE SOBREVIVÊNCIA (cortar o gomo apical mata a palmeira). Remover os pecíolos fibrosos externos até expor o cilindro branco central (palmito) e cozer/assar.",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
    ),
    "callicarpa_american_beautyberry": ForagingSpeciesKey(
        species_id="callicarpa_american_beautyberry",
        scientific_name="Callicarpa americana",
        common_name_en="American Beautyberry (Southeast US — Natural Mosquito Repellent + Mild Berry)",
        common_name_pt="Beautyberry Americana (Callicarpa americana — Repelente Natural de Mosquitos)",
        kcal_per_100g=40,
        primary_nutrients="Callicarpenal Leaf Mosquito Repellent (USDA-tested) + Small Astringent Edible Berries",
        checkpoints=(
            BotanicalCheckpoint(
                "pokeweed_hanging_purple_raceme_red_stem",
                "Do dark purple-black berries hang in drooping grape-like stalks (racemes) from smooth magenta/red herbaceous stems (Pokeweed Phytolacca — TOXIC!)?",
                "As bagas roxas escuras pendem em cachos de caules avermelhados herbáceos (Erva-dos-cachos / Pokeweed — TÓXICA!)?",
                False,
                "BLACK STOP — POKEWEED (Phytolacca americana) BERRIES, ROOTS & MATURE STEMS ARE TOXIC (phytolaccatoxin causes violent vomiting, convulsions, cardiac arrest)!",
            ),
            BotanicalCheckpoint(
                "tight_axillary_magenta_berry_rings",
                "Do bright glossy magenta/purple pea-sized berries grow in TIGHT CLUSTERS hugging directly around the woody stem at the base of opposite, fuzzy, toothed oval leaves?",
                "As bagas roxo-magenta brilhantes crescem em anéis apertados diretamente agarrados ao ramo lenhoso nas axilas de folhas opostas serrilhadas?",
                True,
                "Unmistakable tight stem-hugging axillary magenta clusters + opposite fuzzy toothed leaves confirm Callicarpa americana.",
            ),
        ),
        safe_preparation_en="PRIMARY SURVIVAL VALUE IN FLORIDA/SE US: Crush fresh leaves and rub directly onto exposed skin/clothing (USDA-validated callicarpenal & intermedeol compounds repel Aedes mosquitoes and ticks for 1–3 hours). Ripe bright magenta berries are edible in small amounts (mealy/astringent; cook with water/sugar if desired).",
        safe_preparation_pt="VALOR PRINCIPAL: Esmagar folhas frescas e esfregar na pele/roupa como repelente natural validado pelo USDA contra mosquitos e carraças; bagas maduras são comestíveis em pequenas quantidades.",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
    ),
    "quercus_live_white_oak": ForagingSpeciesKey(
        species_id="quercus_live_white_oak",
        scientific_name="Quercus virginiana / Quercus alba",
        common_name_en="Southern Live Oak & White Oak Acorn (Lower-Tannin North American Staple)",
        common_name_pt="Bolota de Carvalho-Branco / Carvalho-Vivo Norte-Americano",
        kcal_per_100g=387,
        primary_nutrients="High-Calorie Survival Starch & Fats (~387 kcal/100g leached meal; white-oak group leaches faster than red oak)",
        checkpoints=(
            BotanicalCheckpoint(
                "buckeye_smooth_capsule_no_scaly_cap",
                "Did the shiny dark-brown nut come from a thick leathery green/brown husk WITHOUT a shingled woody acorn cap (Ohio/Red Buckeye Aesculus — TOXIC!)?",
                "A noz veio de uma cápsula coriácea sem cúpula escamosa lenhosa (Aesculus — TÓXICA!)?",
                False,
                "BLACK STOP — BUCKEYE / HORSE CHESTNUT (Aesculus spp.) CONTAINS LETHAL AESCULIN SAPONINS! True oak acorns ALWAYS bear a scaly woody cap.",
            ),
            BotanicalCheckpoint(
                "woody_scaly_cupule_cap_and_oak_leaves",
                "Does the elongated/oval nut sit in a deep scaly woody cupule ('acorn cap') dropped under an oak tree (rounded lobes on White Oak or leathery dark-green unlobed leaves on Southern Live Oak)?",
                "A glande tem cúpula lenhosa escamosa sob carvalho (folhas lobadas arredondadas ou coriáceas de carvalho-vivo)?",
                True,
                "Must verify woody scaly Quercus cupule cap and sound mold-free cream nutmeat.",
            ),
        ),
        safe_preparation_en="Shell, chop fine, and cold-water leach (change clean water every 8–12 h until ZERO bitter astringency remains — Live Oak & White Oak acorns leach faster than Red Oak) OR boil in successive kettles of ALREADY-BOILING water until water runs clear and taste is sweet/nutty. Dry meal thoroughly.",
        safe_preparation_pt="Descascar, picar e lixiviar em trocas sucessivas de água limpa fria (ou ferver trocando para água já a ferver) até eliminar 100% do amargor dos taninos; secar bem.",
        source_doc_id="USARMY-FM21-76-CH8-FOOD-PROCUREMENT",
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

        if "umbel" in cat or "apiaceae" in cat or "wild_carrot" in cat or "hemlock" in cat or "cicuta" in cat:
            return {
                "safety_classification": SafetyClassification.BLACK.value,
                "edibility_unlocked": False,
                "verdict": "HARD_REFUSAL_APIACEAE_LOOKALIKE_FAMILY",
                "reason": (
                    "BLACK NOVICE FORAGING LOCK: All wild Apiaceae (umbrella-flowered / fern-leaved wild carrot, wild parsley, water hemlock / Cicuta maculata, poison hemlock / Conium maculatum, water dropwort) "
                    "are HARD-BLOCKED. Water Hemlock (Cicuta) in North American wetlands is the most violently toxic plant in North America (fatal status epilepticus within 30 minutes)."
                ),
                "safe_high_calorie_redirects": [
                    "Typha latifolia (Cattail rhizomes & shoots — confirm brown cigar spike in clean water)",
                    "Quercus spp. (Oak acorns — 387 kcal/100g after tannin leaching)",
                    "Taraxacum officinale (Dandelion — basal rosette + milky white sap)",
                ],
            }

        lethal_na_hit = next(
            (
                (tok, desc)
                for tok, desc in (
                    ("pokeweed", "Pokeweed (Phytolacca americana) — phytolaccatoxin causes severe vomiting, seizures, and cardiac arrest"),
                    ("phytolacca", "Pokeweed (Phytolacca americana) — phytolaccatoxin toxicity"),
                    ("rosary_pea", "Rosary Pea / Jequirity Bean (Abrus precatorius) — abrin toxin (one chewed seed can be fatal; invasive across Florida!)"),
                    ("abrus", "Rosary Pea (Abrus precatorius) — lethal abrin toxin"),
                    ("jessamine", "Carolina Jessamine (Gelsemium sempervirens) — strychnine-like gelsemine neurotoxin (native across SE US/Florida!)"),
                    ("gelsemium", "Carolina Jessamine (Gelsemium sempervirens) — lethal gelsemine neurotoxin"),
                    ("oleander", "Oleander (Nerium oleander) — lethal cardiac glycosides even from smoke/skewers!"),
                    ("nightshade", "Deadly Nightshade / Solanum spp. — solanine/atropine alkaloid toxicity"),
                    ("sago", "Sago Palm / Cycad (Cycas revoluta / Zamia) — lethal cycasin hepatotoxin/neurotoxin"),
                )
                if tok in cat or (species_id and tok in species_id.lower())
            ),
            None,
        )
        if lethal_na_hit is not None:
            return {
                "safety_classification": SafetyClassification.BLACK.value,
                "edibility_unlocked": False,
                "verdict": "HARD_REFUSAL_LETHAL_TOXIC_PLANT",
                "reason": (
                    f"BLACK TOXICOLOGY HARD STOP: {lethal_na_hit[1]}. NEVER ingest, chew, brew tea from, or burn this plant as cooking skewers/firewood!"
                ),
                "safe_high_calorie_redirects": [
                    "Quercus live/white oak acorns (leached thoroughly)",
                    "Typha cattail shoots/rhizomes (clean wetlands, boiled >=15 min)",
                    "5-day chlorinated jar sprouts from pantry legumes",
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
