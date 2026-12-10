"""Domain 22 — Offline Household Survival Inventory, Expiration & Reserve Forecaster."""

from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from edge_runtime.storage.db import AegisStorage
from schemas.survival.models import InventoryItem


class InventoryManager:
    """SQLite-backed survival resource inventory with conservative duration forecasts and Law 9 tool lookup."""

    def __init__(self, storage: AegisStorage) -> None:
        self.storage = storage

    def upsert_item(self, item: InventoryItem) -> None:
        with self.storage.conn:
            self.storage.conn.execute(
                """
                INSERT INTO inventory_items (
                    item_id, category, name, quantity, unit, location,
                    expiration_date, daily_consumption_rate, notes, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(item_id) DO UPDATE SET
                    category=excluded.category,
                    name=excluded.name,
                    quantity=excluded.quantity,
                    unit=excluded.unit,
                    location=excluded.location,
                    expiration_date=excluded.expiration_date,
                    daily_consumption_rate=excluded.daily_consumption_rate,
                    notes=excluded.notes,
                    updated_at=excluded.updated_at
                """,
                (
                    item.item_id,
                    item.category,
                    item.name,
                    item.quantity,
                    item.unit,
                    item.location,
                    item.expiration_date,
                    item.daily_consumption_rate,
                    item.notes,
                    item.updated_at.isoformat(),
                ),
            )

    def delete_item(self, item_id: str) -> bool:
        with self.storage.conn:
            cur = self.storage.conn.execute("DELETE FROM inventory_items WHERE item_id = ?", (item_id,))
            return cur.rowcount > 0

    def list_items(self, category: str | None = None) -> list[InventoryItem]:
        if category:
            rows = self.storage.conn.execute(
                "SELECT * FROM inventory_items WHERE category = ? ORDER BY name", (category,)
            ).fetchall()
        else:
            rows = self.storage.conn.execute("SELECT * FROM inventory_items ORDER BY category, name").fetchall()
        return [
            InventoryItem(
                item_id=r["item_id"],
                category=r["category"],
                name=r["name"],
                quantity=float(r["quantity"]),
                unit=r["unit"],
                location=r["location"],
                expiration_date=r["expiration_date"],
                daily_consumption_rate=r["daily_consumption_rate"],
                notes=r["notes"],
                updated_at=datetime.fromisoformat(r["updated_at"]),
            )
            for r in rows
        ]

    def available_tools_and_ppe(self) -> list[str]:
        """Return currently stocked tools & PPE names (quantity > 0) for Law 9 checks."""
        rows = self.storage.conn.execute(
            "SELECT name FROM inventory_items WHERE category IN ('tool', 'ppe', 'comms') AND quantity > 0"
        ).fetchall()
        return [r["name"] for r in rows]

    def expiring_items(self, within_days: int = 30, reference_date: date | None = None) -> list[dict[str, Any]]:
        today = reference_date or datetime.now(timezone.utc).date()
        alerts: list[dict[str, Any]] = []
        for item in self.list_items():
            if not item.expiration_date:
                continue
            try:
                exp = date.fromisoformat(item.expiration_date[:10])
            except ValueError:
                continue
            delta = (exp - today).days
            if delta <= within_days:
                alerts.append(
                    {
                        "item_id": item.item_id,
                        "name": item.name,
                        "category": item.category,
                        "expiration_date": item.expiration_date,
                        "days_remaining": delta,
                        "status": "EXPIRED" if delta < 0 else "EXPIRING_SOON",
                    }
                )
        return sorted(alerts, key=lambda x: x["days_remaining"])

    def forecast_reserves(self) -> dict[str, Any]:
        """Compute deterministic resource duration forecasts with explicit assumptions & uncertainty."""
        items = self.list_items()
        forecasts: list[dict[str, Any]] = []
        for item in items:
            if item.daily_consumption_rate and item.daily_consumption_rate > 0:
                nominal_days = round(item.quantity / item.daily_consumption_rate, 2)
                conservative_days = round(nominal_days * 0.80, 2)
                forecasts.append(
                    {
                        "item_id": item.item_id,
                        "category": item.category,
                        "name": item.name,
                        "quantity": item.quantity,
                        "unit": item.unit,
                        "daily_consumption_rate": item.daily_consumption_rate,
                        "nominal_days_remaining": nominal_days,
                        "conservative_low_days_remaining": conservative_days,
                    }
                )
        return {
            "forecasts": forecasts,
            "assumptions": [
                "Assumes constant user-declared daily consumption rate and intact storage.",
                "Conservative low estimate applies a -20% buffer for spillage, heat demand, or loss.",
            ],
            "uncertainty": "CONDITIONAL_ESTIMATE — physical inventory verification required.",
        }
