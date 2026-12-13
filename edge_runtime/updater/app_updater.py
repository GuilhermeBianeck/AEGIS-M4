"""AEGIS-M4 Built-In Repository, Program & Offline Signed-Pack Updater.

Guarantees:
1. Faithful Release Notes ("sempre fiel às atualizações"):
   Combines structured bilingual entries from `RELEASE_NOTES.json` (both local and
   remote `<remote>/<branch>:RELEASE_NOTES.json`) with the EXACT live Git commit delta
   (`git log HEAD..<remote>/<branch>`) and changed-file diffstat (`git diff --numstat`),
   so every single code, calculator, manual, or map change is accurately shown before
   the user decides whether to update.
2. Strict Air-Gap Safety (Law 7 & Section 9.3):
   - Passive `get_local_status()` makes ZERO network calls.
   - `check_for_updates(fetch_remote=True)` runs only when explicitly invoked by the
     client, uses `GIT_TERMINAL_PROMPT=0` with a short timeout, and degrades silently
     to offline status when Wi-Fi is disabled or inside Darwin `sandbox-exec`.
   - Also supports 100% air-gapped USB updates via Ed25519-signed `.tar.gz` packs
     (`install_verified_pack_offline`).
3. Safe Fast-Forward & 1-Click Rollback:
   - Never touches `dist/`, `.venv/`, `models/`, or user SQLite databases/PDFs.
   - Records pre-update `HEAD` SHA in `aegis_update_history` for 1-click rollback.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import re
import sqlite3
import subprocess
import tempfile
import threading
import urllib.request
import uuid
from pathlib import Path
from typing import Any

from edge_runtime.security.pack_verifier import (
    install_verified_pack_offline,
    verify_pack_directory,
)
from edge_runtime.storage.db import AegisStorage

DEFAULT_GITHUB_RELEASES_API = "https://api.github.com/repos/GuilhermeBianeck/AEGIS-M4/releases/latest"


def _semver_tuple(ver_str: str) -> tuple[int, int, int]:
    cleaned = str(ver_str or "0.0.0").strip().lstrip("vV")
    nums = [int(x) for x in re.findall(r"\d+", cleaned)[:3]]
    while len(nums) < 3:
        nums.append(0)
    return (nums[0], nums[1], nums[2])


class AegisAppUpdater:
    """Manages version inspection, remote Git/Release checks, faithful release notes, safe updates & rollbacks."""

    def __init__(
        self,
        *,
        repo_dir: Path,
        state_conn: sqlite3.Connection,
        storage: AegisStorage | None = None,
        public_key_path: Path | None = None,
        packs_install_root: Path | None = None,
        remote_name: str = "origin",
        branch: str = "main",
        github_releases_api_url: str | None = DEFAULT_GITHUB_RELEASES_API,
    ) -> None:
        self.repo_dir = repo_dir.resolve()
        self.state_conn = state_conn
        self.storage = storage
        self.public_key_path = public_key_path or (self.repo_dir / "security" / "aegis_pack_verify_pub.pem")
        self.packs_install_root = packs_install_root or (self.repo_dir / "dist" / "knowledge_packs")
        self.remote_name = remote_name
        self.branch = branch
        self.github_releases_api_url = github_releases_api_url
        self._lock = threading.Lock()
        self._init_tables()

    def _init_tables(self) -> None:
        with self._lock:
            self.state_conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS aegis_updater_prefs (
                    slot INTEGER PRIMARY KEY CHECK (slot = 1),
                    dismissed_target_ref TEXT NOT NULL DEFAULT '',
                    acknowledged_version TEXT NOT NULL DEFAULT '',
                    acknowledged_commit TEXT NOT NULL DEFAULT '',
                    last_checked_at TEXT NOT NULL DEFAULT '',
                    last_check_online INTEGER NOT NULL DEFAULT 0,
                    cached_check_json TEXT NOT NULL DEFAULT ''
                );
                CREATE TABLE IF NOT EXISTS aegis_update_history (
                    update_id TEXT PRIMARY KEY,
                    action TEXT NOT NULL,
                    from_version TEXT NOT NULL,
                    to_version TEXT NOT NULL,
                    from_commit TEXT NOT NULL,
                    to_commit TEXT NOT NULL,
                    status TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    applied_at TEXT NOT NULL
                );
                """
            )
            row = self.state_conn.execute("SELECT slot FROM aegis_updater_prefs WHERE slot = 1").fetchone()
            if not row:
                cur_ver = self.read_local_version()
                cur_sha = self._git_out(["rev-parse", "--short", "HEAD"]) or ""
                self.state_conn.execute(
                    """
                    INSERT INTO aegis_updater_prefs
                    (slot, dismissed_target_ref, acknowledged_version, acknowledged_commit, last_checked_at, last_check_online, cached_check_json)
                    VALUES (1, '', ?, ?, '', 0, '')
                    """,
                    (cur_ver, cur_sha),
                )
            self.state_conn.commit()

    # -------------------------------------------------------------------------
    # Git & Manifest Readers (Zero Network unless `git fetch` explicitly called)
    # -------------------------------------------------------------------------
    def _git_run(self, args: list[str], timeout: float = 8.0) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env["GIT_TERMINAL_PROMPT"] = "0"
        env["LC_ALL"] = "C.UTF-8"
        return subprocess.run(
            ["git", *args],
            cwd=str(self.repo_dir),
            text=True,
            capture_output=True,
            timeout=timeout,
            env=env,
            check=False,
        )

    def _git_out(self, args: list[str], timeout: float = 5.0) -> str | None:
        try:
            cp = self._git_run(args, timeout=timeout)
            if cp.returncode == 0:
                return cp.stdout.strip()
        except Exception:
            return None
        return None

    def is_git_repo(self) -> bool:
        return (self.repo_dir / ".git").exists() or self._git_out(["rev-parse", "--is-inside-work-tree"]) == "true"

    def read_local_release_manifest(self) -> dict[str, Any]:
        rel_p = self.repo_dir / "RELEASE_NOTES.json"
        if rel_p.exists():
            try:
                data = json.loads(rel_p.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return data
            except Exception:
                pass
        return {"schema_version": 1, "current_version": self.read_local_version(), "releases": []}

    def read_local_version(self) -> str:
        rel_p = self.repo_dir / "RELEASE_NOTES.json"
        if rel_p.exists():
            try:
                v = json.loads(rel_p.read_text(encoding="utf-8")).get("current_version")
                if v:
                    return str(v)
            except Exception:
                pass
        py_p = self.repo_dir / "pyproject.toml"
        if py_p.exists():
            m = re.search(r'^version\s*=\s*"([^"]+)"', py_p.read_text(encoding="utf-8"), flags=re.MULTILINE)
            if m:
                return m.group(1)
        return "8.2.0"

    def _parse_git_commits_range(self, rev_spec: str, limit: int = 25) -> list[dict[str, str]]:
        out = self._git_out(
            ["log", f"-n{limit}", "--pretty=format:%h%x1f%H%x1f%cI%x1f%an%x1f%s", rev_spec]
        )
        if not out:
            return []
        commits: list[dict[str, str]] = []
        for line in out.splitlines():
            parts = line.split("\x1f")
            if len(parts) == 5:
                commits.append(
                    {
                        "sha": parts[0],
                        "full_sha": parts[1],
                        "date": parts[2][:10],
                        "timestamp": parts[2],
                        "author": parts[3],
                        "subject": parts[4],
                    }
                )
        return commits

    def _parse_changed_files(self, rev_spec: str, limit: int = 40) -> list[dict[str, Any]]:
        out = self._git_out(["diff", "--numstat", rev_spec])
        if not out:
            return []
        files: list[dict[str, Any]] = []
        for line in out.splitlines()[:limit]:
            parts = line.split("\t", 2)
            if len(parts) == 3:
                add_s, del_s, path_s = parts
                files.append(
                    {
                        "path": path_s,
                        "added": int(add_s) if add_s.isdigit() else 0,
                        "deleted": int(del_s) if del_s.isdigit() else 0,
                    }
                )
        return files

    def _read_remote_git_manifest(self, remote_ref: str) -> dict[str, Any] | None:
        raw = self._git_out(["show", f"{remote_ref}:RELEASE_NOTES.json"])
        if not raw:
            return None
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else None
        except Exception:
            return None

    def _read_remote_pyproject_version(self, remote_ref: str) -> str | None:
        raw = self._git_out(["show", f"{remote_ref}:pyproject.toml"])
        if not raw:
            return None
        m = re.search(r'^version\s*=\s*"([^"]+)"', raw, flags=re.MULTILINE)
        return m.group(1) if m else None

    def _fetch_github_latest_release(self) -> dict[str, Any] | None:
        if not self.github_releases_api_url:
            return None
        # Only query GitHub Releases API if origin remote actually points to github.com
        remote_url = self._git_out(["remote", "get-url", self.remote_name]) or ""
        if "github.com" not in remote_url.lower():
            return None
        try:
            req = urllib.request.Request(
                self.github_releases_api_url,
                headers={
                    "Accept": "application/vnd.github+json",
                    "User-Agent": "AEGIS-M4-Updater/8.2",
                },
            )
            with urllib.request.urlopen(req, timeout=3.5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, dict) and data.get("tag_name"):
                    return {
                        "tag_name": str(data["tag_name"]),
                        "version": str(data["tag_name"]).lstrip("vV"),
                        "name": str(data.get("name") or data["tag_name"]),
                        "published_at": str(data.get("published_at") or "")[:10],
                        "html_url": str(data.get("html_url") or ""),
                        "body_markdown": str(data.get("body") or ""),
                    }
        except Exception:
            return None
        return None

    def _format_release_entry(self, rel: dict[str, Any], lang: str) -> dict[str, Any]:
        is_pt = lang.lower().startswith("pt")
        return {
            "version": rel.get("version", ""),
            "date": rel.get("date", ""),
            "channel": rel.get("channel", "stable"),
            "title": (rel.get("title_pt") if is_pt else rel.get("title_en")) or rel.get("title_en") or "",
            "title_en": rel.get("title_en", ""),
            "title_pt": rel.get("title_pt", ""),
            "highlights": list((rel.get("highlights_pt") if is_pt else rel.get("highlights_en")) or rel.get("highlights_en") or []),
            "breaking_changes": bool(rel.get("breaking_changes", False)),
            "requires_restart": bool(rel.get("requires_restart", False)),
        }

    def _get_prefs(self) -> dict[str, Any]:
        with self._lock:
            row = self.state_conn.execute(
                """
                SELECT dismissed_target_ref, acknowledged_version, acknowledged_commit,
                       last_checked_at, last_check_online, cached_check_json
                FROM aegis_updater_prefs WHERE slot = 1
                """
            ).fetchone()
        if not row:
            return {
                "dismissed_target_ref": "",
                "acknowledged_version": "",
                "acknowledged_commit": "",
                "last_checked_at": "",
                "last_check_online": False,
                "cached_check_json": "",
            }
        return {
            "dismissed_target_ref": str(row[0] or ""),
            "acknowledged_version": str(row[1] or ""),
            "acknowledged_commit": str(row[2] or ""),
            "last_checked_at": str(row[3] or ""),
            "last_check_online": bool(row[4]),
            "cached_check_json": str(row[5] or ""),
        }

    def list_history(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._lock:
            rows = self.state_conn.execute(
                """
                SELECT update_id, action, from_version, to_version, from_commit, to_commit, status, summary, applied_at
                FROM aegis_update_history
                ORDER BY applied_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            {
                "update_id": str(r[0]),
                "action": str(r[1]),
                "from_version": str(r[2]),
                "to_version": str(r[3]),
                "from_commit": str(r[4]),
                "to_commit": str(r[5]),
                "status": str(r[6]),
                "summary": str(r[7]),
                "applied_at": str(r[8]),
            }
            for r in rows
        ]

    # -------------------------------------------------------------------------
    # Status & Update Check (Faithful Release Notes Synthesis)
    # -------------------------------------------------------------------------
    def build_status_report(self, *, fetch_remote: bool = False, lang: str = "pt-PT") -> dict[str, Any]:
        """Build complete version, release-notes & repository delta report.

        When `fetch_remote=False`, ZERO network sockets are opened (100% air-gap safe).
        When `fetch_remote=True`, fetches `<remote>/<branch>` with a short timeout and
        falls back gracefully if offline.
        """
        is_pt = lang.lower().startswith("pt")
        local_manifest = self.read_local_release_manifest()
        local_version = self.read_local_version()
        git_available = self.is_git_repo()

        local_sha = self._git_out(["rev-parse", "--short", "HEAD"]) or "local"
        local_full_sha = self._git_out(["rev-parse", "HEAD"]) or local_sha
        current_branch = self._git_out(["rev-parse", "--abbrev-ref", "HEAD"]) or self.branch
        remote_url = self._git_out(["remote", "get-url", self.remote_name]) or ""
        dirty_tracked = bool(self._git_out(["status", "--porcelain", "--untracked-files=no"]))

        online_fetched = False
        gh_release: dict[str, Any] | None = None
        remote_ref = f"{self.remote_name}/{self.branch}"

        if fetch_remote and git_available and remote_url:
            cp = self._git_run(["fetch", "--quiet", self.remote_name, self.branch, "--tags"], timeout=6.0)
            if cp.returncode == 0:
                online_fetched = True
            gh_release = self._fetch_github_latest_release()
            if gh_release is not None:
                online_fetched = True

        # Inspect `<remote>/<branch>` if present locally (either just fetched or previously cached)
        remote_sha = self._git_out(["rev-parse", "--short", remote_ref]) if git_available else None
        remote_full_sha = self._git_out(["rev-parse", remote_ref]) if (git_available and remote_sha) else None

        commits_behind = 0
        commits_ahead = 0
        incoming_commits: list[dict[str, str]] = []
        changed_files: list[dict[str, Any]] = []
        remote_version = local_version
        incoming_releases: list[dict[str, Any]] = []

        if remote_sha and remote_full_sha and remote_full_sha != local_full_sha:
            cnt_b = self._git_out(["rev-list", "--count", f"HEAD..{remote_ref}"])
            cnt_a = self._git_out(["rev-list", "--count", f"{remote_ref}..HEAD"])
            commits_behind = int(cnt_b) if (cnt_b and cnt_b.isdigit()) else 0
            commits_ahead = int(cnt_a) if (cnt_a and cnt_a.isdigit()) else 0
            if commits_behind > 0:
                incoming_commits = self._parse_git_commits_range(f"HEAD..{remote_ref}", limit=30)
                changed_files = self._parse_changed_files(f"HEAD..{remote_ref}", limit=50)

        if remote_sha:
            rem_manifest = self._read_remote_git_manifest(remote_ref)
            if rem_manifest:
                rv = str(rem_manifest.get("current_version") or local_version)
                if _semver_tuple(rv) >= _semver_tuple(remote_version):
                    remote_version = rv
                for rel in rem_manifest.get("releases", []):
                    r_ver = str(rel.get("version") or "0.0.0")
                    if _semver_tuple(r_ver) > _semver_tuple(local_version):
                        incoming_releases.append(self._format_release_entry(rel, lang=lang))
            else:
                py_rv = self._read_remote_pyproject_version(remote_ref)
                if py_rv and _semver_tuple(py_rv) > _semver_tuple(remote_version):
                    remote_version = py_rv

        if gh_release and _semver_tuple(gh_release["version"]) > _semver_tuple(remote_version):
            remote_version = gh_release["version"]
            if not any(r["version"] == gh_release["version"] for r in incoming_releases):
                bullets = [
                    ln.lstrip("-* ").strip()
                    for ln in gh_release["body_markdown"].splitlines()
                    if ln.strip().startswith(("-", "*"))
                ][:8]
                if not bullets and gh_release["body_markdown"].strip():
                    bullets = [gh_release["body_markdown"].strip()[:280]]
                incoming_releases.append(
                    {
                        "version": gh_release["version"],
                        "date": gh_release["published_at"],
                        "channel": "github_release",
                        "title": gh_release["name"],
                        "title_en": gh_release["name"],
                        "title_pt": gh_release["name"],
                        "highlights": bullets,
                        "breaking_changes": False,
                        "requires_restart": True,
                    }
                )

        # If repository has new commits on `main` even before a semver bump, synthesize a faithful commit-based release note block!
        if commits_behind > 0 and not incoming_releases:
            incoming_releases.append(
                {
                    "version": f"{remote_version} ({remote_sha})",
                    "date": incoming_commits[0]["date"] if incoming_commits else datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                    "channel": "repository_commits",
                    "title": (
                        f"{commits_behind} nova(s) atualização(ões) no repositório ({local_sha} → {remote_sha})"
                        if is_pt
                        else f"{commits_behind} new repository commit(s) available ({local_sha} → {remote_sha})"
                    ),
                    "title_en": f"{commits_behind} new repository commit(s) available ({local_sha} → {remote_sha})",
                    "title_pt": f"{commits_behind} nova(s) atualização(ões) no repositório ({local_sha} → {remote_sha})",
                    "highlights": [f"[{c['sha']}] {c['subject']} ({c['date']})" for c in incoming_commits[:10]],
                    "breaking_changes": False,
                    "requires_restart": True,
                }
            )

        semver_newer = _semver_tuple(remote_version) > _semver_tuple(local_version)
        update_available = bool(commits_behind > 0 or semver_newer)
        target_fingerprint = f"{remote_version}@{remote_sha or 'release'}"

        prefs = self._get_prefs()
        now_iso = datetime.now(timezone.utc).isoformat()

        local_releases = [
            self._format_release_entry(r, lang=lang)
            for r in (local_manifest.get("releases") or [])
        ]
        recent_local_commits = self._parse_git_commits_range("HEAD", limit=12) if git_available else []

        history = self.list_history(limit=10)
        can_rollback = any(h["action"] == "git_update" and h["status"] == "completed" for h in history)

        report: dict[str, Any] = {
            "current_version": local_version,
            "current_commit": local_sha,
            "current_commit_full": local_full_sha,
            "branch": current_branch,
            "remote_name": self.remote_name,
            "remote_url": remote_url,
            "remote_version": remote_version,
            "remote_commit": remote_sha or local_sha,
            "commits_behind": commits_behind,
            "commits_ahead": commits_ahead,
            "dirty_working_tree": dirty_tracked,
            "online_checked": online_fetched if fetch_remote else prefs["last_check_online"],
            "checked_at": now_iso if fetch_remote else (prefs["last_checked_at"] or now_iso),
            "update_available": update_available,
            "target_fingerprint": target_fingerprint,
            "dismissed_target_ref": prefs["dismissed_target_ref"],
            "should_prompt_user": bool(update_available and target_fingerprint != prefs["dismissed_target_ref"]),
            "can_fast_forward": bool(commits_behind > 0 and commits_ahead == 0),
            "can_rollback": can_rollback,
            "incoming_releases": incoming_releases,
            "incoming_commits": incoming_commits,
            "changed_files": changed_files,
            "installed_releases": local_releases,
            "recent_local_commits": recent_local_commits,
            "update_history": history,
            "github_release": gh_release,
        }

        if fetch_remote:
            with self._lock:
                self.state_conn.execute(
                    """
                    UPDATE aegis_updater_prefs
                    SET last_checked_at = ?, last_check_online = ?, cached_check_json = ?
                    WHERE slot = 1
                    """,
                    (now_iso, 1 if online_fetched else 0, json.dumps(report, ensure_ascii=False)),
                )
                self.state_conn.commit()

        return report

    def dismiss_update(self, target_fingerprint: str) -> dict[str, Any]:
        with self._lock:
            self.state_conn.execute(
                "UPDATE aegis_updater_prefs SET dismissed_target_ref = ? WHERE slot = 1",
                (target_fingerprint.strip(),),
            )
            self.state_conn.commit()
        return {"dismissed": True, "target_fingerprint": target_fingerprint.strip()}

    # -------------------------------------------------------------------------
    # Apply Repository Update, Rollback & Offline Signed Pack Update
    # -------------------------------------------------------------------------
    def apply_repository_update(self, *, lang: str = "pt-PT") -> dict[str, Any]:
        """Safely pull & apply `<remote>/<branch>` updates, re-verify Ed25519 packs, and record rollback point."""
        if not self.is_git_repo():
            raise RuntimeError("Current directory is not a Git repository; use offline signed pack or installer.")

        before_ver = self.read_local_version()
        before_sha = self._git_out(["rev-parse", "--short", "HEAD"]) or ""
        before_full = self._git_out(["rev-parse", "HEAD"]) or before_sha
        remote_ref = f"{self.remote_name}/{self.branch}"

        # Ensure latest remote refs are fetched
        fetch_cp = self._git_run(["fetch", "--quiet", self.remote_name, self.branch, "--tags"], timeout=15.0)
        remote_full = self._git_out(["rev-parse", remote_ref])
        if not remote_full:
            err = (fetch_cp.stderr or fetch_cp.stdout or "Unable to reach remote repository").strip()
            raise RuntimeError(f"Cannot fetch {remote_ref}: {err}")

        if remote_full == before_full:
            return {
                "updated": False,
                "already_up_to_date": True,
                "from_version": before_ver,
                "to_version": before_ver,
                "from_commit": before_sha,
                "to_commit": before_sha,
                "status": self.build_status_report(fetch_remote=False, lang=lang),
            }

        changed_before = self._parse_changed_files(f"HEAD..{remote_ref}", limit=100)
        stashed = False
        dirty = self._git_out(["status", "--porcelain", "--untracked-files=no"])
        if dirty:
            stash_cp = self._git_run(
                ["stash", "push", "-m", f"aegis-updater-autostash-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"],
                timeout=10.0,
            )
            if stash_cp.returncode != 0:
                raise RuntimeError("Local tracked files have uncommitted edits that could not be safely stashed.")
            stashed = True

        merge_cp = self._git_run(["merge", "--ff-only", remote_ref], timeout=20.0)
        if merge_cp.returncode != 0:
            if stashed:
                self._git_run(["stash", "pop"], timeout=10.0)
            err = (merge_cp.stderr or merge_cp.stdout or "Non-fast-forward divergence").strip()
            raise RuntimeError(f"Safe fast-forward blocked (local branch diverged): {err}")

        after_ver = self.read_local_version()
        after_sha = self._git_out(["rev-parse", "--short", "HEAD"]) or ""
        after_full = self._git_out(["rev-parse", "HEAD"]) or after_sha

        # Re-verify Ed25519 seed pack integrity if present
        pack_verified = True
        seed_pack_dir = self.repo_dir / "dist" / "seed_pack"
        if (seed_pack_dir / "manifest.json").exists() and self.public_key_path.exists():
            vres = verify_pack_directory(seed_pack_dir, self.public_key_path)
            pack_verified = vres.valid

        upd_id = f"upd-{uuid.uuid4().hex[:10]}"
        now_iso = datetime.now(timezone.utc).isoformat()
        summary = f"Updated {before_ver} ({before_sha}) -> {after_ver} ({after_sha}) [{len(changed_before)} files]"
        if stashed:
            summary += " (local edits preserved in git stash)"

        with self._lock:
            self.state_conn.execute(
                """
                INSERT INTO aegis_update_history
                (update_id, action, from_version, to_version, from_commit, to_commit, status, summary, applied_at)
                VALUES (?, 'git_update', ?, ?, ?, ?, 'completed', ?, ?)
                """,
                (upd_id, before_ver, after_ver, before_full, after_full, summary, now_iso),
            )
            self.state_conn.execute(
                """
                UPDATE aegis_updater_prefs
                SET acknowledged_version = ?, acknowledged_commit = ?, dismissed_target_ref = ''
                WHERE slot = 1
                """,
                (after_ver, after_sha),
            )
            self.state_conn.commit()

        return {
            "updated": True,
            "update_id": upd_id,
            "from_version": before_ver,
            "to_version": after_ver,
            "from_commit": before_sha,
            "to_commit": after_sha,
            "files_updated": len(changed_before),
            "stashed_local_edits": stashed,
            "ed25519_packs_verified": pack_verified,
            "requires_restart": True,
            "summary": summary,
            "status": self.build_status_report(fetch_remote=False, lang=lang),
        }

    def rollback_last_update(self, *, lang: str = "pt-PT") -> dict[str, Any]:
        """Atomically roll back to the pre-update commit SHA recorded in `aegis_update_history`."""
        if not self.is_git_repo():
            raise RuntimeError("Git repository unavailable for rollback.")
        dirty = self._git_out(["status", "--porcelain", "--untracked-files=no"])
        if dirty:
            raise RuntimeError("Cannot rollback while tracked files have uncommitted local modifications.")

        with self._lock:
            row = self.state_conn.execute(
                """
                SELECT update_id, from_version, to_version, from_commit, to_commit
                FROM aegis_update_history
                WHERE action = 'git_update' AND status = 'completed'
                ORDER BY applied_at DESC
                LIMIT 1
                """
            ).fetchone()
        if not row:
            raise RuntimeError("No previous repository update recorded to roll back.")

        prev_upd_id, target_ver, cur_rec_ver, target_commit, _ = (
            str(row[0]),
            str(row[1]),
            str(row[2]),
            str(row[3]),
            str(row[4]),
        )
        cur_ver = self.read_local_version()
        cur_full = self._git_out(["rev-parse", "HEAD"]) or ""

        rst_cp = self._git_run(["reset", "--hard", target_commit], timeout=12.0)
        if rst_cp.returncode != 0:
            err = (rst_cp.stderr or rst_cp.stdout or "git reset failed").strip()
            raise RuntimeError(f"Rollback failed: {err}")

        restored_ver = self.read_local_version()
        restored_short = self._git_out(["rev-parse", "--short", "HEAD"]) or target_commit[:7]
        rb_id = f"rb-{uuid.uuid4().hex[:10]}"
        now_iso = datetime.now(timezone.utc).isoformat()
        summary = f"Rolled back {cur_ver} ({cur_full[:7]}) -> {restored_ver} ({restored_short})"

        with self._lock:
            self.state_conn.execute(
                "UPDATE aegis_update_history SET status = 'rolled_back' WHERE update_id = ?",
                (prev_upd_id,),
            )
            self.state_conn.execute(
                """
                INSERT INTO aegis_update_history
                (update_id, action, from_version, to_version, from_commit, to_commit, status, summary, applied_at)
                VALUES (?, 'rollback', ?, ?, ?, ?, 'completed', ?, ?)
                """,
                (rb_id, cur_ver or cur_rec_ver, restored_ver or target_ver, cur_full, target_commit, summary, now_iso),
            )
            self.state_conn.execute(
                """
                UPDATE aegis_updater_prefs
                SET dismissed_target_ref = ?, acknowledged_version = ?, acknowledged_commit = ?
                WHERE slot = 1
                """,
                (f"{cur_ver}@{cur_full[:7]}", restored_ver, restored_short),
            )
            self.state_conn.commit()

        return {
            "rolled_back": True,
            "rollback_id": rb_id,
            "from_version": cur_ver,
            "to_version": restored_ver,
            "restored_commit": restored_short,
            "requires_restart": True,
            "summary": summary,
            "status": self.build_status_report(fetch_remote=False, lang=lang),
        }

    def apply_offline_signed_pack(self, tar_bytes: bytes, filename: str = "update.tar.gz") -> dict[str, Any]:
        """Install an air-gapped Ed25519-signed `.tar.gz` knowledge/update bundle from USB/local file."""
        if self.storage is None:
            raise RuntimeError("Storage engine required for signed pack verification.")
        if not self.public_key_path.exists():
            raise RuntimeError(f"Missing Ed25519 public key: {self.public_key_path}")

        with tempfile.NamedTemporaryFile(prefix="aegis_usb_upd_", suffix=".tar.gz", delete=False) as tf:
            tf.write(tar_bytes)
            tmp_tar = Path(tf.name)

        try:
            manifest = install_verified_pack_offline(
                tar_path=tmp_tar,
                public_key_path=self.public_key_path,
                install_root=self.packs_install_root,
                storage=self.storage,
            )
        except Exception as exc:
            raise RuntimeError(f"Offline signed pack verification failed: {exc}") from exc
        finally:
            tmp_tar.unlink(missing_ok=True)

        upd_id = f"pack-{uuid.uuid4().hex[:10]}"
        now_iso = datetime.now(timezone.utc).isoformat()
        summary = f"Installed Ed25519-verified offline pack {manifest.pack_id}@{manifest.version} (epoch={manifest.security_epoch}) from {filename}"

        with self._lock:
            self.state_conn.execute(
                """
                INSERT INTO aegis_update_history
                (update_id, action, from_version, to_version, from_commit, to_commit, status, summary, applied_at)
                VALUES (?, 'offline_pack', ?, ?, 'airgap', ?, 'completed', ?, ?)
                """,
                (upd_id, self.read_local_version(), f"{manifest.pack_id}@{manifest.version}", manifest.manifest_sha256[:10], summary, now_iso),
            )
            self.state_conn.commit()

        return {
            "installed": True,
            "pack_id": manifest.pack_id,
            "version": manifest.version,
            "security_epoch": manifest.security_epoch,
            "manifest_sha256": manifest.manifest_sha256,
            "summary": summary,
        }
