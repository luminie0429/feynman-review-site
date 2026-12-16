# feynman-review-site

**English** | [简体中文](./README_CN.md)

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC_BY--NC--SA_4.0-191C22.svg)](./LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-v1.1.0-D64531.svg)](./SKILL.md)
[![Offline HTML](https://img.shields.io/badge/Output-Zero--Dependency_HTML-2B547E.svg)](#core-features)

An open-source **Agent Skill** that guides your AI assistant to turn lecture slides (`.pdf` / `.pptx`), course notes, and practice quizzes into a **mobile-first, zero-dependency, offline active-recall study website** — complete with tiered mastery (`60% → 80% → 90%`), 3-state Feynman cloze highlighting, synced Light/Dark mode, and free GitHub Pages hosting.

![feynman-review-site mobile showcase](./assets/site_showcase.png)

---

## Why This Skill Exists

Most students trying to cram dense final exams with AI end up with either messy Markdown walls or bloated web templates full of explanatory clutter and external CDN dependencies that break inside WeChat or iOS Safari.

`feynman-review-site` packages a battle-tested workflow (refined across an 8-module, 860+ item closed-book medical final exam site) into a clean, subject-agnostic skill:
- **Zero-Token Local Extraction**: Parses `.pdf` and `.pptx` locally with `PyMuPDF` and `python-pptx`, preserving instructor red highlights (`🔴`), bold terms, tables, and frequent foreign vocabulary while exporting only garbled/scanned slides as PNGs.
- **Anti-Perfectionist Tiering (`60% → 80% → 90%`)**: Lock down core exam points first, then layer differential comparisons and sprint details. Tier labels are fully customizable in `course_config.json`.
- **Zero-Flash Active Recall Engine**:
  1. **Active Flashcards**: Clean front prompt + subtle progress-linked hint → tap anywhere for in-place reveal with vermilion-highlighted key points and sticky one-handed buttons.
  2. **3-State Feynman Cloze**: Tap 1 to reveal → Tap 2 to mark **fluorescent yellow** (automatically added to Wrong set) → Tap 3 to re-mask. In Wrong-Only mode, mastered blanks stay softly open and only yellow weak spots re-mask for surgical re-testing.
  3. **Single & Multi-Select Quiz**: Parses standardized Chinese or English Markdown quiz banks with L0–L4 quality auditing, instant in-place grading, and concise 2-line comparison tables.
- **Attention Hygiene, Breakpoint Resume & Synced Light/Dark UI**: 70/22/8 Bone Paper Light & Deep Charcoal Dark theme, pre-paint zero-flash hydration, Apple liquid-glass sun/moon pill toggle, a 4-step Spotlight onboarding tour (with subtle `?` replay), and **full breakpoint resume** across modes, chapters, tiers, and modules (never lose your exact question on an accidental tab tap or browser reload).
- **100% Free Cross-Device Deployment**: Pure static HTML + `localStorage` persistence that deploys cleanly to **GitHub Pages** and opens full-screen on iOS Safari (*Add to Home Screen*), Android browsers, and WeChat.

---

## Discipline Fit Guide (Honest Scope)

| Fit | Subjects | Recommendation |
| --- | --- | --- |
| 🟢 **Best Fit** | Medicine, nursing, pharmacy, law, psychology, biology, history, politics, management, education, domain terminology & certification exams | High-density concept discrimination, thresholds, short-answer rubrics, and case reasoning shine with Flashcards + 3-State Feynman Cloze + MCQ. |
| 🟡 **Partial Fit** | CS fundamentals (OS, Networks, Databases), economics, finance theory | Great for definitions, protocols, complexity, and trade-off comparisons; pair with separate coding or numerical problem sets. |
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
│   ├── extract_courseware.py                 # Local zero-token PDF/PPTX extractor + QA report
│   ├── build_module_html.py                  # Strict module compiler + Markdown quiz parser
│   └── build_site.py                         # Multi-module hub packager + ZIP generator
├── templates/
│   └── template_v3.html                      # Zero-flash 3-mode mobile HTML/CSS/JS engine
├── references/
│   ├── data_schema_v1.md                     # Module JSON, `{{...}}` markup & site config spec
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
