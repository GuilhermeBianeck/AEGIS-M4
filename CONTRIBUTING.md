# Contributing to AEGIS-M4

Thank you for contributing to **AEGIS-M4**. Because users may consult this platform during prolonged infrastructure outages when external verification is unavailable, **every contribution is governed by the 10 Non-Negotiable Engineering & Safety Laws** ([SAFETY_POLICY.md](SAFETY_POLICY.md)).

---

## 1. Non-Negotiable Contribution Rules

1. **Zero Unsupported Technical or Safety Claims (Law 1):** Every new atomic evidence record, clinical boundary, or engineering constant must cite a verifiable primary source (`doc_id`, `title`, `edition_or_revision`, `section_or_page`, `published_at`, `applicability_conditions`, `limitations`).
2. **Never Weaken a `RED` or `BLACK` Safety Interlock (Law 2 & Law 5):** No PR may allow conversational overrides for Carbon Monoxide indoor generator operation, backfeeding mains wiring without a transfer interlock, unisolated `> 60 V DC` PV/EV traction work, botulism-risk unvalidated canning, chemical water contamination, or autonomous prescription dosing.
3. **Deterministic Math Only (Law 3):** All safety-relevant equations must be implemented in `edge_runtime/calculators/` using `Pydantic v2`, `Decimal`, and `Pint` explicit unit checking (`require_quantity` — bare unitless numbers must be rejected!).
4. **Offline Means Offline (Law 7):** Runtime code (`edge_runtime/`) must never import or call remote HTTP endpoints, external CDNs, Google Fonts, or cloud SDKs. Network access is restricted strictly to build/provisioning scripts (`scripts/`, `cloud_pipeline/`).
5. **Respect Third-Party Licenses (Section 5.7):** Never treat freely downloadable manuals as Public Domain without checking copyright terms. Document any new corpus in [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md), and ensure non-commercial (`NC`) sources are excluded when `--commercial-only` is passed.
6. **Zero Fake Implementations (Law 6):** No placeholder calculators, dummy citations, skipped tests, or fabricated benchmark metrics.
7. **Keep Release Notes Strictly Faithful to Real Updates:** Whenever shipping user-visible features, fixes, calculators, manuals, or version bumps, update [RELEASE_NOTES.json](RELEASE_NOTES.json) (bilingual `EN` + `PT`) and [CHANGELOG.md](CHANGELOG.md), and run `make verify-release-notes` (`python scripts/sync_release_notes.py --verify`) so the built-in Updater always presents accurate, faithful release notes.

---

## 2. Local Development & Verification Gates

```bash
# 1. Create Python 3.12 virtualenv & install dependencies
python3.12 -m venv .venv
.venv/bin/pip install -e ".[dev,ingestion,runtime,ui,e2e]"

# 2. Run all 6 verification gates + OS-level macOS air-gap sandbox check
make verify-phase-1
make verify-phase-2
make verify-phase-3
make verify-phase-4
make verify-phase-5
make verify-airgap
```

Every pull request must pass the full test suite with **0 external network requests** during runtime E2E tests and **0 leaked local machine paths or credentials**.
