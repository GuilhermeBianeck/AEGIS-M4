"""Phase 1 unit tests: Domain 22 Survival Inventory & Reserve Forecasting."""

from __future__ import annotations

from datetime import date

import pytest

from edge_runtime.inventory.manager import InventoryManager
from edge_runtime.storage.db import AegisStorage
from schemas.survival.models import InventoryItem

pytestmark = pytest.mark.phase1


def test_inventory_crud_expiration_and_forecast(seeded_storage: AegisStorage) -> None:
    inv = InventoryManager(seeded_storage)
    inv.upsert_item(
        InventoryItem(
            item_id="WATER-01",
            category="water",
            name="Sealed Potable Water Jerrycans",
            quantity=120.0,
            unit="L",
            location="Garage shelf",
            expiration_date="2027-01-15",
            daily_consumption_rate=12.0,
        )
    )
    inv.upsert_item(
        InventoryItem(
            item_id="MED-01",
            category="medication",
            name="Oral Rehydration Salts",
            quantity=10.0,
            unit="packets",
            location="First aid kit",
            expiration_date="2026-12-20",
        )
    )
    inv.upsert_item(
        InventoryItem(
            item_id="TOOL-01",
            category="tool",
            name="CAT III Digital Multimeter",
            quantity=1.0,
            unit="unit",
            location="Toolbox",
        )
    )

    assert len(inv.list_items()) == 3
    assert "CAT III Digital Multimeter" in inv.available_tools_and_ppe()

    exp = inv.expiring_items(within_days=30, reference_date=date(2026, 12, 10))
    assert len(exp) == 1
    assert exp[0]["item_id"] == "MED-01"
    assert exp[0]["days_remaining"] == 10

    forecast = inv.forecast_reserves()
    assert len(forecast["forecasts"]) == 1
    f = forecast["forecasts"][0]
    assert f["nominal_days_remaining"] == 10.0
    assert f["conservative_low_days_remaining"] == 8.0
    assert "CONDITIONAL_ESTIMATE" in forecast["uncertainty"]

    assert inv.delete_item("MED-01") is True
    assert len(inv.list_items()) == 2
