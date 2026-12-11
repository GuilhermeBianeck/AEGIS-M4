"""Section 5.4 — Layout-Aware Multimodal PDF, Column, Table, Footnote & Diagram Extractor."""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pdfplumber
import pymupdf

_WARNING_RE = re.compile(
    r"\b(WARNING|CAUTION|DANGER|IMPORTANT|NOTE|BOTULISM|DO\s+NOT|NEVER|AVISO|PERIGO|CUIDADO)\b",
    re.I,
)
_FOOTNOTE_RE = re.compile(r"^(\*{1,3}|†|‡|\d+\)|Note:|Footnote:)\s+.+", re.I)
_CTRL_SPACE_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\xa0]+")
_PUA_BULLET_RE = re.compile(r"[\uf000-\uf8ff]+")
_INWORD_REPL_RE = re.compile(r"(?<=[A-Za-z0-9–—,\-])\ufffd+(?=[A-Za-z0-9°])")
_NUMERIC_OR_UNIT_HEADER_RE = re.compile(
    r"^[\d.,%+\-–—/\s]+(?:ft|feet|in|inch|mm|cm|m|km|min|minutes|hr|hrs|sec|lb|lbs|psi|bar|kpa|g|kg|ml|l|v|a|w|kw|°[cf])?$",
    re.I,
)


def _clean_extracted_text(text: str) -> str:
    """Normalize InDesign custom control-space glyphs (\\x18 / \\ufffd) and Private-Use bullets."""
    if not text:
        return ""
    cleaned = _CTRL_SPACE_RE.sub(" ", text)
    cleaned = _PUA_BULLET_RE.sub("• ", cleaned)
    cleaned = _INWORD_REPL_RE.sub(" ", cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return cleaned.strip()


@dataclass
class ExtractedBlock:
    page_num: int
    column_index: int
    bbox: tuple[float, float, float, float]
    text: str
    is_warning: bool = False
    is_footnote: bool = False


@dataclass
class ExtractedTable:
    page_num: int
    table_index: int
    bbox: tuple[float, float, float, float] | None
    headers: list[str]
    rows: list[list[str]]
    has_missing_headers: bool
    raw_footnotes: list[str] = field(default_factory=list)


@dataclass
class ExtractedDiagram:
    page_num: int
    figure_id: str
    width: int
    height: int
    bbox: tuple[float, float, float, float] | None
    nearby_caption: str


@dataclass
class ExtractedPage:
    page_num: int
    width: float
    height: float
    is_multi_column: bool
    reading_order_text: str
    blocks: list[ExtractedBlock]
    tables: list[ExtractedTable]
    diagrams: list[ExtractedDiagram]
    footnotes: list[str]
    warnings: list[str]
    ocr_used: bool
    ocr_confidence: float


@dataclass
class ExtractedPDFDocument:
    source_path: Path
    page_count: int
    pages: list[ExtractedPage]


def _estimate_text_ocr_confidence(text: str, ocr_used: bool) -> float:
    """Heuristic confidence for born-digital vs OCR text quality."""
    if not text.strip():
        return 0.0
    total = len(text)
    garbage = sum(1 for ch in text if ch in ("\ufffd", "") or ord(ch) < 9)
    alpha_num = sum(1 for ch in text if ch.isalnum() or ch.isspace())
    ratio = alpha_num / max(total, 1)
    base = 0.98 if not ocr_used else 0.85
    penalty = (garbage / max(total, 1)) * 2.5 + max(0.0, 0.70 - ratio)
    return round(max(0.0, min(1.0, base - penalty)), 3)


def _sort_multicolumn_blocks(
    raw_blocks: list[tuple[float, float, float, float, str]], page_width: float
) -> tuple[bool, list[tuple[int, tuple[float, float, float, float], str]]]:
    """Preserve two-column reading order when a PDF page splits left/right columns."""
    mid = page_width * 0.5
    left_narrow = [b for b in raw_blocks if b[2] <= mid + 15.0 and (b[2] - b[0]) < page_width * 0.58]
    right_narrow = [b for b in raw_blocks if b[0] >= mid - 15.0 and (b[2] - b[0]) < page_width * 0.58]
    is_multi = len(left_narrow) >= 2 and len(right_narrow) >= 2

    if not is_multi:
        ordered = sorted(raw_blocks, key=lambda b: (round(b[1], 1), round(b[0], 1)))
        return False, [(0, (b[0], b[1], b[2], b[3]), b[4]) for b in ordered]

    # Full-width banners first (top y), then left column top-to-bottom, then right column top-to-bottom
    top_banners: list[tuple[int, tuple[float, float, float, float], str]] = []
    col0: list[tuple[int, tuple[float, float, float, float], str]] = []
    col1: list[tuple[int, tuple[float, float, float, float], str]] = []
    bottom_banners: list[tuple[int, tuple[float, float, float, float], str]] = []

    min_col_y = min(b[1] for b in left_narrow + right_narrow)
    max_col_y = max(b[3] for b in left_narrow + right_narrow)

    for b in raw_blocks:
        bbox = (b[0], b[1], b[2], b[3])
        width = b[2] - b[0]
        if width >= page_width * 0.58:
            if b[1] <= min_col_y + 10.0:
                top_banners.append((0, bbox, b[4]))
            elif b[1] >= max_col_y - 10.0:
                bottom_banners.append((0, bbox, b[4]))
            else:
                col0.append((0, bbox, b[4]))
        elif (b[0] + b[2]) / 2.0 < mid:
            col0.append((0, bbox, b[4]))
        else:
            col1.append((1, bbox, b[4]))

    top_banners.sort(key=lambda x: x[1][1])
    col0.sort(key=lambda x: (round(x[1][1], 1), round(x[1][0], 1)))
    col1.sort(key=lambda x: (round(x[1][1], 1), round(x[1][0], 1)))
    bottom_banners.sort(key=lambda x: x[1][1])
    return True, top_banners + col0 + col1 + bottom_banners


def _run_tesseract_ocr(pdf_path: Path, page_index_0: int, tmp_dir: Path) -> tuple[str, float]:
    """Fallback local OCR using installed Poppler (`pdftoppm`) + Tesseract (`tesseract`)."""
    if not shutil.which("pdftoppm") or not shutil.which("tesseract"):
        return "", 0.0
    tmp_dir.mkdir(parents=True, exist_ok=True)
    prefix = tmp_dir / f"ocr_p{page_index_0 + 1}"
    subprocess.run(
        [
            "pdftoppm",
            "-png",
            "-r",
            "200",
            "-f",
            str(page_index_0 + 1),
            "-l",
            str(page_index_0 + 1),
            str(pdf_path),
            str(prefix),
        ],
        check=False,
        capture_output=True,
    )
    pngs = sorted(tmp_dir.glob(f"ocr_p{page_index_0 + 1}*.png"))
    if not pngs:
        return "", 0.0
    proc = subprocess.run(
        ["tesseract", str(pngs[0]), "stdout", "--psm", "6"],
        check=False,
        capture_output=True,
        text=True,
    )
    for png in pngs:
        png.unlink(missing_ok=True)
    text = proc.stdout.strip()
    return text, _estimate_text_ocr_confidence(text, ocr_used=True)


def extract_pdf_layout(
    pdf_path: Path,
    max_pages: int | None = None,
    enable_ocr_fallback: bool = True,
    start_page: int = 1,
    sample_stride: int = 1,
) -> ExtractedPDFDocument:
    """Layout-aware PDF extraction preserving reading order, tables, footnotes, bboxes & diagrams."""
    pages_out: list[ExtractedPage] = []
    plumber_doc = None
    try:
        with pymupdf.open(str(pdf_path)) as doc:
            total_pages = len(doc)
            start_idx = max(0, start_page - 1)
            stride = max(1, sample_stride)
            indices = list(range(start_idx, total_pages, stride))
            if max_pages is not None:
                indices = indices[:max_pages]

            for idx in indices:
                page = doc[idx]
                page_num = idx + 1
                rect = page.rect
                p_width, p_height = float(rect.width), float(rect.height)

                raw_blocks: list[tuple[float, float, float, float, str]] = []
                for blk in page.get_text("blocks"):
                    if blk[6] == 0:  # text block
                        txt = _clean_extracted_text(str(blk[4]))
                        if txt:
                            raw_blocks.append((float(blk[0]), float(blk[1]), float(blk[2]), float(blk[3]), txt))

                ocr_used = False
                is_multi, sorted_blocks = _sort_multicolumn_blocks(raw_blocks, p_width)

                blocks: list[ExtractedBlock] = []
                footnotes: list[str] = []
                warnings: list[str] = []

                for col_idx, bbox, txt in sorted_blocks:
                    is_fn = bbox[1] >= p_height * 0.80 or bool(_FOOTNOTE_RE.match(txt))
                    is_warn = bool(_WARNING_RE.search(txt))
                    blocks.append(
                        ExtractedBlock(
                            page_num=page_num,
                            column_index=col_idx,
                            bbox=bbox,
                            text=txt,
                            is_warning=is_warn,
                            is_footnote=is_fn,
                        )
                    )
                    if is_fn:
                        footnotes.append(txt)
                    if is_warn:
                        warnings.append(txt)

                images = page.get_images(full=True)
                reading_text = "\n\n".join(b.text for b in blocks)
                if len(reading_text.strip()) < 25 and enable_ocr_fallback and len(images) >= 1:
                    ocr_txt, ocr_conf = _run_tesseract_ocr(pdf_path, idx, pdf_path.parent / ".ocr_tmp")
                    ocr_txt = _clean_extracted_text(ocr_txt)
                    if ocr_txt:
                        ocr_used = True
                        reading_text = ocr_txt
                        confidence = ocr_conf
                    else:
                        confidence = 0.0
                else:
                    confidence = _estimate_text_ocr_confidence(reading_text, ocr_used=False)

                # Table extraction via pdfplumber ONLY on pages containing vector rulings/boxes (>=2 drawings)
                tables_out: list[ExtractedTable] = []
                if len(page.get_drawings()) >= 2:
                    if plumber_doc is None:
                        plumber_doc = pdfplumber.open(str(pdf_path))
                    p_page = plumber_doc.pages[idx]
                    found_tables = p_page.find_tables()
                else:
                    found_tables = []

                for t_idx, tbl in enumerate(found_tables):
                    raw_rows = tbl.extract() or []
                    cleaned_rows = [
                        [
                            _clean_extracted_text(str(cell).replace("\n", " ")) if cell is not None else ""
                            for cell in row
                        ]
                        for row in raw_rows
                        if any(cell is not None and str(cell).strip() for cell in row)
                    ]
                    if not cleaned_rows:
                        continue
                    headers = cleaned_rows[0]
                    body_rows = cleaned_rows[1:]
                    # Detect missing, single-column callout, empty-cell, or numeric/unit-only headers
                    non_empty_headers = [h for h in headers if h]
                    numeric_headers = [
                        h for h in non_empty_headers if _NUMERIC_OR_UNIT_HEADER_RE.fullmatch(h)
                    ]
                    has_empty_cell_header = any(h == "" for h in headers)
                    has_missing_headers = (
                        len(headers) < 2
                        or len(non_empty_headers) == 0
                        or has_empty_cell_header
                        or (len(non_empty_headers) > 0 and len(numeric_headers) == len(non_empty_headers))
                    )
                    tables_out.append(
                        ExtractedTable(
                            page_num=page_num,
                            table_index=t_idx + 1,
                            bbox=tuple(float(v) for v in tbl.bbox) if tbl.bbox else None,
                            headers=headers,
                            rows=body_rows,
                            has_missing_headers=has_missing_headers,
                            raw_footnotes=list(footnotes),
                        )
                    )

                # Diagram / figure metadata extraction
                diagrams_out: list[ExtractedDiagram] = []
                for img_i, img_info in enumerate(images, 1):
                    xref = img_info[0]
                    w_px, h_px = int(img_info[2]), int(img_info[3])
                    if w_px < 40 or h_px < 40:
                        continue  # ignore tiny spacer/icon sprites
                    img_rects = page.get_image_rects(xref)
                    bbox_t = (
                        (float(img_rects[0].x0), float(img_rects[0].y0), float(img_rects[0].x1), float(img_rects[0].y1))
                        if img_rects
                        else None
                    )
                    caption = ""
                    if bbox_t:
                        nearby = [
                            b.text
                            for b in blocks
                            if abs(b.bbox[1] - bbox_t[3]) <= 45.0 or abs(bbox_t[1] - b.bbox[3]) <= 35.0
                        ]
                        caption = " ".join(nearby)[:240]
                    diagrams_out.append(
                        ExtractedDiagram(
                            page_num=page_num,
                            figure_id=f"P{page_num}-FIG{img_i}",
                            width=w_px,
                            height=h_px,
                            bbox=bbox_t,
                            nearby_caption=caption,
                        )
                    )

                pages_out.append(
                    ExtractedPage(
                        page_num=page_num,
                        width=p_width,
                        height=p_height,
                        is_multi_column=is_multi,
                        reading_order_text=reading_text,
                        blocks=blocks,
                        tables=tables_out,
                        diagrams=diagrams_out,
                        footnotes=footnotes,
                        warnings=warnings,
                        ocr_used=ocr_used,
                        ocr_confidence=confidence,
                    )
                )
    finally:
        if plumber_doc is not None:
            plumber_doc.close()

    return ExtractedPDFDocument(source_path=pdf_path, page_count=len(pages_out), pages=pages_out)
