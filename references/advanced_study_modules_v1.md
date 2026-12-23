# Advanced Study Loop Architecture & Micro-Feedback Spec (v1.0)

> Proven in production across 1,532 items (Internal Medicine + Pediatrics, `v15`–`v19`). All modules below remain **100% zero-dependency, offline-first, single-file HTML**, and can be opted into when building multi-module exam prep sites (such as Emergency Nursing or high-stakes certification courses).

---

## 1. 3-State Feynman Cloze Visual & Motion Standard (Bone Paper Palette)

When using the default **70/22/8 Bone Paper** editorial palette, never let the revealed state (State 2) collapse into black text with a black underline or plain gray background — it blends into the surrounding black body text and breaks scanning speed.

- **Three-Color Visual Hierarchy**:
  1. **State 1 (Masked / Unchecked)**: Solid charcoal ink block (`#191C22` light / `#E6E4DD` dark), transparent text.
  2. **State 2 (Revealed / Mastered)**: **Mineral Slate Blue** — Light `#2B547E` text + `rgba(43, 84, 126, 0.11)` soft highlight + `1.5px rgba(43, 84, 126, 0.52)` bottom line; Dark `#7AA2D4` text + `rgba(122, 162, 212, 0.17)` soft highlight + `1.5px rgba(122, 162, 212, 0.62)` bottom line.
     - *Exception*: In Wrong-Only review mode, previously mastered blanks shown as `.soft-open` stay softly muted so attention locks onto yellow mistake blanks.
  3. **State 3 (Marked Wrong)**: **Fluorescent Yellow** (`#FEF08A` / `#713F12` / `#EAB308` light; `rgba(250,204,21,0.28)` / `#FEF08A` dark) + auto-sync to the module's `wrong` & `fmMarks` sets.
- **Highlighter Sweep Animation**:
  - Use a `340ms` ease-in-out S-curve (`cubic-bezier(0.72, 0, 0.28, 1)`) sweeping left-to-right via layered `linear-gradient` + `background-size: 0% 100% → 100% 100%` + `box-decoration-break: clone` (zero reflow, multi-line safe).
  - Transitioning `State 2 → State 3` layers the yellow sweep directly over the Mineral Blue gradient so there is zero white flash.
  - "Reveal All" applies a lightweight `26ms` stagger (capped at `220ms` max delay).

---

## 2. Optional Closed-Loop Study Modules (Pick What Fits the Exam)

### A. Focused Daily Task Stream (`daily.html`)
- **Quota Scope**: Exclude rapid-skim Flashcards (`fc-*`) from the daily quota; focus strictly on **Quiz + Feynman Cloze** so daily target counts stay realistic and motivating.
- **Anti-Mixing Queue Order**: Traverse chapters sequentially (`01 → 08`), running `Quiz → Feynman` within each chapter and showing a brief **System-Cleared Interlude Card** before entering the next chapter so mental frameworks never collide. Provide a top-right `全题型 | 仅选择` pill for tired commutes.
- **Deterministic Progress & 4-Tier Rewards**:
  - Compact top bar: `今日 X / Y` + live per-item countdown ETA (`≈35min18s` / `≈12min` / `≈40s`, ~18s per MCQ, ~50s per Feynman) + progress bar with **25% / 50% / 75% / 100%** milestone dots.
  - Trigger 4 progressive densities of inline zero-CDN Canvas 2D constructivist confetti at 25% / 50% / 75% / 100% (deduplicated per `subject × date`).
  - Both correct answers and honest wrong marks advance today's progress bar while writing wrong items & yellow Feynman marks immediately back to the originating chapter.
- **Always-Available `‹ 上一题` Undo/Review & Desktop Floating Dock (`v20`)**:
  - Hidden on Q1 (`qPos === 0`); from Q2 onward, always show a compact secondary `‹ 上一题` button on unanswered quiz, answered quiz, Feynman, and Interlude cards so an accidental `下一题` tap can be reversed immediately.
  - Restore exact selections + open `.compare-box` (or Feynman revealed/yellow states) via `sessionHistory` + `frontierPos` cursor with zero double-counting of daily quota, wrong stats, or confetti; anchor ETA to `Math.max(qPos, frontierPos)`.
  - On desktop/tablet (`@media (min-width: 540px)`), collapse `.sticky-bar` into a floating `484px`-wide `18px`-rounded frosted dock aligned pixel-perfectly with `.card`.

### B. Silent 2-Layer Capped Stubborn-Wrong Debuff (`itemStats`)
- Track per-item error history silently in `itemStats[id] = { w, d, t }` without cluttering the UI with spaced-repetition charts:
  - First mistake → `d = 1` (1 correct review clears it from `wrong`).
  - Cumulative mistakes `w >= 2` → **capped at `d = 2`** (1st correct review reduces `d` to 1; 2nd clears it into `mastered`), preventing both premature forgetting and endless review fatigue.
- Surface only a tiny restrained `易错 ×N` tag on stubborn cards; sort Wrong-Only review stubborn-first.

### C. Offline Full / Quick Mock Exam (`mock.html`)
- **Entry Placement**: Keep the top-level portal clean; place a restrained subject-accent `[模拟卷]` glass pill in the right-side hero whitespace of the subject hub (showing a subtle dot + `续考中` when an unfinished draft exists).
- **Two Blueprints**: Full 100-pt exam weighted by real past-exam chapter proportions + Quick 50-pt objective-only sprint. Prioritize `wrong > unseen > mastered` and suppress the last ~180 tested IDs to prevent repeats. Hide chapter names during testing and auto-save drafts.
- **Teacher-Perspective Per-Point Subjective Grading (Zero Shortcut Buttons)**:
  - Never add "Mark All Right / Half Credit" lazy shortcut buttons on subjective answers (learners unconsciously use them to dodge checking missed points).
  - Render every `{{cloze}}` scoring point as an interactive rubric stamp; the learner grades each point against their own draft/recall while live red-ink scoring calculates exact 0.5-pt totals.
  - Default-checked idempotent writeback syncs wrong MCQs, missed subjective points (`fmMarks`), and daily completion count back to chapter storage.

### D. Serverless Cross-Device Sync (`NR1` Sync Code)
- Compress all module `localStorage` states + `fudan_study_plan_v1` via native `CompressionStream('deflate-raw')` + Base64URL (`NR1:...`) so learners can transfer/merge progress between phone and laptop with zero backend or account login.
- **Conflict-Free Merge Rules**: Union mastered/wrong sets with newer timestamp winning per item; for `celebrated` / `daily`, union completed IDs and keep the higher daily goal.

---

## 3. Critical Cross-Page Data Invariants (Bug Prevention)

1. **Unified Daily Ledger UID (`STORAGE_KEY:itemId`)**: Every page that records daily completion into `fudan_study_plan_v1.daily[YYYY-MM-DD].done` (single chapter pages, `daily.html`, and `mock.html`) MUST write `${STORAGE_KEY}:${itemId}` (e.g., `fudan_resp_study_v3:pq-zl-1`). Never use short module codes (`resp:pq-zl-1`), or hub counters will silently drop those completions.
2. **Strict ID Prefix Convention**: Keep flashcards `fc-*`, Feynman items `fm-*`, and quizzes `pq-*` / `qz-*` across all modules so quota filters and analytics never misclassify items.
3. **Quiz Micro-Feedback & Windows Compatibility**: When adding tactile press, green correct micro-burst (sparks ONLY when the user answers right), and `±6.5px` wrong shake via delegated listeners, always snapshot in `capture` and evaluate in `bubble` (`+ setTimeout(0)` fallback) — never `capture → Promise.resolve().then()` — and always provide a gentle fallback when `prefers-reduced-motion: reduce` is active on Windows.
