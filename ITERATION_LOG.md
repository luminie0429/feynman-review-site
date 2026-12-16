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
