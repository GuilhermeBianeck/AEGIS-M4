"""Country-agnostic profiles and cross-jurisdiction institutional localization bridge."""

from edge_runtime.localization.country_profiles import (
    COUNTRY_PROFILES,
    CountryProfile,
    build_llm_localization_directive,
    explain_source_for_country,
    get_country_profile,
    humanize_prose_acronyms,
    list_country_profiles_summary,
)

__all__ = [
    "COUNTRY_PROFILES",
    "CountryProfile",
    "build_llm_localization_directive",
    "explain_source_for_country",
    "get_country_profile",
    "humanize_prose_acronyms",
    "list_country_profiles_summary",
]
