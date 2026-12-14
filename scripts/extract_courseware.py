# -*- coding: utf-8 -*-
"""
Zero-Token Local Courseware Extractor (PDF / PPTX)
Part of `feynman-review-site` Agent Skill.

Capabilities:
1. Extract slide/page text, tables, instructor red highlights (🔴), bold phrases,
   and frequent foreign/English technical terms locally with zero LLM token cost.
2. Automatically detect garbled-font pages and image-only/scanned pages, exporting
   high-resolution PNGs into `check_images/` for targeted vision-model inspection.
3. Output per-file Markdown, a merged `<module>_raw_extract.md`, and a QA report.

Usage:
  python scripts/extract_courseware.py "./slides_dir" --name "Module01"
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

try:
    import pymupdf as fitz
except ImportError:
    try:
        import fitz  # legacy PyMuPDF import
    except ImportError:
        fitz = None

try:
    from pptx import Presentation
except ImportError:
    Presentation = None


EN_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "can", "may", "will", "should", "could",
    "into", "over", "under", "more", "most", "less", "than", "then", "when",
    "what", "which", "who", "how", "why", "all", "any", "each", "other", "some",
    "such", "only", "also", "very", "just", "about", "after", "before", "between",
    "during", "through", "above", "below", "http", "https", "www", "com", "org",
    "edu", "pdf", "ppt", "pptx", "slide", "page", "figure", "table", "chapter",
    "section", "title", "content", "university", "college", "school", "department",
    "microsoft", "powerpoint", "arial", "calibri", "times", "summary", "review",
}

WINGDINGS_BULLETS = {
    "\uf06e": "• ", "\uf0d8": "- ", "\uf0b7": "• ", "\uf0a7": "• ",
    "\uf0fc": "✓ ", "\uf076": "• ", "\uf0a8": "□ ", "\uf06c": "• ",
    "\uf071": "▪ ", "\uf0d2": "→ ", "\uf0e0": "→ ", "\uf02d": "- ",
}


def is_red_rgb(r: int, g: int, b: int) -> bool:
    return r > 150 and g < 95 and b < 95


def int_color_to_rgb(color_int: int):
    r = (color_int >> 16) & 0xFF
    g = (color_int >> 8) & 0xFF
    b = color_int & 0xFF
    return r, g, b


def extract_english_terms(text: str):
    """Capture 3+ char English words or 2-word technical phrases for bilingual review."""
    tokens = re.findall(r"\b[A-Za-z][A-Za-z0-9\-]{2,}(?:\s+[A-Za-z][A-Za-z0-9\-]{2,})?\b", text)
    cleaned = []
    for tok in tokens:
        low = tok.lower()
        parts = low.split()
        if all(p in EN_STOPWORDS for p in parts):
            continue
        if len(low) < 4 and not tok.isupper():
            continue
        cleaned.append(tok.strip())
    return cleaned


def clean_bullet_chars(text: str) -> str:
    for k, v in WINGDINGS_BULLETS.items():
        if k in text:
            text = text.replace(k, v)
    return text


def detect_garbled_ratio(text: str) -> float:
    if not text:
        return 0.0
    bad = 0
    total = 0
    for ch in text:
        if ch.isspace() or ch in WINGDINGS_BULLETS:
            continue
        code = ord(ch)
        if 0xF000 <= code <= 0xF0FF:
            continue
        total += 1
        if ch == "\ufffd" or (0xE000 <= code <= 0xF8FF) or (0x0000 <= code < 0x0020):
            bad += 1
        elif 0x00C0 <= code <= 0x024F:
            bad += 1
        elif (0x3400 <= code <= 0x4DBF) or (0xA000 <= code <= 0xA4CF):
            bad += 1
    return (bad / total) if total else 0.0


def extract_pdf(pdf_path: Path, img_dir: Path):
    if fitz is None:
        raise RuntimeError("PyMuPDF is not installed. Run: pip install pymupdf")

    doc = fitz.open(str(pdf_path))
    pages_out = []
    red_all = []
    en_all = []
    flagged_pages = []
    image_only_count = 0

    stem = pdf_path.stem
    for idx, page in enumerate(doc, start=1):
        pdict = page.get_text("dict")
        lines_md = []
        page_reds = []
        plain_chars = []

        for block in pdict.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                parts = []
                for span in line.get("spans", []):
                    t = clean_bullet_chars(span.get("text", ""))
                    if not t:
                        continue
                    plain_chars.append(t)
                    r, g, b = int_color_to_rgb(span.get("color", 0))
                    flags = span.get("flags", 0)
                    font_name = (span.get("font") or "").lower()
                    is_bold = bool(flags & 16) or ("bold" in font_name) or ("heavy" in font_name)
                    clean_t = t.strip()
                    is_pure_bullet = clean_t in ("•", "-", "✓", "□", "▪", "→")
                    if clean_t and not is_pure_bullet and is_red_rgb(r, g, b):
                        page_reds.append(clean_t)
                        parts.append(f"🔴{t}🔴")
                    elif clean_t and not is_pure_bullet and is_bold and len(clean_t) <= 45:
                        parts.append(f"**{t}**")
                    else:
                        parts.append(t)
                line_str = "".join(parts).strip()
                if line_str:
                    line_str = line_str.replace("🔴🔴", "")
                    lines_md.append(line_str)

        plain_text = "".join(plain_chars).strip()
        non_ws_len = len(re.sub(r"\s+", "", plain_text))
        garbled_ratio = detect_garbled_ratio(plain_text)
        has_images = len(page.get_images(full=False)) > 0

        reason = None
        if garbled_ratio >= 0.04:
            reason = f"Suspected font garbling / 疑似字体乱码 ({garbled_ratio:.1%})"
        elif has_images and non_ws_len < 20:
            reason = f"Suspected image-only or scanned slide / 疑似纯图片页 ({non_ws_len} chars)"
            image_only_count += 1

        img_rel = None
        if reason:
            img_dir.mkdir(parents=True, exist_ok=True)
            safe_stem = re.sub(r'[\\/:*?"<>|\s]+', "_", stem)
            img_name = f"{safe_stem}_P{idx:03d}.png"
            img_path = img_dir / img_name
            pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0))
            pix.save(str(img_path))
            img_rel = f"check_images/{img_name}"
            flagged_pages.append((idx, reason, img_rel))

        red_all.extend(page_reds)
        en_all.extend(extract_english_terms(plain_text))
        pages_out.append({
            "page": idx,
            "lines": lines_md,
            "reds": page_reds,
            "flag_reason": reason,
            "img_rel": img_rel,
        })

    doc.close()
    return {
        "file": pdf_path.name,
        "type": "PDF",
        "total_pages": len(pages_out),
        "pages": pages_out,
        "red_count": len(red_all),
        "en_terms": en_all,
        "flagged_pages": flagged_pages,
        "image_only_count": image_only_count,
    }


def extract_pptx(pptx_path: Path):
    if Presentation is None:
        raise RuntimeError("python-pptx is not installed. Run: pip install python-pptx")

    prs = Presentation(str(pptx_path))
    pages_out = []
    red_all = []
    en_all = []
    flagged_pages = []
    image_only_count = 0

    for idx, slide in enumerate(prs.slides, start=1):
        lines_md = []
        page_reds = []
        plain_chars = []
        pic_count = 0

        for shape in slide.shapes:
            if shape.shape_type == 13:  # PICTURE
                pic_count += 1
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    parts = []
                    for run in para.runs:
                        t = run.text or ""
                        if not t:
                            continue
                        plain_chars.append(t)
                        is_red = False
                        try:
                            rgb = run.font.color.rgb
                            if rgb is not None and is_red_rgb(rgb[0], rgb[1], rgb[2]):
                                is_red = True
                        except Exception:
                            pass
                        is_bold = bool(run.font.bold)
                        clean_t = t.strip()
                        if clean_t and is_red:
                            page_reds.append(clean_t)
                            parts.append(f"🔴{t}🔴")
                        elif clean_t and is_bold and len(clean_t) <= 45:
                            parts.append(f"**{t}**")
                        else:
                            parts.append(t)
                    line_str = "".join(parts).strip().replace("🔴🔴", "")
                    if line_str:
                        lines_md.append(line_str)

            if shape.has_table:
                tbl = shape.table
                rows_md = []
                for r_i, row in enumerate(tbl.rows):
                    cells = []
                    for cell in row.cells:
                        ctext = re.sub(r"\s+", " ", cell.text or "").strip()
                        plain_chars.append(ctext)
                        cells.append(ctext.replace("|", "\\|"))
                    rows_md.append("| " + " | ".join(cells) + " |")
                    if r_i == 0:
                        rows_md.append("| " + " | ".join(["---"] * len(cells)) + " |")
                lines_md.extend(rows_md)

        plain_text = "".join(plain_chars).strip()
        non_ws_len = len(re.sub(r"\s+", "", plain_text))
        reason = None
        if pic_count > 0 and non_ws_len < 20:
            reason = f"Image-heavy slide ({pic_count} images, {non_ws_len} chars) / 图片多文字少，建议核对原 PPT 第 {idx} 页"
            image_only_count += 1
            flagged_pages.append((idx, reason, None))

        red_all.extend(page_reds)
        en_all.extend(extract_english_terms(plain_text))
        pages_out.append({
            "page": idx,
            "lines": lines_md,
            "reds": page_reds,
            "flag_reason": reason,
            "img_rel": None,
        })

    return {
        "file": pptx_path.name,
        "type": "PPTX",
        "total_pages": len(pages_out),
        "pages": pages_out,
        "red_count": len(red_all),
        "en_terms": en_all,
        "flagged_pages": flagged_pages,
        "image_only_count": image_only_count,
    }


def render_file_md(res: dict) -> str:
    out = [f"# {res['file']} ({res['total_pages']} pages · {res['red_count']} red highlights)\n"]
    for p in res["pages"]:
        header = f"## [{res['file']} P{p['page']}]"
        if p["reds"]:
            header += f" 🔴×{len(p['reds'])}"
        out.append(header)
        if p["flag_reason"]:
            note = f"> ⚠️ **Flagged Page**: {p['flag_reason']}"
            if p["img_rel"]:
                note += f" (exported: `{p['img_rel']}`)"
            out.append(note)
        if p["lines"]:
            out.append("\n".join(p["lines"]))
        else:
            out.append("_(No native text detected on this page)_")
        out.append("")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="Local zero-token PDF/PPTX courseware extractor")
    parser.add_argument("input_path", help="Folder containing .pdf/.pptx slides, or a single .pdf/.pptx file")
    parser.add_argument("--name", default=None, help="Module/subject name (defaults to folder or file stem)")
    parser.add_argument("--out", default=None, help="Output directory (defaults to `<name>_raw_extract/`)")
    args = parser.parse_args()

    in_path = Path(args.input_path).resolve()
    if not in_path.exists():
        print(f"[ERROR] Input path not found: {in_path}", file=sys.stderr)
        sys.exit(1)

    if in_path.is_file():
        if in_path.suffix.lower() not in (".pdf", ".pptx"):
            print(f"[ERROR] Unsupported file type (expected .pdf or .pptx): {in_path}", file=sys.stderr)
            sys.exit(1)
        files = [in_path]
        default_name = in_path.stem
        default_parent = in_path.parent
    else:
        files = sorted(
            [p for p in in_path.iterdir() if p.is_file() and p.suffix.lower() in (".pdf", ".pptx")],
            key=lambda p: p.name,
        )
        default_name = re.sub(r"(?i)(ppt|pdf|slides|课件)$", "", in_path.name).strip() or in_path.name
        default_parent = in_path.parent

    if not files:
        print(f"[ERROR] No .pdf or .pptx files found in: {in_path}", file=sys.stderr)
        sys.exit(1)

    mod_name = args.name or default_name
    out_dir = Path(args.out).resolve() if args.out else (default_parent / f"{mod_name}_raw_extract")
    per_file_dir = out_dir / "per_file"
    img_dir = out_dir / "check_images"
    per_file_dir.mkdir(parents=True, exist_ok=True)

    results = []
    merged_parts = [f"# {mod_name} · Raw Courseware Extraction\n"]
    total_pages = 0
    total_reds = 0
    total_img_only = 0
    en_counter = Counter()

    for f in files:
        print(f"Extracting: {f.name} ...")
        res = extract_pdf(f, img_dir) if f.suffix.lower() == ".pdf" else extract_pptx(f)
        results.append(res)
        total_pages += res["total_pages"]
        total_reds += res["red_count"]
        total_img_only += res["image_only_count"]
        en_counter.update(res["en_terms"])

        md_text = render_file_md(res)
        (per_file_dir / f"{f.stem}.md").write_text(md_text, encoding="utf-8")
        merged_parts.append(md_text)

    if en_counter:
        top_en = [f"- `{term}` ({cnt})" for term, cnt in en_counter.most_common(80)]
        merged_parts.append(
            "# Appendix: Frequent Foreign/Technical Terms (for bilingual recognition flashcards)\n\n"
            + "\n".join(top_en) + "\n"
        )

    merged_path = out_dir / f"{mod_name}_raw_extract.md"
    merged_path.write_text("\n---\n\n".join(merged_parts), encoding="utf-8")

    img_ratio = (total_img_only / total_pages) if total_pages else 0.0
    if img_ratio >= 0.30:
        ocr_advice = (
            f"High scanned/image slide ratio ({img_ratio:.1%}): inspect exported PNGs in `check_images/` "
            "with your multimodal AI or run an OCR pass."
        )
    else:
        ocr_advice = (
            f"Native text coverage is {(1 - img_ratio):.1%}: no heavy OCR needed — "
            "only inspect the few flagged pages listed below."
        )

    report = [
        f"# {mod_name} · Courseware Extraction QA Report\n",
        f"- **Input**: `{in_path.name}`",
        f"- **Files**: {len(results)}",
        f"- **Total Pages**: {total_pages}",
        f"- **Red Highlights (🔴)**: {total_reds}",
        f"- **Vision / OCR Assessment**: {ocr_advice}\n",
        "## Per-File Summary\n",
        "| File | Type | Pages | Red Highlights | Flagged Pages |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for r in results:
        report.append(
            f"| {r['file']} | {r['type']} | {r['total_pages']} | {r['red_count']} | {len(r['flagged_pages'])} |"
        )

    report.append("\n## Flagged Pages (Garbled / Image-Only)\n")
    has_flag = False
    for r in results:
        for pno, reason, img_rel in r["flagged_pages"]:
            has_flag = True
            link = f" -> `{img_rel}`" if img_rel else ""
            report.append(f"- **{r['file']} P{pno}**: {reason}{link}")
    if not has_flag:
        report.append("- All pages extracted cleanly with no garbling or image-only warnings.")

    report_path = out_dir / "extraction_qa_report.md"
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("\n" + "=" * 54)
    print(f"[OK] Extraction finished: {merged_path}")
    print(f"[QA] Report saved:        {report_path}")
    print(f"[STATS] {len(results)} files / {total_pages} pages / {total_reds} red highlights")
    print(ocr_advice)
    print("=" * 54)


if __name__ == "__main__":
    main()
