"""Section 5.2 & 5.5 — Source Provenance Hashing & Revision Conflict Tracker."""

from __future__ import annotations

import hashlib
from pathlib import Path

from schemas.evidence.models import SourceDocument, VerificationStatus


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_conflicting_revisions(docs: list[SourceDocument]) -> list[tuple[SourceDocument, SourceDocument]]:
    """Detect older editions that should be marked SUPERSEDED by a newer revision for the same domain/title family."""
    by_family: dict[tuple[str, str, str], list[SourceDocument]] = {}
    for d in docs:
        key = (d.publisher.lower().strip(), d.hazard_domain, d.title.lower().split("(")[0].strip())
        by_family.setdefault(key, []).append(d)

    conflicts: list[tuple[SourceDocument, SourceDocument]] = []
    for group in by_family.values():
        if len(group) < 2:
            continue
        ordered = sorted(group, key=lambda x: (x.published_at, x.revision), reverse=True)
        newest = ordered[0]
        for older in ordered[1:]:
            if older.verification_status != VerificationStatus.SUPERSEDED or older.superseded_by != newest.doc_id:
                conflicts.append((older, newest))
    return conflicts
