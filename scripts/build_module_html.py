# -*- coding: utf-8 -*-
"""
Universal Offline Study Module Compiler (v3 Zero-Flash Template)
Part of `feynman-review-site` Agent Skill.

Capabilities:
1. Compile a lightweight module JSON (`<module>_data.json`) plus optional Markdown
   quiz banks into a 100% self-contained, zero-dependency offline mobile HTML page.
2. Enforce strict schema validation (blocks `undefined`, duplicate IDs, out-of-range
   answers, and unverified/pending quiz answers like `待补充` / `待核验` / `TBD`).
3. Enforce versioned non-overwrite safety by default (pass `--overwrite` explicitly
   to replace an existing file).
4. Run 4 automated QA checks: no leftover template tokens, zero external URLs,
   zero-flash in-place DOM update guard, and `node --check` on every `<script>` block.

Usage:
  python scripts/build_module_html.py "./module_data.json"
  python scripts/build_module_html.py "./module_data.json" --out "./dist/mod1.html"
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import frs_shared_v2 as frs  # noqa: E402

SKILL_ROOT = SCRIPT_DIR.parent
DEFAULT_TEMPLATE_PATH = SKILL_ROOT / "templates" / "template_v4.html"

LETTER_TO_IDX = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4, "F": 5}

DEFAULT_TIERS = [
    {"id": 60, "label": "60% 掌握", "short": "掌握"},
    {"id": 80, "label": "80% 熟悉", "short": "熟悉"},
    {"id": 90, "label": "90% 了解", "short": "了解"},
]

DEFAULT_MODE_LABELS = {
    "flashcard": "题眼闪卡",
    "feynman": "涂黑费曼",
    "quiz": "题库刷题",
}


def parse_quiz_md(filepath: Path, chapter: str, slug: str, meta_map: dict):
    """
    Parse standardized Markdown quiz banks (Chinese or English).
    Supported headers:
      ### 第 N 题   or   ### QN   or   ### Question N
    Supported stem:
      **题干**：...  or  **Question**: ...
    Supported options:
      - A. ...  through  - F. ...
    Supported answer:
      **正确答案：B（...）** / **正确答案：ACD（...）** / **Answer: B (...)**
    """
    text = filepath.read_text(encoding="utf-8-sig")
    blocks = re.split(r"###\s*(?:第\s*(\d+)\s*题|(?:Question|Q)\s*(\d+))", text, flags=re.IGNORECASE)
    items = []
    # re.split with 2 capturing groups yields 3 elements per match: (num_zh, num_en, body)
    for i in range(1, len(blocks), 3):
        qnum_str = blocks[i] or blocks[i + 1]
        qnum = int(qnum_str)
        body = blocks[i + 2]

        m_q = re.search(r"\*\*(?:题干|Question)\*\*[：:]\s*(.+)", body, flags=re.IGNORECASE)
        if not m_q:
            raise ValueError(f"Missing question stem in {filepath.name} Q{qnum}")
        stem = re.sub(r"[：:]?\s*[\(（]\s*[\)）]\s*$", "", m_q.group(1).strip()).strip()

        opts = re.findall(r"^-\s*([A-F])\.\s*(.+)$", body, flags=re.MULTILINE)
        if len(opts) < 2:
            raise ValueError(f"Fewer than 2 options in {filepath.name} Q{qnum}")
        for idx, (letter, _) in enumerate(opts):
            if LETTER_TO_IDX[letter] != idx:
                raise ValueError(f"Non-sequential option letter '{letter}' in {filepath.name} Q{qnum}")
        opt_texts = [t.strip() for _, t in opts]

        m_ans = re.search(r"\*\*(?:正确答案|Answer)[：:]\s*([A-F]+)(?:[^A-Za-z]|$)", body, flags=re.IGNORECASE)
        if not m_ans:
            m_raw = re.search(r"\*\*(?:正确答案|Answer)[：:]\s*([^\*\n]+)", body, flags=re.IGNORECASE)
            raw_hint = m_raw.group(1).strip() if m_raw else "field missing"
            raise ValueError(
                f"Unverified or missing answer (found: '{raw_hint}') in {filepath.name} Q{qnum}. "
                "Resolve or verify this answer before compiling — never guess silently."
            )
        ans_letters = m_ans.group(1).strip().upper()
        for ch in ans_letters:
            if LETTER_TO_IDX[ch] >= len(opt_texts):
                raise ValueError(
                    f"Answer letter '{ch}' exceeds option count ({len(opt_texts)}) in {filepath.name} Q{qnum}"
                )
        if len(ans_letters) == 1:
            ans_val = LETTER_TO_IDX[ans_letters]
        else:
            ans_val = sorted({LETTER_TO_IDX[ch] for ch in ans_letters})

        meta = meta_map.get(str(qnum)) or meta_map.get(qnum) or {}
        tier = int(meta.get("tier", 60))
        tag = meta.get("tag", f"{chapter} · 课后题")
        compare = meta.get("compare", [["要点", "对照课程原文与核心概念核对关键词。"]])

        items.append({
            "id": f"qz-{slug}-{qnum}",
            "chapter": chapter,
            "tier": tier,
            "tag": tag,
            "question": stem,
            "options": opt_texts,
            "answer": ans_val,
            "compare": compare,
        })
    return items


def to_safe_js(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2).replace("</", "<\\/")


def verify_output_html(html: str):
    """Run 4 mandatory QA checks on compiled HTML."""
    # 1. No leftover template placeholders
    placeholders = re.findall(r"__[A-Z0-9_]+__", html)
    assert not placeholders, f"Unreplaced template placeholders found: {placeholders}"

    # 2. Zero external URLs (offline single-file rule)
    ext_urls = re.findall(r"https?://[^\s\"'<>]+", html)
    assert not ext_urls, f"External URLs found (violates offline single-file rule): {ext_urls}"

    # 3. Extract all <script> blocks and verify zero-flash guard + JS syntax
    scripts = re.findall(r"<script(?:\s+[^>]*)?>([\s\S]*?)</script>", html)
    assert scripts, "No inline <script> blocks found"

    main_js = next((s for s in scripts if "function renderFlashcard" in s), "")
    assert main_js, "Main study app <script> block missing"
    for fn_name in ("renderFlashcard", "renderFeynman", "renderQuiz"):
        m_fn = re.search(rf"function {fn_name}\b[\s\S]*?(?=\n    function |\n    // ===)", main_js)
        assert m_fn, f"Critical render function missing: {fn_name}"
        assert "renderStage(" not in m_fn.group(0), (
            f"renderStage() detected inside {fn_name} — causes full-card flash!"
        )

    # 4. Syntax check every <script> block via node --check (if Node.js is installed)
    for idx, code in enumerate(scripts):
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(code)
            tmp_js = tf.name
        try:
            proc = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
            if proc.returncode != 0:
                raise RuntimeError(f"JS syntax error in <script> #{idx + 1}:\n{proc.stderr}")
        except FileNotFoundError:
            if idx == 0:
                print("[WARN] Node.js not found on PATH; skipped `node --check` JS verification.")
            break
        finally:
            if os.path.exists(tmp_js):
                os.remove(tmp_js)


def normalize_tiers(raw_tiers):
    if not raw_tiers:
        return DEFAULT_TIERS
    out = []
    for t in raw_tiers:
        out.append({
            "id": int(t["id"]),
            "label": str(t["label"]),
            "short": str(t.get("short") or t["label"]),
        })
    return sorted(out, key=lambda x: x["id"])


def build_from_config(
    cfg_path: Path,
    out_override: Path = None,
    template_path: Path = None,
    theme_key_override: str = None,
    plan_key_override: str = None,
    accent_override: dict = None,
    course_slug_override: str = None,
    tiers_override=None,
    mode_labels_override=None,
    overwrite: bool = False,
) -> dict:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    base_dir = cfg_path.parent

    module_name = cfg.get("module_name") or cfg.get("system_name")
    assert module_name, f"Missing `module_name` (or `system_name`) in {cfg_path.name}"
    course_name = cfg.get("course_name", "课程复习")
    course_slug = course_slug_override or cfg.get("course_slug", "course")
    version = cfg.get("version", "v1")
    slug = cfg["slug"]
    lang = cfg.get("lang", "zh-CN")

    tiers = normalize_tiers(tiers_override or cfg.get("tiers"))
    valid_tier_ids = {t["id"] for t in tiers}

    mode_labels = dict(DEFAULT_MODE_LABELS)
    if cfg.get("mode_labels"):
        mode_labels.update(cfg["mode_labels"])
    if mode_labels_override:
        mode_labels.update(mode_labels_override)

    all_label = cfg.get("all_chapter_label", "全部")
    chapters = list(cfg["chapters"])
    if not chapters or chapters[0] != all_label:
        chapters = [all_label] + [c for c in chapters if c != all_label]
    valid_chapters = set(chapters[1:])

    flashcards = list(cfg.get("flashcards", []))
    feynman_items = list(cfg.get("feynman_items", []))
    quiz_items = list(cfg.get("quiz_items", cfg.get("poison_quiz", [])))

    # Parse external standardized Markdown quiz files (supports generic `quiz_files` & legacy `chaoxing_quiz_files`)
    raw_qfiles = list(cfg.get("quiz_files", [])) + list(cfg.get("chaoxing_quiz_files", []))
    for qf in raw_qfiles:
        fpath = (base_dir / qf["path"]).resolve()
        parsed = parse_quiz_md(
            fpath,
            chapter=qf["chapter"],
            slug=qf["slug"],
            meta_map=qf.get("meta", {}),
        )
        quiz_items.extend(parsed)

    # Normalize & strictly validate every card to prevent runtime `undefined`
    seen_ids = set()
    for kind, arr in [("flashcards", flashcards), ("feynman_items", feynman_items), ("quiz_items", quiz_items)]:
        for item in arr:
            assert item.get("id"), f"Missing `id` in {kind}"
            assert item["id"] not in seen_ids, f"Duplicate card id: {item['id']}"
            seen_ids.add(item["id"])
            assert item.get("chapter") in valid_chapters, (
                f"Undefined chapter '{item.get('chapter')}' in {kind} ({item['id']}); valid: {sorted(valid_chapters)}"
            )
            assert item.get("tier") in valid_tier_ids, (
                f"Invalid tier '{item.get('tier')}' in {kind} ({item['id']}); valid: {sorted(valid_tier_ids)}"
            )

            if kind == "flashcards":
                assert isinstance(item.get("front"), str) and item["front"].strip(), (
                    f"flashcards missing non-empty `front`: {item['id']}"
                )
                topic = item.get("topic") or item.get("disease")
                assert isinstance(topic, str) and topic.strip(), (
                    f"flashcards missing non-empty `topic` (or `disease`): {item['id']}"
                )
                pts = item.get("points")
                assert isinstance(pts, list) and len(pts) > 0 and all(isinstance(p, str) and p.strip() for p in pts), (
                    f"flashcards missing non-empty `points` array: {item['id']}"
                )
                if "emphasis" not in item and "pptRed" not in item:
                    item["emphasis"] = False
            elif kind == "feynman_items":
                assert isinstance(item.get("qType"), str) and item["qType"].strip(), (
                    f"feynman_items missing non-empty `qType`: {item['id']}"
                )
                assert isinstance(item.get("question"), str) and item["question"].strip(), (
                    f"feynman_items missing non-empty `question`: {item['id']}"
                )
                assert isinstance(item.get("answer"), str) and item["answer"].strip(), (
                    f"feynman_items missing non-empty `answer`: {item['id']}"
                )
            elif kind == "quiz_items":
                assert isinstance(item.get("tag"), str) and item["tag"].strip(), (
                    f"quiz_items missing non-empty `tag`: {item['id']}"
                )
                assert isinstance(item.get("question"), str) and item["question"].strip(), (
                    f"quiz_items missing non-empty `question`: {item['id']}"
                )
                opts = item.get("options")
                assert isinstance(opts, list) and len(opts) >= 2, (
                    f"quiz_items must have at least 2 options: {item['id']}"
                )
                ans = item.get("answer")
                if isinstance(ans, int):
                    assert 0 <= ans < len(opts), f"quiz_items answer index out of range: {item['id']}"
                else:
                    assert isinstance(ans, list) and len(ans) >= 1 and all(
                        isinstance(a, int) and 0 <= a < len(opts) for a in ans
                    ), f"quiz_items multi-select answer invalid: {item['id']}"
                cmp_rows = item.get("compare")
                assert isinstance(cmp_rows, list) and len(cmp_rows) > 0 and all(
                    isinstance(r, list) and len(r) == 2 for r in cmp_rows
                ), f"quiz_items missing valid `compare` rows: {item['id']}"

    if out_override is not None:
        out_path = Path(out_override).resolve()
    elif cfg.get("output_file"):
        p = Path(cfg["output_file"])
        out_path = p if p.is_absolute() else (base_dir / p).resolve()
    else:
        out_path = (base_dir / "dist" / f"{slug}_{version}.html").resolve()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and not overwrite:
        raise FileExistsError(
            f"Target file already exists (versioned non-overwrite safety): {out_path}\n"
            "Increment `version` in JSON (e.g. v2) or pass --overwrite explicitly."
        )

    storage_key = cfg.get("storage_key") or f"frs_{course_slug}_{slug}_{version}"
    legacy_keys = cfg.get("legacy_storage_keys", [])
    theme_key = theme_key_override or cfg.get("theme_storage_key") or f"frs_{course_slug}_theme_pref"
    plan_key = plan_key_override or cfg.get("plan_storage_key") or f"frs_{course_slug}_plan_v1"
    accent = accent_override or frs.resolve_accent(cfg)

    tpl_file = Path(template_path) if template_path else DEFAULT_TEMPLATE_PATH
    tpl = tpl_file.read_text(encoding="utf-8-sig")
    title = f"{course_name} · {module_name} {version}"

    html = (
        tpl.replace("__LANG__", lang)
        .replace("__TITLE__", title)
        .replace("__ACCENT_LIGHT__", accent["light"])
        .replace("__ACCENT_SOFT_LIGHT__", accent["light_soft"])
        .replace("__ACCENT_DARK__", accent["dark"])
        .replace("__ACCENT_SOFT_DARK__", accent["dark_soft"])
        .replace("__MICRO_MOTION_CSS__", frs.get_micro_motion_css())
        .replace("__CONFETTI_CSS__", frs.get_confetti_css())
        .replace("__MICRO_MOTION_JS__", frs.get_micro_motion_js())
        .replace("__CONFETTI_JS__", frs.get_confetti_js(plan_key, accent, in_module=True))
        .replace("__CHAPTERS_JSON__", to_safe_js(chapters))
        .replace("__TIERS_JSON__", to_safe_js(tiers))
        .replace("__MODE_LABELS_JSON__", to_safe_js(mode_labels))
        .replace("__FLASHCARDS_JSON__", to_safe_js(flashcards))
        .replace("__FEYNMAN_JSON__", to_safe_js(feynman_items))
        .replace("__QUIZ_JSON__", to_safe_js(quiz_items))
        .replace("__STORAGE_KEY_JSON__", json.dumps(storage_key, ensure_ascii=False))
        .replace("__LEGACY_KEYS_JSON__", json.dumps(legacy_keys, ensure_ascii=False))
        .replace("__THEME_KEY_JSON__", json.dumps(theme_key, ensure_ascii=False))
        .replace("__PLAN_KEY_JSON__", json.dumps(plan_key, ensure_ascii=False))
    )

    verify_output_html(html)
    non_fc = feynman_items + quiz_items
    t60 = sum(1 for x in non_fc if x["tier"] <= 60)
    t80 = sum(1 for x in non_fc if x["tier"] <= 80)
    t90 = len(non_fc)
    meta_payload = json.dumps({
        "storage_key": storage_key,
        "legacy_storage_keys": legacy_keys,
        "counts": {"fc": len(flashcards), "fm": len(feynman_items), "pq": len(quiz_items)},
        "non_fc_tiers": {"t60": t60, "t80": t80, "t90": t90},
        "total": len(flashcards) + len(feynman_items) + len(quiz_items),
    }, ensure_ascii=False)
    html = f"<!-- FRS_META:{meta_payload} -->\n" + html
    out_path.write_text(html, encoding="utf-8")

    stats = {
        "out_path": str(out_path),
        "bytes": out_path.stat().st_size,
        "storage_key": storage_key,
        "legacy_storage_keys": legacy_keys,
        "counts": {"fc": len(flashcards), "fm": len(feynman_items), "pq": len(quiz_items)},
        "non_fc_tiers": {"t60": t60, "t80": t80, "t90": t90},
        "total": len(flashcards) + len(feynman_items) + len(quiz_items),
        "quizzes": quiz_items,
        "feynmans": feynman_items,
    }

    print("=" * 56)
    print(f"[OK] Built & verified module HTML: {out_path}")
    print(f"[SIZE] {stats['bytes']:,} bytes")
    print(
        f"[COUNTS] Flashcards: {stats['counts']['fc']} | "
        f"Feynman Cloze: {stats['counts']['fm']} | Quiz: {stats['counts']['pq']} "
        f"(Total: {stats['total']})"
    )
    print("=" * 56)
    return stats


def main():
    parser = argparse.ArgumentParser(description="Compile a single offline mobile study module HTML")
    parser.add_argument("config_json", help="Path to module data JSON file")
    parser.add_argument("--out", default=None, help="Optional explicit output HTML path")
    parser.add_argument("--template", default=None, help="Optional custom HTML template path")
    parser.add_argument("--theme-key", default=None, help="Optional localStorage key for Light/Dark sync")
    parser.add_argument("--course-slug", default=None, help="Optional course slug for storage key namespace")
    parser.add_argument("--overwrite", action="store_true", help="Explicitly allow overwriting existing output file")
    args = parser.parse_args()

    build_from_config(
        Path(args.config_json).resolve(),
        out_override=Path(args.out) if args.out else None,
        template_path=Path(args.template) if args.template else None,
        theme_key_override=args.theme_key,
        course_slug_override=args.course_slug,
        overwrite=args.overwrite,
    )


if __name__ == "__main__":
    main()
