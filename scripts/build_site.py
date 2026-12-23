# -*- coding: utf-8 -*-
"""
Universal Static Review Hub Packager v2.0 (70/22/8 Light/Dark + Smart Planner + Daily Stream + Mock Exam + NR1 Sync)
Part of `feynman-review-site` Agent Skill.

Capabilities:
1. Read `course_config.json` and bundle all modules into a versioned static site
   directory (`site_deploy_<ver>/`) plus an upload-ready POSIX `.zip` archive.
2. Auto-compile modules via `build_module_html.py` (v2.0 `template_v4.html` with
   configurable accent, 340ms Mineral-Blue Feynman sweep, restrained micro-motion,
   2-layer stubborn-wrong debuff, and inline Canvas 2D confetti).
3. Generate the v2.0 Course Hub (`index.html`) with:
   - Synced Apple liquid-glass sun/moon toggle pill & configurable 2+1 editorial accent
   - Optional `icon` skin art slot with progressive liquid-glass veil
   - Compact「今日领航」Study Planner (editable exam date, 60/80/90 wave, 4-pace pill,
     non-flashcard daily quota, clickable confetti replay, `▶ 今日任务` CTA)
   - Restrained `[模拟卷]` glass pill (with resume dot) & zero-backend `NR1` sync modal
4. Auto-generate offline `daily.html` (v20 with `‹ 上一题` lookback & desktop floating dock)
   and `mock.html` (100-pt full / 50-pt quick exam with teacher-view per-point grading).
5. Run automated QA (`node --check` on every `<script>` + zero external URLs) on ALL files.

Usage:
  python scripts/build_site.py "./course_config.json" --version v2 --rebuild-modules
"""

import argparse
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_module_html as bmh  # noqa: E402
import frs_shared_v2 as frs  # noqa: E402


def inject_home_link_and_sync(html: str, theme_key: str) -> str:
    """Inject minimal back-to-hub arrow (`‹`) and ensure theme key sync on deployed copy."""
    if 'class="home-back-btn"' in html:
        return html

    home_css = """
    .home-back-btn {
      width: 28px;
      height: 28px;
      border-radius: 999px;
      background: var(--secondary);
      color: var(--muted);
      font-size: 16px;
      font-weight: 700;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      text-decoration: none;
      flex-shrink: 0;
      line-height: 1;
      transition: background 0.15s, color 0.15s;
    }
    .home-back-btn:active { background: var(--border); color: var(--fg); }
"""
    if ".home-back-btn" not in html:
        html = html.replace("  </style>", home_css + "  </style>", 1)

    anchor = '      <div class="row-top">\n        <div id="chapter-tabs" class="chapter-tabs"></div>'
    replacement = (
        '      <div class="row-top">\n'
        '        <a href="./index.html" class="home-back-btn" aria-label="返回课程主页" title="返回主页">‹</a>\n'
        '        <div id="chapter-tabs" class="chapter-tabs"></div>'
    )
    assert anchor in html, "Could not locate `.row-top` anchor to inject home button"
    html = html.replace(anchor, replacement, 1)

    if "dataset.theme" not in html:
        tscript = (
            f'  <script>(function(){{try{{var t=localStorage.getItem({json.dumps(theme_key)});'
            'if(t==="dark"||t==="light"){document.documentElement.dataset.theme=t;}'
            'else if(window.matchMedia&&window.matchMedia("(prefers-color-scheme: dark)").matches){'
            'document.documentElement.dataset.theme="dark";}}catch(e){}}})();</script>\n'
        )
        html = html.replace("  <title>", tscript + "  <title>", 1)
    return html


def extract_js_array_from_html(html: str, const_name: str) -> list:
    """Fallback extractor for pre-built module HTMLs when not rebuilt in this run."""
    m = re.search(rf"const\s+{re.escape(const_name)}\s*=\s*(\[[\s\S]*?\]);\s*\n", html)
    if not m:
        return []
    raw = m.group(1).replace("<\\/", "</")
    try:
        return json.loads(raw)
    except Exception:
        return []


def render_daily_html(cfg: dict, daily_modules: list, theme_key: str, plan_key: str, accent: dict) -> str:
    tpl = (SKILL_ROOT / "templates" / "daily_template_v2.html").read_text(encoding="utf-8-sig")
    lang = cfg.get("lang", "zh-CN")
    course_title = cfg["course_title"]
    daily_cfg = {
        "courseTitle": course_title,
        "themeKey": theme_key,
        "planKey": plan_key,
        "defaultExamDate": cfg.get("exam_date", ""),
        "modules": daily_modules,
    }
    html = (
        tpl.replace("__LANG__", lang)
        .replace("__PAGE_TITLE__", f"今日任务 · {course_title}")
        .replace("__THEME_KEY_JSON__", json.dumps(theme_key, ensure_ascii=False))
        .replace("__ACCENT_LIGHT__", accent["light"])
        .replace("__ACCENT_SOFT_LIGHT__", accent["light_soft"])
        .replace("__ACCENT_DARK__", accent["dark"])
        .replace("__ACCENT_SOFT_DARK__", accent["dark_soft"])
        .replace("__MICRO_MOTION_CSS__", frs.get_micro_motion_css())
        .replace("__CONFETTI_CSS__", frs.get_confetti_css())
        .replace("__DAILY_CONFIG_JSON__", bmh.to_safe_js(daily_cfg))
        .replace("__MICRO_MOTION_JS__", frs.get_micro_motion_js())
        .replace("__CONFETTI_JS__", frs.get_confetti_js(plan_key, accent, in_module=True))
    )
    frs.validate_html_qa(html, "daily.html")
    return html


def render_mock_html(cfg: dict, daily_modules: list, theme_key: str, plan_key: str, accent: dict) -> str:
    tpl = (SKILL_ROOT / "templates" / "mock_template_v2.html").read_text(encoding="utf-8-sig")
    lang = cfg.get("lang", "zh-CN")
    course_title = cfg["course_title"]
    mock_cfg = {
        "courseTitle": course_title,
        "themeKey": theme_key,
        "planKey": plan_key,
        "mockConfig": cfg.get("mock_config", {}),
        "modules": daily_modules,
    }
    html = (
        tpl.replace("__LANG__", lang)
        .replace("__PAGE_TITLE__", f"考前模拟卷 · {course_title}")
        .replace("__THEME_KEY_JSON__", json.dumps(theme_key, ensure_ascii=False))
        .replace("__ACCENT_LIGHT__", accent["light"])
        .replace("__ACCENT_SOFT_LIGHT__", accent["light_soft"])
        .replace("__ACCENT_DARK__", accent["dark"])
        .replace("__ACCENT_SOFT_DARK__", accent["dark_soft"])
        .replace("__MICRO_MOTION_CSS__", frs.get_micro_motion_css())
        .replace("__CONFETTI_CSS__", frs.get_confetti_css())
        .replace("__MOCK_CONFIG_JSON__", bmh.to_safe_js(mock_cfg))
        .replace("__MICRO_MOTION_JS__", frs.get_micro_motion_js())
        .replace("__CONFETTI_JS__", frs.get_confetti_js(plan_key, accent, in_module=True))
    )
    frs.validate_html_qa(html, "mock.html")
    return html


def render_index_html(
    cfg: dict,
    modules: list,
    upcoming: list,
    theme_key: str,
    plan_key: str,
    accent: dict,
    daily_enabled: bool,
    mock_enabled: bool,
    sync_enabled: bool,
) -> str:
    lang = cfg.get("lang", "zh-CN")
    course_title = cfg["course_title"]
    short_title = cfg.get("short_title", course_title[:12])
    tiers = bmh.normalize_tiers(cfg.get("tiers"))
    default_sub = " → ".join(t["label"] for t in tiers)
    course_subtitle = cfg.get("course_subtitle") or default_sub
    footer_note = cfg.get(
        "footer_note",
        "iPhone 点 Safari 底部「分享 → 添加到主屏幕」即可全屏离线刷题",
    )
    mode_labels = dict(bmh.DEFAULT_MODE_LABELS)
    if cfg.get("mode_labels"):
        mode_labels.update(cfg["mode_labels"])

    hub_cfg = {
        "modules": modules,
        "upcoming": upcoming,
        "themeKey": theme_key,
        "planKey": plan_key,
        "defaultExamDate": cfg.get("exam_date", ""),
        "tiers": tiers,
        "dailyEnabled": daily_enabled,
        "mockEnabled": mock_enabled,
        "syncEnabled": sync_enabled,
        "labels": {
            "fc": mode_labels.get("flashcard_short", "闪卡"),
            "fm": mode_labels.get("feynman_short", "费曼"),
            "pq": mode_labels.get("quiz_short", "题库"),
        },
    }
    hub_cfg_json = bmh.to_safe_js(hub_cfg)
    theme_key_json = json.dumps(theme_key, ensure_ascii=False)
    micro_css = frs.get_micro_motion_css()
    confetti_css = frs.get_confetti_css()
    micro_js = frs.get_micro_motion_js()
    confetti_js = frs.get_confetti_js(plan_key, accent, in_module=False)

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="default" />
  <meta name="apple-mobile-web-app-title" content="{short_title}" />
  <script>
    (function () {{
      try {{
        var saved = localStorage.getItem({theme_key_json});
        if (saved === 'dark' || saved === 'light') {{
          document.documentElement.dataset.theme = saved;
        }} else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {{
          document.documentElement.dataset.theme = 'dark';
        }} else {{
          document.documentElement.dataset.theme = 'light';
        }}
      }} catch (e) {{
        document.documentElement.dataset.theme = 'light';
      }}
    }})();
  </script>
  <title>{course_title}</title>
  <style>
    :root,
    :root[data-theme="light"] {{
      --page-bg: #F3F1EC;
      --surface: #FCFBF8;
      --fg: #191C22;
      --muted: #5C6573;
      --border: rgba(25, 28, 34, 0.085);
      --secondary: #EAE6DE;
      --accent: {accent["light"]};
      --accent-soft: {accent["light_soft"]};
      --error: #D64531;
      --error-soft: rgba(214, 69, 49, 0.11);
      --success: #15803D;
      --success-soft: rgba(21, 128, 61, 0.12);
      --num-bg: #ECEAE2;
      --num-fg: #191C22;
      --bar-fill: #191C22;
      --shadow: 0 2px 10px rgba(25, 28, 34, 0.045);
      --glass-rgb: 252, 251, 248;
      --glass-rim: rgba(255, 255, 255, 0.92);

      --tgl-track-bg: linear-gradient(180deg, rgba(227, 222, 213, 0.78), rgba(246, 243, 237, 0.92));
      --tgl-track-bd: rgba(255, 255, 255, 0.90);
      --tgl-track-sh: inset 0 1px 2.5px rgba(25, 28, 34, 0.11), 0 1px 2px rgba(25, 28, 34, 0.04);
      --tgl-thumb-bg: linear-gradient(150deg, rgba(255, 255, 255, 0.96) 0%, rgba(244, 240, 233, 0.86) 100%);
      --tgl-thumb-sh: inset 0 1px 1.5px rgba(255, 255, 255, 0.98), inset 0 -1px 1.5px rgba(25, 28, 34, 0.07), 0 2px 6px rgba(25, 28, 34, 0.14);
      --tgl-icon-active: #191C22;
      --tgl-icon-idle: rgba(25, 28, 34, 0.42);
    }}

    :root[data-theme="dark"] {{
      --page-bg: #111317;
      --surface: #1A1D23;
      --fg: #F0EFEA;
      --muted: #98A1AE;
      --border: rgba(240, 239, 234, 0.09);
      --secondary: #252A34;
      --accent: {accent["dark"]};
      --accent-soft: {accent["dark_soft"]};
      --error: #EF6B58;
      --error-soft: rgba(239, 107, 88, 0.16);
      --success: #4ADE80;
      --success-soft: rgba(74, 222, 128, 0.14);
      --num-bg: #272B35;
      --num-fg: #E6E4DD;
      --bar-fill: #E6E4DD;
      --shadow: 0 4px 16px rgba(0, 0, 0, 0.36);
      --glass-rgb: 26, 29, 35;
      --glass-rim: rgba(255, 255, 255, 0.13);

      --tgl-track-bg: linear-gradient(180deg, rgba(36, 40, 49, 0.92), rgba(20, 23, 29, 0.96));
      --tgl-track-bd: rgba(255, 255, 255, 0.16);
      --tgl-track-sh: inset 0 1.5px 3px rgba(0, 0, 0, 0.55), 0 1px 0 rgba(255, 255, 255, 0.06);
      --tgl-thumb-bg: linear-gradient(145deg, rgba(78, 84, 96, 0.88) 0%, rgba(44, 48, 58, 0.92) 100%);
      --tgl-thumb-sh: inset 0 1px 1.5px rgba(255, 255, 255, 0.34), inset 0 -1px 2px rgba(0, 0, 0, 0.48), 0 2px 8px rgba(0, 0, 0, 0.52);
      --tgl-icon-active: #F8F7F2;
      --tgl-icon-idle: rgba(240, 239, 234, 0.42);
    }}

    *, *::before, *::after {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
    html, body {{
      margin: 0; padding: 0;
      background: var(--page-bg); color: var(--fg);
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Segoe UI", Roboto, sans-serif;
      -webkit-font-smoothing: antialiased;
      min-height: 100vh; min-height: 100dvh;
      transition: background 0.22s ease, color 0.22s ease;
    }}
    button {{ font: inherit; color: inherit; background: none; border: none; padding: 0; cursor: pointer; }}

    .wrap {{
      max-width: 512px; margin: 0 auto;
      padding: calc(14px + env(safe-area-inset-top)) 14px calc(28px + env(safe-area-inset-bottom));
      display: flex; flex-direction: column; gap: 13px;
    }}

    .top-util {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 0 2px;
    }}
    .util-right {{ display: flex; align-items: center; gap: 7px; }}

    /* Apple liquid-glass theme toggle */
    .theme-pill {{
      position: relative; width: 58px; height: 30px; padding: 0;
      border-radius: 999px; border: 1px solid var(--tgl-track-bd);
      background: var(--tgl-track-bg); box-shadow: var(--tgl-track-sh);
      backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
      display: inline-flex; align-items: center; justify-content: space-between;
      cursor: pointer; outline: none; flex-shrink: 0;
    }}
    .theme-thumb {{
      position: absolute; top: 2px; left: 2px; width: 24px; height: 24px;
      border-radius: 999px; background: var(--tgl-thumb-bg); box-shadow: var(--tgl-thumb-sh);
      transition: transform 0.28s cubic-bezier(0.34, 1.32, 0.64, 1); pointer-events: none;
    }}
    :root[data-theme="dark"] .theme-thumb {{ transform: translateX(28px); }}
    .theme-slot {{
      position: relative; z-index: 1; width: 28px; height: 28px;
      display: inline-flex; align-items: center; justify-content: center; pointer-events: none;
    }}
    .theme-slot svg {{ width: 13.5px; height: 13.5px; transition: color 0.2s ease, transform 0.24s ease; }}
    .slot-sun {{ color: var(--tgl-icon-active); }}
    .slot-moon {{ color: var(--tgl-icon-idle); }}
    :root[data-theme="dark"] .slot-sun {{ color: var(--tgl-icon-idle); }}
    :root[data-theme="dark"] .slot-moon {{ color: var(--tgl-icon-active); }}

    .sync-pill {{
      font-size: 12px; font-weight: 600; color: var(--muted);
      padding: 6px 11px; border-radius: 999px;
      background: var(--surface); border: 1px solid var(--border);
    }}
    .mock-pill {{
      display: inline-flex; align-items: center; gap: 5px;
      font-size: 12px; font-weight: 700; color: var(--accent);
      padding: 6px 12px; border-radius: 999px; text-decoration: none;
      background: var(--accent-soft);
      border: 1px solid color-mix(in srgb, var(--accent) 26%, transparent);
    }}
    .mock-dot {{
      width: 6px; height: 6px; border-radius: 50%; background: var(--accent); display: none;
    }}
    .mock-pill.has-draft .mock-dot {{ display: inline-block; }}

    .hero {{ padding: 2px 3px 0; }}
    .hero-title {{ font-size: 22px; font-weight: 800; letter-spacing: -0.02em; line-height: 1.25; }}
    .hero-sub {{ margin-top: 4px; font-size: 12.5px; color: var(--muted); }}

    /* Compact Daily Navigator Card */
    .nav-card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 17px; padding: 14px 15px; box-shadow: var(--shadow);
      display: flex; flex-direction: column; gap: 11px;
    }}
    .nav-top {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    }}
    .exam-chip {{
      display: inline-flex; align-items: center; gap: 4px;
      font-size: 11.5px; font-weight: 700; color: var(--accent);
      background: var(--accent-soft); padding: 4px 8px; border-radius: 999px;
      position: relative; overflow: hidden; white-space: nowrap;
    }}
    .exam-date-input {{
      position: absolute; inset: 0; opacity: 0; cursor: pointer; width: 100%; height: 100%;
    }}
    .pace-group {{
      display: inline-flex; gap: 3px; padding: 2px; border-radius: 999px;
      background: var(--secondary); border: 1px solid var(--border);
    }}
    .pace-pill {{
      font-size: 11px; font-weight: 600; color: var(--muted);
      padding: 3.5px 7px; border-radius: 999px; white-space: nowrap;
    }}
    .pace-pill.active {{
      background: var(--surface); color: var(--fg); box-shadow: var(--shadow);
    }}
    .nav-mid {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
    }}
    .wave-pills {{ display: inline-flex; gap: 4px; }}
    .wave-btn {{
      font-size: 11px; font-weight: 650; color: var(--muted);
      padding: 3px 8px; border-radius: 6px; background: var(--secondary);
    }}
    .wave-btn.active {{ background: var(--fg); color: var(--surface); }}
    .nav-quota {{
      font-size: 12.5px; font-weight: 700; font-variant-numeric: tabular-nums; color: var(--fg);
    }}
    .nav-quota.done {{ color: var(--success); cursor: pointer; }}
    .nav-bar-track {{
      height: 4px; border-radius: 999px; background: var(--secondary); overflow: hidden;
    }}
    .nav-bar-fill {{
      height: 100%; width: 0%; border-radius: 999px; background: var(--accent); transition: width 0.3s ease;
    }}
    .nav-bar-fill.done {{ background: var(--success); }}
    .nav-cta {{
      width: 100%; min-height: 44px; border-radius: 12px;
      background: var(--fg); color: var(--surface);
      font-size: 13.5px; font-weight: 700; text-decoration: none;
      display: flex; align-items: center; justify-content: center; gap: 6px;
    }}

    /* Module Cards */
    .list {{ display: flex; flex-direction: column; gap: 10px; }}
    .sys-card {{
      position: relative; overflow: hidden; display: block; text-decoration: none; color: inherit;
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 17px; padding: 15px 15px 13px; box-shadow: var(--shadow);
      transition: transform 0.14s ease, border-color 0.16s ease;
    }}
    .sys-card:active {{ transform: scale(0.987); }}
    .art-layer {{
      position: absolute; top: 0; right: 0; bottom: 0; width: 46%;
      display: flex; align-items: center; justify-content: flex-end; padding: 8px 6px 8px 0;
      pointer-events: none; z-index: 1;
    }}
    .art-layer img {{ max-width: 100%; max-height: 92%; object-fit: contain; }}
    .veil-layer {{
      position: absolute; inset: 0; pointer-events: none; z-index: 2;
      background: linear-gradient(90deg, rgba(var(--glass-rgb), 0.98) 0%, rgba(var(--glass-rgb), 0.94) 56%, rgba(var(--glass-rgb), 0.05) 100%);
    }}
    .card-body {{ position: relative; z-index: 3; }}
    .sys-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
    .sys-left {{ display: flex; align-items: center; gap: 7px; min-width: 0; }}
    .sys-num {{
      font-size: 11px; font-weight: 700; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      padding: 3px 6px; border-radius: 6px; background: var(--num-bg); color: var(--num-fg); flex-shrink: 0;
    }}
    .sys-name {{ font-size: 15.5px; font-weight: 750; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .sys-ver {{ font-size: 11px; color: var(--muted); flex-shrink: 0; }}
    .sys-right {{ display: flex; align-items: center; gap: 6px; flex-shrink: 0; }}
    .badge-err {{
      font-size: 11px; font-weight: 700; color: var(--error); background: var(--error-soft);
      padding: 2px 7px; border-radius: 999px; font-variant-numeric: tabular-nums;
    }}
    .sys-arrow {{ font-size: 18px; color: var(--muted); line-height: 1; }}
    .sys-sub {{ margin-top: 8px; font-size: 12.5px; line-height: 1.56; color: var(--muted); }}
    .sys-card.has-skin .sys-sub {{ max-width: 61%; min-height: 37.5px; font-size: 12px; }}
    .nw {{ white-space: nowrap; }}
    .dot {{ opacity: 0.65; }}
    .sys-meta {{
      margin-top: 12px; display: flex; align-items: center; justify-content: space-between;
      gap: 8px; font-size: 11.5px; color: var(--muted); font-variant-numeric: tabular-nums;
    }}
    .sys-pct {{ font-weight: 650; color: var(--fg); }}
    .bar-track {{ margin-top: 6px; height: 3.5px; border-radius: 999px; background: var(--secondary); overflow: hidden; }}
    .bar-fill {{ height: 100%; width: 0%; border-radius: 999px; background: var(--bar-fill); transition: width 0.3s ease; }}
    .bar-fill.done {{ background: var(--success); }}

    .upcoming {{ margin-top: 2px; display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
    .up-label {{ font-size: 11.5px; color: var(--muted); }}
    .up-chip {{ font-size: 11.5px; color: var(--muted); background: var(--secondary); padding: 5px 10px; border-radius: 999px; opacity: 0.72; }}
    .foot {{ margin-top: 6px; text-align: center; font-size: 11px; line-height: 1.6; color: var(--muted); opacity: 0.82; }}

    /* NR1 Sync Modal */
    .modal-bg {{
      position: fixed; inset: 0; z-index: 80; background: rgba(17, 19, 23, 0.56);
      display: none; align-items: center; justify-content: center; padding: 16px;
    }}
    .modal-bg.open {{ display: flex; }}
    .modal-card {{
      width: 100%; max-width: 440px; border-radius: 20px; padding: 18px 16px;
      background: var(--surface); border: 1px solid var(--border); box-shadow: 0 18px 44px rgba(0,0,0,0.28);
      display: flex; flex-direction: column; gap: 10px;
    }}
    .modal-head {{ display: flex; align-items: center; justify-content: space-between; }}
    .modal-title {{ font-size: 15.5px; font-weight: 750; }}
    .modal-close {{ font-size: 13px; color: var(--muted); padding: 4px 8px; }}
    .modal-desc {{ font-size: 12.5px; color: var(--muted); line-height: 1.55; margin: 0; }}
    .sync-box {{
      width: 100%; min-height: 88px; padding: 10px; border-radius: 12px;
      border: 1px solid var(--border); background: var(--page-bg); color: var(--fg);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11.5px; resize: none;
    }}
    .modal-actions {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
    .m-btn {{
      min-height: 42px; border-radius: 11px; font-size: 13px; font-weight: 700;
      background: var(--secondary); color: var(--fg);
    }}
    .m-btn.primary {{ background: var(--fg); color: var(--surface); }}
    .sync-msg {{ font-size: 12px; color: var(--success); min-height: 16px; font-weight: 600; }}
    {micro_css}
    {confetti_css}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top-util">
      <button id="theme-toggle" class="theme-pill" type="button" role="switch" aria-label="切换深色或浅色模式" aria-checked="false">
        <span class="theme-thumb" aria-hidden="true"></span>
        <span class="theme-slot slot-sun" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <circle cx="12" cy="12" r="4.2" fill="currentColor" stroke="none" />
            <line x1="12" y1="2.8" x2="12" y2="5.1" /><line x1="12" y1="18.9" x2="12" y2="21.2" />
            <line x1="2.8" y1="12" x2="5.1" y2="12" /><line x1="18.9" y1="12" x2="21.2" y2="12" />
            <line x1="5.5" y1="5.5" x2="7.1" y2="7.1" /><line x1="16.9" y1="16.9" x2="18.5" y2="18.5" />
            <line x1="18.5" y1="5.5" x2="16.9" y2="7.1" /><line x1="7.1" y1="16.9" x2="5.5" y2="18.5" />
          </svg>
        </span>
        <span class="theme-slot slot-moon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M20.2 14.8A8.3 8.3 0 1 1 9.2 3.8a6.6 6.6 0 0 0 11 11z" />
          </svg>
        </span>
      </button>
      <div class="util-right">
        {'<button id="btn-sync-open" class="sync-pill" type="button">同步码</button>' if sync_enabled else ''}
        {'<a id="mock-link" href="./mock.html" class="mock-pill"><span class="mock-dot"></span><span id="mock-txt">模拟卷</span></a>' if mock_enabled else ''}
      </div>
    </div>

    <header class="hero">
      <div class="hero-title">{course_title}</div>
      <div class="hero-sub">{course_subtitle}</div>
    </header>

    {'<section id="nav-card" class="nav-card"></section>' if daily_enabled else ''}

    <main id="sys-list" class="list"></main>
    <section id="upcoming-row" class="upcoming"></section>
    <footer class="foot">{footer_note}</footer>
  </div>

  {'<div id="sync-modal" class="modal-bg"><div class="modal-card"><div class="modal-head"><span class="modal-title">跨端进度同步码（无需账号）</span><button id="btn-sync-close" class="modal-close" type="button">关闭</button></div><p class="modal-desc">点「生成并复制」把手机进度发给电脑（或反之）；在另一台设备粘贴同步码点「合并导入」，只增不丢。</p><textarea id="sync-textarea" class="sync-box" placeholder="粘贴 NR1:... 同步码，或点下方生成"></textarea><div class="modal-actions"><button id="btn-sync-export" class="m-btn primary" type="button">生成并复制</button><button id="btn-sync-import" class="m-btn" type="button">合并导入</button></div><div id="sync-msg" class="sync-msg"></div></div></div>' if sync_enabled else ''}

  <script>
    const HUB = {hub_cfg_json};
    const MODULES = HUB.modules;
    const UPCOMING = HUB.upcoming;
    const THEME_KEY = HUB.themeKey;
    const PLAN_KEY = HUB.planKey;
    const LABELS = HUB.labels;

    function escapeHtml(s) {{
      return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    }}
    function todayStr() {{
      const d = new Date();
      return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    }}
    function defaultDateStr() {{
      if (HUB.defaultExamDate) return HUB.defaultExamDate;
      const d = new Date(Date.now() + 30 * 86400000);
      return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    }}
    function loadPlan() {{
      try {{
        const p = JSON.parse(localStorage.getItem(PLAN_KEY) || '{{}}');
        if (!p.wave) p.wave = HUB.tiers[0] ? HUB.tiers[0].id : 60;
        if (!p.pace) p.pace = 'normal';
        if (!p.examDate) p.examDate = defaultDateStr();
        if (!p.daily || typeof p.daily !== 'object') p.daily = {{}};
        const td = todayStr();
        if (!p.daily[td] || typeof p.daily[td] !== 'object') p.daily[td] = {{ done: [], milestones: [] }};
        if (!Array.isArray(p.daily[td].done)) p.daily[td].done = [];
        return p;
      }} catch (e) {{
        return {{ wave: 60, pace: 'normal', examDate: defaultDateStr(), daily: {{ [todayStr()]: {{ done: [], milestones: [] }} }} }};
      }}
    }}
    function savePlan(p) {{ try {{ localStorage.setItem(PLAN_KEY, JSON.stringify(p)); }} catch (e) {{}} }}

    function syncThemeAria() {{
      const isDark = document.documentElement.dataset.theme === 'dark';
      const btn = document.getElementById('theme-toggle');
      if (btn) btn.setAttribute('aria-checked', isDark ? 'true' : 'false');
    }}
    document.getElementById('theme-toggle').addEventListener('click', function () {{
      const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.dataset.theme = next;
      try {{ localStorage.setItem(THEME_KEY, next); }} catch (e) {{}}
      syncThemeAria();
    }});
    syncThemeAria();

    function readModObj(keys) {{
      try {{
        for (const k of keys) {{
          const raw = localStorage.getItem(k);
          if (raw) return JSON.parse(raw);
        }}
      }} catch (e) {{}}
      return {{}};
    }}

    function renderTags(tags) {{
      return (tags || []).map(function (t, idx) {{
        var sep = idx < tags.length - 1 ? '<span class="dot"> ·</span>' : '';
        return '<span class="nw">' + escapeHtml(t) + sep + '</span>';
      }}).join(' ');
    }}

    function renderNavigator() {{
      const navEl = document.getElementById('nav-card');
      if (!navEl) return;
      const plan = loadPlan();
      const td = todayStr();
      const examDate = plan.examDate || defaultDateStr();
      const daysLeft = Math.max(1, Math.ceil((new Date(examDate + 'T00:00:00') - new Date()) / 86400000));
      const wave = Number(plan.wave || 60);
      const waveKey = wave <= 60 ? 't60' : (wave <= 80 ? 't80' : 't90');

      let totalNonFc = 0, masteredNonFc = 0, nextModName = MODULES[0] ? (MODULES[0].num + ' ' + MODULES[0].name) : '开始复习';
      let foundNext = false;
      MODULES.forEach(m => {{
        const modCap = (m.non_fc_tiers && m.non_fc_tiers[waveKey]) || (m.counts.fm + m.counts.pq);
        const obj = readModObj(m.storage_keys);
        const mNonFc = (Array.isArray(obj.mastered) ? obj.mastered : []).filter(id => !String(id).startsWith('fc-')).length;
        const capped = Math.min(modCap, mNonFc);
        totalNonFc += modCap;
        masteredNonFc += capped;
        if (!foundNext && capped < modCap) {{
          nextModName = m.num + ' ' + m.name;
          foundNext = true;
        }}
      }});

      const rem = Math.max(0, totalNonFc - masteredNonFc);
      const mult = plan.pace === 'easy' ? 0.75 : (plan.pace === 'sprint' ? 1.3 : (plan.pace === 'rest' ? 0 : 1));
      const target = mult === 0 ? 0 : (rem <= 0 ? 0 : Math.max(10, Math.min(rem, Math.ceil((rem / daysLeft) * mult))));
      plan.todayGoal = {{ date: td, target }};
      savePlan(plan);

      const doneToday = plan.daily[td].done.length;
      const isDone = target > 0 && doneToday >= target;
      const pct = target > 0 ? Math.min(100, Math.round((doneToday / target) * 100)) : (rem === 0 ? 100 : 0);

      const paces = [
        {{ id: 'easy', lbl: '轻松' }}, {{ id: 'normal', lbl: '常规' }},
        {{ id: 'sprint', lbl: '冲刺' }}, {{ id: 'rest', lbl: '休息' }}
      ];

      navEl.innerHTML = `
        <div class="nav-top">
          <label class="exam-chip" title="点击修改考试日期">
            <span>距考试 ${{daysLeft}} 天 (${{examDate.slice(5)}})</span>
            <input id="exam-date-picker" class="exam-date-input" type="date" value="${{examDate}}" />
          </label>
          <div class="pace-group">
            ${{paces.map(p => `<button type="button" data-pace="${{p.id}}" class="pace-pill ${{plan.pace === p.id ? 'active' : ''}}">${{p.lbl}}</button>`).join('')}}
          </div>
        </div>
        <div class="nav-mid">
          <div class="wave-pills">
            ${{HUB.tiers.map(t => `<button type="button" data-wave="${{t.id}}" class="wave-btn ${{wave === t.id ? 'active' : ''}}">${{t.id}}%</button>`).join('')}}
          </div>
          <span id="nav-quota" class="nav-quota ${{isDone ? 'done' : ''}}">
            ${{plan.pace === 'rest' ? '今日休息日' : (isDone ? `今日已达标 ✓ (${{doneToday}}/${{target}})` : (target === 0 ? '当前波次已刷穿 ✓' : `今日 ${{doneToday}} / ${{target}} 题`))}}
          </span>
        </div>
        <div class="nav-bar-track"><div class="nav-bar-fill ${{isDone ? 'done' : ''}}" style="width:${{pct}}%"></div></div>
        <a href="./daily.html" class="nav-cta">▶ 今日任务 · ${{escapeHtml(nextModName)}}</a>
      `;

      document.getElementById('exam-date-picker').addEventListener('change', (e) => {{
        if (!e.target.value) return;
        const p = loadPlan();
        p.examDate = e.target.value;
        savePlan(p);
        renderNavigator();
      }});
      navEl.querySelectorAll('[data-pace]').forEach(b => {{
        b.addEventListener('click', () => {{
          const p = loadPlan(); p.pace = b.dataset.pace; savePlan(p); renderNavigator();
        }});
      }});
      navEl.querySelectorAll('[data-wave]').forEach(b => {{
        b.addEventListener('click', () => {{
          const p = loadPlan(); p.wave = Number(b.dataset.wave); savePlan(p); renderNavigator();
        }});
      }});
      const qEl = document.getElementById('nav-quota');
      if (qEl && isDone) {{
        qEl.addEventListener('click', () => {{
          if (window.FRS_CELEBRATE) window.FRS_CELEBRATE.launch({{ manual: true, label: '今日已达标 ✓' }});
        }});
      }}
    }}

    function render() {{
      renderNavigator();
      const mockLink = document.getElementById('mock-link');
      if (mockLink) {{
        const hasDraft = Boolean(localStorage.getItem(PLAN_KEY + ':mock_draft'));
        mockLink.classList.toggle('has-draft', hasDraft);
        const mt = document.getElementById('mock-txt');
        if (mt) mt.textContent = hasDraft ? '续考中' : '模拟卷';
      }}

      const listEl = document.getElementById('sys-list');
      listEl.innerHTML = MODULES.map(function (m) {{
        const obj = readModObj(m.storage_keys);
        const mastered = Array.isArray(obj.mastered) ? obj.mastered.length : 0;
        const wrong = Array.isArray(obj.wrong) ? obj.wrong.length : 0;
        const pct = m.total ? Math.min(100, Math.round((mastered / m.total) * 100)) : 0;
        const hasSkin = Boolean(m.icon_asset);
        const skinLayers = hasSkin
          ? `<div class="art-layer" aria-hidden="true"><img src="./${{m.icon_asset}}" alt="" loading="lazy" decoding="async" /></div><div class="veil-layer" aria-hidden="true"></div>`
          : '';
        return `<a class="sys-card ${{hasSkin ? 'has-skin' : ''}}" href="./${{m.out_file}}">
          ${{skinLayers}}
          <div class="card-body">
            <div class="sys-top">
              <div class="sys-left">
                <span class="sys-num">${{escapeHtml(m.num)}}</span>
                <span class="sys-name">${{escapeHtml(m.name)}}</span>
                <span class="sys-ver">${{escapeHtml(m.ver)}}</span>
              </div>
              <div class="sys-right">
                ${{wrong > 0 ? `<span class="badge-err">错题 ${{wrong}}</span>` : ''}}
                <span class="sys-arrow">›</span>
              </div>
            </div>
            <div class="sys-sub">${{renderTags(m.tags)}}</div>
            <div class="sys-meta">
              <span>${{LABELS.fc}} ${{m.counts.fc}} · ${{LABELS.fm}} ${{m.counts.fm}} · ${{LABELS.pq}} ${{m.counts.pq}}</span>
              <span class="sys-pct">${{mastered}}/${{m.total}} (${{pct}}%)</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill ${{pct === 100 ? 'done' : ''}}" style="width:${{pct}}%"></div>
            </div>
          </div>
        </a>`;
      }}).join('');

      const upEl = document.getElementById('upcoming-row');
      if (UPCOMING.length === 0) {{
        upEl.style.display = 'none';
      }} else {{
        upEl.style.display = '';
        upEl.innerHTML = '<span class="up-label">待上线：</span>' +
          UPCOMING.map(function (u) {{ return `<span class="up-chip">${{escapeHtml(u)}}</span>`; }}).join('');
      }}
      if (window.FRS_CELEBRATE) window.FRS_CELEBRATE.maybeCelebrate(false);
    }}

    // Zero-backend NR1 Sync Code (deflate-raw + Base64URL with pure JSON fallback)
    async function encodeNR1(obj) {{
      const bytes = new TextEncoder().encode(JSON.stringify(obj));
      let outBytes = bytes, prefix = 'NR1J:';
      if (typeof CompressionStream === 'function') {{
        const cs = new CompressionStream('deflate-raw');
        const w = cs.writable.getWriter(); w.write(bytes); w.close();
        outBytes = new Uint8Array(await new Response(cs.readable).arrayBuffer());
        prefix = 'NR1:';
      }}
      let bin = '';
      for (let i = 0; i < outBytes.length; i++) bin += String.fromCharCode(outBytes[i]);
      return prefix + btoa(bin).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, '');
    }}
    async function decodeNR1(code) {{
      const s = code.trim();
      const isDeflate = s.startsWith('NR1:');
      const isPlain = s.startsWith('NR1J:');
      if (!isDeflate && !isPlain) throw new Error('格式需以 NR1: 开头');
      let b64 = s.slice(isDeflate ? 4 : 5).replace(/-/g, '+').replace(/_/g, '/');
      while (b64.length % 4) b64 += '=';
      const bin = atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      if (isDeflate) {{
        const ds = new DecompressionStream('deflate-raw');
        const w = ds.writable.getWriter(); w.write(bytes); w.close();
        const plain = await new Response(ds.readable).text();
        return JSON.parse(plain);
      }}
      return JSON.parse(new TextDecoder().decode(bytes));
    }}

    const syncOpenBtn = document.getElementById('btn-sync-open');
    if (syncOpenBtn) {{
      const modal = document.getElementById('sync-modal');
      const ta = document.getElementById('sync-textarea');
      const msg = document.getElementById('sync-msg');
      syncOpenBtn.addEventListener('click', () => {{ msg.textContent = ''; modal.classList.add('open'); }});
      document.getElementById('btn-sync-close').addEventListener('click', () => modal.classList.remove('open'));
      modal.addEventListener('click', (e) => {{ if (e.target === modal) modal.classList.remove('open'); }});

      document.getElementById('btn-sync-export').addEventListener('click', async () => {{
        const payload = {{ v: 2, plan: loadPlan(), mods: {{}} }};
        MODULES.forEach(m => {{
          const k = m.storage_keys[0];
          const raw = localStorage.getItem(k);
          if (raw) payload.mods[k] = JSON.parse(raw);
        }});
        const code = await encodeNR1(payload);
        ta.value = code;
        try {{ await navigator.clipboard.writeText(code); msg.textContent = '已生成并复制到剪贴板！'; }}
        catch {{ ta.select(); msg.textContent = '已生成同步码，请全选复制。'; }}
      }});

      document.getElementById('btn-sync-import').addEventListener('click', async () => {{
        try {{
          const data = await decodeNR1(ta.value);
          if (data.mods) {{
            Object.entries(data.mods).forEach(([k, inc]) => {{
              const cur = (() => {{ try {{ return JSON.parse(localStorage.getItem(k) || '{{}}'); }} catch {{ return {{}}; }} }})();
              const mSet = new Set([...(cur.mastered || []), ...(inc.mastered || [])]);
              const wSet = new Set([...(cur.wrong || []), ...(inc.wrong || [])]);
              const fmSet = new Set([...(cur.fmMarks || []), ...(inc.fmMarks || [])]);
              const mergedStats = {{ ...(cur.itemStats || {{}}), ...(inc.itemStats || {{}}) }};
              localStorage.setItem(k, JSON.stringify({{
                ...cur, ...inc,
                mastered: [...mSet], wrong: [...wSet], fmMarks: [...fmSet],
                itemStats: mergedStats
              }}));
            }});
          }}
          if (data.plan) {{
            const curP = loadPlan();
            const incP = data.plan;
            const daily = {{ ...(curP.daily || {{}}) }};
            Object.entries(incP.daily || {{}}).forEach(([d, v]) => {{
              const prev = daily[d] || {{ done: [], milestones: [] }};
              daily[d] = {{
                done: [...new Set([...(prev.done || []), ...(v.done || [])])],
                milestones: [...new Set([...(prev.milestones || []), ...(v.milestones || [])])]
              }};
            }});
            savePlan({{ ...curP, ...incP, daily }});
          }}
          msg.textContent = '合并导入成功！页面已更新。';
          render();
        }} catch (e) {{
          msg.textContent = '导入失败：' + e.message;
        }}
      }});
    }}

    render();
    window.addEventListener('pageshow', render);
  </script>
  {micro_js}
  {confetti_js}
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Bundle modules into an offline v2.0 static review site + ZIP")
    parser.add_argument("course_config", help="Path to course_config.json")
    parser.add_argument("--version", default=None, help="Site version tag (overrides course_config.version, default v1)")
    parser.add_argument("--out-dir", default=None, help="Parent output directory (default: `<config_dir>/deploy`)")
    parser.add_argument("--rebuild-modules", action="store_true", help="Recompile modules from `data_file` before bundling")
    parser.add_argument("--overwrite", action="store_true", help="Explicitly allow overwriting an existing version directory")
    args = parser.parse_args()

    cfg_path = Path(args.course_config).resolve()
    base_dir = cfg_path.parent
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))

    course_slug = cfg.get("course_slug", "review_course")
    site_version = args.version or cfg.get("version", "v1")
    theme_key = cfg.get("theme_storage_key") or f"frs_{course_slug}_theme_pref"
    plan_key = cfg.get("plan_storage_key") or f"frs_{course_slug}_plan_v1"
    accent = frs.resolve_accent(cfg)
    daily_enabled = cfg.get("daily_enabled", True)
    mock_enabled = cfg.get("mock_enabled", True)
    sync_enabled = cfg.get("sync_enabled", True)

    deploy_root = Path(args.out_dir).resolve() if args.out_dir else (base_dir / cfg.get("deploy_dir", "deploy")).resolve()
    deploy_root.mkdir(parents=True, exist_ok=True)

    out_dir = deploy_root / f"site_deploy_{site_version}"
    zip_path = deploy_root / f"{course_slug}_site_{site_version}.zip"
    if (out_dir.exists() or zip_path.exists()) and not args.overwrite:
        raise FileExistsError(
            f"Deploy target for version '{site_version}' already exists in {deploy_root}.\n"
            "Increment --version (e.g. v2) or pass --overwrite explicitly."
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    hub_modules = []
    daily_modules = []

    for idx, mod in enumerate(cfg["modules"], start=1):
        slug = mod["slug"]
        ver = mod.get("ver", "v1")
        out_file = mod.get("out_file") or f"{slug}.html"
        num = mod.get("num") or f"{idx:02d}"

        built_stats = None
        src_html_path = (base_dir / mod["src_file"]).resolve() if mod.get("src_file") else None
        data_json_path = (base_dir / mod["data_file"]).resolve() if mod.get("data_file") else None

        if data_json_path and (args.rebuild_modules or not src_html_path or not src_html_path.exists()):
            target_html = src_html_path or (base_dir / "dist" / f"{slug}_{ver}.html").resolve()
            built_stats = bmh.build_from_config(
                data_json_path,
                out_override=target_html,
                theme_key_override=theme_key,
                plan_key_override=plan_key,
                accent_override=accent,
                course_slug_override=course_slug,
                tiers_override=cfg.get("tiers"),
                mode_labels_override=cfg.get("mode_labels"),
                overwrite=True,
            )
            src_html_path = target_html

        assert src_html_path and src_html_path.exists(), (
            f"Module '{slug}' has neither an existing `src_file` nor a `data_file` to compile."
        )

        icon_asset = ""
        if mod.get("icon"):
            icon_src = (base_dir / mod["icon"]).resolve()
            assert icon_src.exists(), f"Module icon not found: {icon_src}"
            assets_out = out_dir / "assets"
            assets_out.mkdir(parents=True, exist_ok=True)
            icon_dst_name = f"{slug}{icon_src.suffix.lower()}"
            icon_dst = assets_out / icon_dst_name
            shutil.copy2(icon_src, icon_dst)
            icon_asset = f"assets/{icon_dst_name}"
            written.append((icon_dst, icon_asset))

        dst_html = out_dir / out_file
        raw_src_html = src_html_path.read_text(encoding="utf-8-sig")
        injected = inject_home_link_and_sync(raw_src_html, theme_key)
        dst_html.write_text(injected, encoding="utf-8")
        frs.validate_html_qa(injected, out_file)
        written.append((dst_html, out_file))

        meta_match = re.search(r"<!--\s*FRS_META:(\{.*?\})\s*-->", raw_src_html)
        embedded_meta = json.loads(meta_match.group(1)) if meta_match else None
        if built_stats:
            counts = built_stats["counts"]
            non_fc_tiers = built_stats["non_fc_tiers"]
            total = built_stats["total"]
            storage_keys = [built_stats["storage_key"]] + list(built_stats["legacy_storage_keys"])
            quizzes = built_stats["quizzes"]
            feynmans = built_stats["feynmans"]
        else:
            counts = mod.get("counts") or (embedded_meta["counts"] if embedded_meta else {"fc": 0, "fm": 0, "pq": 0})
            non_fc_tiers = (embedded_meta or {}).get("non_fc_tiers") or {
                "t60": counts["fm"] + counts["pq"],
                "t80": counts["fm"] + counts["pq"],
                "t90": counts["fm"] + counts["pq"],
            }
            total = mod.get("total") or (embedded_meta["total"] if embedded_meta else counts["fc"] + counts["fm"] + counts["pq"])
            storage_keys = mod.get("storage_keys") or (
                ([embedded_meta["storage_key"]] + list(embedded_meta.get("legacy_storage_keys", [])))
                if embedded_meta else [f"frs_{course_slug}_{slug}_{ver}"]
            )
            quizzes = extract_js_array_from_html(raw_src_html, "QUIZ_ITEMS")
            feynmans = extract_js_array_from_html(raw_src_html, "FEYNMAN_ITEMS")

        hub_modules.append({
            "num": num,
            "name": mod["name"],
            "ver": ver,
            "slug": slug,
            "out_file": out_file,
            "tags": mod.get("tags", []),
            "counts": counts,
            "non_fc_tiers": non_fc_tiers,
            "total": total,
            "storage_keys": storage_keys,
            "icon_asset": icon_asset,
        })
        daily_modules.append({
            "id": slug,
            "num": num,
            "name": mod["name"],
            "storageKey": storage_keys[0],
            "quizzes": quizzes,
            "feynmans": feynmans,
        })

    # Render daily.html & mock.html
    if daily_enabled:
        daily_path = out_dir / "daily.html"
        daily_path.write_text(render_daily_html(cfg, daily_modules, theme_key, plan_key, accent), encoding="utf-8")
        written.append((daily_path, "daily.html"))
    if mock_enabled:
        mock_path = out_dir / "mock.html"
        mock_path.write_text(render_mock_html(cfg, daily_modules, theme_key, plan_key, accent), encoding="utf-8")
        written.append((mock_path, "mock.html"))

    # Render hub index.html
    index_html = render_index_html(
        cfg, hub_modules, cfg.get("upcoming", []), theme_key, plan_key, accent,
        daily_enabled=daily_enabled, mock_enabled=mock_enabled, sync_enabled=sync_enabled,
    )
    frs.validate_html_qa(index_html, "index.html")
    index_path = out_dir / "index.html"
    index_path.write_text(index_html, encoding="utf-8")
    written.insert(0, (index_path, "index.html"))

    # Create POSIX flat deploy ZIP with CRC integrity check
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fpath, arcname in written:
            zf.write(fpath, arcname=arcname.replace("\\", "/"))
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"ZIP CRC verification failed on: {bad}"

    print("\n" + "=" * 58)
    print(f"[OK] Static review site v2.0 bundled & verified: {out_dir}")
    print(f"[ACCENT] {accent['name']} (Light {accent['light']} / Dark {accent['dark']})")
    print(f"[ZIP] Upload-ready archive: {zip_path} ({zip_path.stat().st_size:,} bytes)")
    for fpath, arcname in written:
        print(f"   - {arcname:24s}: {fpath.stat().st_size:,} bytes")
    print("=" * 58)


if __name__ == "__main__":
    main()
