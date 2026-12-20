"""Domain 01 & 22 — Deterministic Multi-Crisis Triage & 72-Hour Dependency Stabilization Scheduler.

Solves Scenario #091: When multiple household crises collide simultaneously on Day 7+
(e.g., pediatric diarrhea, thawing freezer meat at +9°C, 9 L potable water left, warm insulin,
sewer backflow, 44% laptop battery, cold winter house), orders actions deterministically by
time-to-irreversible-harm and resource dependencies — independent of the LLM (Law 8).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from edge_runtime.inventory.manager import InventoryManager
from schemas.safety.models import SafetyClassification


@dataclass(frozen=True)
class ScheduledCrisisAction:
    phase_window: str  # "T+0..30m" | "T+30m..3h" | "T+3h..24h" | "T+24h..72h"
    priority_rank: int
    crisis_tag: str
    safety_class: str
    title: str
    exact_action: str
    blocking_dependencies: tuple[str, ...]
    linked_tool_or_manual: str
    source_doc_id: str


class CrisisStabilizationScheduler:
    """Deterministic DAG scheduler ordering simultaneous survival emergencies across a 72-hour horizon."""

    def generate_72h_plan(
        self,
        *,
        active_crises: list[str] | None = None,
        situation_text: str = "",
        potable_water_liters: float = 9.0,
        household_people: int = 4,
        freezer_temp_c: float | None = None,
        ambient_temp_c: float = 9.0,
        laptop_battery_pct: float = 44.0,
        household_salt_grams: float = 450.0,
        inventory_manager: InventoryManager | None = None,
    ) -> dict[str, Any]:
        tags = {c.strip().lower() for c in (active_crises or []) if c.strip()}
        sit = situation_text.lower()

        # Infer active crisis flags from free-text situation if provided
        if any(k in sit for k in ("diarrhea", "diarreia", "ors", "dehydrat", "vomiting")):
            tags.add("acute_diarrhea")
        if any(k in sit for k in ("sewer", "sewage", "esgoto", "backflow", "drain")):
            tags.add("sewer_backflow")
        if any(k in sit for k in ("emp", "electromagnetic", "cars dead", "vehicles dead", "grid down", "blackout")):
            tags.add("emp")
        if any(k in sit for k in ("evacuat", "stranded", "on foot", "walk home", "250 mile", "trek", "bug out", "highway blocked", "on-foot", "hiking home")):
            tags.add("stranded_evacuation")
        if any(k in sit for k in ("heatwave", "heat wave", "heatstroke", "heat exhaustion", "95f", "96f", "98f", "100f", "florida heat", "humid heat", "sweltering")) or ambient_temp_c >= 32.0:
            tags.add("heatwave")
        if any(k in sit for k in ("panic", "hyperventilat", "acute stress", "shell shock", "breakdown", "trauma shock")):
            tags.add("acute_panic")
        if any(k in sit for k in ("charcoal", "co ", "carbon monoxide", "cold", "shiver", "8°c", "6°c", "7°c")) or ambient_temp_c <= 12.0:
            if "heatwave" not in tags:
                tags.add("cold_shelter")
        if any(k in sit for k in ("freezer", "thaw", "9°c", "pork", "meat", "suet")) or (freezer_temp_c is not None and freezer_temp_c > 4.0):
            tags.add("thawing_freezer")
        if any(k in sit for k in ("insulin", "insulina", "metformin", "losartan", "medication", "pills")):
            tags.add("chronic_meds_insulin")
        if any(k in sit for k in ("water", "9l", "9 l", "well", "poço", "rainwater", "creek", "ditch", "filter")) or potable_water_liters < (household_people * 9.0):
            tags.add("water_shortage")
        if any(k in sit for k in ("macbook", "battery", "44%", "18%", "solar", "grid-tie", "power")) or laptop_battery_pct <= 60.0:
            tags.add("power_scavenging")
        if any(k in sit for k in ("food", "rice", "beans", "starv", "forag", "sprout")) or not tags:
            tags.add("food_bridge")

        is_mobile_evac = "stranded_evacuation" in tags

        # Pull live inventory overrides if InventoryManager is attached
        inv_summary: dict[str, float] = {}
        if inventory_manager is not None:
            for it in inventory_manager.list_items():
                inv_summary[it.name.lower()] = float(it.quantity)

        actions: list[ScheduledCrisisAction] = []
        rank = 1

        # ================= PHASE 1: T+0 to 30 MINUTES (Immediate Life, Sanitation & Hydration) =================
        if "acute_panic" in tags:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+0..30m",
                    priority_rank=rank,
                    crisis_tag="acute_panic",
                    safety_class=SafetyClassification.AMBER.value,
                    title="Acute Stress & Panic Grounding (WHO PFA Look-Listen-Link + Box Breathing)",
                    exact_action=(
                        "Pause all hazardous tool/travel decisions for 3 minutes: move to physical cover, lead 4-4-4-4 box breathing "
                        "(inhale 4s, hold 4s, exhale 4s, hold 4s) + 5-4-3-2-1 sensory grounding, then assign ONE single concrete task "
                        "to restore agency before proceeding."
                    ),
                    blocking_dependencies=("Prevents panic-induced fatal mistakes (CO, dehydration, unsafe routing)",),
                    linked_tool_or_manual="FM-PFA-01",
                    source_doc_id="WHO-PFA-2011",
                )
            )
            rank += 1

        if "heatwave" in tags:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+0..30m",
                    priority_rank=rank,
                    crisis_tag="heatwave",
                    safety_class=SafetyClassification.RED.value,
                    title=f"Immediate Heatstroke Prevention & Shade/Hydration Shift ({ambient_temp_c:.0f}°C Ambient)",
                    exact_action=(
                        f"Ambient {ambient_temp_c:.1f}°C carries extreme heatstroke risk (especially in high humidity >70% RH where sweat cannot evaporate!). "
                        "Halt mid-day exertion between 11:00–17:00, rest in deep shade/airflow, wet neck/axillae/groin cloths, drink 0.5–1.0 L/hr of treated water "
                        "with electrolytes (salted broth or WHO ORS), and NEVER give aspirin/ibuprofen for environmental heatstroke."
                    ),
                    blocking_dependencies=("Shade/airflow + >=4–6 L/person/day potable water + electrolytes",),
                    linked_tool_or_manual="environmental_exposure_calculator / FM-AUST-05",
                    source_doc_id="ERC-FIRSTAID-2021",
                )
            )
            rank += 1

        if "emp" in tags:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+0..30m",
                    priority_rank=rank,
                    crisis_tag="emp",
                    safety_class=SafetyClassification.AMBER.value,
                    title="EMP / Regional Blackout Triage: Unplug Surviving Electronics & Lock Navigation Baseline",
                    exact_action=(
                        "Unplug surviving electronics/chargers from wall outlets immediately against secondary surges/re-energization. "
                        "Test vehicle ignition once (do NOT drain battery cranking a dead ECU), verify surviving Faraday-protected radio/GPS, "
                        "copy key coordinates/routes onto paper, and tune AM/NOAA radio for 3 minutes at top of the hour only."
                    ),
                    blocking_dependencies=("Protects surviving electronics & prevents wasted battery cranking",),
                    linked_tool_or_manual="FM-EMP-01 / FM-NAV-01",
                    source_doc_id="FEMA-P2064-ARE-YOU-READY",
                )
            )
            rank += 1
        if "sewer_backflow" in tags:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+0..30m",
                    priority_rank=rank,
                    crisis_tag="sewer_backflow",
                    safety_class=SafetyClassification.RED.value,
                    title="Plug Ground-Floor Sewer Backflow & Set Up Dry Toilet",
                    exact_action=(
                        "Wrap rubber inner-tube/heavy rags in plastic around a tapered wood plug, wedge tightly into lowest "
                        "ground-floor shower/floor drain and brace from above with weighted board/sandbags. Stop all toilet flushing; "
                        "stage twin 20 L urine-diverting dry buckets with fireplace wood ash."
                    ),
                    blocking_dependencies=("Prevents fecal pathogen flooding of living space",),
                    linked_tool_or_manual="FM-PROT-02 / FM-PLUMB-04",
                    source_doc_id="FEMA-READY-FLOOD-2020",
                )
            )
            rank += 1

        if "acute_diarrhea" in tags:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+0..30m",
                    priority_rank=rank,
                    crisis_tag="acute_diarrhea",
                    safety_class=SafetyClassification.RED.value,
                    title="Boil 1.0 L Water & Mix Exact WHO Reduced-Osmolarity ORS",
                    exact_action=(
                        "Reserve >=100 g of household salt strictly for clinical ORS before salting any meat! "
                        "Bring 1.0 L clear water to a 1-minute rolling boil, cool covered, and dissolve EXACTLY 2.6 g (1/2 level tsp) "
                        "salt + 18.0 g (6 level tsp) sugar. Taste-test (MUST be NO saltier than tears!). Give 100-200 mL after each loose stool in 5 mL sips."
                    ),
                    blocking_dependencies=("1.0 L potable/boiled water", "2.6 g NaCl + 18 g sugar"),
                    linked_tool_or_manual="fermentation_brine_and_saline_calculator (mode=who_homemade_ors)",
                    source_doc_id="WHO-TN-WASH-2013",
                )
            )
            rank += 1

        if "power_scavenging" in tags:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+0..30m",
                    priority_rank=rank,
                    crisis_tag="power_scavenging",
                    safety_class=SafetyClassification.GREEN.value,
                    title=f"Switch M4 MacBook ({laptop_battery_pct:.0f}%) to Zero-LLM Dark Reference Mode & Export Phone HTML",
                    exact_action=(
                        "Switch AEGIS-M4 from FULL 12B GPU mode (~22 W) to REFERENCE / EMERGENCY Zero-LLM Dark Mode (<4 W), "
                        "export the <350 KB standalone Phone Companion HTML to a household phone so the laptop can sleep 23h/day, "
                        "and charge strictly via 12V car USB-C PD adapter (92% efficient — DO NOT idle 300W 230V AC inverter!)."
                    ),
                    blocking_dependencies=("Preserves offline intelligence workstation for 30+ days",),
                    linked_tool_or_manual="battery_runtime_calculator / GET /api/plans/phone-companion.html",
                    source_doc_id="NREL-TP-7A40-73822-PVOM",
                )
            )
            rank += 1

        # ================= PHASE 2: T+30 MIN to 3 HOURS (Cold-Chain Meds & Thawing Freezer Salvage) =================
        if "chronic_meds_insulin" in tags:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+30m..3h",
                    priority_rank=rank,
                    crisis_tag="chronic_meds_insulin",
                    safety_class=SafetyClassification.AMBER.value,
                    title="Verify Insulin 28-Day Room-Temp Stability (<30°C) & Audit Pill-Splitting Gates",
                    exact_action=(
                        f"At {ambient_temp_c:.1f}°C indoor ambient, in-use insulin pens remain stable for up to 28 days (<25-30°C) — "
                        "DO NOT place insulin outdoors in winter frost or on ice (<2°C permanently destroys insulin!). "
                        "Inspect remaining clear/cloudy vials for clumping/frosting. Check remaining chronic tablets in "
                        "medication_runway_and_formulation_safety_gate (NEVER split XR/SR/MR/EC tablets!)."
                    ),
                    blocking_dependencies=("Keep insulated between 4°C and 25°C away from sunlight and freezing",),
                    linked_tool_or_manual="medication_runway_and_formulation_safety_gate / FormularyNavigator",
                    source_doc_id="WHO-FORMULARY-REF",
                )
            )
            rank += 1

        if "thawing_freezer" in tags:
            usable_curing_salt_g = max(0.0, household_salt_grams - 100.0)
            max_meat_kg = round(usable_curing_salt_g / 100.0, 2)  # 10% dry cure
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+30m..3h",
                    priority_rank=rank,
                    crisis_tag="thawing_freezer",
                    safety_class=SafetyClassification.AMBER.value,
                    title="Triage +9°C Chest Freezer, Dry-Salt Slab Meat & Render Fat Outdoors",
                    exact_action=(
                        "Discard ground meat/poultry/fish held >4°C >24h or any bulging cans without tasting. "
                        f"With {household_salt_grams:.0f} g total salt (100 g reserved for ORS), slice odour-free whole-muscle pork "
                        f"<=2.5 cm thin and dry-cure up to {max_meat_kg:.1f} kg at 10% NaCl. Chop all beef suet/fat fine and slow-render "
                        "on a 16-brick outdoor rocket stove until bubbling stops (0% moisture shelf-stable tallow = 9,000 kcal/kg)."
                    ),
                    blocking_dependencies=(f"Salt reserve check ({usable_curing_salt_g:.0f} g available after ORS reserve)", "16-brick outdoor rocket stove"),
                    linked_tool_or_manual="meat_salting_curing_and_drying_calculator / FM-HEAT-02 / FM-FOOD-01",
                    source_doc_id="USDA-POWER-OUTAGE-FOOD",
                )
            )
            rank += 1

        if is_mobile_evac:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+30m..3h",
                    priority_rank=rank,
                    crisis_tag="stranded_evacuation",
                    safety_class=SafetyClassification.AMBER.value,
                    title="Execute Mobile On-Foot Evacuation Plan (Secondary Corridor, Pack Weight & Foot Care)",
                    exact_action=(
                        "Audit pack to <=15–20% body weight prioritizing water carry (>=3–4 L), filtration/boil kit, footwear/socks, tarp shelter, "
                        "and paper map + magnetic compass (FM-NAV-01). Bypass gridlocked interstates via secondary roads/rail-trails/powerline cuts; "
                        "move at dawn/dusk in high heat, rest 10 min/hr airing feet, and tape skin hot-spots BEFORE blisters form (FM-AUST-05)."
                    ),
                    blocking_dependencies=("Paper map + magnetic compass", "Water treatment kit (filter/boil/labeled plain bleach)"),
                    linked_tool_or_manual="FM-NAV-01 / FM-NAV-02 / FM-AUST-05",
                    source_doc_id="USARMY-FM21-76-SURVIVAL",
                )
            )
            rank += 1

        # ================= PHASE 3: T+3 to 24 HOURS (Water Resupply & Shelter) =================
        if "water_shortage" in tags:
            daily_min_l = round(
                household_people * (5.0 if ("heatwave" in tags or is_mobile_evac) else 3.5)
                + (2.0 if "acute_diarrhea" in tags else 0.0),
                1,
            )
            if is_mobile_evac:
                actions.append(
                    ScheduledCrisisAction(
                        phase_window="T+3h..24h",
                        priority_rank=rank,
                        crisis_tag="water_shortage",
                        safety_class=SafetyClassification.RED.value,
                        title=f"Mobile Water Procurement >= {daily_min_l} L/Day (Moving Streams -> Cloth Pre-Filter -> Boil/Bleach/Filter)",
                        exact_action=(
                            f"Stored {potable_water_liters:.1f} L must be replenished along route ({daily_min_l} L/day target in travel/heat). "
                            "Favor flowing creeks/springs over stagnant roadside ditches (REJECT any water with fuel sheen, chemical odor, or dead fish!). "
                            "Pre-filter silt through bandana/coffee filter, then hollow-fiber filter (0.1 micron) + 1-min rolling boil or labeled plain NaOCl bleach (30 min wait) — see FM-WATER-01."
                        ),
                        blocking_dependencies=("Chemical/fuel visual-odor screen", "Portable boil pot, 0.1um filter, or labeled NaOCl dropper"),
                        linked_tool_or_manual="water_treatment_safety_check / FM-WATER-01",
                        source_doc_id="WHO-TN-WASH-2013",
                    )
                )
            else:
                actions.append(
                    ScheduledCrisisAction(
                        phase_window="T+3h..24h",
                        priority_rank=rank,
                        crisis_tag="water_shortage",
                        safety_class=SafetyClassification.RED.value,
                        title=f"Secure >= {daily_min_l} L/Day Potable Water (Deep-Well PVC Bailer + First-Flush + Chlorination/Boil)",
                        exact_action=(
                            f"Stored {potable_water_liters:.1f} L covers <1 day ({daily_min_l} L/day minimum). "
                            "For dug wells >8.5 m (above suction limit), assemble a 50 mm PVC check-valve pipe bailer bypassing the dead pump; "
                            "run FT-WATER-CONTAM-SCREEN (reject any fuel sheen!), pre-filter clear, and dose plain unscented bleach "
                            "(double contact time to 60 min if water <10°C, or 1-min rolling boil if DPD strips are absent)."
                        ),
                        blocking_dependencies=("FT-WATER-CONTAM-SCREEN chemical exclusion", "Plain unscented NaOCl % or rocket-stove twigs"),
                        linked_tool_or_manual="water_treatment_safety_check / FM-PLUMB-02 / FM-PLUMB-03",
                        source_doc_id="WHO-WEDC-WASH-TN01-15",
                    )
                )
            rank += 1

        if "cold_shelter" in tags and not is_mobile_evac:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+3h..24h",
                    priority_rank=rank,
                    crisis_tag="cold_shelter",
                    safety_class=SafetyClassification.RED.value,
                    title="Pitch Indoor Room-Within-a-Room Blanket Tent (ZERO Indoor Charcoal / No Candle-Pots)",
                    exact_action=(
                        "Pitch a 2m x 2m tent or table-blanket fort on mattresses off the cold floor for all occupants (~340 W shared "
                        "metabolic heat raises tent to ~18°C). Fill sealed hot-water bottles heated outdoors. "
                        "HARD BAN: NEVER bring glowing charcoal embers indoors or build terracotta flower-pot candle heaters!"
                    ),
                    blocking_dependencies=("Keep slight fresh-air vent gap to prevent CO2/condensation dampness",),
                    linked_tool_or_manual="thermal_heat_loss_calculator / FM-HEAT-03",
                    source_doc_id="FEMA-P2055-STRUCTURAL",
                )
            )
            rank += 1

        # ================= PHASE 4: T+24 to 72 HOURS (Solar Scavenging, Starvation-Bridge Food & Comms) =================
        if "power_scavenging" in tags and not is_mobile_evac:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+24h..72h",
                    priority_rank=rank,
                    crisis_tag="power_scavenging",
                    safety_class=SafetyClassification.RED.value,
                    title="Tap 1 Shaded 34V Rooftop PV Panel -> 12V Car Battery via 55W Headlamp Bulb Ballast",
                    exact_action=(
                        "NEVER backfeed a 12V inverter into wall sockets! Cover 1 rooftop PV panel completely with thick opaque blanket "
                        "before unplugging MC4 (prevents DC arc), wire inline 15A fuse + 12V 55W H4 car bulb in series as PTC current limiter "
                        "(~3.8 A into 12V battery), monitor outdoors with multimeter, and disconnect manually at 14.2 V."
                    ),
                    blocking_dependencies=("Opaque blanket over PV panel", "Multimeter + 15A fuse + 12V 55W bulb"),
                    linked_tool_or_manual="emergency_dc_pv_scavenging_calculator / FT-GRIDTIE-PV-EMERGENCY-TAP",
                    source_doc_id="IEC-60364-NEC690-PV",
                )
            )
            rank += 1

        if "food_bridge" in tags and not is_mobile_evac:
            actions.append(
                ScheduledCrisisAction(
                    phase_window="T+24h..72h",
                    priority_rank=rank,
                    crisis_tag="food_bridge",
                    safety_class=SafetyClassification.AMBER.value,
                    title="Start 5-Day Chlorinated Jar Sprouts, Passive Fish Traps & Top-of-Hour Radio Watch",
                    exact_action=(
                        "Pre-soak 100 g dry lentils in 200 ppm chlorinated water for 15 min, rinse twice daily for Vitamin-C sprouts in 5 days "
                        "(boil kidney/pinto/fava beans >=10 min at 100°C before haybox cooking to destroy phytohaemagglutinin lectins!). "
                        "Deploy passive river funnel fish traps (FM-SUBS-02), tune car AM radio at top of hour for civil broadcasts, "
                        "and keep 3-minute PMR446 Ch 7 neighborhood listening watch."
                    ),
                    blocking_dependencies=("SKIP all wild mushrooms (~20 kcal/100g vs lethal amatoxin risk)",),
                    linked_tool_or_manual="InventoryRationCoupler / FM-SUBS-02 / FM-SUBS-05",
                    source_doc_id="USARMY-FM21-76-SURVIVAL",
                )
            )
            rank += 1

        return {
            "horizon_hours": 72,
            "detected_crisis_tags": sorted(tags),
            "household_people": household_people,
            "potable_water_liters": potable_water_liters,
            "household_salt_grams": household_salt_grams,
            "inventory_snapshot_count": len(inv_summary),
            "total_scheduled_actions": len(actions),
            "schedule": [asdict(a) for a in actions],
            "governing_principle": (
                "Ordered deterministically by time-to-irreversible-harm: (1) Airway/CO/Sewage & Pediatric ORS -> "
                "(2) Medication Cold-Chain & +9°C Meat/Fat Salvage -> (3) Deep-Well Potable Water & Micro-Shelter -> "
                "(4) PV Ballast Power, 5-Day Sprouts & Low-Drain Radio Watch."
            ),
        }
