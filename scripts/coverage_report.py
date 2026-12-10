#!/usr/bin/env python3
"""Validate machine-readable 24-domain Coverage Matrix and generate COVERAGE_MATRIX.md."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from edge_runtime.survival.coverage import (
    load_coverage_matrix,
    render_coverage_markdown,
    validate_coverage_matrix,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="AEGIS-M4 Survival Coverage Matrix Audit")
    parser.add_argument(
        "--matrix",
        type=Path,
        default=ROOT / "knowledge" / "corpus_manifest" / "coverage_matrix.yaml",
    )
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--check", action="store_true", help="Exit non-zero if validation fails")
    args = parser.parse_args()

    meta, entries = load_coverage_matrix(args.matrix)
    errors = validate_coverage_matrix(entries)
    if errors:
        for err in errors:
            print(f"[COVERAGE ERROR] {err}", file=sys.stderr)
        if args.check:
            return 1

    md = render_coverage_markdown(meta, entries)
    out_path = args.output or (ROOT / "COVERAGE_MATRIX.md")
    out_path.write_text(md, encoding="utf-8")
    print(f"[COVERAGE OK] Audited {len(entries)}/24 domains -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
