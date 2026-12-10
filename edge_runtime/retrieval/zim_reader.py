"""Section 5.7 — Native Offline Kiwix ZIM Multi-Tier Encyclopedic Reader (libzim).

Provides instant full-text search across unlimited offline Kiwix `.zim` libraries
(Wikipedia PT/EN, WikiMed, WikEM, MedlinePlus, NHS Medicines, Appropedia, Energypedia,
WikiCiv, iFixit, Stack Exchange) while strictly enforcing Authority Tier separation:
Tier 4-7 encyclopedic ZIM hits can NEVER override Tier 1-2 verified safety interlocks.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup

try:
    from libzim.reader import Archive as ZimArchive
    from libzim.search import Query as ZimQuery
    from libzim.search import Searcher as ZimSearcher

    LIBZIM_AVAILABLE = True
except Exception:  # pragma: no cover - optional runtime dependency fallback
    ZimArchive = None
    ZimQuery = None
    ZimSearcher = None
    LIBZIM_AVAILABLE = False

_WHITESPACE_RE = re.compile(r"\s+")


@dataclass(frozen=True)
class ZimArticleHit:
    archive_name: str
    path: str
    title: str
    snippet: str
    full_text: str
    license_notice: str
    authority_tier_label: str = "TIER_4_7_KIWIX_ENCYCLOPEDIC_REFERENCE"


def _clean_html_to_text(raw_bytes: bytes) -> str:
    html = raw_bytes.decode("utf-8", errors="ignore")
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    text = soup.get_text(" ", strip=True)
    return _WHITESPACE_RE.sub(" ", text).strip()


class KiwixZimLibrary:
    """Air-gapped multi-archive `.zim` searcher with strict license and safety-tier tagging."""

    def __init__(self, zim_dir: Path | None = None) -> None:
        self.zim_dir = zim_dir
        self._archives: list[tuple[str, Any, str]] = []
        if zim_dir and zim_dir.exists() and LIBZIM_AVAILABLE:
            self.reload()

    def reload(self) -> int:
        self._archives.clear()
        if not self.zim_dir or not self.zim_dir.exists() or not LIBZIM_AVAILABLE:
            return 0
        for zim_file in sorted(self.zim_dir.glob("*.zim")):
            try:
                arc = ZimArchive(str(zim_file))
                lic = "Creative Commons / Open Kiwix Archive (verify per-source license)"
                for meta_key in ("M/License", "M/Rights", "M/Publisher"):
                    try:
                        if arc.has_entry_by_path(meta_key):
                            val = bytes(arc.get_entry_by_path(meta_key).get_item().content).decode("utf-8", errors="ignore").strip()
                            if val:
                                lic = val[:160]
                                break
                    except Exception:
                        pass
                self._archives.append((zim_file.name, arc, lic))
            except Exception:
                continue
        return len(self._archives)

    def list_archives(self) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for name, arc, lic in self._archives:
            try:
                count = int(arc.article_count)
            except Exception:
                count = 0
            out.append({"filename": name, "article_count": count, "license": lic})
        return out

    def search(self, query_text: str, limit: int = 5) -> list[ZimArticleHit]:
        """Full-text Xapian search across all mounted local `.zim` archives."""
        if not LIBZIM_AVAILABLE or not self._archives or not query_text.strip():
            return []

        results: list[ZimArticleHit] = []
        per_arc = max(2, limit)
        for name, arc, lic in self._archives:
            try:
                searcher = ZimSearcher(arc)
                search = searcher.search(ZimQuery().set_query(query_text))
                paths = list(search.getResults(0, per_arc))
            except Exception:
                continue

            for path in paths:
                try:
                    entry = arc.get_entry_by_path(path)
                    if entry.is_redirect:
                        entry = entry.get_redirect_entry()
                    item = entry.get_item()
                    raw = bytes(item.content)
                    text = _clean_html_to_text(raw) if "html" in item.mimetype.lower() else raw.decode("utf-8", errors="ignore")
                    if len(text) < 40:
                        continue
                    results.append(
                        ZimArticleHit(
                            archive_name=name,
                            path=entry.path,
                            title=entry.title or entry.path,
                            snippet=text[:500],
                            full_text=text[:6000],
                            license_notice=lic,
                        )
                    )
                except Exception:
                    continue
                if len(results) >= limit:
                    return results
        return results

    def read_article(self, archive_name: str, path: str) -> ZimArticleHit | None:
        for name, arc, lic in self._archives:
            if name != archive_name:
                continue
            try:
                entry = arc.get_entry_by_path(path)
                if entry.is_redirect:
                    entry = entry.get_redirect_entry()
                item = entry.get_item()
                raw = bytes(item.content)
                text = _clean_html_to_text(raw) if "html" in item.mimetype.lower() else raw.decode("utf-8", errors="ignore")
                return ZimArticleHit(
                    archive_name=name,
                    path=entry.path,
                    title=entry.title or entry.path,
                    snippet=text[:500],
                    full_text=text[:12000],
                    license_notice=lic,
                )
            except Exception:
                return None
        return None
