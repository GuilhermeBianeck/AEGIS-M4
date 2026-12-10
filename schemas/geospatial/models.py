"""Domain 15 — Offline Geospatial, Waypoint, Route & Map Metadata Schemas."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class OfflineWaypoint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    waypoint_id: str = Field(..., min_length=2)
    name: str = Field(..., min_length=1)
    category: str = Field(..., pattern=r"^(shelter|water|medical|evacuation|hazard|comms|rally_point|custom)$")
    lat: float = Field(..., ge=-80.0, le=84.0)
    lon: float = Field(..., ge=-180.0, le=180.0)
    elevation_m: float | None = None
    datum: str = Field(default="WGS84", pattern=r"^(WGS84|ETRS89)$")
    notes: str = ""
    recorded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class OfflineMapMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pack_name: str
    region: str
    datum: str = "WGS84"
    map_vintage_date: str
    source_attribution: str
    is_live_hazard_feed: bool = False
    currency_warning: str = (
        "OFFLINE STATIC MAP DATA ONLY: Historical roads, bridges, flood zones, and wildfire perimeters "
        "do NOT reflect live conditions or current passability."
    )
    extra: dict[str, Any] = Field(default_factory=dict)
