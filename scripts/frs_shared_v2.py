# -*- coding: utf-8 -*-
"""
Shared v2.0 visual/motion/celebration/QA utilities for `feynman-review-site`.
Zero external CDN dependencies. All CSS/JS generated here are pure vanilla offline code.
"""

import json
import re
import subprocess
import tempfile
from pathlib import Path

ACCENT_PRESETS = {
    "vermilion": {
        "name": "Signal Vermilion",
        "light": "#D64531",
        "light_deep": "#9A2B1D",
        "light_soft": "rgba(214, 69, 49, 0.10)",
        "dark": "#EF6B58",
        "dark_deep": "#A84133",
        "dark_soft": "rgba(239, 107, 88, 0.16)",
    },
    "mineral-blue": {
        "name": "Mineral Slate Blue",
        "light": "#2B547E",
        "light_deep": "#1B3856",
        "light_soft": "rgba(43, 84, 126, 0.11)",
        "dark": "#7AA2D4",
        "dark_deep": "#496D9B",
        "dark_soft": "rgba(122, 162, 212, 0.17)",
    },
    "terracotta": {
        "name": "Warm Terracotta",
        "light": "#CE5928",
        "light_deep": "#923713",
        "light_soft": "rgba(206, 89, 40, 0.10)",
        "dark": "#E87C4C",
        "dark_deep": "#A14E2A",
        "dark_soft": "rgba(232, 124, 76, 0.16)",
    },
    "sage": {
        "name": "Botanical Sage",
        "light": "#2F6B57",
        "light_deep": "#1D4638",
        "light_soft": "rgba(47, 107, 87, 0.11)",
        "dark": "#6EAE8C",
        "dark_deep": "#3E6E54",
        "dark_soft": "rgba(110, 174, 140, 0.17)",
    },
    "indigo": {
        "name": "Archival Indigo",
        "light": "#3B4D8F",
        "light_deep": "#253263",
        "light_soft": "rgba(59, 77, 143, 0.11)",
        "dark": "#8FA4E8",
        "dark_deep": "#5367AD",
        "dark_soft": "rgba(143, 164, 232, 0.17)",
    },
}


def _hex_to_rgb(hex_color: str):
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return (214, 69, 49)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _darken_hex(hex_color: str, factor: float = 0.70) -> str:
    r, g, b = _hex_to_rgb(hex_color)
    return f"#{int(r * factor):02X}{int(g * factor):02X}{int(b * factor):02X}"


def resolve_accent(cfg: dict) -> dict:
    preset_key = (cfg.get("accent_preset") or "vermilion").strip().lower()
    base = dict(ACCENT_PRESETS.get(preset_key, ACCENT_PRESETS["vermilion"]))
    if cfg.get("accent_light"):
        al = cfg["accent_light"].strip()
        r, g, b = _hex_to_rgb(al)
        base["light"] = al
        base["light_deep"] = _darken_hex(al, 0.70)
        base["light_soft"] = f"rgba({r}, {g}, {b}, 0.11)"
    if cfg.get("accent_dark"):
        ad = cfg["accent_dark"].strip()
        r, g, b = _hex_to_rgb(ad)
        base["dark"] = ad
        base["dark_deep"] = _darken_hex(ad, 0.68)
        base["dark_soft"] = f"rgba({r}, {g}, {b}, 0.16)"
    return base


def get_micro_motion_css() -> str:
    return """
    /* === FRS v2.0 Restrained Micro-Motion & 340ms Mineral-Blue Feynman Sweep === */
    :root {
      --nr-spring: cubic-bezier(0.3, 1.45, 0.5, 1);
      --nr-ease-out: cubic-bezier(0.16, 1, 0.3, 1);
      --nr-fm-dur: 340ms;
      --nr-fm-ease: cubic-bezier(0.72, 0, 0.28, 1);
      --nr-rev-fg: #2B547E;
      --nr-rev-bg: rgba(43, 84, 126, 0.11);
      --nr-rev-line: rgba(43, 84, 126, 0.52);
      --nr-ylw-bg: #FEF08A;
      --nr-ylw-fg: #713F12;
      --nr-ylw-bd: #EAB308;
    }
    :root[data-theme="dark"] {
      --nr-rev-fg: #7AA2D4;
      --nr-rev-bg: rgba(122, 162, 212, 0.17);
      --nr-rev-line: rgba(122, 162, 212, 0.62);
      --nr-ylw-bg: rgba(250, 204, 21, 0.28);
      --nr-ylw-fg: #FEF08A;
      --nr-ylw-bd: rgba(250, 204, 21, 0.80);
    }

    .opt-btn, .bar-btn, .btn, .fp-btn, .icon-back, .tab-btn, .tier-btn,
    .mode-btn, .fm-reveal-btn, .fm-toggle, .cta-btn, .wrong-pill,
    .mock-pill, .nav-cta, .chip, .pace-pill, .sync-pill {
      transition:
        transform 0.24s var(--nr-spring),
        background-color 0.16s ease,
        border-color 0.16s ease,
        color 0.16s ease,
        box-shadow 0.18s ease,
        opacity 0.18s ease;
    }
    .opt-btn:not(:disabled):active {
      transform: scale(0.974) translateY(1.2px);
      box-shadow: inset 0 1px 3px rgba(25, 28, 34, 0.08);
      transition-duration: 0.07s;
      transition-timing-function: ease-out;
    }
    .bar-btn:not(:disabled):active, .btn:not(:disabled):active,
    .cta-btn:active, .wrong-pill:active, .mock-pill:active,
    .nav-cta:active, .chip:active, .pace-pill:active, .sync-pill:active {
      transform: scale(0.962) translateY(1.2px);
      transition-duration: 0.07s;
      transition-timing-function: ease-out;
    }
    .fp-btn:active, .icon-back:active, .tab-btn:active,
    .tier-btn:active, .mode-btn:active {
      transform: scale(0.93);
      transition-duration: 0.07s;
    }
    @media (hover: hover) {
      .opt-btn:not(:disabled):not(.correct):not(.wrong):not(.missed):not(.dim):hover {
        border-color: color-mix(in srgb, var(--fg) 28%, transparent);
        box-shadow: 0 2px 9px rgba(25, 28, 34, 0.06);
      }
    }
    .opt-btn:disabled:not(.correct):not(.wrong):not(.missed):not(.selected) {
      opacity: 0.56;
    }
    .compare-box {
      animation: nrSlideFadeIn 0.24s var(--nr-ease-out);
    }
    @keyframes nrSlideFadeIn {
      from { opacity: 0; transform: translateY(6px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .nr-fx-layer {
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 9998;
      overflow: hidden;
    }
    .nr-fx-ring {
      position: fixed;
      border-radius: 50%;
      border: 2px solid var(--success, #16a34a);
      box-sizing: border-box;
      pointer-events: none;
      will-change: transform, opacity;
    }
    .nr-fx-spark {
      position: fixed;
      pointer-events: none;
      will-change: transform, opacity;
    }

    /* 3-State Feynman Cloze: Mineral Slate Blue reveal + 340ms highlighter sweep */
    .cloze.revealed,
    .cloze-revealed:not(.soft-open) {
      color: var(--nr-rev-fg);
      font-weight: 700;
      padding: 1.5px 6px;
      margin: 0 1.5px;
      border-bottom: none;
      border-radius: 5px;
      background-color: transparent;
      background-image: linear-gradient(
        to top,
        var(--nr-rev-line) 0px,
        var(--nr-rev-line) 1.5px,
        var(--nr-rev-bg) 1.5px,
        var(--nr-rev-bg) 100%
      );
      background-repeat: no-repeat;
      background-position: left center;
      background-size: 100% 100%;
      -webkit-box-decoration-break: clone;
      box-decoration-break: clone;
    }
    .cloze.revealed.nr-sweep-rev,
    .cloze-revealed:not(.soft-open).nr-sweep-rev {
      animation: nrFmSweepReveal var(--nr-fm-dur) var(--nr-fm-ease) both;
    }
    @keyframes nrFmSweepReveal {
      0% {
        background-size: 0% 100%;
        color: color-mix(in srgb, var(--nr-rev-fg) 22%, transparent);
      }
      45% { color: var(--nr-rev-fg); }
      100% {
        background-size: 100% 100%;
        color: var(--nr-rev-fg);
      }
    }
    .cloze.wrong-mark,
    .cloze-yellow {
      color: var(--nr-ylw-fg);
      font-weight: 700;
      padding: 1.5px 6px;
      margin: 0 1.5px;
      border-radius: 5px;
      box-shadow: none;
      background-color: transparent;
      background-image:
        linear-gradient(
          to top,
          var(--nr-ylw-bd) 0px,
          var(--nr-ylw-bd) 1.8px,
          var(--nr-ylw-bg) 1.8px,
          var(--nr-ylw-bg) 100%
        ),
        linear-gradient(
          to top,
          var(--nr-rev-line) 0px,
          var(--nr-rev-line) 1.5px,
          var(--nr-rev-bg) 1.5px,
          var(--nr-rev-bg) 100%
        );
      background-repeat: no-repeat;
      background-position: left center, left center;
      background-size: 100% 100%, 100% 100%;
      -webkit-box-decoration-break: clone;
      box-decoration-break: clone;
    }
    .cloze.wrong-mark.nr-sweep-yellow,
    .cloze-yellow.nr-sweep-yellow {
      animation: nrFmSweepYellow var(--nr-fm-dur) var(--nr-fm-ease) both;
    }
    @keyframes nrFmSweepYellow {
      0% { background-size: 0% 100%, 100% 100%; }
      100% { background-size: 100% 100%, 100% 100%; }
    }
"""


def get_micro_motion_js() -> str:
    return """  <script id="frs-micro-motion-js">
  (function () {
    if (window.FRS_MICRO_MOTION_READY) return;
    window.FRS_MICRO_MOTION_READY = true;

    const isReduced = () =>
      !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    const hasWAAPI = (el) => !!(el && typeof el.animate === 'function');

    function getFxLayer() {
      let layer = document.getElementById('nr-fx-layer');
      if (!layer) {
        layer = document.createElement('div');
        layer.id = 'nr-fx-layer';
        layer.className = 'nr-fx-layer';
        layer.setAttribute('aria-hidden', 'true');
        document.body.appendChild(layer);
      }
      return layer;
    }

    function pulseHaptic(pattern) {
      if (isReduced()) return;
      try {
        if (navigator && typeof navigator.vibrate === 'function') navigator.vibrate(pattern);
      } catch (e) {}
    }

    function isDarkMode() {
      const t = document.documentElement.dataset.theme;
      if (t === 'dark') return true;
      if (t === 'light') return false;
      return !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    }

    function burstCorrect(btn, withSparks) {
      if (!btn) return;
      if (hasWAAPI(btn)) {
        btn.animate(
          [{ transform: 'scale(0.978)' }, { transform: 'scale(1.018)', offset: 0.44 }, { transform: 'scale(1)' }],
          { duration: 280, easing: 'cubic-bezier(0.16, 1, 0.3, 1)' }
        );
      }
      const keyEl = btn.querySelector('.opt-key');
      if (keyEl && hasWAAPI(keyEl)) {
        keyEl.animate(
          [{ transform: 'scale(0.78)' }, { transform: 'scale(1.28)', offset: 0.48 }, { transform: 'scale(1)' }],
          { duration: 340, easing: 'cubic-bezier(0.3, 1.45, 0.5, 1)' }
        );
      }
      if (!withSparks) return;

      const anchor = keyEl || btn;
      const rect = anchor.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const cx = keyEl ? (rect.left + rect.width * 0.5) : (rect.left + 26);
      const cy = rect.top + rect.height * 0.5;
      const layer = getFxLayer();

      const dark = isDarkMode();
      const cGreen = dark ? '#4ade80' : '#16a34a';
      const cMint = dark ? '#86efac' : '#22c55e';
      const cGold = dark ? '#E5BA5C' : '#C89B3C';

      const ring = document.createElement('span');
      ring.className = 'nr-fx-ring';
      const rSize = Math.max(24, Math.min(30, rect.height + 4));
      ring.style.width = rSize + 'px';
      ring.style.height = rSize + 'px';
      ring.style.left = (cx - rSize * 0.5) + 'px';
      ring.style.top = (cy - rSize * 0.5) + 'px';
      ring.style.borderColor = cGreen;
      layer.appendChild(ring);
      if (hasWAAPI(ring)) {
        const rAnim = ring.animate(
          [{ transform: 'scale(0.55)', opacity: 0.92 }, { transform: 'scale(2.35)', opacity: 0 }],
          { duration: 420, easing: 'cubic-bezier(0.2, 0.7, 0.3, 1)', fill: 'forwards' }
        );
        rAnim.onfinish = () => ring.remove();
      } else {
        setTimeout(() => ring.remove(), 420);
      }

      const count = 8;
      for (let i = 0; i < count; i++) {
        const spark = document.createElement('span');
        spark.className = 'nr-fx-spark';
        const isDot = (i % 2 === 0);
        const sz = isDot ? 6 : 5;
        spark.style.width = sz + 'px';
        spark.style.height = sz + 'px';
        spark.style.left = (cx - sz * 0.5) + 'px';
        spark.style.top = (cy - sz * 0.5) + 'px';
        spark.style.background = isDot ? (i % 4 === 0 ? cGreen : cMint) : cGold;
        spark.style.borderRadius = isDot ? '50%' : '1.5px';
        layer.appendChild(spark);

        const angle = (i / count) * Math.PI * 2 + 0.32;
        const dist = isDot ? 33 : 26;
        const dx = (Math.cos(angle) * dist).toFixed(1);
        const dy = (Math.sin(angle) * dist).toFixed(1);
        const rot = isDot ? '0deg' : '45deg';
        if (hasWAAPI(spark)) {
          const sAnim = spark.animate(
            [
              { transform: `translate(0px, 0px) rotate(${rot}) scale(1.1)`, opacity: 1 },
              { transform: `translate(${dx}px, ${dy}px) rotate(${rot}) scale(0.15)`, opacity: 0 }
            ],
            { duration: 460, delay: 16, easing: 'cubic-bezier(0.15, 0.75, 0.3, 1)', fill: 'forwards' }
          );
          sAnim.onfinish = () => spark.remove();
        } else {
          setTimeout(() => spark.remove(), 480);
        }
      }
      pulseHaptic(12);
    }

    function shakeWrong(btn) {
      if (!btn) return;
      if (hasWAAPI(btn)) {
        btn.animate(
          [
            { transform: 'translateX(0)' },
            { transform: 'translateX(-6.5px)', offset: 0.16 },
            { transform: 'translateX(6px)', offset: 0.36 },
            { transform: 'translateX(-4px)', offset: 0.56 },
            { transform: 'translateX(2.2px)', offset: 0.76 },
            { transform: 'translateX(0)' }
          ],
          { duration: 340, easing: 'ease-out' }
        );
      }
      const keyEl = btn.querySelector('.opt-key');
      if (keyEl && hasWAAPI(keyEl)) {
        keyEl.animate(
          [{ transform: 'scale(1)' }, { transform: 'scale(0.82)', offset: 0.38 }, { transform: 'scale(1)' }],
          { duration: 240, easing: 'ease-out' }
        );
      }
      pulseHaptic([14, 28, 14]);
    }

    function calmFocusCorrect(btn) {
      if (!btn || !hasWAAPI(btn)) return;
      btn.animate(
        [{ transform: 'scale(1)' }, { transform: 'scale(1.012)', offset: 0.45 }, { transform: 'scale(1)' }],
        { duration: 260, easing: 'cubic-bezier(0.16, 1, 0.3, 1)' }
      );
    }

    function popBadge(btn) {
      const keyEl = btn && btn.querySelector('.opt-key');
      if (keyEl && hasWAAPI(keyEl)) {
        keyEl.animate(
          [{ transform: 'scale(0.8)' }, { transform: 'scale(1.18)', offset: 0.55 }, { transform: 'scale(1)' }],
          { duration: 220, easing: 'cubic-bezier(0.3, 1.45, 0.5, 1)' }
        );
      }
    }

    function triggerClozeSweep(el, cls, delayMs) {
      el.classList.remove('nr-sweep-rev', 'nr-sweep-yellow');
      el.style.animationDelay = delayMs ? (delayMs + 'ms') : '';
      void el.offsetWidth;
      el.classList.add(cls);
    }

    let pendingCheck = null;
    function runPendingCheck() {
      const job = pendingCheck;
      if (!job) return;
      pendingCheck = null;
      try { job(); } catch (e) {}
    }

    document.addEventListener('click', function (ev) {
      const target = ev.target;
      if (!target || typeof target.closest !== 'function') return;

      const optBtn = target.closest('.opt-btn');
      if (optBtn) {
        const wasLocked =
          optBtn.disabled ||
          optBtn.classList.contains('correct') ||
          optBtn.classList.contains('wrong') ||
          optBtn.classList.contains('missed');
        if (wasLocked) return;
        const wasSelected = optBtn.classList.contains('selected');
        const listEl = optBtn.closest('.opt-list, .opts');
        pendingCheck = () => {
          if (optBtn.classList.contains('correct')) {
            burstCorrect(optBtn, true);
          } else if (optBtn.classList.contains('wrong')) {
            shakeWrong(optBtn);
            if (listEl) listEl.querySelectorAll('.opt-btn.correct').forEach(calmFocusCorrect);
          } else if (!wasSelected && optBtn.classList.contains('selected')) {
            popBadge(optBtn);
          }
        };
        setTimeout(runPendingCheck, 0);
        return;
      }

      const subBtn = target.closest('#btn-submit-multi, #pq-submit');
      if (subBtn && !subBtn.disabled) {
        const listEl = document.querySelector('#opt-list, #pq-opts');
        if (!listEl) return;
        const prevSelected = new Set(Array.from(listEl.querySelectorAll('.opt-btn.selected')));
        pendingCheck = () => {
          const wrongs = Array.from(listEl.querySelectorAll('.opt-btn.wrong'));
          const missed = Array.from(listEl.querySelectorAll('.opt-btn.missed'));
          const corrects = Array.from(listEl.querySelectorAll('.opt-btn.correct'));
          const missedInDaily = corrects.filter(b => !prevSelected.has(b));
          const isAllRight = wrongs.length === 0 && missed.length === 0 && missedInDaily.length === 0 && corrects.length > 0;
          if (isAllRight) {
            corrects.forEach((b, i) => burstCorrect(b, i === 0));
          } else {
            wrongs.forEach(shakeWrong);
            if (wrongs.length === 0) {
              (missed.length ? missed : missedInDaily).forEach(shakeWrong);
            } else {
              corrects.forEach(calmFocusCorrect);
            }
          }
        };
        setTimeout(runPendingCheck, 0);
        return;
      }

      const clozeEl = target.closest('.cloze, [data-cloze]');
      if (clozeEl) {
        const wasMasked = clozeEl.classList.contains('masked') || clozeEl.classList.contains('cloze-hidden');
        const wasRevealed = clozeEl.classList.contains('revealed') || clozeEl.classList.contains('cloze-revealed');
        pendingCheck = () => {
          const nowRevealed = clozeEl.classList.contains('revealed') || (clozeEl.classList.contains('cloze-revealed') && !clozeEl.classList.contains('soft-open'));
          const nowYellow = clozeEl.classList.contains('wrong-mark') || clozeEl.classList.contains('cloze-yellow');
          if (wasMasked && nowRevealed) triggerClozeSweep(clozeEl, 'nr-sweep-rev', 0);
          else if (wasRevealed && nowYellow) {
            triggerClozeSweep(clozeEl, 'nr-sweep-yellow', 0);
            pulseHaptic(10);
          }
        };
        setTimeout(runPendingCheck, 0);
        return;
      }

      const revAllBtn = target.closest('#fm-reveal-all, #toggle-all-cloze');
      if (revAllBtn) {
        const container = document.querySelector('#fm-body, #cloze-body');
        if (!container) return;
        const prevMasked = Array.from(container.querySelectorAll('.cloze.masked, .cloze-hidden'));
        if (!prevMasked.length) return;
        pendingCheck = () => {
          let seq = 0;
          prevMasked.forEach(el => {
            const nowRevealed = el.classList.contains('revealed') || (el.classList.contains('cloze-revealed') && !el.classList.contains('soft-open'));
            if (nowRevealed) {
              triggerClozeSweep(el, 'nr-sweep-rev', Math.min(seq * 26, 220));
              seq++;
            }
          });
        };
        setTimeout(runPendingCheck, 0);
      }
    }, true);

    document.addEventListener('click', runPendingCheck, false);
    window.FRS_MICRO_MOTION = { burstCorrect, shakeWrong, calmFocusCorrect, triggerClozeSweep };
  })();
  </script>"""


def get_confetti_css() -> str:
    return """
    /* === FRS v2.0 Constructivist Paper-Ribbon Confetti (Zero-CDN) === */
    .nr-confetti-canvas {
      position: fixed;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 9990;
    }
    .nr-celebrate-toast {
      position: fixed;
      left: 50%;
      bottom: calc(28px + env(safe-area-inset-bottom));
      transform: translateX(-50%) translateY(14px) scale(0.92);
      z-index: 9995;
      pointer-events: none;
      opacity: 0;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 8px 15px 8px 12px;
      border-radius: 999px;
      background: rgba(252, 251, 248, 0.84);
      backdrop-filter: blur(18px) saturate(165%);
      -webkit-backdrop-filter: blur(18px) saturate(165%);
      border: 1px solid rgba(255, 255, 255, 0.92);
      box-shadow: 0 10px 30px rgba(25, 28, 34, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.65);
      color: #191C22;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.01em;
      white-space: nowrap;
      transition: transform 0.42s cubic-bezier(0.22, 1.32, 0.36, 1), opacity 0.28s ease;
    }
    .nr-celebrate-toast.nr-in-mod {
      bottom: calc(134px + env(safe-area-inset-bottom));
    }
    :root[data-theme="dark"] .nr-celebrate-toast {
      background: rgba(26, 29, 35, 0.86);
      border-color: rgba(255, 255, 255, 0.16);
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.46), inset 0 1px 0 rgba(255, 255, 255, 0.12);
      color: #F0EFEA;
    }
    .nr-celebrate-toast.show {
      opacity: 1;
      transform: translateX(-50%) translateY(0) scale(1);
    }
    .nr-celebrate-toast .nr-ck {
      width: 17px;
      height: 17px;
      border-radius: 50%;
      background: #16a34a;
      color: #fff;
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }
    :root[data-theme="dark"] .nr-celebrate-toast .nr-ck {
      background: #4ade80;
      color: #0D1410;
    }
"""


def get_confetti_js(plan_key: str, accent: dict, in_module: bool = False) -> str:
    pal_light = [
        {"f": accent["light"], "b": accent["light_deep"], "w": 0.38},
        {"f": "#CFA04B", "b": "#936B28", "w": 0.22, "foil": "#FBEBC0"},
        {"f": "#DDD2BD", "b": "#B7A88E", "w": 0.16},
        {"f": "#1F242C", "b": "#3C434F", "w": 0.13},
        {"f": "#4A7E64", "b": "#2E5642", "w": 0.11},
    ]
    pal_dark = [
        {"f": accent["dark"], "b": accent["dark_deep"], "w": 0.38},
        {"f": "#E6BE73", "b": "#9A7836", "w": 0.22, "foil": "#FFF3CE"},
        {"f": "#EAE6DD", "b": "#ACA699", "w": 0.16},
        {"f": "#434C5E", "b": "#282E3A", "w": 0.13},
        {"f": "#6EAE8C", "b": "#3E6E54", "w": 0.11},
    ]
    return f"""  <script id="frs-confetti-js">
  (function () {{
    'use strict';
    if (window.FRS_CELEBRATE) return;
    var PLAN_KEY = {json.dumps(plan_key, ensure_ascii=False)};
    var IN_MOD = {'true' if in_module else 'false'};
    var PAL_LIGHT = {json.dumps(pal_light, ensure_ascii=False)};
    var PAL_DARK = {json.dumps(pal_dark, ensure_ascii=False)};

    var activeCanvas = null, activeRaf = 0, activeResize = null, toastEl = null, toastTimer = 0;

    function todayStr() {{
      var d = new Date();
      return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    }}
    function rand(a, b) {{ return a + Math.random() * (b - a); }}
    function pickColor(pal) {{
      var r = Math.random(), acc = 0;
      for (var i = 0; i < pal.length; i++) {{ acc += pal[i].w; if (r <= acc) return pal[i]; }}
      return pal[0];
    }}
    function cleanupCanvas() {{
      if (activeRaf) {{ cancelAnimationFrame(activeRaf); activeRaf = 0; }}
      if (activeResize) {{ window.removeEventListener('resize', activeResize); activeResize = null; }}
      if (activeCanvas && activeCanvas.parentNode) activeCanvas.parentNode.removeChild(activeCanvas);
      activeCanvas = null;
    }}
    function showToast(label) {{
      if (!toastEl) {{
        toastEl = document.createElement('div');
        toastEl.className = 'nr-celebrate-toast' + (IN_MOD ? ' nr-in-mod' : '');
        toastEl.innerHTML = '<span class="nr-ck"><svg viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="2.2 6.4 4.9 9 9.8 3.2"/></svg></span><span class="nr-txt"></span>';
        document.body.appendChild(toastEl);
      }}
      toastEl.querySelector('.nr-txt').textContent = label || '今日已达标';
      toastEl.classList.remove('show');
      void toastEl.offsetWidth;
      toastEl.classList.add('show');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(function () {{ if (toastEl) toastEl.classList.remove('show'); }}, 2400);
    }}

    function launchConfetti(opts) {{
      opts = opts || {{}};
      var reduced = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
      var gentle = reduced && !opts.manual;
      var scale = typeof opts.scale === 'number' ? opts.scale : 1.0;
      var isDark = document.documentElement.dataset.theme === 'dark';
      var pal = isDark ? PAL_DARK : PAL_LIGHT;

      showToast(opts.label || '今日已达标');
      if (!gentle && navigator && typeof navigator.vibrate === 'function') {{
        try {{ navigator.vibrate([16, 48, 22]); }} catch (e) {{}}
      }}

      cleanupCanvas();
      var canvas = document.createElement('canvas');
      canvas.className = 'nr-confetti-canvas';
      canvas.setAttribute('aria-hidden', 'true');
      document.body.appendChild(canvas);
      activeCanvas = canvas;
      var ctx = canvas.getContext('2d');
      var W = 0, H = 0, dpr = 1;
      function resize() {{
        var nw = window.innerWidth, nh = window.innerHeight;
        if (nw === W && nh === H) return;
        W = nw; H = nh;
        dpr = Math.min(window.devicePixelRatio || 1, 2);
        canvas.width = Math.round(W * dpr);
        canvas.height = Math.round(H * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }}
      resize();
      activeResize = resize;
      window.addEventListener('resize', resize);

      var ox = Math.max(18, Math.min(W * 0.08, 42));
      var oy = H - (IN_MOD ? 92 : 32);
      var speedScale = Math.sqrt(Math.max(0.75, Math.min(1.25, H / 780)));

      var nRibbons = Math.max(3, Math.round((gentle ? 5 : 8) * scale));
      var nPieces = Math.max(18, Math.round((gentle ? 34 : 66) * scale));
      var nFlecks = Math.max(6, Math.round((gentle ? 8 : 18) * scale));

      var ribbons = [], pieces = [], flecks = [];
      for (var i = 0; i < nRibbons; i++) {{
        var ang = rand(-1.32, -0.52);
        var spd = rand(680, 1020) * speedScale;
        var col = pickColor(pal);
        var segs = [];
        for (var s = 0; s < 14; s++) segs.push({{ x: ox, y: oy }});
        ribbons.push({{
          x: ox, y: oy, vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd,
          col: col, w: rand(4.5, 7.5), phase: rand(0, Math.PI * 2),
          freq: rand(5.5, 9.0) * (gentle ? 0.55 : 1), amp: rand(12, 22),
          segs: segs, life: 0, maxLife: rand(2.5, 3.4)
        }});
      }}
      var shapes = ['strip', 'para', 'arc', 'disc'];
      for (var j = 0; j < nPieces; j++) {{
        var a2 = rand(-1.42, -0.34);
        var sp2 = rand(480, 980) * speedScale;
        pieces.push({{
          x: ox + rand(-10, 14), y: oy + rand(-10, 10),
          vx: Math.cos(a2) * sp2, vy: Math.sin(a2) * sp2,
          col: pickColor(pal), shape: shapes[j % 4],
          w: rand(6, 13), h: rand(4, 9),
          rot: rand(0, Math.PI * 2), vrot: rand(-7, 7) * (gentle ? 0.55 : 1),
          tilt: rand(0, Math.PI * 2), vtilt: rand(6, 12) * (gentle ? 0.55 : 1),
          sway: rand(0, Math.PI * 2), swaySpd: rand(2.5, 5.0),
          drag: rand(0.955, 0.976), g: rand(410, 560),
          life: 0, maxLife: rand(2.4, 3.6)
        }});
      }}
      for (var k = 0; k < nFlecks; k++) {{
        var a3 = rand(-1.45, -0.3);
        var sp3 = rand(280, 620) * speedScale;
        flecks.push({{
          x: ox, y: oy, vx: Math.cos(a3) * sp3, vy: Math.sin(a3) * sp3,
          col: pickColor(pal), r: rand(1.6, 3.0), life: 0, maxLife: rand(0.8, 1.4)
        }});
      }}

      var last = performance.now();
      var baseAlpha = gentle ? 0.88 : 1.0;

      function frame(now) {{
        var dt = Math.min(0.05, (now - last) / 1000);
        last = now;
        ctx.clearRect(0, 0, W, H);
        var alive = 0;

        for (var i = 0; i < ribbons.length; i++) {{
          var rb = ribbons[i];
          rb.life += dt;
          if (rb.life >= rb.maxLife) continue;
          alive++;
          rb.vx *= Math.pow(0.28, dt);
          rb.vy = rb.vy * Math.pow(0.32, dt) + 210 * dt;
          rb.x += rb.vx * dt + Math.sin(rb.life * rb.freq + rb.phase) * rb.amp * dt * 2.2;
          rb.y += rb.vy * dt;
          rb.segs.unshift({{ x: rb.x, y: rb.y }});
          if (rb.segs.length > 16) rb.segs.pop();
          var alpha = baseAlpha * (rb.life > rb.maxLife - 0.7 ? Math.max(0, (rb.maxLife - rb.life) / 0.7) : 1);
          ctx.save();
          ctx.globalAlpha = alpha;
          ctx.lineCap = 'round';
          ctx.lineJoin = 'round';
          for (var s = 1; s < rb.segs.length; s++) {{
            var p0 = rb.segs[s - 1], p1 = rb.segs[s];
            var tw = Math.cos(rb.life * rb.freq + s * 0.45 + rb.phase);
            ctx.strokeStyle = tw >= 0 ? (rb.col.foil && tw > 0.82 ? rb.col.foil : rb.col.f) : rb.col.b;
            ctx.lineWidth = Math.max(1.2, rb.w * (0.3 + 0.7 * Math.abs(tw)) * (1 - s / 22));
            ctx.beginPath();
            ctx.moveTo(p0.x, p0.y);
            ctx.lineTo(p1.x, p1.y);
            ctx.stroke();
          }}
          ctx.restore();
        }}

        for (var j = 0; j < pieces.length; j++) {{
          var p = pieces[j];
          p.life += dt;
          if (p.life >= p.maxLife || p.y > H + 40) continue;
          alive++;
          p.vx *= Math.pow(p.drag, dt * 60);
          p.vy = p.vy * Math.pow(p.drag, dt * 60) + p.g * dt;
          if (p.vy > 190) p.vy = 190;
          p.x += p.vx * dt + Math.sin(p.life * p.swaySpd + p.sway) * 26 * dt;
          p.y += p.vy * dt;
          p.rot += p.vrot * dt;
          p.tilt += p.vtilt * dt;
          var flip = Math.cos(p.tilt);
          var alpha2 = baseAlpha * (p.life > p.maxLife - 0.65 ? Math.max(0, (p.maxLife - p.life) / 0.65) : 1);
          ctx.save();
          ctx.globalAlpha = alpha2;
          ctx.translate(p.x, p.y);
          ctx.rotate(p.rot);
          ctx.scale(1, Math.max(0.14, Math.abs(flip)));
          ctx.fillStyle = flip >= 0 ? (p.col.foil && flip > 0.85 ? p.col.foil : p.col.f) : p.col.b;
          if (p.shape === 'strip') {{
            ctx.fillRect(-p.w * 0.5, -p.h * 0.35, p.w, p.h * 0.7);
          }} else if (p.shape === 'para') {{
            ctx.beginPath();
            ctx.moveTo(-p.w * 0.45, -p.h * 0.45);
            ctx.lineTo(p.w * 0.55, -p.h * 0.45);
            ctx.lineTo(p.w * 0.35, p.h * 0.45);
            ctx.lineTo(-p.w * 0.55, p.h * 0.45);
            ctx.closePath();
            ctx.fill();
          }} else if (p.shape === 'arc') {{
            ctx.beginPath();
            ctx.moveTo(0, 0);
            ctx.arc(0, 0, p.w * 0.52, 0, Math.PI * 0.58);
            ctx.closePath();
            ctx.fill();
          }} else {{
            ctx.beginPath();
            ctx.arc(0, 0, p.h * 0.48, 0, Math.PI * 2);
            ctx.fill();
          }}
          ctx.restore();
        }}

        for (var k = 0; k < flecks.length; k++) {{
          var f = flecks[k];
          f.life += dt;
          if (f.life >= f.maxLife) continue;
          alive++;
          f.vx *= Math.pow(0.92, dt * 60);
          f.vy = f.vy * Math.pow(0.92, dt * 60) + 320 * dt;
          f.x += f.vx * dt;
          f.y += f.vy * dt;
          ctx.save();
          ctx.globalAlpha = baseAlpha * Math.max(0, 1 - f.life / f.maxLife);
          ctx.fillStyle = f.col.f;
          ctx.beginPath();
          ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        }}

        if (alive > 0) activeRaf = requestAnimationFrame(frame);
        else cleanupCanvas();
      }}
      activeRaf = requestAnimationFrame(frame);
    }}

    function maybeCelebrate(manual) {{
      try {{
        var plan = JSON.parse(localStorage.getItem(PLAN_KEY) || '{{}}');
        if (!plan || plan.pace === 'rest') return false;
        var td = todayStr();
        var goal = Number((plan.todayGoal && plan.todayGoal.date === td) ? plan.todayGoal.target : 0);
        if (!goal || goal <= 0) return false;
        var doneArr = (plan.daily && plan.daily[td] && Array.isArray(plan.daily[td].done)) ? plan.daily[td].done : [];
        if (doneArr.length < goal) return false;
        var cel = plan.celebrated || {{}};
        if (!manual && cel.date === td && Number(cel.target || 0) >= goal) return false;
        plan.celebrated = {{ date: td, target: goal }};
        localStorage.setItem(PLAN_KEY, JSON.stringify(plan));
        launchConfetti({{ manual: !!manual, label: '今日已达标 ✓' }});
        return true;
      }} catch (e) {{
        return false;
      }}
    }}

    window.FRS_CELEBRATE = {{
      launch: launchConfetti,
      maybeCelebrate: maybeCelebrate,
      todayStr: todayStr
    }};
  }})();
  </script>"""


def validate_html_qa(html: str, label: str = "page") -> int:
    """Verify zero external URLs and `node --check` on every <script> block. Returns script count."""
    if re.search(r"https?://", html):
        raise AssertionError(f"[{label}] External URL detected — offline single-file HTML must be 100% self-contained")
    scripts = re.findall(r"<script(?:\s+[^>]*)?>([\s\S]*?)</script>", html)
    if not scripts:
        raise AssertionError(f"[{label}] No <script> blocks found")
    for idx, sc in enumerate(scripts, 1):
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(sc)
            tmp_path = Path(tf.name)
        try:
            res = subprocess.run(["node", "--check", str(tmp_path)], capture_output=True, text=True)
            if res.returncode != 0:
                raise AssertionError(f"[{label}] JS syntax error in <script> #{idx}:\n{res.stderr}")
        finally:
            tmp_path.unlink(missing_ok=True)
    return len(scripts)
