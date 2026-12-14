# Optional Cross-AI / High-Stakes Fact-Checking Protocol (v1.0)

> **When to use**: Most courses can be built smoothly in a **single-AI workflow** directly from your lecture slides and textbooks. Activate this optional step when preparing for **high-stakes or strict-accuracy exams** (medicine, nursing, pharmacy, law, CPA/accounting, civil service statutes) where a single wrong threshold, drug contraindication, dosage, or statutory article costs marks.

---

## 1. Error Classification (A-Class vs B-Class)

When verifying an extracted study outline (`<module>_outline.md`), separate findings into two buckets:

| Bucket | Definition | Action When Building Website |
| --- | --- | --- |
| **A-Class (Hard Error)** | Objective typo, wrong sign/unit (`>` vs `<`, `mg` vs `g`), garbled PDF number, swapped concept, or factually false mechanism | **Fix immediately** in the module JSON before compiling HTML. |
| **B-Class (Version / Exam-Key Difference)** | Course textbook or instructor slides follow an older edition or exam-specific convention that differs from the latest clinical guideline or statutory amendment | **Keep the instructor's exam-scoring wording** as the primary answer, and attach a concise 1-line note (e.g., `最新指南补充：...`) in the card details so the student gets full exam credit without memorizing outdated facts blindly. |

---

## 2. Ready-to-Use Cross-AI Fact-Check Prompt (Outputs `.md`)

Attach your `<module>_outline.md` (remove any private names/school headers if needed) to a web-search-enabled AI (e.g., ChatGPT, Claude, Gemini, or Perplexity) and run:

```text
Please perform a strict, source-backed fact check on the attached study outline for [Course Name — Module Name].

Follow these 4 steps:
1. Decompose claims: separate verifiable facts (numbers, thresholds, classifications, formulas, legal/clinical criteria, foreign term translations) from high-level summaries.
2. Verify via authoritative sources (standard textbooks, official clinical guidelines, statutory codes, peer-reviewed references) and grade every checked item on a 5-level confidence scale:
   - [Verified] Matches authoritative sources
   - [Textbook/Exam Variant — B-Class] Matches classic textbook/exam convention, though latest guideline/edition updates it
   - [Hard Error — A-Class] Clearly wrong number, unit, sign, drug/statute, or garbled OCR text
   - [Ambiguous / Missing Boundary] True only under unstated conditions
   - [Unverified] Could not confirm from authoritative sources
3. Check reasoning chains for swapped concepts, false causality, or missing contraindications/exceptions.
4. Output a structured report with:
   - Summary table of all A-Class fixes (must change) and B-Class notes (keep exam key + append note)
   - Concise corrected lines ready to copy back into the study cards
   - Source list (title + edition/year/URL)

IMPORTANT: Deliver the entire report as a single downloadable `.md` file (or, if file download is unavailable, wrapped inside one complete ```markdown code block) so I can drop it straight back into my project workspace.
```

---

## 3. Merging Back Into the Study Site

Once the verification `.md` report returns:
1. Apply every confirmed **A-Class** fix directly to `<module>_data.json`.
2. For **B-Class** notes, verify against the instructor's original slides — keep the exam key intact and append the short modern note inside `points` or `compare`.
3. Re-run `scripts/build_module_html.py` with an incremented version (`v2`) and record the fixes in `ITERATION_LOG.md`.
