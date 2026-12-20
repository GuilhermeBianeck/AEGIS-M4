"""Domain 24 — Peaceful Civilian Community Emergency Coordination & Recovery (ANEPC Aldeia Segura Model)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CommunityCheckInMember(BaseModel):
    """Privacy-preserving, consent-gated local check-in roster entry (Domain 24)."""

    model_config = ConfigDict(extra="forbid")

    member_id: str = Field(..., min_length=2)
    display_name: str = Field(..., min_length=2)
    consent_recorded: bool = Field(..., description="Explicit resident consent is mandatory before storing contact or vulnerability data.")
    needs_evacuation_assistance: bool = False
    medical_power_dependency: bool = False
    pmr446_channel: int | None = Field(default=None, ge=1, le=16)
    status: str = Field(default="UNKNOWN", pattern=r"^(SAFE|NEEDS_ASSISTANCE|EVACUATED|UNKNOWN)$")
    last_checked_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class InfrastructureDamageLog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    log_id: str = Field(..., min_length=2)
    asset_type: str = Field(..., pattern=r"^(water_main|well|road_bridge|power_line|shelter|comms|other)$")
    location_description: str = Field(..., min_length=3)
    severity: str = Field(..., pattern=r"^(MINOR|MODERATE|SEVERE_UNSAFE)$")
    reported_to_civil_protection: bool = False
    notes: str = ""
    recorded_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CommunityCoordinator:
    """Offline civilian community preparedness, load prioritization, and consent-gated check-in manager."""

    # Standard civilian community power & resource restoration hierarchy
    COMMUNITY_POWER_PRIORITY_ORDER: tuple[dict[str, str], ...] = (
        {"tier": "1", "category": "Life-Support & Cold-Chain Medication", "examples": "Oxygen concentrators, insulin/vaccine 2–8°C cooler, emergency medical triage"},
        {"tier": "2", "category": "Potable Water Pumping & Verification", "examples": "Community well pump (after contamination screen), water treatment"},
        {"tier": "3", "category": "Emergency Communications & Lighting", "examples": "PMR446/VHF base charging, emergency phones, assembly-point lighting"},
        {"tier": "4", "category": "Food Refrigeration & Essential Shelter Heating", "examples": "Shared freezer rotation, CO-safe circulation blowers"},
    )

    def __init__(self, store_path: Path | None = None) -> None:
        self.store_path = store_path
        self._members: dict[str, CommunityCheckInMember] = {}
        self._damage_logs: list[InfrastructureDamageLog] = []
        self._load()

    def _load(self) -> None:
        if self.store_path and self.store_path.exists():
            raw = json.loads(self.store_path.read_text(encoding="utf-8"))
            for m in raw.get("members", []):
                obj = CommunityCheckInMember.model_validate(m)
                self._members[obj.member_id] = obj
            self._damage_logs = [InfrastructureDamageLog.model_validate(d) for d in raw.get("damage_logs", [])]

    def _save(self) -> None:
        if self.store_path:
            self.store_path.parent.mkdir(parents=True, exist_ok=True)
            self.store_path.write_text(json.dumps(self.export_bundle(), indent=2), encoding="utf-8")

    def register_member(self, member: CommunityCheckInMember) -> CommunityCheckInMember:
        """Enforce Domain 24 privacy invariant: explicit resident consent is mandatory."""
        if not member.consent_recorded:
            raise ValueError(
                "PRIVACY / CONSENT REQUIRED (Domain 24): Cannot store neighbor vulnerability or contact data without explicit resident consent."
            )
        self._members[member.member_id] = member
        self._save()
        return member

    def list_members(self) -> list[CommunityCheckInMember]:
        # Prioritize vulnerable / needs-assistance residents at top of roster
        return sorted(
            self._members.values(),
            key=lambda m: (
                0 if m.status == "NEEDS_ASSISTANCE" else 1,
                0 if (m.medical_power_dependency or m.needs_evacuation_assistance) else 1,
                m.display_name.lower(),
            ),
        )

    def log_damage(self, entry: InfrastructureDamageLog) -> InfrastructureDamageLog:
        self._damage_logs.append(entry)
        self._save()
        return entry

    def list_damage_logs(self) -> list[InfrastructureDamageLog]:
        return list(self._damage_logs)

    def export_bundle(self, *, country: str = "PT") -> dict[str, Any]:
        cc = (country or "PT").strip().upper()
        if cc in ("US", "CA"):
            protocol = "AEGIS-M4 Community Recovery Offline Sync v1 (FEMA CERT / Neighborhood Mutual-Aid Aligned)"
            comms_ex = "FRS/GMRS/MURS/VHF base charging, emergency phones, assembly-point lighting"
        elif cc == "UK":
            protocol = "AEGIS-M4 Community Recovery Offline Sync v1 (UK Resilience / Community Emergency Plan Aligned)"
            comms_ex = "PMR446/VHF base charging, emergency phones, assembly-point lighting"
        elif cc == "BR":
            protocol = "AEGIS-M4 Community Recovery Offline Sync v1 (Defesa Civil / Apoio Comunitário)"
            comms_ex = "Rádios FRS/VHF comunitários, telemóveis de emergência, iluminação de ponto de encontro"
        elif cc == "PT":
            protocol = "AEGIS-M4 Community Recovery Offline Sync v1 (ANEPC Aldeia Segura Aligned)"
            comms_ex = "PMR446/VHF base charging, emergency phones, assembly-point lighting"
        else:
            protocol = "AEGIS-M4 Community Recovery Offline Sync v1 (Civilian Mutual-Aid Standard)"
            comms_ex = "License-exempt two-way radio / VHF base charging, emergency phones, assembly-point lighting"

        tiers = []
        for t in self.COMMUNITY_POWER_PRIORITY_ORDER:
            td = dict(t)
            if td["tier"] == "3":
                td["examples"] = comms_ex
            tiers.append(td)

        sorted_members = self.list_members()
        priority_queue = [
            {
                "member_id": m.member_id,
                "display_name": m.display_name,
                "status": m.status,
                "medical_power_dependency": m.medical_power_dependency,
                "needs_evacuation_assistance": m.needs_evacuation_assistance,
            }
            for m in sorted_members
            if m.status == "NEEDS_ASSISTANCE" or m.medical_power_dependency or m.needs_evacuation_assistance
        ]
        return {
            "country": cc,
            "protocol": protocol,
            "principles": [
                "Peaceful civilian cooperation only.",
                "Explicit resident consent required for all personal/vulnerability entries.",
                "Never publish personal medical data onto unauthenticated networks.",
            ],
            "power_priority_tiers": tiers,
            "priority_dispatch_queue": priority_queue,
            "members": [m.model_dump() for m in sorted_members],
            "damage_logs": [d.model_dump() for d in self._damage_logs],
        }
