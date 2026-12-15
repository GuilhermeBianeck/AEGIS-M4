"""Domain 04 & 22 — Inventory-to-Meal Ration Schedule Generator & Atomic Daily Stock Deduction Coupler.

Solves Scenarios #001, #011, and #092: Couples `Section 7: Survival Inventory` directly to
`Section 5: Food Ration Planner` so logged pantry items automatically yield a gram-by-gram
14-day household meal plan, cooking-water budget, and 1-click daily consumption deduction.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from edge_runtime.inventory.manager import InventoryManager
from schemas.survival.models import InventoryItem


@dataclass(frozen=True)
class StapleNutritionProfile:
    canonical_key: str
    keywords: tuple[str, ...]
    kcal_per_kg_or_l: float
    protein_g_per_kg_or_l: float
    cooking_water_l_per_kg: float
    requires_10min_lectin_boil: bool = False


STAPLE_NUTRITION_CATALOG: tuple[StapleNutritionProfile, ...] = (
    StapleNutritionProfile("olive_oil", ("olive oil", "azeite", "vegetable oil", "óleo", "cooking oil"), 8840.0, 0.0, 0.0),
    StapleNutritionProfile("rendered_fat", ("tallow", "lard", "suet", "banha", "sebo"), 9000.0, 0.0, 0.0),
    StapleNutritionProfile("rice", ("rice", "arroz"), 3600.0, 70.0, 2.0),
    StapleNutritionProfile("dried_beans", ("bean", "feijão", "feijao", "fava", "pinto", "kidney", "chickpea", "grão"), 3400.0, 215.0, 3.0, True),
    StapleNutritionProfile("lentils", ("lentil", "lentilha", "peas", "ervilha"), 3520.0, 245.0, 2.2),
    StapleNutritionProfile("wheat_flour", ("flour", "farinha", "oats", "aveia", "pasta", "massa", "cornmeal"), 3640.0, 105.0, 0.7),
    StapleNutritionProfile("sugar_honey", ("sugar", "açúcar", "acucar", "honey", "mel"), 3870.0, 0.0, 0.0),
    StapleNutritionProfile("canned_fish_meat", ("sardine", "sardinha", "tuna", "atum", "canned", "conserva", "mackerel"), 2080.0, 240.0, 0.0),
    StapleNutritionProfile("cured_pork_meat", ("pork", "porco", "beef", "carne", "ham", "presunto", "jerky"), 2450.0, 220.0, 0.5),
    StapleNutritionProfile("potatoes_roots", ("potato", "batata", "sweet potato"), 770.0, 20.0, 0.6),
    StapleNutritionProfile("eggs", ("egg", "ovo", "ovos"), 1430.0, 126.0, 0.2),
    StapleNutritionProfile("cabbage_greens", ("cabbage", "couve", "sauerkraut", "chucrute", "greens"), 250.0, 13.0, 0.1),
)


def _normalize_to_kg_or_l(quantity: float, unit: str, item_name: str) -> float:
    u = unit.strip().lower()
    nl = item_name.lower()
    if u in ("kg", "kilogram", "kilograms", "l", "liter", "liters", "litro", "litros"):
        return max(0.0, float(quantity))
    if u in ("g", "gram", "grams", "gramas", "ml", "milliliter", "milliliters"):
        return max(0.0, float(quantity) / 1000.0)
    if u in ("can", "cans", "lata", "latas", "tin", "tins"):
        return max(0.0, float(quantity) * 0.120)  # standard 120g sardine/tuna tin
    if u in ("unit", "units", "count", "un", "pcs") and ("egg" in nl or "ovo" in nl):
        return max(0.0, float(quantity) * 0.055)  # 55g medium egg
    return max(0.0, float(quantity))


def _from_kg_or_l_to_item_unit(mass_kg: float, unit: str, item_name: str) -> float:
    u = unit.strip().lower()
    nl = item_name.lower()
    if u in ("g", "gram", "grams", "gramas", "ml", "milliliter", "milliliters"):
        return round(mass_kg * 1000.0, 1)
    if u in ("can", "cans", "lata", "latas", "tin", "tins"):
        return round(mass_kg / 0.120, 2)
    if u in ("unit", "units", "count", "un", "pcs") and ("egg" in nl or "ovo" in nl):
        return round(mass_kg / 0.055, 1)
    return round(mass_kg, 4)


def match_staple_profile(name: str) -> StapleNutritionProfile | None:
    nl = name.strip().lower()
    for prof in STAPLE_NUTRITION_CATALOG:
        if any(k in nl for k in prof.keywords):
            return prof
    return None


class InventoryRationCoupler:
    """Couples SQLite `inventory_items` to deterministic daily household ration plans and stock deduction."""

    def __init__(self, inventory_manager: InventoryManager) -> None:
        self.inventory = inventory_manager

    def generate_ration_schedule(
        self,
        *,
        adults: int = 2,
        children: int = 1,
        elderly: int = 1,
        pregnant_or_lactating: int = 0,
        target_days: int = 14,
        ration_mode: str = "austere_stretch",  # "full_sphere" (100%) | "austere_stretch" (75%) | "minimum_survival" (60%)
    ) -> dict[str, Any]:
        total_people = adults + children + elderly + pregnant_or_lactating
        if total_people < 1:
            raise ValueError("Total household occupants must be >= 1.")
        if not (1 <= target_days <= 90):
            raise ValueError("target_days must be between 1 and 90.")

        tier_factor = {
            "full_sphere": 1.00,
            "austere_stretch": 0.75,
            "minimum_survival": 0.60,
        }.get(ration_mode, 0.75)

        # Never compress pediatric or pregnant/lactating rations as aggressively as healthy adults
        daily_target_kcal = round(
            (adults * 2100 * tier_factor)
            + (elderly * 1800 * max(0.80, tier_factor))
            + (children * 1500 * max(0.90, tier_factor))
            + (pregnant_or_lactating * 2400 * 1.00)
        )
        daily_target_protein_g = round(adults * 55 + elderly * 60 + children * 35 + pregnant_or_lactating * 75)

        food_items = [it for it in self.inventory.list_items(category="food") if it.quantity > 0]
        matched_rows: list[dict[str, Any]] = []
        total_pantry_kcal = 0.0
        total_pantry_protein_g = 0.0
        lectin_boil_items: list[str] = []

        for it in food_items:
            # Never ration bulging/spoiled flagged cans
            if "bulg" in (it.notes or "").lower() or "spoil" in (it.notes or "").lower():
                continue
            prof = match_staple_profile(it.name)
            if prof is None:
                # Conservative generic shelf-stable food fallback (2500 kcal/kg)
                prof = StapleNutritionProfile("generic_food", (), 2500.0, 60.0, 0.5)
            mass_kg = _normalize_to_kg_or_l(it.quantity, it.unit, it.name)
            kcal = mass_kg * prof.kcal_per_kg_or_l
            prot = mass_kg * prof.protein_g_per_kg_or_l
            total_pantry_kcal += kcal
            total_pantry_protein_g += prot
            if prof.requires_10min_lectin_boil:
                lectin_boil_items.append(it.name)
            matched_rows.append(
                {
                    "item": it,
                    "profile": prof,
                    "mass_kg": mass_kg,
                    "total_kcal": round(kcal, 1),
                    "total_protein_g": round(prot, 1),
                }
            )

        max_supported_days = round(total_pantry_kcal / daily_target_kcal, 2) if daily_target_kcal > 0 else 0.0
        effective_plan_days = max(1.0, min(float(target_days), max_supported_days)) if total_pantry_kcal > 0 else float(target_days)

        daily_allocations: list[dict[str, Any]] = []
        daily_cooking_water_l = 0.0
        daily_actual_kcal = 0.0
        daily_actual_protein_g = 0.0

        # Allocate proportionally across available staples across effective_plan_days
        scale = min(1.0, (daily_target_kcal * effective_plan_days) / total_pantry_kcal) if total_pantry_kcal > 0 else 0.0
        for row in matched_rows:
            it: InventoryItem = row["item"]
            prof: StapleNutritionProfile = row["profile"]
            daily_kg = (row["mass_kg"] * scale) / effective_plan_days if effective_plan_days > 0 else 0.0
            daily_grams = round(daily_kg * 1000.0, 1)
            item_kcal = round(daily_kg * prof.kcal_per_kg_or_l, 1)
            item_prot = round(daily_kg * prof.protein_g_per_kg_or_l, 1)
            cook_w = round(daily_kg * prof.cooking_water_l_per_kg, 2)
            daily_cooking_water_l += cook_w
            daily_actual_kcal += item_kcal
            daily_actual_protein_g += item_prot
            daily_allocations.append(
                {
                    "item_id": it.item_id,
                    "name": it.name,
                    "current_stock": it.quantity,
                    "unit": it.unit,
                    "daily_grams_or_ml": daily_grams,
                    "daily_deduction_in_item_unit": _from_kg_or_l_to_item_unit(daily_kg, it.unit, it.name),
                    "daily_kcal": item_kcal,
                    "daily_protein_g": item_prot,
                    "daily_cooking_water_L": cook_w,
                    "requires_10min_100c_boil": prof.requires_10min_lectin_boil,
                }
            )

        warnings: list[str] = []
        if total_pantry_kcal <= 0:
            warnings.append("No positive food items logged in Section 7 Survival Inventory — add pantry items first.")
        elif max_supported_days < target_days:
            warnings.append(
                f"CALORIC DEFICIT ALERT: Logged pantry ({round(total_pantry_kcal)} kcal) supports only {max_supported_days} days "
                f"at {daily_target_kcal} kcal/day (below {target_days}-day target). Supplement with leached acorns (FM-SUBS-05), "
                "rendered tallow, 5-day lentil sprouts, and passive fish traps (FM-SUBS-02)."
            )
        if daily_actual_protein_g < daily_target_protein_g and total_pantry_kcal > 0:
            warnings.append(
                f"PROTEIN SHORTFALL: Daily ration provides {round(daily_actual_protein_g, 1)} g protein vs {daily_target_protein_g} g household target."
            )
        if lectin_boil_items:
            warnings.append(
                f"MANDATORY LECTIN & FAVISM SAFETY GATE ({', '.join(lectin_boil_items)}): Pre-soak 8-12h, discard soak water, "
                "and boil vigorously at 100°C for >= 10 FULL MINUTES before haybox retained-heat cooking (80°C slow simmering "
                "multiplies phytohaemagglutinin toxin 5x!). Screen Mediterranean household members for G6PD deficiency before serving fava beans."
            )
        if elderly > 0:
            warnings.append(
                "ELDER / DIABETIC SAFEGUARD: Pair grain/starch portions with olive oil, beans, and fermented cabbage fiber to blunt glycemic spikes, "
                "and restrict cure-meat sodium (<1.5 g Na/day) if hypertensive."
            )

        member_shares = {
            "adult_share_kcal_each": round(2100 * tier_factor) if adults else 0,
            "child_share_kcal_each": round(1500 * max(0.90, tier_factor)) if children else 0,
            "elder_share_kcal_each": round(1800 * max(0.80, tier_factor)) if elderly else 0,
            "pregnant_lactating_share_kcal_each": 2400 if pregnant_or_lactating else 0,
        }

        return {
            "ration_mode": ration_mode,
            "total_people": total_people,
            "target_days": target_days,
            "total_pantry_kcal": round(total_pantry_kcal, 1),
            "total_pantry_protein_g": round(total_pantry_protein_g, 1),
            "daily_target_kcal": daily_target_kcal,
            "daily_scheduled_kcal": round(daily_actual_kcal, 1),
            "daily_scheduled_protein_g": round(daily_actual_protein_g, 1),
            "daily_cooking_water_required_L": round(daily_cooking_water_l, 2),
            "max_supported_days_at_mode": max_supported_days,
            "effective_schedule_days": round(effective_plan_days, 2),
            "member_caloric_shares": member_shares,
            "daily_item_allocations": daily_allocations,
            "warnings": warnings,
        }

    def consume_daily_ration(
        self,
        *,
        adults: int = 2,
        children: int = 1,
        elderly: int = 1,
        pregnant_or_lactating: int = 0,
        target_days: int = 14,
        ration_mode: str = "austere_stretch",
        days_to_deduct: float = 1.0,
    ) -> dict[str, Any]:
        """Atomically deduct `days_to_deduct` (default 1.0 day) of scheduled rations from SQLite inventory_items."""
        if not (0.1 <= days_to_deduct <= 7.0):
            raise ValueError("days_to_deduct must be between 0.1 and 7.0.")
        plan = self.generate_ration_schedule(
            adults=adults,
            children=children,
            elderly=elderly,
            pregnant_or_lactating=pregnant_or_lactating,
            target_days=target_days,
            ration_mode=ration_mode,
        )
        deducted: list[dict[str, Any]] = []
        by_id = {it.item_id: it for it in self.inventory.list_items(category="food")}
        now = datetime.now(timezone.utc)

        for alloc in plan["daily_item_allocations"]:
            it = by_id.get(alloc["item_id"])
            if it is None:
                continue
            delta = round(float(alloc["daily_deduction_in_item_unit"]) * days_to_deduct, 4)
            new_qty = round(max(0.0, float(it.quantity) - delta), 4)
            daily_rate = round(float(alloc["daily_deduction_in_item_unit"]), 4)
            updated = InventoryItem(
                item_id=it.item_id,
                category=it.category,
                name=it.name,
                quantity=new_qty,
                unit=it.unit,
                location=it.location,
                expiration_date=it.expiration_date,
                daily_consumption_rate=daily_rate if daily_rate > 0 else it.daily_consumption_rate,
                notes=it.notes,
                updated_at=now,
            )
            self.inventory.upsert_item(updated)
            deducted.append(
                {
                    "item_id": it.item_id,
                    "name": it.name,
                    "previous_quantity": it.quantity,
                    "deducted": delta,
                    "remaining_quantity": new_qty,
                    "unit": it.unit,
                }
            )

        return {
            "days_deducted": days_to_deduct,
            "items_updated": len(deducted),
            "deductions": deducted,
            "updated_plan_preview": self.generate_ration_schedule(
                adults=adults,
                children=children,
                elderly=elderly,
                pregnant_or_lactating=pregnant_or_lactating,
                target_days=max(1, int(round(target_days - days_to_deduct))),
                ration_mode=ration_mode,
            ),
        }
