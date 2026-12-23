---
name: feynman-review-site
description: >-
  Feynman Review Site Builder Skill (v2.0) / 费曼分层刷分复习网站构建 Skill。
  Trigger whenever the user asks to turn lecture slides (PDF/PPTX), textbooks, notes,
  or quiz banks into a mobile-first, zero-dependency, offline active-recall study website
  with tiered mastery (60% / 80% / 90%), flashcards, 3-state Mineral-Blue 340ms Feynman cloze,
  single/multi-choice quizzes, restrained micro-motion, Focused Daily Task Stream (`daily.html`),
  Offline Mock Exam (`mock.html`), serverless `NR1` cross-device sync, configurable 70/22/8
  Light/Dark editorial accents, and free GitHub Pages hosting.
  Supports single-AI execution across Antigravity, Claude Code, OpenAI Codex, and Cursor,
  plus an optional cross-AI fact-checking branch for high-stakes exams.
  当用户说“帮我把课件/PPT/题库做成手机复习网站”“搭建分层刷分网页”“生成费曼涂黑/闪卡/刷题 HTML”
  或“复刻这套期末复习网页”时触发。自动跟随用户语言（中文或英文）交互。
---

# Feynman Review Site Builder (`feynman-review-site` v2.0)

Build a **mobile-first, zero-dependency, offline active-recall study website** from any course's lecture slides (`.pdf` / `.pptx`), notes, and quiz banks — engineered for effortless one-handed review on iOS Safari, Android browsers, and WeChat, and deployable free to **GitHub Pages**.

**Language Rule**: Always match the user's language (Chinese or English) for dialogue and study card content unless the user explicitly asks for bilingual cards.

---

## 1. Discipline Fit Declaration (Set Honest Expectations First)

Before extracting slides, briefly align with the user on subject fit so nobody wastes time using the wrong study tool:

| Fit Level | Subject Types | Why / Recommendation |
| --- | --- | --- |
| 🟢 **Best Fit** | Medicine, nursing, pharmacy, law, psychology, biology, history, politics, management, education, domain vocabulary / certification exams | High-density concept discrimination, threshold numbers, short-answer frameworks, and case reasoning shine with **Flashcards + 3-State Feynman Cloze + MCQ**. |
| 🟡 **Partial Fit** | Formal logic, discrete math, CS fundamentals (OS, Networks, DB), economics, finance theory | Great for definitions, laws, symbolization, truth-table classification, proof-rule recall (with monospace ` ``` ` proof blocks & inline `<svg>` diagrams), and complexity tables; advise learners to keep scratch paper handy for full hand derivations. |
| 🔴 **Not Recommended** | Calculus, linear algebra, multi-step physics derivations, live coding interviews | Multi-step symbolic derivation and debugging require pen-and-paper or an IDE; cloze cards alone will not build calculation fluency. |

---

## 2. Core Product Philosophy (Non-Negotiable)

1. **Tiered Anti-Perfectionist Review (`60% → 80% → 90%`)**:
   - `60% Core (掌握)`: instructor-highlighted red/bold points, high-frequency exam frameworks, must-know definitions.
   - `80% Standard (熟悉)`: differential comparisons, case analysis, typical traps.
   - `90% Deep (了解)`: edge details and sprint polish.
   - Tier labels are fully customizable in `course_config.json` (e.g., `Core / Standard / Deep`).
2. **Attention Hygiene & Zero-Flash Flow**:
   - **Zero clutter**: no permanent instruction banners or distracting dashboards on the study screen; first-time onboarding uses a **4-step Spotlight + Glassmorphism tour** with a subtle `?` replay button.
   - **Zero-flash in-place DOM updates**: tapping flashcard reveal, toggling 3-state Feynman cloze blocks, or picking MCQ options updates only the target nodes without rebuilding the card or jumping scroll position.
   - **3-State Precision Feynman Cloze**: Tap 1 → reveal in **Mineral Slate Blue** (`#2B547E` light / `#7AA2D4` dark with soft tint & bottom line, never plain black/gray so revealed scoring points pop from body text); Tap 2 → sweep **fluorescent yellow** (`340ms` ease-in-out S-curve left-to-right highlighter stroke) & auto-add to Wrong set; Tap 3 → hide back to black. Reviewing in Wrong-Only mode leaves mastered blanks softly open (`.soft-open`) and re-masks only yellow mistake points.
   - **Full Breakpoint Resume**: Persists per-bucket (`mode|chapter|tier|wrong`) card IDs to `localStorage`, so accidental bottom-tab taps, chapter/tier switches, cross-module navigation via the hub, or browser reloads always land right back on the exact question where you left off (with smart first-resume jumping to the first unmastered card).
3. **Clean Skinless 70/22/8 Light & Dark UI (Default)**:
   - Ships with a clean **70% Bone Paper (`#F3F1EC`) / 22% Charcoal Ink (`#191C22`) / 8% Signal Vermilion (`#D64531`)** Light palette and matched **Deep Charcoal (`#111317`)** Dark palette, synced across the hub and all module pages via a pre-paint `<head>` script and an Apple liquid-glass ☀️/🌙 toggle pill.
   - Zero image dependencies required out of the box. For medical/life-science users who later want visual art cards, `course_config.json` includes an optional `icon` slot natively compatible with [luminie0429/constructivist-medical-atlas](https://github.com/luminie0429/constructivist-medical-atlas).
4. **Zero-Hallucination & Versioned Safety**:
   - Strictly anchor study content to the user's actual courseware and textbooks; never invent numbers, contraindications, or missing quiz answers (`待补充` / `TBD` halts build cleanly).
   - Never overwrite existing compiled HTML versions or deploy bundles silently; increment `version` (`v1 → v2`) and keep a concise `ITERATION_LOG.md`.

---

## 3. Six-Step Single-AI Standard Workflow

Designed to run smoothly end-to-end inside **a single AI agent** (Antigravity, Claude Code, OpenAI Codex, or Cursor). Only load reference files when needed.

### Step 1 — Course Discovery & Setup
Ask the user for 3 quick inputs (if not already provided):
1. Course name, module list, and folder containing `.pdf` / `.pptx` slides (and optional raw quiz banks).
2. Whether the exam includes **foreign-language terms** (e.g., English-to-Chinese recognition cards via `isForeign: true`) or custom tier names.
3. Whether this is a **high-stakes / strict-accuracy subject** (medicine, law, licensing) that should activate the optional Step 3B fact-check branch.

### Step 2 — Local Zero-Token Slide Extraction
Run `scripts/extract_courseware.py` locally so raw text, tables, instructor red highlights (`🔴`), bold phrases, and frequent foreign terms are extracted at zero LLM token cost:

```bash
pip install -r requirements.txt
python scripts/extract_courseware.py "<slides_folder>" --name "<module_name>"
```

Check `<module>_raw_extract/extraction_qa_report.md`. If any pages were flagged as garbled or image-only, inspect only those exported PNGs in `check_images/` using your multimodal vision capability.

### Step 3A — Distill Tiered Study Outline & Standardize Quizzes
1. Synthesize `<module>_raw_extract.md` into a concise, tiered study outline (`60% / 80% / 90%`) faithful to the instructor's emphasis.
2. If the user provides raw quiz exports (LMS copy-paste, TXT, screenshots), standardize them into clean UTF-8 Markdown following [references/quiz_standardization_v2.md](./references/quiz_standardization_v2.md) (L0–L4 minimal necessary audit + independent audit log when answers are mis-keyed or ambiguous).

### Step 3B — Optional High-Stakes Fact Check (Skip for Standard Courses)
For strict exams (medicine, nursing, pharmacy, law, accounting), pause before coding and either run a web-backed self-audit or hand the user a ready-to-paste `.md` verification prompt from [references/fact_check_protocol_v1.md](./references/fact_check_protocol_v1.md):
- Fix **A-Class hard errors** immediately.
- Preserve **B-Class textbook/exam conventions** while appending a concise 1-line modern note.

### Step 4 — Author Module JSON & Compile Offline HTML
Author `<module>_data.json` strictly following [references/data_schema_v1.md](./references/data_schema_v1.md) (using `{{...}}` for red key points in flashcards and 3-state black cloze masks in Feynman items), then compile:

```bash
python scripts/build_module_html.py "<module>_data.json"
```

The script automatically blocks missing/`undefined` fields, duplicate IDs, unverified quiz answers (`待补充` / `TBD`), external URLs, full-card flash regressions, and JS syntax errors (`node --check`).

### Step 5 — Bundle Multi-Module Hub & Deploy ZIP
Create `course_config.json` listing all modules (with `"icon": ""` for the clean skinless default) and run:

```bash
python scripts/build_site.py "./course_config.json" --version v1 --rebuild-modules
```

This generates:
- `deploy/site_deploy_v1/` (`index.html` + per-module `.html` files with synced ☀️/🌙 theme & `‹` back-to-hub arrow)
- `deploy/<course_slug>_site_v1.zip` (upload-ready flat archive)

### Step 6 — Free Cross-Device Hosting (GitHub Pages)
Walk the user through [references/github_pages_deploy_guide.md](./references/github_pages_deploy_guide.md) (either 3-minute GitHub Web drag-and-drop or 1-command `gh` CLI deploy) so the site works seamlessly on **iOS Safari (Add to Home Screen), Android, and WeChat**.

---

## 4. Quick Smoke Test (Public-Domain Demo Included)

To verify the toolchain locally before adding private courseware, build the bundled public-domain **Intro to Cognitive Psychology** demo (`examples/demo_psychology/`):

```bash
python scripts/build_site.py "examples/demo_psychology/course_config.json" --version v1 --rebuild-modules
```

---

## 5. Reference Index

- JSON & Quiz Markdown contract: [references/data_schema_v1.md](./references/data_schema_v1.md)
- L0–L4 quiz cleaning & dual-layer audit workflow: [references/quiz_standardization_v2.md](./references/quiz_standardization_v2.md)
- Optional high-stakes fact-checking protocol: [references/fact_check_protocol_v1.md](./references/fact_check_protocol_v1.md)
- Optional closed-loop study extensions (daily task stream, 2-layer wrong debuff, offline mock exam, NR1 cross-device sync, micro-feedback invariants): [references/advanced_study_modules_v1.md](./references/advanced_study_modules_v1.md)
- Free GitHub Pages deployment guide: [references/github_pages_deploy_guide.md](./references/github_pages_deploy_guide.md)
- Skill version history: [ITERATION_LOG.md](./ITERATION_LOG.md)
