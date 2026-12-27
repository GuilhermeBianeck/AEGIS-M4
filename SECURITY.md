# Security & Life-Safety Vulnerability Policy

AEGIS-M4 treats **both** software security vulnerabilities (RCE, path traversal, signature bypass, LAN auth bypass, air-gap leakage) **and** life-safety hazard defects (incorrect deterministic equations, weakened `RED`/`BLACK` safety interlocks, corrupted citation provenance) as **Critical Security Issues**.

---

## 1. Security Architecture Summary

| Defense Layer | Implementation | Verification Command |
|---|---|---|
| **Kernel-Enforced Air-Gap** | Zero external CDNs, zero telemetry, zero remote fonts; hardened `Content-Security-Policy` (`default-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `form-action 'self'`, `frame-ancestors 'none'`), `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, `COOP` & `CORP`; verified inside macOS `sandbox-exec (deny network*)` | `make verify-airgap` |
| **Cryptographic Pack Integrity** | All 13 modular knowledge packs + seed pack signed with **Ed25519** (`security/aegis_pack_verify_pub.pem`) + per-file **SHA-256** manifests + monotonic anti-rollback epoch checks + streaming tar-bomb & `Path.is_relative_to()` extraction guards | `make verify-integrity` |
| **Prompt-Injection & Parser Hardening** | Imported PDFs, DOCX, EPUB, GPX, and web archives pass through `cloud_pipeline/extraction/injection_guard.py`, streaming upload size caps, zip/tar decompression-bomb limits, GPX XML DTD/ENTITY rejection, and `Pillow` `MAX_IMAGE_PIXELS` + signed 32-bit `mode="I"` TIFF rejection (`CVE-2026-137940`) | `make verify-phase-2` |
| **Localhost-Only Default, CSRF Guard & Dual-Token LAN** | FastAPI binds strictly to `127.0.0.1` by default with same-origin `Origin`/`Sec-Fetch-Site` CSRF protection; optional `--lan` mode enforces constant-time (`hmac.compare_digest`) `X-AEGIS-LAN-Token` read-only guest auth, separate host-only `X-AEGIS-LAN-Admin-Token` for mutations, unforgeable TCP peer checks, and full LAN isolation of the private AES-256-GCM vault | `make verify-phase-4` |
| **Vendored JS & Dependency CVE Gate** | Vendored MapLibre GL JS upgraded to **`5.24.2`** (patching CRITICAL `CVE-2026-85061`), `pyproject.toml` dependency floors locked to patched CVE versions, GitHub Dependabot + Secret Scanning Push Protection enabled, and automated OSV verification via `scripts/verify_cve_and_web_security.py` | `make verify-security` |
| **Encrypted Personal Vault** | Household notes (allergies, equipment, well specs) are encrypted at rest with **AES-256-GCM** (never exposed to LAN guests or LAN LLM prompts); offline cyber workbench uses **PBKDF2-HMAC-SHA256 (600,000 iterations) + AES-256-GCM** | `make verify-phase-4` |

---

## 2. Reporting a Security or Safety Vulnerability

1. **Do NOT rely on an unpatched release in real-world hazardous operations** if you suspect a deterministic calculator error, unit conversion bug, or bypassed safety interlock.
2. Please report security vulnerabilities or safety-critical calculation errors via **GitHub Security Advisories** ("Report a vulnerability" on the repository's **Security** tab) or open a `[SAFETY-CRITICAL]` issue if no exploit secret is involved.
3. Include:
   - Exact reproduction inputs / query / units.
   - Expected physical/clinical/security behavior and authoritative standard reference (e.g., `IEC 60364`, `USDA Complete Guide to Home Canning`, `WHO`, `ICRP Pub 103`).
   - Actual observed output and commit SHA.
