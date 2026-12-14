# Quiz Bank Standardization & Quality Audit Workflow (V2.0)

> Turn messy LMS exports, screenshots, PDFs, or text copies into clean, verifiable, machine-parseable Markdown quiz banks ready for `build_module_html.py`.

---

## 1. Scope & Dual-Layer Delivery Principle

When instructors upload quizzes to online learning platforms, raw exports often contain noise (user scores, timestamps, UI labels) and occasionally **mis-keyed answers or ambiguous stems**.

V2.0 solves this with **Dual-Layer Delivery**:
1. **Clean Quiz File (`<chapter>_quiz.md`)**: unified Markdown with only the clean stems, options, and verified best answers — ready for direct parsing into the study site.
2. **Independent Audit Log (`<module>_quiz_audit_log.md`)**: records original verbatim questions, raw platform answers, revision levels, authoritative evidence, and unresolved disputes. Keep disputes out of the daily drill file so cards stay clean and counts never duplicate.

---

## 2. Five-Level Minimal Necessary Revision Scale (L0–L4)

Keep the real exam discrimination intact. Do not rewrite reasonable distractors into obviously false statements just to eliminate edge-case exceptions.

| Level | Trigger Condition | Action |
| --- | --- | --- |
| **L0** | Valid question with one clear best answer (even if phrasing is slightly informal) | Keep verbatim; keep all distractors untouched; add a note in the audit log only if needed. |
| **L1** | Clear typo, OCR glitch, missing unit, or wrong symbol (e.g., `10^9/L`, misspelled term) | Fix directly after checking authoritative references; log before/after. |
| **L2** | Question is solid, but the platform answer key was clearly mis-clicked | Fix the answer key in the clean quiz file (with a short note if exam grading differs); preserve raw platform answer in the audit log. |
| **L3** | Under-specified stem creates genuine multiple valid answers | First tighten the stem with minimal qualifiers (e.g., "most typical", "primary mechanism"); edit options only if stem tightening cannot resolve it. |
| **L4** | Fundamentally outdated or broken premise unfixable by minor edits | Reconstruct only with authoritative evidence while keeping the same tested concept, difficulty, and numbering; otherwise mark as `待核验` / `TBD`. |

**Decision Order**: Check if a clear best answer already exists → if yes, preserve (`L0` or `L2`) → if genuinely ambiguous, tighten stem (`L3`) → adjust option only as last resort → reconstruct (`L4`) only when backed by authoritative sources.

**Course-Key Priority Rule**: Before finalizing any `L2`–`L4` change into the study website, cross-check the instructor's lecture slides:
- Confirmed platform mis-click / factual bug → adopt the corrected answer and add a 1-line `校订注` (Revision Note) in the card's `compare` box.
- Deliberate traditional textbook/exam convention explicitly kept on the instructor's slides → preserve the exam-scoring answer and add a 1-line `说明/前沿注` (Note) in `compare` so students score full marks without learning wrong facts.

---

## 3. Evidence Grades for Answers (Zero Guessing)

| Case | How to Write in Clean Quiz Markdown |
| --- | --- |
| Platform shows official key (undisputed) | `**正确答案：B（Option text）**` or `**Answer: B (Option text)**` |
| Multi-select official key | `**正确答案：ACD（A. ...；C. ...；D. ...）**` |
| User supplies missing answer later | Record answer + note source in YAML header or audit log |
| Missing key / partial score only | `**正确答案：待补充（原文未提供）**` or `**Answer: TBD**` — **NEVER guess** |
| Disputed and evidence insufficient | `**正确答案：待核验**` — `build_module_html.py` will halt and prompt for confirmation |

---

## 4. Standardized Markdown Format (Parser Contract)

Both Chinese and English templates are natively parsed by `scripts/build_module_html.py`:

### Chinese Format
```markdown
---
课程: 认知心理学导论
模块: 注意与记忆
章节: 注意机制
来源: 课程课后练习
题目总数: 2
---

### 第 1 题

**题干**：在双耳分听实验中，认为未被注意通道的信息完全被过滤掉的模型是？

- A. Broadbent 早期选择滤波器模型
- B. Treisman 衰减模型
- C. Deutsch & Deutsch 晚期选择模型
- D. Johnston 灵活选择模型

**正确答案：A（Broadbent 早期选择滤波器模型）**

---
```

### English Format
```markdown
### Q1

**Question**: Which model proposes that unattended auditory input is attenuated rather than completely blocked?

- A. Broadbent's Filter Model
- B. Treisman's Attenuation Model
- C. Late Selection Model
- D. Feature Integration Theory

**Answer: B (Treisman's Attenuation Model)**

---
```

---

## 5. Copy-Paste Prompt for Cleaning Raw Quiz Exports

Use this prompt with your current AI (or a secondary web-connected AI) to standardize raw pasted text or screenshots:

```text
You are my course quiz standardization assistant. Clean, minimally audit (L0–L4), and export the raw questions I provide into standardized UTF-8 Markdown quiz files.

Course: [Course Name]
Module: [Module / Unit Name]
Source: [LMS / Textbook / Practice Bank]

Rules:
1. Remove noise (usernames, scores, timestamps, personal answers, UI buttons) while preserving chapter names, question numbers, full stems, negation words ("NOT", "EXCEPT"), units, formulas, and all options in original order.
2. Never treat my personal submission as the official key. Mark any missing or uncertain answer as `待补充` / `TBD` — never guess.
3. Apply L0–L4 minimal necessary revision: fix obvious typos/units (L1); log suspected mis-keyed answers (L2) or multi-answer stems (L3/L4) with authoritative citations in a separate audit log (`<module>_quiz_audit_log.md`) instead of mixing debates into the clean drill file.
4. Format each question using `### 第 n 题` (or `### Qn`), `**题干**：` (or `**Question**:`), `- A. ...` option lines, and `**正确答案：X（...）**` (or `**Answer: X (...)**`), separated by `---`.
5. Output the final clean Markdown file(s) and, if any L2–L4 changes occurred, the independent audit log `.md` file.
```
