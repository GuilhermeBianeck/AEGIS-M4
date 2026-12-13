"""Section 5.7 — Curated 6-Category x 3-Tier Offline Kiwix ZIM Catalog & Install Status Inspector.

Matches and surpasses Project NOMAD's Kiwix catalog (45 verified open-license ZIM archives across
Medicine, Survival & WASH, DIY & Repair, Agriculture & Food, Education & Encyclopedias, and
Computing & Embedded) with Lusophone/Portugal localization, cumulative tier resolution, storage
budgeting, and strict AEGIS Authority-Tier subordination (Tier 4-7 encyclopedic sources NEVER
override Tier 1-2 deterministic safety interlocks, calculators, or clinical abstention gates).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

TIER_ORDER: tuple[str, ...] = ("essential", "standard", "comprehensive")


@dataclass(frozen=True)
class KiwixResourceSpec:
    resource_id: str
    category: str
    tier: str  # essential | standard | comprehensive
    subdir: str
    filename_pattern: str
    title: str
    description: str
    language: str
    est_size_mb: int
    license: str
    authority_tier_note: str = "Tier 4-7 Encyclopedic Supplement (subordinate to Tier 1-2 AEGIS safety rules)"


KIWIX_CATEGORIES_META: list[dict[str, str]] = [
    {
        "slug": "medicine",
        "name": "Medicine & Austere Health",
        "description": "Emergency medicine, NIH/NHS/CDC references, military field medicine, and pathology.",
    },
    {
        "slug": "survival",
        "name": "Survival, WASH & Off-Grid Resilience",
        "description": "Water treatment, food preservation, knots, appropriate technology, CD3WD, and amateur radio.",
    },
    {
        "slug": "diy",
        "name": "DIY, Mechanical, Electronics & Repair",
        "description": "Illustrated hardware/appliance repair (iFixit EN/PT), automotive mechanics, electronics, and carpentry.",
    },
    {
        "slug": "agriculture",
        "name": "Agriculture, Homesteading & Low-Resource Cooking",
        "description": "Gardening, soil/crop troubleshooting, ad-free offline recipes, and classic agronomy texts.",
    },
    {
        "slug": "education",
        "name": "Offline Encyclopedias & STEM Textbooks",
        "description": "Wikipedia (PT & EN), Wikibooks, Wikiversity, and LibreTexts math, physics, chemistry, biology, and engineering.",
    },
    {
        "slug": "computing",
        "name": "Digital Resilience, Embedded & Offline DevDocs",
        "description": "Python, Bash, JS, HTML, Arduino, Raspberry Pi, and offline software engineering documentation.",
    },
]


KIWIX_CURATED_CATALOG: tuple[KiwixResourceSpec, ...] = (
    # --- 1. MEDICINE (9) ---
    KiwixResourceSpec("wikem_en", "medicine", "essential", "other", r"wikem_en_all_nopic_[\d\-]+\.zim", "WikEM Emergency Medicine", "Point-of-care emergency medicine quick reference", "en", 45, "CC BY-SA 4.0"),
    KiwixResourceSpec("zimgit-medicine_en", "medicine", "essential", "other", r"zimgit-medicine_en_[\d\-]+\.zim", "ZimGit Field Medical Library", "Field and emergency medicine manuals and guides", "en", 67, "Public Domain / Open"),
    KiwixResourceSpec("nhs.uk_en_medicines", "medicine", "essential", "zimit", r"nhs\.uk_en_medicines_[\d\-]+\.zim", "NHS Medicines A to Z", "UK NHS consumer medication actions, side effects, and cautions", "en", 16, "OGL v3.0"),
    KiwixResourceSpec("irp.fas.org_en_military-medicine", "medicine", "essential", "zimit", r"irp\.fas\.org_en_military-medicine_[\d\-]+\.zim", "US Military Field Medicine", "Public-domain tactical and austere field medicine manuals", "en", 62, "Public Domain"),
    KiwixResourceSpec("wwwnc.cdc.gov_en_all", "medicine", "essential", "zimit", r"wwwnc\.cdc\.gov_en_all_[\d\-]+\.zim", "CDC Infectious Disease & Outbreak Reference", "Disease prevention, waterborne/foodborne outbreaks, and sanitation", "en", 170, "Public Domain"),
    KiwixResourceSpec("medlineplus.gov_en_all", "medicine", "standard", "zimit", r"medlineplus\.gov_en_all_[\d\-]+\.zim", "NIH MedlinePlus Encyclopedia", "NIH health encyclopedia covering conditions, symptoms, and lab tests", "en", 1800, "Public Domain"),
    KiwixResourceSpec("wikipedia_en_medicine_maxi", "medicine", "comprehensive", "wikipedia", r"wikipedia_en_medicine_(?:maxi|nopic)_[\d\-]+\.zim", "WikiMed Medical Encyclopedia", "Comprehensive offline medical articles from Wikipedia", "en", 1778, "CC BY-SA 4.0"),
    KiwixResourceSpec("libretexts.org_en_med", "medicine", "comprehensive", "libretexts", r"libretexts\.org_en_med_[\d\-]+\.zim", "LibreTexts Medicine", "Open-access clinical, anatomy, physiology, and nutrition textbooks", "en", 1100, "CC BY / Open"),
    KiwixResourceSpec("librepathology_en_all_maxi", "medicine", "comprehensive", "other", r"librepathology_en_all_maxi_[\d\-]+\.zim", "LibrePathology", "Illustrated pathology reference for disease identification", "en", 95, "CC BY-SA"),
    # --- 2. SURVIVAL, WASH & OFF-GRID (11) ---
    KiwixResourceSpec("ready.gov_en_all", "survival", "essential", "other", r"(?:www\.)?ready\.gov_en(?:_all)?_[\d\-]+\.zim", "FEMA Ready.gov Preparedness", "Official US civil preparedness and disaster checklists", "en", 55, "Public Domain"),
    KiwixResourceSpec("zimgit-water_en", "survival", "essential", "other", r"zimgit-water_en_[\d\-]+\.zim", "ZimGit Water Supply & Sanitation", "Wells, rainwater, biosand filtration, and emergency WASH manuals", "en", 95, "Public Domain / Open"),
    KiwixResourceSpec("zimgit-food-preparation_en", "survival", "essential", "other", r"zimgit-food-preparation_en_[\d\-]+\.zim", "ZimGit Food Preservation & Storage", "Offline food drying, root cellaring, canning, and storage guides", "en", 85, "Public Domain / Open"),
    KiwixResourceSpec("zimgit-knots_en", "survival", "essential", "other", r"zimgit-knots_en_[\d\-]+\.zim", "ZimGit Rigging & Knots", "Field knots, lashing, and rope work reference", "en", 32, "Public Domain / Open"),
    KiwixResourceSpec("appropedia_en_all", "survival", "standard", "other", r"appropedia_en_all_(?:maxi|nopic)_[\d\-]+\.zim", "Appropedia Appropriate Technology", "Peer-edited off-grid engineering, water, solar, and low-resource DIY", "en", 555, "CC BY-SA"),
    KiwixResourceSpec("energypedia_en_all", "survival", "standard", "other", r"energypedia_en_all_nopic_[\d\-]+\.zim", "Energypedia Off-Grid Energy", "Solar PV, micro-hydro, batteries, biogas, and efficient cookstoves", "en", 90, "CC BY-SA"),
    KiwixResourceSpec("outdoors.stackexchange.com_en_all", "survival", "standard", "stack_exchange", r"outdoors\.stackexchange\.com_en_all_[\d\-]+\.zim", "The Great Outdoors Stack Exchange", "Wilderness navigation, shelter, exposure, and field gear Q&A", "en", 140, "CC BY-SA 4.0"),
    KiwixResourceSpec("ham.stackexchange.com_en_all", "survival", "standard", "stack_exchange", r"ham\.stackexchange\.com_en_all_[\d\-]+\.zim", "Amateur Radio Stack Exchange", "HF/VHF/UHF antennas, propagation, transceivers, and power Q&A", "en", 95, "CC BY-SA 4.0"),
    KiwixResourceSpec("cd3wdproject.org_en_all", "survival", "comprehensive", "zimit", r"cd3wdproject\.org_en_all_[\d\-]+\.zim", "CD3WD Developing-World Engineering Library", "Legendary offline collection on wells, pumps, metalworking, agriculture, and construction", "en", 3400, "Open / Public Educational"),
    KiwixResourceSpec("100r.co_en_all", "survival", "comprehensive", "zimit", r"100r\.co_en_all_[\d\-]+\.zim", "100 Rabbits Low-Tech Resilience", "Off-grid marine/solar living, low-power computing, and repair notes", "en", 120, "BY-NC-SA 4.0"),
    KiwixResourceSpec("zimgit-post-disaster_en", "survival", "comprehensive", "other", r"zimgit-post-disaster_en_[\d\-]+\.zim", "ZimGit Post-Disaster Recovery", "Community infrastructure, shelter, and post-disaster reconstruction manuals", "en", 180, "Public Domain / Open"),
    # --- 3. DIY, MECHANICAL & ELECTRONICS (6) ---
    KiwixResourceSpec("mechanics.stackexchange.com_en_all", "diy", "essential", "stack_exchange", r"mechanics\.stackexchange\.com_en_all_[\d\-]+\.zim", "Motor Vehicle Maintenance & Repair Q&A", "Diesel/petrol engines, electrical diagnostics, OBD-II, and drivetrains", "en", 290, "CC BY-SA 4.0"),
    KiwixResourceSpec("woodworking.stackexchange.com_en_all", "diy", "essential", "stack_exchange", r"woodworking\.stackexchange\.com_en_all_[\d\-]+\.zim", "Woodworking & Timber Joinery Q&A", "Hand/power tools, structural timber joinery, and wood preservation", "en", 160, "CC BY-SA 4.0"),
    KiwixResourceSpec("diy.stackexchange.com_en_all", "diy", "standard", "stack_exchange", r"diy\.stackexchange\.com_en_all_[\d\-]+\.zim", "Home Improvement & Plumbing/Electrical DIY", "Residential wiring, plumbing, roofing, masonry, and HVAC troubleshooting", "en", 980, "CC BY-SA 4.0"),
    KiwixResourceSpec("electronics.stackexchange.com_en_all", "diy", "standard", "stack_exchange", r"electronics\.stackexchange\.com_en_all_[\d\-]+\.zim", "Electrical Engineering & SMPS Repair Q&A", "Power electronics, MOSFET/IGBT drivers, PCBs, and schematic diagnostics", "en", 2100, "CC BY-SA 4.0"),
    KiwixResourceSpec("ifixit_pt_all", "diy", "comprehensive", "ifixit", r"ifixit_pt_all(?:_(?:maxi|nopic))?_[\d\-]+\.zim", "iFixit Guias de Reparação (Português)", "Guias passo-a-passo de desmontagem e reparação de equipamento em português", "pt", 850, "CC BY-NC-SA"),
    KiwixResourceSpec("ifixit_en_all", "diy", "comprehensive", "ifixit", r"ifixit_en_all(?:_(?:maxi|nopic))?_[\d\-]+\.zim", "iFixit Complete Hardware Repair Guides", "Tens of thousands of teardown and component replacement manuals", "en", 3100, "CC BY-NC-SA"),
    # --- 4. AGRICULTURE & FOOD (6) ---
    KiwixResourceSpec("based.cooking_en_all", "agriculture", "essential", "zimit", r"based\.cooking_en_all_[\d\-]+\.zim", "Based.Cooking Minimalist Recipes", "Zero-bloat staple cooking recipes using basic pantry ingredients", "en", 25, "Public Domain"),
    KiwixResourceSpec("foss.cooking_en_all", "agriculture", "essential", "zimit", r"foss\.cooking_en_all_[\d\-]+\.zim", "FOSS Cooking Pantry Archive", "Open-source everyday cooking and baking recipes", "en", 18, "Open License"),
    KiwixResourceSpec("gardening.stackexchange.com_en_all", "agriculture", "standard", "stack_exchange", r"gardening\.stackexchange\.com_en_all_[\d\-]+\.zim", "Gardening & Crop Disease Stack Exchange", "Vegetable growing, composting, plant fungal/pest diagnosis, and orchards", "en", 620, "CC BY-SA 4.0"),
    KiwixResourceSpec("cooking.stackexchange.com_en_all", "agriculture", "standard", "stack_exchange", r"cooking\.stackexchange\.com_en_all_[\d\-]+\.zim", "Seasoned Advice Food Science & Storage Q&A", "Ingredient substitutions, baking chemistry, and food safety practices", "en", 380, "CC BY-SA 4.0"),
    KiwixResourceSpec("gutenberg_en_lcc-s", "agriculture", "comprehensive", "gutenberg", r"gutenberg_en_lcc-s_[\d\-]+\.zim", "Project Gutenberg Agriculture (LCC Class S)", "Classic public-domain agronomy, animal husbandry, forestry, and soil books", "en", 1450, "Public Domain"),
    KiwixResourceSpec("gutenberg_en_lcc-u", "agriculture", "comprehensive", "gutenberg", r"gutenberg_en_lcc-u_[\d\-]+\.zim", "Project Gutenberg Fieldcraft Reference (LCC U)", "Historical field engineering, logistics, and camp sanitation texts", "en", 950, "Public Domain"),
    # --- 5. EDUCATION, ENCYCLOPEDIAS & STEM (8) ---
    KiwixResourceSpec("wikipedia_pt_all_nopic", "education", "essential", "wikipedia", r"wikipedia_pt_all_(?:nopic|mini)_[\d\-]+\.zim", "Wikipédia em Português (Completa sem imagens)", "Enciclopédia lusófona completa offline (~1,99M entradas em PT)", "pt", 1625, "CC BY-SA 4.0"),
    KiwixResourceSpec("wikipedia_en_top_nopic", "education", "essential", "wikipedia", r"wikipedia_en_top(?:1m)?_(?:nopic|mini)_[\d\-]+\.zim", "Wikipedia English Top 1M+ Collection", "High-priority English general encyclopedia articles (~6.75M entries)", "en", 4976, "CC BY-SA 4.0"),
    KiwixResourceSpec("wikibooks_pt_all", "education", "essential", "wikibooks", r"wikibooks_pt_all_(?:maxi|nopic)_[\d\-]+\.zim", "Wikilivros em Português", "Manuais didáticos abertos de ciências, matemática e ofícios em português", "pt", 240, "CC BY-SA 4.0"),
    KiwixResourceSpec("wikibooks_en_all_nopic", "education", "standard", "wikibooks", r"wikibooks_en_all_nopic_[\d\-]+\.zim", "Wikibooks English Open Textbooks", "Thousands of open textbooks across engineering, sciences, and trades", "en", 1300, "CC BY-SA 4.0"),
    KiwixResourceSpec("libretexts.org_en_chem", "education", "standard", "libretexts", r"libretexts\.org_en_chem_[\d\-]+\.zim", "LibreTexts Chemistry", "Analytical, organic, inorganic, and physical chemistry textbooks", "en", 1600, "CC BY / Open"),
    KiwixResourceSpec("libretexts.org_en_phys", "education", "standard", "libretexts", r"libretexts\.org_en_phys_[\d\-]+\.zim", "LibreTexts Physics", "Mechanics, thermodynamics, optics, and electromagnetism textbooks", "en", 1250, "CC BY / Open"),
    KiwixResourceSpec("libretexts.org_en_bio", "education", "comprehensive", "libretexts", r"libretexts\.org_en_bio_[\d\-]+\.zim", "LibreTexts Biology & Microbiology", "Botany, microbiology, genetics, and ecology textbooks", "en", 1850, "CC BY / Open"),
    KiwixResourceSpec("libretexts.org_en_eng", "education", "comprehensive", "libretexts", r"libretexts\.org_en_eng_[\d\-]+\.zim", "LibreTexts Engineering", "Civil, electrical, mechanical, and materials engineering textbooks", "en", 1500, "CC BY / Open"),
    # --- 6. COMPUTING & EMBEDDED RESILIENCE (5) ---
    KiwixResourceSpec("devdocs_en_python", "computing", "essential", "devdocs", r"devdocs_en_python_[\d\-]+\.zim", "DevDocs Python Reference", "Complete offline Python standard library & language reference", "en", 45, "Open Docs"),
    KiwixResourceSpec("devdocs_en_bash", "computing", "essential", "devdocs", r"devdocs_en_bash_[\d\-]+\.zim", "DevDocs Bash & POSIX Shell", "Offline shell scripting and UNIX command manual", "en", 12, "Open Docs"),
    KiwixResourceSpec("arduino.stackexchange.com_en_all", "computing", "standard", "stack_exchange", r"arduino\.stackexchange\.com_en_all_[\d\-]+\.zim", "Arduino & Microcontroller Sensor Q&A", "Offline microcontroller wiring, sensors, relays, and serial comms", "en", 190, "CC BY-SA 4.0"),
    KiwixResourceSpec("raspberrypi.stackexchange.com_en_all", "computing", "standard", "stack_exchange", r"raspberrypi\.stackexchange\.com_en_all_[\d\-]+\.zim", "Raspberry Pi & Low-Power Linux Q&A", "Low-power SBC servers, GPIO, serial radio interfaces, and offline Linux", "en", 260, "CC BY-SA 4.0"),
    KiwixResourceSpec("freecodecamp_en_all", "computing", "comprehensive", "freecodecamp", r"freecodecamp_en_all_[\d\-]+\.zim", "freeCodeCamp Programming Curriculum", "Self-paced programming and systems tutorials", "en", 620, "CC BY-SA"),
)


def select_catalog_resources(
    *,
    category: str | None = None,
    max_tier: str = "comprehensive",
    language: str | None = None,
) -> list[KiwixResourceSpec]:
    """Filter catalog cumulatively up to `max_tier` (essential <= standard <= comprehensive)."""
    if max_tier not in TIER_ORDER:
        raise ValueError(f"Unknown tier '{max_tier}'. Valid tiers: {TIER_ORDER}")
    allowed_tiers = set(TIER_ORDER[: TIER_ORDER.index(max_tier) + 1])
    out: list[KiwixResourceSpec] = []
    for item in KIWIX_CURATED_CATALOG:
        if item.tier not in allowed_tiers:
            continue
        if category and item.category != category:
            continue
        if language and item.language != language:
            continue
        out.append(item)
    return out


def build_catalog_status(zim_dir: Path | None = None) -> dict[str, Any]:
    """Inspect local `dist/kiwix_zims/` and report installed vs. available 6-category x 3-tier packs."""
    import re as _re

    local_files = [p.name for p in sorted(zim_dir.glob("*.zim"))] if (zim_dir and zim_dir.exists()) else []
    categories_out: list[dict[str, Any]] = []
    total_installed = 0

    for cat in KIWIX_CATEGORIES_META:
        slug = cat["slug"]
        cat_items = [r for r in KIWIX_CURATED_CATALOG if r.category == slug]
        tiers_map: dict[str, list[dict[str, Any]]] = {t: [] for t in TIER_ORDER}
        for spec in cat_items:
            rx = _re.compile(spec.filename_pattern)
            matched = [f for f in local_files if rx.fullmatch(f)]
            installed = len(matched) > 0
            if installed:
                total_installed += 1
            d = asdict(spec)
            d["installed"] = installed
            d["installed_filename"] = matched[-1] if matched else None
            tiers_map[spec.tier].append(d)

        categories_out.append(
            {
                "slug": slug,
                "name": cat["name"],
                "description": cat["description"],
                "total_resources": len(cat_items),
                "essential_size_mb": sum(r.est_size_mb for r in cat_items if r.tier == "essential"),
                "standard_cumulative_mb": sum(r.est_size_mb for r in cat_items if r.tier in ("essential", "standard")),
                "comprehensive_cumulative_mb": sum(r.est_size_mb for r in cat_items),
                "tiers": tiers_map,
            }
        )

    return {
        "catalog_version": "2026.12-v2",
        "total_curated_zims": len(KIWIX_CURATED_CATALOG),
        "installed_curated_zims": total_installed,
        "unmanaged_local_zims": len(local_files),
        "total_full_catalog_gb": round(sum(r.est_size_mb for r in KIWIX_CURATED_CATALOG) / 1024.0, 2),
        "authority_policy": (
            "Section 5.1/5.7 Law: Kiwix ZIM archives operate strictly at Authority Tiers 4-7. "
            "They enrich encyclopedic breadth across millions of articles while NEVER overriding Tier 1-2 "
            "deterministic Safety Triage, calculators, or clinical abstention boundaries."
        ),
        "categories": categories_out,
    }
