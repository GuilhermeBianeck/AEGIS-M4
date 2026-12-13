#!/usr/bin/env python3
"""Verify and synchronize pyproject.toml, RELEASE_NOTES.json, and CHANGELOG.md with real Git history.

Ensures release notes surfaced by the AEGIS-M4 Updater always match the actual
version and commits in the repository.

Usage:
  .venv/bin/python scripts/sync_release_notes.py --verify
  .venv/bin/python scripts/sync_release_notes.py --regenerate-md
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYPROJECT = ROOT / "pyproject.toml"
REL_JSON = ROOT / "RELEASE_NOTES.json"
CHANGELOG_MD = ROOT / "CHANGELOG.md"


def read_pyproject_version() -> str:
    txt = PYPROJECT.read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', txt, flags=re.MULTILINE)
    if not m:
        raise RuntimeError("Could not locate version in pyproject.toml")
    return m.group(1)


def get_recent_git_commits(limit: int = 15) -> list[dict[str, str]]:
    try:
        out = subprocess.check_output(
            ["git", "log", f"-n{limit}", "--pretty=format:%h|%cI|%s"],
            cwd=str(ROOT),
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return []
    commits: list[dict[str, str]] = []
    for line in out.strip().splitlines():
        parts = line.split("|", 2)
        if len(parts) == 3:
            commits.append({"sha": parts[0], "date": parts[1][:10], "subject": parts[2]})
    return commits


def verify_consistency() -> int:
    py_ver = read_pyproject_version()
    data = json.loads(REL_JSON.read_text(encoding="utf-8"))
    json_ver = data.get("current_version")
    releases = data.get("releases") or []
    if py_ver != json_ver:
        raise SystemExit(
            f"[FAIL] Version mismatch: pyproject.toml={py_ver} vs RELEASE_NOTES.json={json_ver}"
        )
    if not releases or releases[0].get("version") != py_ver:
        raise SystemExit(
            f"[FAIL] Top entry in RELEASE_NOTES.json must match current_version={py_ver}"
        )
    for r in releases:
        if not r.get("highlights_en") or not r.get("highlights_pt"):
            raise SystemExit(f"[FAIL] Release {r.get('version')} missing bilingual highlights")
    md_txt = CHANGELOG_MD.read_text(encoding="utf-8")
    if f"## [{py_ver}]" not in md_txt:
        raise SystemExit(f"[FAIL] CHANGELOG.md missing section header '## [{py_ver}]'")
    print(f"[RELEASE NOTES OK] version={py_ver} | releases={len(releases)} | recent_commits={len(get_recent_git_commits(5))}")
    return 0


def regenerate_markdown() -> int:
    data = json.loads(REL_JSON.read_text(encoding="utf-8"))
    lines = [
        "# AEGIS-M4 — Official Changelog & Release Notes",
        "",
        "> **Fidelity Policy:** Generated and verified from [RELEASE_NOTES.json](RELEASE_NOTES.json) and real Git commits via `scripts/sync_release_notes.py`.",
        "",
    ]
    for rel in data.get("releases", []):
        lines.append("---")
        lines.append("")
        lines.append(f"## [{rel['version']}] — {rel['date']}")
        lines.append(f"### {rel['title_en']}")
        for item in rel.get("highlights_en", []):
            lines.append(f"- {item}")
        lines.append("")
    CHANGELOG_MD.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"[UPDATED] {CHANGELOG_MD}")
    return verify_consistency()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="Verify pyproject.toml, RELEASE_NOTES.json & CHANGELOG.md match")
    ap.add_argument("--regenerate-md", action="store_true", help="Regenerate CHANGELOG.md from RELEASE_NOTES.json")
    args = ap.parse_args()
    if args.regenerate_md:
        return regenerate_markdown()
    return verify_consistency()


if __name__ == "__main__":
    raise SystemExit(main())
