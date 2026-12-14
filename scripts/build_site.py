# -*- coding: utf-8 -*-
"""
Universal Static Review Hub Packager (Skinless 70/22/8 Light/Dark + Optional Art Slot)
Part of `feynman-review-site` Agent Skill.

Capabilities:
1. Read `course_config.json` and bundle all modules into a versioned static site
   directory (`site_deploy_<ver>/`) plus an upload-ready `.zip` archive (never
   overwrites existing versions unless `--overwrite` is passed).
2. Auto-compile any module with `data_file` via `build_module_html.py` (or reuse
   pre-built `src_file`), auto-extracting card counts and `localStorage` keys.
3. Generate a clean 70/22/8 Bone-Paper Light + Deep Charcoal Dark hub (`index.html`)
   with a synced Apple liquid-glass sun/moon toggle pill, zero-flash pre-paint theme
   hydration, anti-orphan nowrap tag rows, and live per-module progress tracking.
4. Support an optional `icon` field per module (transparent PNG/WebP, e.g., generated
   with `constructivist-medical-atlas`) that enables the progressive liquid-glass veil
   layout automatically while keeping skinless cards full-width by default.

Usage:
  python scripts/build_site.py "./course_config.json" --version v1
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_module_html as bmh  # noqa: E402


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

    # Ensure pre-paint theme script exists even if source HTML came from an older template
    if "dataset.theme" not in html:
        tscript = (
            f'  <script>(function(){{try{{var t=localStorage.getItem({json.dumps(theme_key)});'
            'if(t==="dark"||t==="light"){document.documentElement.dataset.theme=t;}'
            'else if(window.matchMedia&&window.matchMedia("(prefers-color-scheme: dark)").matches){'
            'document.documentElement.dataset.theme="dark";}}catch(e){}}})();</script>\n'
        )
        html = html.replace("  <title>", tscript + "  <title>", 1)
    return html


def render_index_html(cfg: dict, modules: list, upcoming: list, theme_key: str) -> str:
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

    modules_json = json.dumps(modules, ensure_ascii=False, indent=2).replace("</", "<\\/")
    upcoming_json = json.dumps(upcoming, ensure_ascii=False).replace("</", "<\\/")
    theme_key_json = json.dumps(theme_key, ensure_ascii=False)
    labels_json = json.dumps({
        "fc": mode_labels.get("flashcard_short", "闪卡"),
        "fm": mode_labels.get("feynman_short", "费曼"),
        "pq": mode_labels.get("quiz_short", "题库"),
    }, ensure_ascii=False)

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
    /* 2+1 Editorial Palette: 70% Bone Paper #F3F1EC / 22% Charcoal Ink #191C22 / 8% Signal Vermilion #D64531 */
    :root,
    :root[data-theme="light"] {{
      --page-bg: #F3F1EC;
      --surface: #FCFBF8;
      --fg: #191C22;
      --muted: #5C6573;
      --border: rgba(25, 28, 34, 0.085);
      --secondary: #EAE6DE;
      --accent: #D64531;
      --success: #15803D;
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
      --accent: #EF6B58;
      --success: #4ADE80;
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

    *, *::before, *::after {{
      box-sizing: border-box;
      -webkit-tap-highlight-color: transparent;
    }}

    html, body {{
      margin: 0;
      padding: 0;
      background: var(--page-bg);
      color: var(--fg);
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Segoe UI", Roboto, sans-serif;
      -webkit-font-smoothing: antialiased;
      min-height: 100vh;
      min-height: 100dvh;
      transition: background 0.22s ease, color 0.22s ease;
    }}

    .wrap {{
      max-width: 512px;
      margin: 0 auto;
      padding: calc(14px + env(safe-area-inset-top)) 14px calc(28px + env(safe-area-inset-bottom));
      display: flex;
      flex-direction: column;
      gap: 13px;
    }}

    .top-util {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 0 2px;
    }}

    .theme-pill {{
      position: relative;
      width: 58px;
      height: 30px;
      padding: 0;
      border-radius: 999px;
      border: 1px solid var(--tgl-track-bd);
      background: var(--tgl-track-bg);
      box-shadow: var(--tgl-track-sh);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      display: inline-flex;
      align-items: center;
      justify-content: space-between;
      cursor: pointer;
      outline: none;
      flex-shrink: 0;
      transition: background 0.24s ease, border-color 0.24s ease, box-shadow 0.24s ease;
    }}
    .theme-pill:active {{
      transform: scale(0.96);
    }}
    .theme-thumb {{
      position: absolute;
      top: 2px;
      left: 2px;
      width: 24px;
      height: 24px;
      border-radius: 999px;
      background: var(--tgl-thumb-bg);
      box-shadow: var(--tgl-thumb-sh);
      backdrop-filter: blur(6px);
      -webkit-backdrop-filter: blur(6px);
      transition: transform 0.28s cubic-bezier(0.34, 1.32, 0.64, 1), background 0.22s ease, box-shadow 0.22s ease;
      pointer-events: none;
    }}
    :root[data-theme="dark"] .theme-thumb {{
      transform: translateX(28px);
    }}
    .theme-slot {{
      position: relative;
      z-index: 1;
      width: 28px;
      height: 28px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      pointer-events: none;
    }}
    .theme-slot svg {{
      width: 14px;
      height: 14px;
      display: block;
      transition: color 0.22s ease, opacity 0.22s ease, transform 0.25s ease;
    }}
    .slot-sun {{ color: var(--tgl-icon-active); }}
    .slot-moon {{ color: var(--tgl-icon-idle); }}
    :root[data-theme="dark"] .slot-sun {{ color: var(--tgl-icon-idle); }}
    :root[data-theme="dark"] .slot-moon {{ color: var(--tgl-icon-active); }}
    .slot-moon .moon-fill {{
      fill: transparent;
      transition: fill 0.22s ease;
    }}
    :root[data-theme="dark"] .slot-moon .moon-fill {{
      fill: currentColor;
    }}

    .hero {{
      padding: 0 2px 2px;
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 10px;
    }}
    .hero-title {{
      font-size: 21px;
      font-weight: 700;
      letter-spacing: -0.02em;
      line-height: 1.25;
    }}
    .hero-sub {{
      margin-top: 4px;
      font-size: 12px;
      color: var(--muted);
    }}
    .hero-pill {{
      flex-shrink: 0;
      font-size: 11px;
      font-weight: 600;
      color: var(--fg);
      background: var(--secondary);
      padding: 4.5px 10px;
      border-radius: 999px;
      font-variant-numeric: tabular-nums;
    }}

    .list {{
      display: flex;
      flex-direction: column;
      gap: 11px;
    }}

    .sys-card {{
      position: relative;
      display: block;
      text-decoration: none;
      color: var(--fg);
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 15px 15px 13px;
      box-shadow: var(--shadow), inset 0 1px 0 var(--glass-rim);
      overflow: hidden;
      isolation: isolate;
      transition: transform 0.12s ease, border-color 0.15s ease, background 0.22s ease;
    }}
    .sys-card:active {{
      transform: scale(0.985);
    }}

    /* Optional art skin layers (only rendered when module provides `icon`) */
    .art-layer {{
      position: absolute;
      z-index: 1;
      pointer-events: none;
      right: 16px;
      top: 50%;
      transform: translateY(-60%);
      width: 116px;
      height: 114px;
      display: flex;
      align-items: center;
      justify-content: center;
      opacity: 0.95;
      -webkit-mask-image:
        linear-gradient(96deg, transparent 0%, rgba(0,0,0,0.55) 12%, #000 30%),
        linear-gradient(180deg, #000 0%, #000 66%, rgba(0,0,0,0.18) 92%, transparent 100%);
      -webkit-mask-composite: source-in;
      mask-image:
        linear-gradient(96deg, transparent 0%, rgba(0,0,0,0.55) 12%, #000 30%),
        linear-gradient(180deg, #000 0%, #000 66%, rgba(0,0,0,0.18) 92%, transparent 100%);
      mask-composite: intersect;
    }}
    .art-layer img {{
      width: 100%;
      height: 100%;
      object-fit: contain;
      display: block;
    }}
    .veil-layer {{
      position: absolute;
      inset: 0;
      z-index: 2;
      pointer-events: none;
      backdrop-filter: blur(6px) saturate(118%);
      -webkit-backdrop-filter: blur(6px) saturate(118%);
      background:
        linear-gradient(95deg,
          rgba(var(--glass-rgb), 0.92) 0%,
          rgba(var(--glass-rgb), 0.72) 55%,
          rgba(var(--glass-rgb), 0.08) 72%,
          rgba(var(--glass-rgb), 0.00) 84%
        ),
        linear-gradient(0deg,
          rgba(var(--glass-rgb), 0.96) 0%,
          rgba(var(--glass-rgb), 0.84) 26%,
          rgba(var(--glass-rgb), 0.18) 44%,
          rgba(var(--glass-rgb), 0.00) 58%
        );
      -webkit-mask-image:
        radial-gradient(ellipse 96px 58px at 78% 36%, transparent 0%, rgba(0,0,0,0.18) 66%, #000 100%);
      mask-image:
        radial-gradient(ellipse 96px 58px at 78% 36%, transparent 0%, rgba(0,0,0,0.18) 66%, #000 100%);
    }}

    .card-body {{
      position: relative;
      z-index: 3;
    }}
    .sys-top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .sys-left {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }}
    .sys-num {{
      font-size: 11px;
      font-weight: 700;
      color: var(--num-fg);
      background: var(--num-bg);
      padding: 3px 7px;
      border-radius: 6px;
      font-variant-numeric: tabular-nums;
      letter-spacing: 0.03em;
    }}
    .sys-name {{
      font-size: 16.5px;
      font-weight: 700;
      letter-spacing: -0.01em;
    }}
    .sys-ver {{
      font-size: 11px;
      color: var(--muted);
      font-weight: 500;
    }}
    .sys-right {{
      display: flex;
      align-items: center;
      gap: 6px;
      flex-shrink: 0;
    }}
    .badge-err {{
      font-size: 11px;
      font-weight: 600;
      color: var(--accent);
      background: color-mix(in srgb, var(--surface) 78%, transparent);
      border: 1px solid color-mix(in srgb, var(--accent) 28%, transparent);
      padding: 2.5px 8px;
      border-radius: 999px;
      font-variant-numeric: tabular-nums;
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
    }}
    .sys-arrow {{
      font-size: 18px;
      color: var(--muted);
      line-height: 1;
    }}

    .sys-sub {{
      margin-top: 8px;
      font-size: 12.5px;
      line-height: 1.56;
      color: var(--muted);
    }}
    .sys-card.has-skin .sys-sub {{
      max-width: 61%;
      min-height: 37.5px;
      font-size: 12px;
    }}
    .nw {{ white-space: nowrap; }}
    .dot {{ opacity: 0.65; }}

    .sys-meta {{
      margin-top: 13px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 11.5px;
      color: var(--muted);
      font-variant-numeric: tabular-nums;
    }}
    .sys-pct {{
      font-weight: 600;
      color: var(--fg);
    }}
    .bar-track {{
      margin-top: 6px;
      height: 3.5px;
      border-radius: 999px;
      background: var(--secondary);
      overflow: hidden;
    }}
    .bar-fill {{
      height: 100%;
      width: 0%;
      border-radius: 999px;
      background: var(--bar-fill);
      transition: width 0.3s ease;
    }}
    .bar-fill.done {{ background: var(--success); }}

    .upcoming {{
      margin-top: 2px;
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      align-items: center;
    }}
    .up-label {{
      font-size: 11.5px;
      color: var(--muted);
      margin-right: 2px;
    }}
    .up-chip {{
      font-size: 11.5px;
      color: var(--muted);
      background: var(--secondary);
      padding: 5px 10px;
      border-radius: 999px;
      opacity: 0.72;
    }}
    .foot {{
      margin-top: 6px;
      text-align: center;
      font-size: 11px;
      line-height: 1.6;
      color: var(--muted);
      opacity: 0.82;
    }}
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
            <line x1="12" y1="2.8" x2="12" y2="5.1" />
            <line x1="12" y1="18.9" x2="12" y2="21.2" />
            <line x1="2.8" y1="12" x2="5.1" y2="12" />
            <line x1="18.9" y1="12" x2="21.2" y2="12" />
            <line x1="5.5" y1="5.5" x2="7.1" y2="7.1" />
            <line x1="16.9" y1="16.9" x2="18.5" y2="18.5" />
            <line x1="18.5" y1="5.5" x2="16.9" y2="7.1" />
            <line x1="7.1" y1="16.9" x2="5.5" y2="18.5" />
          </svg>
        </span>
        <span class="theme-slot slot-moon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path class="moon-fill" d="M20.2 14.8A8.3 8.3 0 1 1 9.2 3.8a6.6 6.6 0 0 0 11 11z" />
          </svg>
        </span>
      </button>
      <span id="total-pill" class="hero-pill"></span>
    </div>

    <header class="hero">
      <div>
        <div class="hero-title">{course_title}</div>
        <div class="hero-sub">{course_subtitle}</div>
      </div>
    </header>

    <main id="sys-list" class="list"></main>

    <section id="upcoming-row" class="upcoming"></section>

    <footer class="foot">{footer_note}</footer>
  </div>

  <script>
    const MODULES = {modules_json};
    const UPCOMING = {upcoming_json};
    const THEME_KEY = {theme_key_json};
    const LABELS = {labels_json};

    function escapeHtml(s) {{
      return String(s == null ? '' : s)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');
    }}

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

    function readProgress(keys) {{
      try {{
        for (const k of keys) {{
          const raw = localStorage.getItem(k);
          if (raw) {{
            const obj = JSON.parse(raw);
            return {{
              mastered: Array.isArray(obj.mastered) ? obj.mastered.length : 0,
              wrong: Array.isArray(obj.wrong) ? obj.wrong.length : 0
            }};
          }}
        }}
      }} catch (e) {{}}
      return {{ mastered: 0, wrong: 0 }};
    }}

    function renderTags(tags) {{
      return (tags || []).map(function (t, idx) {{
        var sep = idx < tags.length - 1 ? '<span class="dot"> ·</span>' : '';
        return '<span class="nw">' + escapeHtml(t) + sep + '</span>';
      }}).join(' ');
    }}

    function render() {{
      const listEl = document.getElementById('sys-list');
      let sumMastered = 0;
      let sumTotal = 0;

      listEl.innerHTML = MODULES.map(function (m) {{
        const p = readProgress(m.storage_keys);
        const pct = m.total ? Math.min(100, Math.round((p.mastered / m.total) * 100)) : 0;
        sumMastered += p.mastered;
        sumTotal += m.total;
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
                ${{p.wrong > 0 ? `<span class="badge-err">错题 ${{p.wrong}}</span>` : ''}}
                <span class="sys-arrow">›</span>
              </div>
            </div>
            <div class="sys-sub">${{renderTags(m.tags)}}</div>
            <div class="sys-meta">
              <span>${{LABELS.fc}} ${{m.counts.fc}} · ${{LABELS.fm}} ${{m.counts.fm}} · ${{LABELS.pq}} ${{m.counts.pq}}</span>
              <span class="sys-pct">${{p.mastered}}/${{m.total}} (${{pct}}%)</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill ${{pct === 100 ? 'done' : ''}}" style="width:${{pct}}%"></div>
            </div>
          </div>
        </a>`;
      }}).join('');

      document.getElementById('total-pill').textContent =
        sumMastered > 0 ? `总已过 ${{sumMastered}}/${{sumTotal}}` : `共 ${{sumTotal}} 题`;

      const upEl = document.getElementById('upcoming-row');
      if (UPCOMING.length === 0) {{
        upEl.style.display = 'none';
      }} else {{
        upEl.style.display = '';
        upEl.innerHTML = '<span class="up-label">待上线：</span>' +
          UPCOMING.map(function (u) {{ return `<span class="up-chip">${{escapeHtml(u)}}</span>`; }}).join('');
      }}
    }}

    render();
    window.addEventListener('pageshow', render);
  </script>
</body>
</html>
"""


def verify_html_file(path: Path):
    html = path.read_text(encoding="utf-8-sig")
    ext_urls = re.findall(r"https?://[^\s\"'<>]+", html)
    assert not ext_urls, f"External URLs found in {path.name}: {ext_urls}"
    scripts = re.findall(r"<script>([\s\S]*?)</script>", html)
    assert scripts, f"No inline <script> blocks found in {path.name}"
    for idx, code in enumerate(scripts):
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(code)
            tmp_js = tf.name
        try:
            proc = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
            if proc.returncode != 0:
                raise RuntimeError(f"JS syntax error in {path.name} <script> #{idx + 1}:\n{proc.stderr}")
        except FileNotFoundError:
            break
        finally:
            if os.path.exists(tmp_js):
                os.remove(tmp_js)


def main():
    parser = argparse.ArgumentParser(description="Bundle modules into an offline static review site + ZIP")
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
                course_slug_override=course_slug,
                tiers_override=cfg.get("tiers"),
                mode_labels_override=cfg.get("mode_labels"),
                overwrite=True,
            )
            src_html_path = target_html

        assert src_html_path and src_html_path.exists(), (
            f"Module '{slug}' has neither an existing `src_file` nor a `data_file` to compile."
        )

        # Optional skin icon support (compatible with constructivist-medical-atlas)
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

        # Copy module HTML into deploy folder with injected home button
        dst_html = out_dir / out_file
        raw_src_html = src_html_path.read_text(encoding="utf-8-sig")
        injected = inject_home_link_and_sync(raw_src_html, theme_key)
        dst_html.write_text(injected, encoding="utf-8")
        verify_html_file(dst_html)
        written.append((dst_html, out_file))

        # Resolve counts & storage keys automatically (build stats > FRS_META comment > manual config)
        meta_match = re.search(r"<!--\s*FRS_META:(\{.*?\})\s*-->", raw_src_html)
        embedded_meta = json.loads(meta_match.group(1)) if meta_match else None
        if built_stats:
            counts = built_stats["counts"]
            total = built_stats["total"]
            storage_keys = [built_stats["storage_key"]] + list(built_stats["legacy_storage_keys"])
        elif embedded_meta:
            counts = mod.get("counts") or embedded_meta["counts"]
            total = mod.get("total") or embedded_meta["total"]
            storage_keys = mod.get("storage_keys") or (
                [embedded_meta["storage_key"]] + list(embedded_meta.get("legacy_storage_keys", []))
            )
        else:
            counts = mod.get("counts", {"fc": 0, "fm": 0, "pq": 0})
            total = mod.get("total", counts["fc"] + counts["fm"] + counts["pq"])
            storage_keys = mod.get("storage_keys") or [f"frs_{course_slug}_{slug}_{ver}"]

        hub_modules.append({
            "num": num,
            "name": mod["name"],
            "ver": ver,
            "slug": slug,
            "out_file": out_file,
            "tags": mod.get("tags", []),
            "counts": counts,
            "total": total,
            "storage_keys": storage_keys,
            "icon_asset": icon_asset,
        })

    # Render hub index.html
    index_path = out_dir / "index.html"
    index_path.write_text(
        render_index_html(cfg, hub_modules, cfg.get("upcoming", []), theme_key),
        encoding="utf-8",
    )
    verify_html_file(index_path)
    written.insert(0, (index_path, "index.html"))

    # Create flat deploy ZIP
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fpath, arcname in written:
            zf.write(fpath, arcname=arcname)

    print("\n" + "=" * 58)
    print(f"[OK] Static review site bundled & verified: {out_dir}")
    print(f"[ZIP] Upload-ready archive: {zip_path} ({zip_path.stat().st_size:,} bytes)")
    for fpath, arcname in written:
        print(f"   - {arcname:24s}: {fpath.stat().st_size:,} bytes")
    print("=" * 58)


if __name__ == "__main__":
    main()
