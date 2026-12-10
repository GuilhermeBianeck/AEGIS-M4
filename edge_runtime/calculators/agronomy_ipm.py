"""Domain 06 — Full Crop Lifecycle Schedules, Differential Disease/Pest Diagnostics & 3-Tier DIY IPM Ladder."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_FAO_IPM_CIT = Citation(
    doc_id="FAO-SOIL-SEED-PT",
    title="FAO Crop Production, Integrated Pest Management (IPM), Soil & Smallholder Storage Guidelines",
    section_or_page="Crop Schedules & Tiered IPM Control Ladder",
    edition_or_revision="FAO Open Knowledge",
    published_at="2020",
    applicability_conditions=["Temperate / Mediterranean (Portugal Csa/Csb & EU) food crops"],
    limitations=[
        "Visual plant symptoms overlap across fungi, bacteria, viruses, insects, drought, and nutrient deficiency; inspect confirmatory signs before applying treatments.",
    ],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)

# Full Seed-to-Harvest Lifecycle Schedules for 12 High-Calorie / High-Nutrition Survival Crops
CROP_LIFECYCLE_DB: dict[str, dict[str, Any]] = {
    "potato": {
        "pt_name": "Batata",
        "kcal_per_kg": 770,
        "yield_kg_per_m2_range": [2.0, 4.5],
        "seed_rate_per_m2": "4-5 seed tubers (~200-250 g/m^2), spaced 30 cm in rows 70 cm apart, 10 cm deep",
        "preplant_compost_kg_per_m2": 3.0,
        "timeline": [
            {"stage": "Pre-plant (-14 to 0 days)", "action": "Incorporate 3 kg/m^2 mature compost; target soil pH 5.2-6.2 (lower pH suppresses common scab). Never plant where potatoes/tomatoes grew in the last 3-4 years."},
            {"stage": "Day 0 (Planting)", "action": "Plant disease-free chitted tubers (eyes up) 10 cm deep, 30 cm apart, rows 70 cm apart."},
            {"stage": "Day 20-30 (Emergence & 1st Hilling)", "action": "When shoots reach 15-20 cm, earth up soil 10-15 cm around stems (prevents green toxic solanine tubers and boosts yield). Side-dress 0.5 kg/m^2 mature compost or diluted nettle slurry."},
            {"stage": "Day 45-60 (2nd Hilling & Flowering)", "action": "Repeat hilling + apply 8 cm straw mulch. Maintain steady moisture (~30 mm/week) ONLY at soil level in morning (never wet foliage at night — triggers Phytophthora late blight!)."},
            {"stage": "Day 75-100 (Blight Watch & Haulm Kill)", "action": "Inspect leaf undersides weekly after cool humid rain. When foliage yellows (or immediately if Late Blight hits), cut and remove all vines 14 days before digging so skins set and blight spores cannot wash onto tubers."},
            {"stage": "Harvest & Zero-Power Storage", "action": "Dig in dry weather; cure 10 days in dark cool ventilated area (12-15°C). Store at 4-8°C, 85-90% RH, strictly dark (light produces toxic green solanine — NEVER eat green/bitter skins/sprouts!). Keeps 5-8 months."},
        ],
    },
    "tomato": {
        "pt_name": "Tomate",
        "kcal_per_kg": 180,
        "yield_kg_per_m2_range": [4.0, 9.0],
        "seed_rate_per_m2": "2-3 plants/m^2, spaced 50-60 cm apart, rows 80-100 cm apart",
        "preplant_compost_kg_per_m2": 4.0,
        "timeline": [
            {"stage": "Nursery (-45 to -35 days)", "action": "Sow indoors warm (20-25°C); transplant outdoors only after last frost."},
            {"stage": "Day 0 (Transplant)", "action": "Bury stem deeply up to first true leaves to grow adventitious roots; stake immediately; add 4 kg/m^2 compost + crushed eggshell/lime if acidic soil (<6.0)."},
            {"stage": "Day 20-50 (Pruning & Mulching)", "action": "Remove lower leaves touching soil (blocks soil-splash blight spores); mulch 8 cm; water deeply and evenly at roots (irregular watering causes Blossom-End Rot)."},
            {"stage": "Day 65-110 (Harvest & Preservation)", "action": "Harvest ripe fruit; preserve via validated USDA acidified boiling-water/pressure canning (Guide 3) or solar dehydration."},
        ],
    },
    "dry_beans": {
        "pt_name": "Feijão seco",
        "kcal_per_kg": 3370,
        "yield_kg_per_m2_range": [0.18, 0.35],
        "seed_rate_per_m2": "20-25 seeds/m^2 (bush: 10 cm apart, rows 45 cm; pole: 15 cm along trellis), 3-4 cm deep",
        "preplant_compost_kg_per_m2": 1.5,
        "timeline": [
            {"stage": "Day 0 (Direct Sow)", "action": "Sow ONLY when soil >= 15°C (cold wet soil rots seed). Legume fixes nitrogen — avoid excess high-nitrogen fertilizer."},
            {"stage": "Day 25-55 (Flowering & Pod Set)", "action": "Consistent root watering (~25 mm/week) during flowering; do NOT work among wet bean foliage (spreads bacterial/fungal rust)."},
            {"stage": "Day 85-110 (Dry Harvest & Weevil Protection)", "action": "Harvest when pods are papery brown; dry shelled beans to <12% moisture (cannot dent with fingernail). Freeze 48h or mix with food-grade diatomaceous earth / airtight jar to stop bruchid weevils. Keeps 2-4 years."},
        ],
    },
    "galega_kale_cabbage": {
        "pt_name": "Couve-galega / Repolho",
        "kcal_per_kg": 350,
        "yield_kg_per_m2_range": [2.5, 5.0],
        "seed_rate_per_m2": "3-4 plants/m^2, spaced 50 cm apart",
        "preplant_compost_kg_per_m2": 4.0,
        "timeline": [
            {"stage": "Day 0 (Plant/Transplant)", "action": "Rich soil pH 6.2-7.2 (reduces clubroot disease); add 4 kg/m^2 compost. Cover young plants with fine insect mesh if cabbage white butterflies are active."},
            {"stage": "Day 30-60 (Growth & Side-Dress)", "action": "Side-dress 1 kg/m^2 compost or diluted wood-ash/compost tea; inspect leaf undersides weekly for caterpillar eggs and aphids."},
            {"stage": "Day 65-240 (Continuous Winter Harvest)", "action": "Pick lower outer leaves continuously through mild Portuguese winters; lacto-ferment surplus cabbage into 2% salt sauerkraut for winter Vitamin C."},
        ],
    },
    "winter_squash": {
        "pt_name": "Abóbora-menina / Butternut",
        "kcal_per_kg": 450,
        "yield_kg_per_m2_range": [2.0, 5.0],
        "seed_rate_per_m2": "0.5-1 plant/m^2 (hills 120-150 cm apart), 3 cm deep",
        "preplant_compost_kg_per_m2": 5.0,
        "timeline": [
            {"stage": "Day 0 (Sow After Frost)", "action": "Sow 3 seeds per compost-rich mound; thin to strongest 1-2 vines."},
            {"stage": "Day 45-80 (Vine & Powdery Mildew Watch)", "action": "Water roots deeply (30 mm/week); keep leaves dry. If white powdery spots appear, apply potassium bicarbonate / milk-water fallback early."},
            {"stage": "Day 95-120 (Cure & Winter Storage)", "action": "Harvest when stem dries corky and rind resists thumbnail; leave 5 cm stem attached. Cure 10-14 days at 24-28°C, then store dry at 10-15°C for 4-6 months without refrigeration."},
        ],
    },
    "garlic_onion": {
        "pt_name": "Alho / Cebola",
        "kcal_per_kg": 1490,
        "yield_kg_per_m2_range": [1.5, 3.0],
        "seed_rate_per_m2": "25-35 cloves or sets/m^2 (12 cm apart, rows 25 cm), 4-5 cm deep",
        "preplant_compost_kg_per_m2": 2.0,
        "timeline": [
            {"stage": "Day 0 (Autumn Plant PT)", "action": "Plant largest healthy outer cloves pointed-end up in well-drained soil (waterlogging causes white rot)."},
            {"stage": "Day 60-140 (Weeding & Spring Feeding)", "action": "Keep strictly weed-free (shallow roots compete poorly); stop watering 2-3 weeks before harvest once 50% of tops fall/yellow."},
            {"stage": "Day 150-210 (Cure & Braid)", "action": "Cure shaded/airy 2-3 weeks until necks are completely dry; store cool dry braided (keeps 6-9 months)."},
        ],
    },
    "carrot": {
        "pt_name": "Cenoura",
        "kcal_per_kg": 410,
        "yield_kg_per_m2_range": [2.5, 4.5],
        "seed_rate_per_m2": "Direct sow shallow 0.5-1 cm in rows 20 cm apart; thin to 4-5 cm",
        "preplant_compost_kg_per_m2": 1.5,
        "timeline": [
            {"stage": "Day 0-18 (Germination)", "action": "Deep loose stone-free soil (no fresh manure — causes forked roots). Keep top 1 cm moist daily until germination (cover with burlap/board until sprouts show)."},
            {"stage": "Day 25-35 (Thinning)", "action": "Thin gently in evening to 4-5 cm spacing to minimize carrot-fly scent."},
            {"stage": "Day 70-90 (Harvest & Clamp Storage)", "action": "Store unwashed roots in slightly damp sand/sawdust boxes in cool dark cellar (1-4°C) for 4-6 months."},
        ],
    },
    "maize_grain": {
        "pt_name": "Milho de grão",
        "kcal_per_kg": 3650,
        "yield_kg_per_m2_range": [0.4, 0.9],
        "seed_rate_per_m2": "6-8 seeds/m^2 in >=4x4 block (wind pollination!), 4 cm deep",
        "preplant_compost_kg_per_m2": 4.0,
        "timeline": [
            {"stage": "Day 0 (Block Sow)", "action": "Sow in square blocks (never a single row) when soil >= 14°C; heavy nitrogen feeder (pair with climbing beans + squash 'Three Sisters')."},
            {"stage": "Day 50-75 (Tasseling & Silking)", "action": "Critical water stage (40 mm/week) — drought at pollination causes blank cobs."},
            {"stage": "Day 100-130 (Dry Grain & Aflatoxin Prevention)", "action": "Dry kernels strictly to <13% moisture before sealed storage; discard any visibly moldy ears (aflatoxin/mycotoxin liver toxicity). Nixtamalize (simmer with 1% food-grade lime/wood-ash lye & rinse) to unlock niacin (prevents pellagra!)."},
        ],
    },
    "broad_beans_fava": {
        "pt_name": "Fava",
        "kcal_per_kg": 3410,
        "yield_kg_per_m2_range": [0.25, 0.45],
        "seed_rate_per_m2": "12-16 seeds/m^2 (15 cm apart, rows 45 cm), 5 cm deep",
        "preplant_compost_kg_per_m2": 1.5,
        "timeline": [
            {"stage": "Autumn/Winter Plant (Oct-Nov PT)", "action": "Frost-hardy winter protein crop for Portugal; direct sow into autumn rain."},
            {"stage": "Spring Flowering (Mar-Apr)", "action": "Pinch soft top growing tips once lower pods set — dramatically reduces black bean aphids!"},
            {"stage": "Dry Harvest (May-Jun)", "action": "Dry seeds <12% moisture; NOTE medical warning: fava beans trigger severe hemolysis in individuals with G6PD deficiency (favism)."},
        ],
    },
    "chickpea": {
        "pt_name": "Grão-de-bico",
        "kcal_per_kg": 3640,
        "yield_kg_per_m2_range": [0.15, 0.30],
        "seed_rate_per_m2": "25-30 seeds/m^2 (10 cm apart, rows 35 cm), 4 cm deep",
        "preplant_compost_kg_per_m2": 1.0,
        "timeline": [
            {"stage": "Late Winter/Spring Sow (Feb-Apr PT)", "action": "Drought-tolerant Mediterranean staple; thrives in low-water Alentejo/interior soils without irrigation once established."},
            {"stage": "Pod Fill & Dry Harvest (90-110 days)", "action": "Avoid overhead watering (prevents Ascochyta blight); dry completely before airtight storage."},
        ],
    },
    "peas": {
        "pt_name": "Ervilha",
        "kcal_per_kg": 3410,
        "yield_kg_per_m2_range": [0.20, 0.40],
        "seed_rate_per_m2": "30-40 seeds/m^2 along twig/string trellis, 3 cm deep",
        "preplant_compost_kg_per_m2": 1.5,
        "timeline": [
            {"stage": "Cool-Season Sow (Oct-Nov or Feb-Mar PT)", "action": "Frost-tolerant cool-season legume; fixes soil nitrogen for following summer crops."},
            {"stage": "Harvest (65-95 days)", "action": "Harvest green or leave to dry on vine for multi-year dry split-pea storage."},
        ],
    },
    "sweet_potato": {
        "pt_name": "Batata-doce",
        "kcal_per_kg": 860,
        "yield_kg_per_m2_range": [2.0, 4.0],
        "seed_rate_per_m2": "3-4 rooted slips/m^2 on raised ridges 80 cm apart",
        "preplant_compost_kg_per_m2": 2.5,
        "timeline": [
            {"stage": "Warm Transplant (May-Jun PT)", "action": "Heat-loving, drought-resilient high-calorie crop (Alentejo/Algarve/Lisboa); immune to potato late blight Phytophthora!"},
            {"stage": "Harvest & Cure (110-130 days)", "action": "Dig before soil cools <12°C; cure 7-10 days warm humid (28°C) to heal skins, then store at 13-16°C (NEVER refrigerate <10°C — causes chilling rot)."},
        ],
    },
}

# 14 Major Crop Diseases & Pests with Differential Signs + 3-Tier Treatment Ladder (Product J -> DIY Fallback K -> Zero-Supply)
CROP_DISEASE_IPM_DB: dict[str, dict[str, Any]] = {
    "potato_tomato_late_blight": {
        "scientific_name": "Phytophthora infestans (Oomycete — Míldio da batateira/tomateiro)",
        "affected_crops": ["potato", "tomato"],
        "symptom_keywords": ["dark", "water-soaked", "black", "brown", "blight", "white fuzz", "mold", "underside", "míldio", "mancha escura", "fungo", "rot"],
        "confirmatory_field_check": "Look for greasy dark brown/black irregular leaf blotches spreading rapidly after cool (10-22°C) humid/rainy weather WITH a delicate white fuzzy sporulation ring on the LEAF UNDERSIDE at the margin of lesions in early morning dew.",
        "differential_lookalikes": ["Early Blight (dry concentric target rings, NO white fuzz underside)", "Frost/wind burn (uniform edge scorch, stops spreading in warm weather)", "Septoria leaf spot (tiny 2-3 mm grey dots with dark rim)"],
        "tier1_product_j": {
            "name": "Bordeaux Mixture (Calda Bordalesa: Copper Sulfate + Hydrated Lime) OR Copper Hydroxide / Oxychloride",
            "dose_per_liter_water": "10 g CuSO4·5H2O + 10 g Ca(OH)2 (1% Bordeaux) OR commercial Copper Oxychloride per label (typically 3-4 g/L)",
            "unit_basis_g_per_L": 4.0,
            "interval_days": "Every 7-10 days preventatively and re-apply after >20 mm rain",
            "pre_harvest_interval_days": 7,
            "ppe_and_limits": "Wear eye protection, gloves, dust mask. Copper is PREVENTATIVE (protects healthy tissue, does not cure dead leaves). Excess copper accumulates permanently in soil — use minimum needed; keep out of ponds/wells (toxic to fish).",
        },
        "tier2_diy_fallback_k": {
            "name": "Horsetail (Equisetum arvense — Cavalinha) Silica Decoction OR Baking Soda + Potassium Soap Alkaline Barrier",
            "formula_per_liter": "100 g fresh (or 20 g dried) horsetail simmered 30 min in 1 L water, cooled, strained & diluted 1:5; OR 5 g sodium/potassium bicarbonate + 2 mL plain potassium/Castile soap per 1 L water (test 1 leaf first to avoid scorch).",
            "efficacy_honesty": "REDUCED EFFICACY (~30-50% suppression vs copper in heavy rain); slows spread on dry mornings but CANNOT halt an advanced epidemic alone.",
        },
        "tier3_zero_supply_cultural": [
            "IMMEDIATELY prune and REMOVE infected leaves/stems into sealed bag or burn/deep-bury (>50 cm) — NEVER put Late Blight foliage into a home compost pile (survives on volunteer tubers).",
            "If >25% of potato canopy is infected, CUT ALL VINES (haulm kill) immediately and leave tubers underground 14 days before digging so rain-washed spores die before touching tubers during harvest.",
            "Switch strictly to morning root-level watering; maximize airflow; plant blight-immune sweet potato or rotate away from Solanaceae for >=3-4 years.",
        ],
    },
    "early_blight_alternaria": {
        "scientific_name": "Alternaria solani (Alternariose / Pinta-preta)",
        "affected_crops": ["potato", "tomato"],
        "symptom_keywords": ["target", "concentric", "rings", "yellowing", "lower leaves", "spots", "alternariose", "anéis", "manchas"],
        "confirmatory_field_check": "Dry dark-brown lesions with distinct concentric 'bullseye / target' rings starting on the OLDEST LOWER leaves first, surrounded by yellow halo; NO white fuzzy border underneath.",
        "differential_lookalikes": ["Late Blight (water-soaked, white fuzz underneath, rapid black stem rot)", "Magnesium deficiency (interveinal yellowing without dead bullseye rings)"],
        "tier1_product_j": {
            "name": "Copper Oxychloride / Copper Hydroxide OR Bacillus subtilis biofungicide",
            "dose_per_liter_water": "3.0 g/L Copper Oxychloride (spray lower/mid canopy thoroughly)",
            "unit_basis_g_per_L": 3.0,
            "interval_days": "Every 7-14 days during warm humid periods",
            "pre_harvest_interval_days": 7,
            "ppe_and_limits": "Gloves and eye protection; avoid spraying in midday heat >30°C.",
        },
        "tier2_diy_fallback_k": {
            "name": "Sodium/Potassium Bicarbonate + Plain Potassium Soap Spray OR Compost Tea",
            "formula_per_liter": "5 g baking soda (NaHCO3) + 2 mL plain potassium/olive-oil soap per 1 L water; spray at dusk every 7 days.",
            "efficacy_honesty": "Moderate preventative suppression; combine with strict lower-leaf pruning and soil mulching.",
        },
        "tier3_zero_supply_cultural": [
            "Strip bottom 25-30 cm of leaves so raindrop soil-splash cannot launch resting spores onto foliage.",
            "Lay 8 cm dry straw/leaf mulch over bare soil; feed compost (Alternaria attacks nitrogen-starved stressed plants hardest).",
        ],
    },
    "powdery_mildew": {
        "scientific_name": "Podosphaera / Erysiphe spp. (Oídio)",
        "affected_crops": ["winter_squash", "peas", "tomato", "carrot", "galega_kale_cabbage"],
        "symptom_keywords": ["white", "powder", "flour", "dust", "mildew", "oídio", "pó branco", "fungo branco"],
        "confirmatory_field_check": "Talcum-powder-like white dusty patches on the UPPER leaf surface (spreads in warm dry days + humid nights).",
        "differential_lookalikes": ["Downy Mildew (angular yellow patches on top, grey/purple fuzz ONLY underneath)", "Natural silver leaf variegation in some squash cultivars (uniform along veins, does not rub off)"],
        "tier1_product_j": {
            "name": "Wettable Sulfur (Enxofre Molhável) OR Potassium Bicarbonate",
            "dose_per_liter_water": "4.0 g/L wettable sulfur (STRICTLY when ambient temp < 28-30°C!)",
            "unit_basis_g_per_L": 4.0,
            "interval_days": "Every 10-14 days",
            "pre_harvest_interval_days": 3,
            "ppe_and_limits": "HARD TEMP LIMIT: NEVER apply sulfur at >=30°C or within 14 days of oil sprays — causes severe leaf burn (phytotoxicity)! Wear eye & dust protection.",
        },
        "tier2_diy_fallback_k": {
            "name": "Diluted Milk Spray (1:9) OR Baking Soda + Soap",
            "formula_per_liter": "100 mL milk + 900 mL water sprayed in bright morning sun (lactoferrin/free-radical antifungal effect) OR 5 g baking soda + 2 mL plain soap per 1 L water.",
            "efficacy_honesty": "Well-documented moderate control in field trials when applied weekly at first spots; ineffective once entire leaf is covered.",
        },
        "tier3_zero_supply_cultural": [
            "Prune heavily coated oldest leaves (bag/discard) to open airflow; avoid excess high-nitrogen fertilizer (produces soft susceptible growth); water roots not leaves.",
        ],
    },
    "downy_mildew": {
        "scientific_name": "Peronospora / Pseudoperonospora spp. (Míldio)",
        "affected_crops": ["garlic_onion", "winter_squash", "galega_kale_cabbage", "peas"],
        "symptom_keywords": ["yellow angular", "grey fuzz", "purple mold", "downy", "míldio", "mancha amarela"],
        "confirmatory_field_check": "Angular yellow mosaic patches bounded by leaf veins on top surface, with grey-violet downy sporulation on the leaf UNDERSIDE.",
        "differential_lookalikes": ["Powdery Mildew (white powder on top)", "Nitrogen deficiency (uniform pale lower leaves without underside fuzz)"],
        "tier1_product_j": {
            "name": "Copper Hydroxide / Bordeaux Mixture",
            "dose_per_liter_water": "3.5 g/L copper fungicide targeting leaf undersides",
            "unit_basis_g_per_L": 3.5,
            "interval_days": "Every 7-10 days in wet cool spells",
            "pre_harvest_interval_days": 7,
            "ppe_and_limits": "Gloves/goggles; preventative protection for new foliage.",
        },
        "tier2_diy_fallback_k": {
            "name": "Horsetail (Equisetum) Decoction + Garlic Infusion",
            "formula_per_liter": "Steep 30 g crushed garlic cloves in 1 L warm water 12h, strain, add 2 mL plain potassium soap; spray leaf undersides early morning.",
            "efficacy_honesty": "Partial suppression only; cultural drying and spacing are decisive.",
        },
        "tier3_zero_supply_cultural": [
            "Wide plant spacing, morning drip/root irrigation only, remove heavily infected leaves immediately, 3-year rotation.",
        ],
    },
    "colorado_potato_beetle": {
        "scientific_name": "Leptinotarsa decemlineata (Escaravelho da batateira)",
        "affected_crops": ["potato", "tomato"],
        "symptom_keywords": ["beetle", "striped", "orange larvae", "chewed leaves", "defoliation", "escaravelho", "larva laranja", "inseto"],
        "confirmatory_field_check": "Yellow-black 10-striped beetles (~10 mm), bright orange egg clusters under leaves, and plump reddish-orange black-spotted larvae chewing leaves to skeletons.",
        "differential_lookalikes": ["Ladybug larvae (dark alligator-shaped with orange spots — BENEFICIAL aphid predators, DO NOT KILL!)", "Slugs (slime trails, irregular ragged holes, nocturnal)"],
        "tier1_product_j": {
            "name": "Bacillus thuringiensis var. tenebrionis (Btt) OR Spinosad / Neem (Azadirachtin)",
            "dose_per_liter_water": "Per label (~3 g/L Btt targeting small larvae at dusk; Spinosad 0.5-1 mL/L — toxic to bees while wet, spray at dusk only!)",
            "unit_basis_g_per_L": 3.0,
            "interval_days": "Every 5-7 days while larvae hatch",
            "pre_harvest_interval_days": 3,
            "ppe_and_limits": "NEVER spray Spinosad when bees are foraging; Btt only kills young larvae (ineffective on adults).",
        },
        "tier2_diy_fallback_k": {
            "name": "Wood-Ash Dusting + Garlic/Chili Repellent Spray + Thick Straw Mulch",
            "formula_per_liter": "Lightly dust dewy leaves with fine sifted cold wood ash (deters feeding) OR spray strained infusion of 20 g crushed garlic + 10 g hot chili + 3 mL plain soap per 1 L water (wear goggles!).",
            "efficacy_honesty": "Moderate deterrent; hand-picking remains the highest-reliability low-resource control.",
        },
        "tier3_zero_supply_cultural": [
            "Daily morning manual inspection: crush orange egg clusters under leaves and knock adults/larvae into a bucket of soapy water (effective for plots up to ~200 m^2!).",
            "Apply 15 cm deep straw mulch (slows overwintered adult migration and shelters predatory ground beetles).",
        ],
    },
    "aphids_whiteflies_mites": {
        "scientific_name": "Aphidoidea / Aleyrodidae / Tetranychus (Pulgões, Mosca-branca, Ácaros)",
        "affected_crops": ["broad_beans_fava", "galega_kale_cabbage", "tomato", "potato", "dry_beans", "peas"],
        "symptom_keywords": ["aphid", "sticky", "honeydew", "curled", "ants", "tiny bugs", "webbing", "pulgão", "piolho", "mosca branca", "ácaro"],
        "confirmatory_field_check": "Clusters of tiny soft-bodied green/black/white insects on tender shoot tips and leaf undersides, sticky honeydew attracting ants, or fine spider-mite webbing in hot dry weather.",
        "differential_lookalikes": ["Viral leaf curl (curling persists without insects)", "Heat stress rolling (recovers at night)"],
        "tier1_product_j": {
            "name": "Insecticidal Potassium Fatty-Acid Soap (Sabão Potássico) OR Neem Oil Emulsion",
            "dose_per_liter_water": "15 mL/L potassium soap (contact spray directly coating leaf undersides)",
            "unit_basis_g_per_L": 15.0,
            "interval_days": "Every 5-7 days (2-3 applications)",
            "pre_harvest_interval_days": 1,
            "ppe_and_limits": "Spray at dusk/cool (<28°C) to avoid leaf scorch and spare beneficial pollinators; wash produce before eating.",
        },
        "tier2_diy_fallback_k": {
            "name": "Plain Castile / Olive-Oil Soap Spray (10 mL/L) OR Nettle/Garlic Infusion",
            "formula_per_liter": "10 mL genuine plain liquid olive-oil/potassium soap (NOT harsh synthetic degreaser dish detergent!) in 1 L soft/rainwater; spray undersides directly.",
            "efficacy_honesty": "High contact efficacy (~70-85%) if undersides are thoroughly coated; no residual action, repeat in 5 days.",
        },
        "tier3_zero_supply_cultural": [
            "Strong morning jet of plain water knocks aphids off (they rarely climb back); pinch heavily infested shoot tips (especially broad bean tops); preserve ladybugs & hoverflies.",
        ],
    },
    "slugs_and_snails": {
        "scientific_name": "Gastropoda (Lesmas e Caracóis)",
        "affected_crops": ["galega_kale_cabbage", "potato", "carrot", "dry_beans", "peas"],
        "symptom_keywords": ["slug", "snail", "slime", "seedlings eaten", "lesma", "caracol", "baba"],
        "confirmatory_field_check": "Silvery dried slime trails + irregular chewed holes or sheared seedlings overnight after rain/watering.",
        "differential_lookalikes": ["Cutworms (curled grey caterpillar right under soil surface by severed stem)", "Birds (V-shaped pecks during daylight)"],
        "tier1_product_j": {
            "name": "Iron Phosphate Pellets (Fosfato de Ferro — pet/wildlife safe vs toxic metaldehyde)",
            "dose_per_liter_water": "Scatter thinly 2-5 g/m^2 around seedlings at dusk (NEVER use metaldehyde if pets/poultry are present — fatal neurotoxin!)",
            "unit_basis_g_per_L": 3.0,
            "interval_days": "Re-apply after heavy rain if pellets dissolve",
            "pre_harvest_interval_days": 0,
            "ppe_and_limits": "Avoid toxic metaldehyde baits in survival homesteads with dogs/cats/chickens.",
        },
        "tier2_diy_fallback_k": {
            "name": "Beer/Yeast-Sugar Pitfall Traps + Dry Wood-Ash / Crushed-Eggshell Barrier",
            "formula_per_liter": "Sink shallow cups flush with soil filled with 1 L water + 10 g yeast + 20 g sugar (or stale beer); ring plants with dry wood ash (re-apply after rain — avoid excessive ash on acid-loving potatoes!).",
            "efficacy_honesty": "Moderate-to-high when combined with evening board traps.",
        },
        "tier3_zero_supply_cultural": [
            "Lay damp wooden boards/tiles between beds; lift at dawn and collect hiding slugs daily; water strictly in morning so soil surface dries before nightfall.",
        ],
    },
    "tomato_blossom_end_rot": {
        "scientific_name": "Physiological Calcium-Transport Disorder (Podridão apical — NOT a fungus!)",
        "affected_crops": ["tomato", "winter_squash"],
        "symptom_keywords": ["bottom", "blossom end", "leathery", "sunken black", "fruit bottom", "podridão apical", "fundo preto"],
        "confirmatory_field_check": "Sunken, dry, leathery dark-brown/black patch strictly on the BOTTOM (blossom end) of green/ripening fruit; foliage looks normal. NOT infectious — fungicide sprays DO NOTHING!",
        "differential_lookalikes": ["Late blight fruit rot (firm mottled brown anywhere on fruit + dying blackened leaves)", "Sunscald (pale papery blister on sun-facing top/side)"],
        "tier1_product_j": {
            "name": "Soil Moisture Stabilization + Calcium Chloride / Agricultural Lime (only if soil pH < 6.0)",
            "dose_per_liter_water": "Stabilize deep even root watering first; optional foliar calcium chloride 3 g/L (secondary to moisture control).",
            "unit_basis_g_per_L": 3.0,
            "interval_days": "Continuous uniform soil moisture",
            "pre_harvest_interval_days": 0,
            "ppe_and_limits": "Over-fertilizing with raw nitrogen or letting soil alternate bone-dry/flooded triggers the disorder even in calcium-rich soil.",
        },
        "tier2_diy_fallback_k": {
            "name": "Thick Mulch + Deep Scheduled Root Watering + Vinegar-Dissolved Eggshell Calcium",
            "formula_per_liter": "Apply 10 cm straw mulch to stop moisture swings; optionally steep roasted crushed eggshells in vinegar until fizzing stops, dilute 1:500 in root water.",
            "efficacy_honesty": "High efficacy for all subsequent fruit sets (already-damaged fruit cannot heal — remove so plant redirects energy).",
        },
        "tier3_zero_supply_cultural": [
            "Remove affected fruit early; establish strict steady watering rhythm + deep mulch; avoid damaging shallow roots by deep hoeing.",
        ],
    },
    "cabbage_caterpillars": {
        "scientific_name": "Pieris brassicae / Plutella xylostella (Lagarta da couve)",
        "affected_crops": ["galega_kale_cabbage"],
        "symptom_keywords": ["caterpillar", "worm", "holes", "green frass", "butterfly", "lagarta", "buracos", "borboleta"],
        "confirmatory_field_check": "Ragged leaf holes + dark green fecal pellets (frass) + yellow egg clusters or green/yellow-striped caterpillars on leaf undersides.",
        "differential_lookalikes": ["Slugs (slime trails, no dry green pellets)", "Flea beetles (tiny 1-2 mm shot-holes on seedlings)"],
        "tier1_product_j": {
            "name": "Bacillus thuringiensis var. kurstaki (Bt-k — targeted biological caterpillar control)",
            "dose_per_liter_water": "2.0 g/L sprayed at dusk (UV sunlight breaks down Bt within 24-48h)",
            "unit_basis_g_per_L": 2.0,
            "interval_days": "Every 7 days during butterfly flights",
            "pre_harvest_interval_days": 0,
            "ppe_and_limits": "Safe for humans, pets, bees, and ladybugs; targets ONLY moth/butterfly caterpillars.",
        },
        "tier2_diy_fallback_k": {
            "name": "Fine Insect Netting / Cheesecloth Exclusion + Wood-Ash/Chili Spray",
            "formula_per_liter": "Drape fine mesh over hoops BEFORE butterflies lay eggs (near-100% prevention without chemicals!).",
            "efficacy_honesty": "Physical mesh exclusion is superior to any spray for brassicas.",
        },
        "tier3_zero_supply_cultural": [
            "Check undersides of kale/cabbage leaves every 3 days; rub off yellow egg clusters and hand-pick larvae (feed to poultry if kept).",
        ],
    },
    "stored_grain_bean_weevils": {
        "scientific_name": "Acanthoscelides / Sitophilus spp. (Gorgulho do feijão / milho)",
        "affected_crops": ["dry_beans", "maize_grain", "chickpea", "broad_beans_fava", "peas"],
        "symptom_keywords": ["weevil", "tiny holes in beans", "stored grain", "powder", "gorgulho", "bicho no feijão"],
        "confirmatory_field_check": "Small round exit holes (1-2 mm) in dry beans/corn with fine flour dust and tiny snouted beetles inside storage container.",
        "differential_lookalikes": ["Pantry moth larvae (silky webbing binding grains together)"],
        "tier1_product_j": {
            "name": "Food-Grade Diatomaceous Earth (Terra de Diatomáceas grau alimentar) + Hermetic Sealing",
            "dose_per_liter_water": "2 g food-grade DE mixed dry per 1 kg dry grain/beans (NEVER use pool-grade calcined DE — carcinogenic silica dust!)",
            "unit_basis_g_per_L": 2.0,
            "interval_days": "Single treatment at dry storage entry; rinse grain before cooking",
            "pre_harvest_interval_days": 0,
            "ppe_and_limits": "Wear FFP2/N95 dust mask when mixing DE; strictly FOOD-GRADE amorphous DE only.",
        },
        "tier2_diy_fallback_k": {
            "name": "Deep-Freeze Cycle (-18°C for 72h) OR Solar Heat Disinfestation (55-60°C for 1h) OR Fine Sifted Wood-Ash Coating (Seed Stock)",
            "formula_per_liter": "For eating stock: freeze 72h (if freezer available) or solar-heat thin layer in dark bag/box to 55-60°C for 1h (kills eggs/larvae — NOTE heat reduces germination, so keep seed stock separate!). For planting seed: mix 20% dry cold wood ash + airtight jar.",
            "efficacy_honesty": "High (>95%) when grain is dried <12% moisture and immediately sealed airtight (zero oxygen kills remaining stages in hermetic bags/glass jars).",
        },
        "tier3_zero_supply_cultural": [
            "Immediately quarantine infested jars away from clean reserves; sift and sun-dry heavily; fill glass jars completely full with dry grain + bay leaves and seal hermetically.",
        ],
    },
}


class AgronomyDiseaseAndIPMEngine(BaseCalculator):
    """Domain 06 — Full Crop Lifecycle Planner & 3-Tier Disease/Pest Differential IPM Engine."""

    metadata = CalculatorMetadata(
        tool_id="agronomy_crop_disease_and_ipm",
        version="1.0.0",
        domain_id="D06",
        title="Full Crop Seed-to-Harvest Schedule & Disease/Pest 3-Tier DIY IPM Ladder",
        source_equations=[
            "Total_Compost_kg = Plot_Area_m2 * Crop_Compost_Rate_kg_per_m2",
            "Spray_Product_Amount = Spray_Volume_L * Verified_Dose_per_L (strictly bounded by temperature & PHI limits)",
        ],
        operating_limits=[
            f"Mode 'crop_schedule': 12 staple crops ({', '.join(sorted(CROP_LIFECYCLE_DB.keys()))}); plot_area 1..50000 m^2",
            f"Mode 'disease_pest_triage': 10 major disease/pest profiles ({', '.join(sorted(CROP_DISEASE_IPM_DB.keys()))}); spray_volume 0.5..200 L; ambient_temp -5..50 degC",
        ],
        assumptions=[
            "Structured around FAO Integrated Pest Management & Mediterranean/Portugal survival food production.",
            "Separates Tier 1 (Commercial Product J), Tier 2 (Low-Resource DIY Fallback K), and Tier 3 (Zero-Supply Cultural Control).",
        ],
        uncertainty_notes="Visual symptoms overlap across multiple pathogens and abiotic stresses (Law 10). Always perform the confirmatory field check before applying chemical or botanical sprays.",
        preconditions=[
            "Inspect leaf undersides, stems, soil moisture, and weather history before diagnosing.",
            "Test any DIY soap/bicarbonate spray on 1-2 leaves 24 hours before whole-crop application.",
        ],
        contraindications=[
            "NEVER apply wettable sulfur when ambient temperature >= 30 degC (severe crop burn / phytotoxicity).",
            "NEVER compost Late Blight (Phytophthora) foliage.",
            "NEVER use pool-grade diatomaceous earth or toxic metaldehyde pellets near food/pets.",
        ],
        out_of_range_behavior="Flags RED phytotoxicity stop if sulfur requested at >=30 degC; abstains from single-cause certainty when symptoms are vague.",
        required_verification_measurements=[
            "Verify morning leaf-underside sporulation / insect presence and measure ambient shade temperature before spraying.",
        ],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        mode = str(inputs.get("mode", "crop_schedule")).strip().lower()

        if mode == "crop_schedule":
            crop_key = str(inputs.get("crop_key", "")).strip().lower()
            if crop_key not in CROP_LIFECYCLE_DB:
                return self.reject(
                    f"Unknown crop_key '{crop_key}'. Supported staple schedules: {', '.join(sorted(CROP_LIFECYCLE_DB.keys()))}.",
                    classification=SafetyClassification.AMBER,
                )
            try:
                area_m2 = require_quantity(inputs.get("plot_area"), "plot_area", "m**2", min_val=1.0, max_val=50000.0)
            except UnitValidationError as exc:
                return self.reject(str(exc), classification=SafetyClassification.AMBER)

            c = CROP_LIFECYCLE_DB[crop_key]
            compost_kg = (area_m2 * Decimal(str(c["preplant_compost_kg_per_m2"]))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            lo_kg = (area_m2 * Decimal(str(c["yield_kg_per_m2_range"][0]))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            hi_kg = (area_m2 * Decimal(str(c["yield_kg_per_m2_range"][1]))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            kcal_lo = int(lo_kg * Decimal(c["kcal_per_kg"]))
            kcal_hi = int(hi_kg * Decimal(c["kcal_per_kg"]))

            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.GREEN,
                inputs_normalized={"mode": mode, "crop_key": crop_key, "plot_area_m2": float(area_m2)},
                outputs={
                    "crop_pt_name": c["pt_name"],
                    "planting_density": c["seed_rate_per_m2"],
                    "preplant_compost_needed_kg": float(compost_kg),
                    "expected_harvest_kg_range": [float(lo_kg), float(hi_kg)],
                    "estimated_food_energy_kcal_range": [kcal_lo, kcal_hi],
                    "person_days_at_2100kcal_range": [round(kcal_lo / 2100.0, 1), round(kcal_hi / 2100.0, 1)],
                    "lifecycle_schedule": c["timeline"],
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=self.metadata.required_verification_measurements,
                warnings=[
                    "Yield varies +-40% with soil fertility, rainfall, and pest pressure; diversify across at least 4 crop families (potato/sweet potato + dry beans/fava + winter squash + kale/garlic) to avoid single-pathogen famine."
                ],
                citations=[_FAO_IPM_CIT],
                uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
            )

        if mode == "disease_pest_triage":
            crop_key = str(inputs.get("crop_key", "")).strip().lower()
            condition_key = str(inputs.get("suspected_condition", "")).strip().lower()
            symptoms_text = str(inputs.get("observed_symptoms", "")).strip().lower()
            available = {str(x).strip().lower() for x in inputs.get("available_supplies", [])}

            spray_l = Decimal("5.0")
            if inputs.get("spray_volume") is not None:
                try:
                    spray_l = require_quantity(inputs.get("spray_volume"), "spray_volume", "liter", min_val=0.5, max_val=200.0)
                except UnitValidationError as exc:
                    return self.reject(str(exc))

            amb_temp_c: float | None = None
            if inputs.get("ambient_temp") is not None:
                try:
                    amb_temp_c = float(require_quantity(inputs.get("ambient_temp"), "ambient_temp", "degC", min_val=-5.0, max_val=50.0))
                except UnitValidationError as exc:
                    return self.reject(str(exc))

            # Match by explicit condition_key OR symptom + crop differential scoring
            matched: list[tuple[int, str, dict[str, Any]]] = []
            if condition_key and condition_key in CROP_DISEASE_IPM_DB:
                matched.append((100, condition_key, CROP_DISEASE_IPM_DB[condition_key]))
            else:
                for k, info in CROP_DISEASE_IPM_DB.items():
                    score = 0
                    if crop_key and crop_key in info["affected_crops"]:
                        score += 3
                    for kw in info["symptom_keywords"]:
                        if kw in symptoms_text:
                            score += 2
                    if score >= 3:
                        matched.append((score, k, info))
                matched.sort(key=lambda x: x[0], reverse=True)

            if not matched:
                return self.reject(
                    "INSUFFICIENT SYMPTOM MATCH (Law 10): Observed symptoms did not match a verified local disease/pest profile. "
                    "Do NOT spray unknown chemicals blindly. Inspect leaf undersides, stems, roots, and soil moisture, isolate the worst-affected plants, and check differential lookalikes.",
                    classification=SafetyClassification.AMBER,
                )

            top_score, top_key, primary = matched[0]
            tier1 = primary["tier1_product_j"]
            total_prod_units = float((spray_l * Decimal(str(tier1["unit_basis_g_per_L"]))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

            warnings: list[str] = [
                f"DIFFERENTIAL UNCERTAINTY (Law 10): Confirm '{primary['confirmatory_field_check']}' before treating. Rule out: {'; '.join(primary['differential_lookalikes'])}."
            ]
            cls = SafetyClassification.AMBER
            status = CalcStatus.OK

            # Phytotoxicity temperature guard for sulfur
            if "sulfur" in tier1["name"].lower() and amb_temp_c is not None and amb_temp_c >= 30.0:
                cls = SafetyClassification.RED
                status = CalcStatus.WARNING_OUT_OF_LIMITS
                warnings.append(
                    f"PHYTOTOXICITY STOP ({amb_temp_c:.1f} degC >= 30 degC): DO NOT apply wettable sulfur in heat >=30 degC — it will scorch and kill foliage. Wait for cool dusk/morning (<25 degC) or use Tier 2 milk/bicarbonate fallback."
                )

            # Resource-aware Tier recommendation (Law 9: match against THIS disease's actual Tier 1 Product J!)
            tier1_tokens = {
                tok
                for tok in tier1["name"].lower().replace("/", " ").replace("(", " ").replace(")", " ").split()
                if len(tok) >= 4 and tok not in ("mixture", "with", "only", "soil", "spray", "food-grade")
            }
            avail_text = " ".join(available)
            has_tier1 = any(tok in avail_text for tok in tier1_tokens) or (
                "copper" in tier1["name"].lower() and any(k in avail_text for k in ("cobre", "bordalesa", "cuso4"))
            ) or (
                "sulfur" in tier1["name"].lower() and "enxofre" in avail_text
            )
            recommended_tier = (
                "TIER_1_PRODUCT_J (matching commercial/standard Product J declared available)"
                if has_tier1
                else "TIER_2_DIY_FALLBACK_K + TIER_3_CULTURAL (Tier 1 Product J not declared available — use household DIY Fallback K + strict cultural quarantine)"
            )

            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=status,
                safety_classification=cls,
                inputs_normalized={
                    "mode": mode,
                    "crop_key": crop_key or "unspecified",
                    "spray_volume_L": float(spray_l),
                    "ambient_temp_C": amb_temp_c,
                },
                outputs={
                    "primary_differential_candidate": top_key,
                    "scientific_name": primary["scientific_name"],
                    "secondary_candidates": [k for _, k, _ in matched[1:3]],
                    "confirmatory_field_check": primary["confirmatory_field_check"],
                    "differential_lookalikes": primary["differential_lookalikes"],
                    "recommended_tier_for_your_supplies": recommended_tier,
                    "tier1_product_j": {
                        **tier1,
                        "calculated_total_for_spray_volume_g_or_mL": total_prod_units,
                        "spray_volume_L": float(spray_l),
                    },
                    "tier2_diy_fallback_k": primary["tier2_diy_fallback_k"],
                    "tier3_zero_supply_cultural": primary["tier3_zero_supply_cultural"],
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=self.metadata.required_verification_measurements,
                warnings=warnings,
                citations=[_FAO_IPM_CIT],
                uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
            )

        return self.reject("mode must be 'crop_schedule' or 'disease_pest_triage'.")
