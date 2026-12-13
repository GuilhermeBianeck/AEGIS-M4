# Security & Life-Safety Vulnerability Policy

AEGIS-M4 treats **both** software security vulnerabilities (RCE, path traversal, signature bypass, LAN auth bypass, air-gap leakage) **and** life-safety hazard defects (incorrect deterministic equations, weakened `RED`/`BLACK` safety interlocks, corrupted citation provenance) as **Critical Security Issues**.

---

## 1. Security Architecture Summary

| Defense Layer | Implementation | Verification Command |
|---|---|---|
| **Kernel-Enforced Air-Gap** | Zero external CDNs, zero telemetry, zero remote fonts; strict `Content-Security-Policy: default-src 'self'`; verified inside macOS `sandbox-exec (deny network*)` | `make verify-airgap` |
| **Cryptographic Pack Integrity** | All 13 modular knowledge packs + seed pack signed with **Ed25519** (`security/aegis_pack_verify_pub.pem`) + per-file **SHA-256** manifests + monotonic anti-rollback epoch checks | `make verify-integrity` |
| **Prompt-Injection Quarantine** | Imported PDFs, DOCX, EPUB, and web archives pass through `cloud_pipeline/extraction/injection_guard.py` before indexing; untrusted corpus text can never override Law 2 triage | `make verify-phase-2` |
| **Localhost-Only Default & Authenticated LAN** | FastAPI binds strictly to `127.0.0.1` by default; optional `--lan` mode requires a constant-time (`hmac.compare_digest`) `X-AEGIS-LAN-Token` header | `make verify-phase-4` |
| **Encrypted Personal Vault** | Household notes (allergies, equipment, well specs) are encrypted at rest with **AES-256-GCM**; offline cyber workbench uses **PBKDF2-HMAC-SHA256 (600,000 iterations) + AES-256-GCM** | `make verify-phase-4` |

---

## 2. Reporting a Security or Safety Vulnerability

1. **Do NOT rely on an unpatched release in real-world hazardous operations** if you suspect a deterministic calculator error, unit conversion bug, or bypassed safety interlock.
2. Please report security vulnerabilities or safety-critical calculation errors via **GitHub Security Advisories** ("Report a vulnerability" on the repository's **Security** tab) or open a `[SAFETY-CRITICAL]` issue if no exploit secret is involved.
3. Include:
   - Exact reproduction inputs / query / units.
   - Expected physical/clinical/security behavior and authoritative standard reference (e.g., `IEC 60364`, `USDA Complete Guide to Home Canning`, `WHO`, `ICRP Pub 103`).
   - Actual observed output and commit SHA.
