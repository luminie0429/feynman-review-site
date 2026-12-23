# feynman-review-site

**English** | [简体中文](./README_CN.md)

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC_BY--NC--SA_4.0-191C22.svg)](./LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-v2.0.0-D64531.svg)](./SKILL.md)
[![Offline HTML](https://img.shields.io/badge/Output-Zero--Dependency_HTML-2B547E.svg)](#core-features)

An open-source **Agent Skill** that guides your AI assistant to turn lecture slides (`.pdf` / `.pptx`), course notes, and practice quizzes into a **mobile-first, zero-dependency, offline active-recall study website** — complete with tiered mastery (`60% → 80% → 90%`), 340ms Mineral-Blue 3-state Feynman cloze, restrained micro-motion, Focused Daily Task Stream (`daily.html`), Offline Mock Exam (`mock.html`), serverless `NR1` cross-device sync, configurable 70/22/8 Light/Dark editorial accents, and free GitHub Pages hosting.

![feynman-review-site mobile showcase](./assets/site_showcase.png)

---

## Why This Skill Exists

Most students trying to cram dense final exams with AI end up with either messy Markdown walls or bloated web templates full of explanatory clutter and external CDN dependencies that break inside WeChat or iOS Safari.

`feynman-review-site` packages a battle-tested workflow (refined across 1,500+ closed-book medical & formal logic review items) into a clean, subject-agnostic engine:
- **Zero-Token Local Extraction**: Parses `.pdf` and `.pptx` locally with `PyMuPDF` and `python-pptx`, preserving instructor red highlights (`🔴`), bold terms, tables, and frequent foreign vocabulary while exporting only garbled/scanned slides as PNGs.
- **Anti-Perfectionist Tiering (`60% → 80% → 90%`)**: Lock down core exam points first, then layer differential comparisons and sprint details. Tier labels are fully customizable in `course_config.json`.
- **Zero-Flash Active Recall Engine + Restrained Micro-Motion**:
  1. **Active Flashcards**: Clean front prompt + subtle progress-linked hint → tap anywhere for in-place reveal with highlighted key points and sticky one-handed buttons.
  2. **3-State Mineral-Blue Feynman Cloze**: Tap 1 to sweep reveal in **Mineral Slate Blue** (`340ms` ease-in-out S-curve highlighter stroke) → Tap 2 to sweep **fluorescent yellow** (auto-added to Wrong set) → Tap 3 to re-mask. Supports monospace ` ``` ` proof/table blocks with interactive cloze inside formal derivations, plus inline `<svg>` diagrams.
  3. **Single & Multi-Select Quiz**: Parses standardized Chinese or English Markdown quiz banks with L0–L4 auditing, tactile press spring, emerald correct micro-burst, `±6.5px` wrong shake (with Windows `prefers-reduced-motion` gentle fallback), and silent **2-layer capped stubborn-wrong debuff** (`易错 ×N`).
- **Closed-Loop Study System (New in `v2.0.0`)**:
  - **Smart Daily Navigator & Focused Daily Task Stream (`daily.html`)**: Editable exam countdown, 4-pace selector (`轻松 / 常规 / 冲刺 / 休息`), non-flashcard daily quota, sequential module queue (`Quiz → Feynman`) with System-Cleared Interludes, live `min/s` countdown ETA, 4-tier zero-CDN Constructivist Canvas 2D confetti (25% / 50% / 75% / 100%), always-available `‹ 上一题` lookback with exact state restore, and desktop floating `484px` rounded dock.
  - **Offline Full / Quick Mock Exam (`mock.html`)**: 100-pt full exam & 50-pt objective sprint prioritizing `wrong > unseen > mastered`, hidden chapter tags, auto-saved resume draft, **Teacher-Perspective Per-Point Subjective Grading** (zero lazy shortcut buttons), and idempotent writeback to chapter storage.
  - **Serverless `NR1` Cross-Device Sync**: Native `CompressionStream('deflate-raw')` + Base64URL sync codes to merge progress between phone and laptop with zero backend or account login.
- **Configurable 70/22/8 Light/Dark Accents & Breakpoint Resume**: Bone Paper Light & Deep Charcoal Dark palette with 5 built-in editorial accent presets (`vermilion`, `mineral-blue`, `terracotta`, `sage`, `indigo`, or custom HEX), pre-paint zero-flash hydration, Apple liquid-glass sun/moon pill toggle, 4-step Spotlight onboarding tour, and **full breakpoint resume** across modes, chapters, tiers, and modules.
- **100% Free Cross-Device Deployment**: Pure static HTML + `localStorage` persistence that deploys cleanly to **GitHub Pages** and opens full-screen on iOS Safari (*Add to Home Screen*), Android browsers, and WeChat.

---

## Discipline Fit Guide (Honest Scope)

| Fit | Subjects | Recommendation |
| --- | --- | --- |
| 🟢 **Best Fit** | Medicine, nursing, pharmacy, law, psychology, biology, history, politics, management, education, domain terminology & certification exams | High-density concept discrimination, thresholds, short-answer rubrics, and case reasoning shine with Flashcards + 3-State Feynman Cloze + MCQ. |
| 🟡 **Partial Fit** | Formal logic, discrete math, CS fundamentals (OS, Networks, Databases), economics, finance theory | Great for definitions, laws, symbolization, proof-rule recall (`template_v4.html` supports monospace ` ``` ` proof blocks & inline `<svg>` diagrams), and trade-off comparisons; keep scratch paper handy for full hand derivations. |
| 🔴 **Not Recommended** | Calculus, linear algebra, multi-step physics derivations, live coding interviews | Symbolic proofs and multi-step calculations belong on paper or in an IDE rather than cloze cards. |

---

## Installation

Works out of the box with a **single AI coding agent** across **Antigravity**, **Claude Code**, **OpenAI Codex**, and **Cursor**:

### Option 1: One-Line CLI (`skills` CLI)
```bash
npx skills add luminie0429/feynman-review-site
```

### Option 2: Manual Clone into Your Agent's Skill Directory

| AI Agent | Global / Project Skill Directory | Command |
| --- | --- | --- |
| **Antigravity** | `~/.gemini/config/skills/feynman-review-site` | `git clone https://github.com/luminie0429/feynman-review-site.git ~/.gemini/config/skills/feynman-review-site` |
| **Claude Code** | `~/.claude/skills/feynman-review-site` | `git clone https://github.com/luminie0429/feynman-review-site.git ~/.claude/skills/feynman-review-site` |
| **OpenAI Codex** | `~/.codex/skills/feynman-review-site` | `git clone https://github.com/luminie0429/feynman-review-site.git ~/.codex/skills/feynman-review-site` |
| **Cursor** | `.cursor/skills/feynman-review-site` | `git clone https://github.com/luminie0429/feynman-review-site.git .cursor/skills/feynman-review-site` |

### Python Dependencies (Optional — only needed for PDF/PPTX extraction)
```bash
pip install -r requirements.txt
```
> Compiling HTML modules (`build_module_html.py`) and bundling the static site (`build_site.py`) require **Python 3.9+ standard library only** (plus optional `node` on PATH for automated JS syntax verification).

---

## How to Use

Simply talk to your AI agent in natural language (Chinese or English):

> *"Install `luminie0429/feynman-review-site` from GitHub, then help me turn this folder of lecture slides and practice questions into a mobile offline review website."*

Your agent follows the 6-step pipeline defined in [`SKILL.md`](./SKILL.md):
1. **Course Discovery**: Aligns on subject fit, module list, tier names, foreign-term flashcards, and whether high-stakes fact checking is needed.
2. **Zero-Token Slide Extraction**: Runs `scripts/extract_courseware.py` locally and inspects only flagged garbled/scanned PNGs.
3. **Outline & Quiz Standardization**: Distills `60% / 80% / 90%` outlines and cleans raw quiz exports via L0–L4 minimal auditing (`references/quiz_standardization_v2.md`). *(Optional cross-AI fact-check prompt included in `references/fact_check_protocol_v1.md` for medicine/law/licensing exams.)*
4. **Module Compilation + QA**: Generates `<module>_data.json` and runs `scripts/build_module_html.py` (auto-blocks missing answers, `undefined` fields, external URLs, full-card flash bugs, and JS syntax errors).
5. **Multi-Module Hub Bundling**: Runs `scripts/build_site.py` to output `deploy/site_deploy_v1/` and an upload-ready `.zip`.
6. **Free GitHub Pages Hosting**: Walks you through 3-minute Web UI drag-and-drop or 1-command `gh` CLI publishing (`references/github_pages_deploy_guide.md`).

---

## Try the Bundled Demo (Zero Private Data)

A 100% synthetic public-domain **Intro to Cognitive Psychology** course (2 modules, 18 items covering Baddeley's Working Memory, Treisman's Attenuation, Ebbinghaus, Dual-Process Theory, and Kahneman & Tversky heuristics) is bundled under `examples/demo_psychology/`:

```bash
python scripts/build_site.py examples/demo_psychology/course_config.json --version v1 --rebuild-modules
```

Open `examples/demo_psychology/deploy/site_deploy_v1/index.html` in your browser to preview the Light/Dark hub, 4-step Spotlight onboarding tour, flashcards, 3-state yellow Feynman cloze, and single/multi-select quizzes immediately.

---

## Optional Visual Skins Ecosystem

`feynman-review-site` ships clean and **skinless by default** so any subject looks crisp with zero artwork overhead.

If you are building a medical, anatomical, or life-science review site and want custom transparent Bauhaus/Constructivist organ emblems on each hub card, pair this skill with its companion repository:
👉 **[luminie0429/constructivist-medical-atlas](https://github.com/luminie0429/constructivist-medical-atlas)**

Simply point each module's `"icon"` field in `course_config.json` to your transparent PNG/WebP file — `build_site.py` automatically copies the asset and activates the progressive liquid-glass veil layout with zero code edits.

![Real-world 8-module medical review site styled with constructivist-medical-atlas](./assets/showcase_nursing_cn.png)

---

## Repository Layout

```text
feynman-review-site/
├── SKILL.md                                  # Core Agent Skill instructions (EN + ZH triggers)
├── README.md / README_CN.md                  # Bilingual documentation
├── LICENSE                                   # CC BY-NC-SA 4.0 (Non-Commercial)
├── requirements.txt                          # pymupdf, python-pptx (for slide extraction)
├── assets/
│   ├── site_showcase.png                     # 4-screen skinless Light & Dark showcase (EN)
│   └── showcase_nursing_cn.png               # Real-world skinned showcase (ZH, 8 modules / 863 items)
├── scripts/
│   ├── frs_shared_v2.py                      # Accent presets, zero-CDN confetti, micro-motion & QA
│   ├── extract_courseware.py                 # Local zero-token PDF/PPTX extractor + QA report
│   ├── build_module_html.py                  # Strict v2.0 module compiler + Markdown quiz parser
│   └── build_site.py                         # Hub + daily.html + mock.html packager + ZIP generator
├── templates/
│   ├── template_v4.html                      # v2.0 zero-flash 3-mode engine (340ms sweep, debuff, proofs/SVG)
│   ├── daily_template_v2.html                # Focused Daily Task Stream (with ‹ 上一题 & floating dock)
│   ├── mock_template_v2.html                 # Offline 100-pt / 50-pt Mock Exam (teacher-view grading)
│   └── template_v3.html                      # Legacy v1.1 template preserved for compatibility
├── references/
│   ├── data_schema_v1.md                     # Module JSON, `{{...}}` markup & site config spec
│   ├── advanced_study_modules_v1.md          # Closed-loop daily/mock/debuff/NR1 invariants spec
│   ├── quiz_standardization_v2.md            # L0–L4 quiz cleaning & dual-layer audit workflow
│   ├── fact_check_protocol_v1.md             # Optional A/B-class high-stakes verification prompt
│   └── github_pages_deploy_guide.md          # Beginner-friendly GitHub Pages + iOS PWA guide
└── examples/
    └── demo_psychology/                      # Public-domain runnable demo course (2 modules)
```

---

## License

Released under **[CC BY-NC-SA 4.0 (Attribution-NonCommercial-ShareAlike 4.0 International)](./LICENSE)**.

- **Free for personal study, students, and non-profit sharing** (with attribution to `luminie0429`).
- **Commercial use is prohibited** (no paid reselling, paid template bundles, or commercial courses without prior written permission).
- Derivative distributions must carry the same **CC BY-NC-SA 4.0** license.

Contributions, subject presets, and feedback are warmly welcome.
