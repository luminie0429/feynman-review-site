# `feynman-review-site` Skill Iteration Log

## v1.0.0 (2026-12-14)
- **Origin**: Distilled from building and deploying an 8-module, 863-item closed-book final exam review web app across iOS Safari, Android Edge, and WeChat, generalized into a universal subject-agnostic Agent Skill.
- **Delivered Components**:
  - `SKILL.md`: bilingual EN+ZH triggers, 🟢/🟡/🔴 discipline applicability table, 6-step single-AI default workflow + optional high-stakes fact-check branch.
  - `scripts/extract_courseware.py`: local zero-token PDF/PPTX text, table, red/bold highlight, and foreign-term extractor with garbled/scanned slide PNG export.
  - `scripts/build_module_html.py`: strict-validation module compiler with Chinese & English single/multi-choice Markdown quiz parser, unverified-answer blocker, zero-external-URL & `node --check` QA, and `<!-- FRS_META:... -->` count embedding.
  - `scripts/build_site.py`: universal skinless 70/22/8 Bone-Paper Light + Deep Charcoal Dark hub generator with synced Apple liquid-glass ☀️/🌙 toggle pill, zero-flash pre-paint theme hydration, and optional `icon` slot compatible with `luminie0429/constructivist-medical-atlas`.
  - `templates/template_v3.html`: unified 70/22/8 Light/Dark zero-flash 3-mode mobile study app (Flashcards, 3-State Feynman Cloze, Single/Multi-Choice Quiz, 4-step Spotlight + Glassmorphism tour).
  - `references/`: `data_schema_v1.md`, `quiz_standardization_v2.md`, `fact_check_protocol_v1.md`, `github_pages_deploy_guide.md`.
  - `examples/demo_psychology/`: 100% synthetic public-domain Cognitive Psychology demo (2 modules, 18 items) for zero-privacy-leak verification and visual showcase.
  - `assets/`: `site_showcase.png` (4-screen EN-annotated skinless Light/Dark showcase) and `showcase_nursing_cn.png` (4-screen ZH-annotated real-world 8-module skinned production showcase).

## v1.0.1 (2026-12-14)
- **License Update**: Switched repository license from MIT to **CC BY-NC-SA 4.0 (Attribution-NonCommercial-ShareAlike 4.0 International)** to keep the skill free for students and non-profit sharing while prohibiting commercial reselling or paid bundling. Updated `LICENSE`, bilingual README badges & sections, and both showcase poster footers.

## v1.1.0 (2026-12-16)
- **Motivation**: Real student feedback from live exam review showed that accidentally tapping another bottom mode tab (e.g., Quiz Q6 → Feynman → back to Quiz) or switching between modules via the hub reset the question counter back to Q1, breaking study flow.
- **Upgrade (`templates/template_v3.html`)**:
  - Added **Full Breakpoint Resume** via a `positions` map inside each module's existing `localStorage` entry (`N/W|mode|chapter|tier -> item.id`), preserving exact card position across accidental mode taps, chapter/tier switches, wrong-only toggles, cross-module hub navigation, and browser reloads;
  - Added **Smart First-Resume**: when entering a bucket with no saved position yet, automatically jumps to the first unmastered card while keeping 100% backward compatibility with existing saved progress;
  - Protected saved positions while the Spotlight onboarding tour is active and restored chapter/tier/mode cleanly on tour exit; added `pagehide` safety persistence.

## v1.2.0 (2026-12-22)
- **Motivation**: Distill battle-tested closed-loop exam prep upgrades from scaling the nursing site to 1,532 items across Internal Medicine + Pediatrics (`v15`–`v19`), ready for direct reuse on new subjects (e.g., Emergency Nursing) and future open-source sync.
- **Upgrade**:
  - Updated `SKILL.md` 3-State Feynman Cloze standard: lock revealed state (State 2) to **Mineral Slate Blue** (`#2B547E` / `#7AA2D4`) + `340ms` left-to-right S-curve highlighter sweep (`cubic-bezier(0.72, 0, 0.28, 1)`), eliminating low-contrast black/gray revealed text regressions under Bone Paper theming;
  - Added `references/advanced_study_modules_v1.md` documenting optional offline extensions & critical data invariants: Focused Daily Task Stream (`daily.html` excluding `fc-*`, sequential chapter queue, `min`/`s` ETA, 4-tier confetti), Silent 2-Layer Capped Stubborn-Wrong Debuff, Offline Full/Quick Mock Exam (`mock.html` with zero-shortcut teacher-view per-point subjective grading), Serverless `NR1` Cross-Device Sync, and unified `${STORAGE_KEY}:${itemId}` daily ledger UID convention.

## v2.0.0 (2026-12-23)
- **Motivation**: Upgrade the entire code engine (`scripts/` + `templates/`) from `v1.1.0` to full `v2.0.0` parity so any user cloning `feynman-review-site` gets all closed-loop study capabilities out of the box, and battle-test it immediately on a brand-new discipline (Formal Logic / 自考《逻辑学》, 61 pages, symbolic proofs & truth tables).
- **Delivered Components**:
  - `scripts/frs_shared_v2.py`: reusable zero-CDN accent palette resolver (`vermilion`, `mineral-blue`, `terracotta`, `sage`, `indigo`, or custom HEX), Constructivist Canvas 2D confetti engine, restrained micro-motion + 340ms Mineral-Blue Feynman highlighter engine (Windows `prefers-reduced-motion` gentle fallback + `capture→bubble` fix), and unified `node --check` + zero-external-URL QA validator.
  - `templates/template_v4.html`: upgraded module study template with configurable accent, silent 2-layer capped stubborn-wrong debuff (`itemStats` + `易错 ×N` + stubborn-first wrong review), `${STORAGE_KEY}:${itemId}` daily ledger hook, inline `<svg>` diagram support (`item.diagram`), and fenced ` ``` ` monospace `<pre class="proof-block">` rendering with interactive `{{...}}` cloze blanks inside formal proofs & truth tables.
  - `templates/daily_template_v2.html`: universal offline Focused Daily Task Stream (`daily.html`) with sequential module queue (`Quiz → Feynman`), System-Cleared Interlude card, `全题型 | 仅选择` pill, `min/s` live countdown ETA, 4-tier progressive confetti (25/50/75/100%), always-available `‹ 上一题` lookback with exact state restoration & zero double-counting (`v20`), and desktop floating `484px` rounded frosted dock.
  - `templates/mock_template_v2.html`: universal offline Full (100-pt) & Quick (50-pt) Mock Exam (`mock.html`) with priority draw (`wrong > unseen > mastered`, anti-repeat window), hidden chapter tags, auto-saved resume draft, Teacher-Perspective Per-Point Subjective Grading (zero lazy shortcut buttons), and idempotent writeback to chapter storage.
  - `scripts/build_module_html.py` & `scripts/build_site.py` (v2.0): full compilation of `index.html` (with compact「今日领航」planner, editable `exam_date`, 4-pace selector, clickable confetti replay, `[模拟卷]` glass pill, and zero-backend `NR1` cross-device sync modal) + auto-generated `daily.html` and `mock.html` + POSIX CRC-checked ZIP.
