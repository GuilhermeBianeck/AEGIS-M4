"""Section 5.7 — Licensing & Redistribution Compliance Gate."""

from __future__ import annotations

from dataclasses import dataclass

ALLOWED_DISTRIBUTABLE_LICENSES: frozenset[str] = frozenset(
    {
        "U.S. Government Public Domain",
        "CC0 1.0",
        "CC BY 4.0",
        "CC BY-SA 4.0",
        "CC BY-NC-SA 3.0 IGO",
        "EU Public Regulatory Reference",
        "Public Official Civil Protection Guidance (PT)",
        "Apache-2.0",
        "MIT",
    }
)

LOCAL_IMPORT_ONLY_LICENSES: frozenset[str] = frozenset(
    {
        "User-Supplied Local Only (No Redistribution)",
        "Licensed Professional Reference (Local Only)",
    }
)


@dataclass(frozen=True)
class LicenseCheckResult:
    allowed: bool
    redistributable: bool
    license_label: str
    reason: str


def validate_license(license_label: str | None, for_redistribution: bool = True) -> LicenseCheckResult:
    """Enforce Section 5.7: freely downloadable != public domain."""
    if not license_label or not license_label.strip():
        return LicenseCheckResult(
            allowed=False,
            redistributable=False,
            license_label="",
            reason="Missing license metadata. Freely downloadable documents cannot be assumed public domain.",
        )

    cleaned = license_label.strip()
    lower = cleaned.lower()
    if any(bad in lower for bad in ("unknown", "free download", "scraped", "all rights reserved", "proprietary")):
        if not for_redistribution and cleaned in LOCAL_IMPORT_ONLY_LICENSES:
            return LicenseCheckResult(
                allowed=True,
                redistributable=False,
                license_label=cleaned,
                reason="Permitted strictly for user-local offline import; redistribution prohibited.",
            )
        return LicenseCheckResult(
            allowed=False,
            redistributable=False,
            license_label=cleaned,
            reason=f"Rejected unverified or restricted license '{cleaned}' (Section 5.7).",
        )

    if cleaned in ALLOWED_DISTRIBUTABLE_LICENSES:
        return LicenseCheckResult(
            allowed=True,
            redistributable=True,
            license_label=cleaned,
            reason="Approved distributable license.",
        )

    if not for_redistribution and cleaned in LOCAL_IMPORT_ONLY_LICENSES:
        return LicenseCheckResult(
            allowed=True,
            redistributable=False,
            license_label=cleaned,
            reason="Approved for local-only user import.",
        )

    return LicenseCheckResult(
        allowed=False,
        redistributable=False,
        license_label=cleaned,
        reason=f"License '{cleaned}' is not in the approved allowlist for {'redistribution' if for_redistribution else 'local import'}.",
    )
