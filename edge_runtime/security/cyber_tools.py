"""Domain 23 — Air-Gapped Data, Crypto, Integrity & Subnet Workbench (Native CyberChef / IT-Tools Equivalent).

100% offline Python stdlib + `cryptography` implementation (zero Docker container, zero browser CDN):
  - Deterministic encoding/decoding: Base64, Hex, URL, Gzip+Base64
  - Cryptographic digests & MACs: SHA-256, SHA-512, BLAKE2b, HMAC-SHA256
  - Password-authenticated offline payload encryption: PBKDF2-HMAC-SHA256 (600,000 iterations) + AES-256-GCM
  - File/payload Shannon entropy & digest inspector
  - Offline LAN / Mesh IPv4 CIDR subnet calculator
"""

from __future__ import annotations

import base64
import gzip
import hashlib
import hmac
import ipaddress
import json
import math
import os
import urllib.parse
from collections import Counter
from typing import Any

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

PBKDF2_ITERATIONS = 600_000

SUPPORTED_CYBER_OPS: tuple[str, ...] = (
    "base64_encode",
    "base64_decode",
    "hex_encode",
    "hex_decode",
    "url_encode",
    "url_decode",
    "gzip_base64_compress",
    "gzip_base64_decompress",
    "sha256",
    "sha512",
    "blake2b",
    "hmac_sha256",
)


def transform_data(operation: str, text: str, key: str = "") -> dict[str, Any]:
    """Execute deterministic offline data encoding, compression, or hashing operation."""
    op = operation.strip().lower()
    if op not in SUPPORTED_CYBER_OPS:
        raise ValueError(f"Unsupported operation '{operation}'. Supported: {SUPPORTED_CYBER_OPS}")

    raw = text.encode("utf-8")
    if op == "base64_encode":
        out = base64.b64encode(raw).decode("ascii")
    elif op == "base64_decode":
        out = base64.b64decode(text.strip(), validate=True).decode("utf-8", errors="replace")
    elif op == "hex_encode":
        out = raw.hex()
    elif op == "hex_decode":
        out = bytes.fromhex(text.strip()).decode("utf-8", errors="replace")
    elif op == "url_encode":
        out = urllib.parse.quote(text, safe="")
    elif op == "url_decode":
        out = urllib.parse.unquote(text)
    elif op == "gzip_base64_compress":
        out = base64.b64encode(gzip.compress(raw, compresslevel=9)).decode("ascii")
    elif op == "gzip_base64_decompress":
        out = gzip.decompress(base64.b64decode(text.strip(), validate=True)).decode("utf-8", errors="replace")
    elif op == "sha256":
        out = hashlib.sha256(raw).hexdigest()
    elif op == "sha512":
        out = hashlib.sha512(raw).hexdigest()
    elif op == "blake2b":
        out = hashlib.blake2b(raw, digest_size=32).hexdigest()
    elif op == "hmac_sha256":
        if not key:
            raise ValueError("hmac_sha256 requires a non-empty secret 'key'.")
        out = hmac.new(key.encode("utf-8"), raw, hashlib.sha256).hexdigest()
    else:  # pragma: no cover
        raise ValueError(f"Unhandled operation {op}")

    return {"operation": op, "input_bytes": len(raw), "output": out}


def _derive_aes256_key(passphrase: str, salt: bytes, iterations: int = PBKDF2_ITERATIONS) -> bytes:
    if len(passphrase) < 8:
        raise ValueError("Passphrase must be at least 8 characters for offline AES-256-GCM protection.")
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=iterations,
    )
    return kdf.derive(passphrase.encode("utf-8"))


def encrypt_offline_payload(plaintext: str, passphrase: str, iterations: int = PBKDF2_ITERATIONS) -> dict[str, Any]:
    """Encrypt sensitive survival notes/credentials offline using PBKDF2-HMAC-SHA256 + AES-256-GCM."""
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = _derive_aes256_key(passphrase, salt, iterations=iterations)
    ct = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), b"AEGIS-M4-OFFLINE-AEAD-V1")
    envelope = {
        "v": "AEGIS-AEAD-1",
        "kdf": "PBKDF2-HMAC-SHA256",
        "iter": iterations,
        "cipher": "AES-256-GCM",
        "salt_b64": base64.b64encode(salt).decode("ascii"),
        "nonce_b64": base64.b64encode(nonce).decode("ascii"),
        "ct_b64": base64.b64encode(ct).decode("ascii"),
    }
    return {"envelope": envelope, "serialized": json.dumps(envelope, separators=(",", ":"))}


def decrypt_offline_payload(envelope_or_json: str | dict[str, Any], passphrase: str) -> str:
    """Authenticate and decrypt an `AEGIS-AEAD-1` offline envelope."""
    env = json.loads(envelope_or_json) if isinstance(envelope_or_json, str) else envelope_or_json
    if env.get("v") != "AEGIS-AEAD-1":
        raise ValueError("Unsupported encrypted envelope version.")
    iters = int(env.get("iter", PBKDF2_ITERATIONS))
    if iters < 10_000 or iters > 5_000_000:
        raise ValueError("Envelope KDF iteration count out of allowed safety bounds.")
    salt = base64.b64decode(env["salt_b64"], validate=True)
    nonce = base64.b64decode(env["nonce_b64"], validate=True)
    ct = base64.b64decode(env["ct_b64"], validate=True)
    key = _derive_aes256_key(passphrase, salt, iterations=iters)
    pt = AESGCM(key).decrypt(nonce, ct, b"AEGIS-M4-OFFLINE-AEAD-V1")
    return pt.decode("utf-8")


def analyze_bytes_integrity(raw: bytes) -> dict[str, Any]:
    """Compute SHA-256, SHA-512, and Shannon entropy (0..8 bits/byte) for local file inspection."""
    n = len(raw)
    entropy = 0.0
    if n > 0:
        counts = Counter(raw)
        for c in counts.values():
            p = c / n
            entropy -= p * math.log2(p)
    return {
        "byte_length": n,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "sha512": hashlib.sha512(raw).hexdigest(),
        "shannon_entropy_bits_per_byte": round(entropy, 4),
    }


def calculate_ipv4_subnet(cidr: str) -> dict[str, Any]:
    """Deterministic offline LAN / emergency Wi-Fi IPv4 CIDR subnet planner."""
    net = ipaddress.IPv4Network(cidr.strip(), strict=False)
    usable = max(0, net.num_addresses - 2) if net.prefixlen <= 30 else net.num_addresses
    first_host = str(net.network_address + 1) if net.prefixlen <= 30 else str(net.network_address)
    last_host = str(net.broadcast_address - 1) if net.prefixlen <= 30 else str(net.broadcast_address)
    return {
        "cidr": str(net),
        "network_address": str(net.network_address),
        "netmask": str(net.netmask),
        "broadcast_address": str(net.broadcast_address),
        "prefix_length": net.prefixlen,
        "usable_hosts": usable,
        "first_usable_host": first_host,
        "last_usable_host": last_host,
        "is_private_rfc1918": net.is_private,
    }
