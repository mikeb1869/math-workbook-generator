# Changelog

This file documents the shared-engine refactor and, more usefully, the
real bugs it surfaced along the way. Each of these was found by treating
"the three books should behave identically where they claim to" as a
testable property, not an assumption.

## Refactor: extract `engine/`

**Before:** `multiplication.py`, `division.py`, and `addsub.py` each
carried their own copy of the `Doc` class, `draw_problem`,
`draw_stopwatch`, `draw_award_seal`, `draw_fillin_row`, both page-header
renderers, and the answer-key renderer. This was a reasonable way to
build the first book fast and the second one by copy-paste-adapt — but
by the third book, the copies had quietly drifted out of sync with each
other, in ways that mattered.

**After:** that logic lives once, in `engine/`, and each book imports it.
Verified by direct comparison against the pre-refactor files:
`draw_award_seal` was byte-identical across all three and is now copied
verbatim; `draw_stopwatch` and `draw_fillin_row` were functionally
identical (only a variable name differed) and are now unified without
behavior change.

### What the drift had already caused

**`draw_problem` had a real, live bug in two of the three copies.**
The original approach anchored the arithmetic operator to the *left edge
of the problem block*, which is sized to fit the widest number in the
book (so every rule lines up). That's fine when the block is narrow. It
breaks down for Division, where dividends run to 3 digits (up to 144): a
single-digit divisor like `7` right-aligns in a column sized for `144`,
leaving a large gap between the operator and its own digit — while the
gap *between adjacent problems* stayed small. The result: on dense
pages, the eye grouped the wrong digits together. Division's copy of
`draw_problem` had already been fixed (the operator anchors to the
*bottom number's* position instead), but that fix never made it back
into Multiplication's copy, because it was a separate file.

**The refactor promoted Division's fixed version to `engine/drawing.py`**
and applied it to all three books. Multiplication's dense pages measurably
improved as a result (verified: on a 100-problem page, the gap *between*
problems is now larger than the gap *inside* a problem, which is the
correct relationship — before the fix on this book it was inverted).

**Multiplication's page-sizing formula had never received the
"guaranteed writing room" fix that Division and Addition & Subtraction
got.** The other two books size their type so there's always a minimum
amount of clear space below the rule for a child to write an answer;
Multiplication was still using an older formula with no such guarantee.
Since Multiplication's numbers reach the same 3-digit range as
Division's (12 × 12 = 144), it now uses Division's width-aware, gutter-safe
sizing rather than reverting to a Multiplication-specific formula that
would just be a fourth slightly-different implementation of the same
idea.

**Two fact-family generators could silently produce duplicate problems.**
Division's and Addition & Subtraction's "fact family" pages build four
related facts from two numbers (e.g. `7 × 8 = 56`, `8 × 7 = 56`,
`56 ÷ 8 = 7`, `56 ÷ 7 = 8`). If the two numbers happened to be equal
(`5 × 5`), the family degenerates: two of the four facts become
identical, so the page silently prints a duplicate problem instead of
four distinct ones. Fixed in both generators by rejecting `a == b` when
building a family.

## Content bug: zero-heavy pages in Addition & Subtraction

Independent of the refactor: the original addition/subtraction problem
generator drew the second operand as `random(0, within - a)`. When the
first operand was large, that range collapses toward zero, so the
generator systematically over-produced problems like `9 + 0` and
`10 + 0`. On some pages, most of the bottom row was `X + 0` variants.

Fixed by switching to rejection sampling over the full valid range
(uniform over all `(a, b)` pairs with `a + b <= within`), plus an
explicit per-page cap on "trivial" problems — a zero operand, or a
subtraction that reduces to `X − X = 0` — so no single page is dominated
by either. Addition doubles (`3 + 3`) are deliberately *not* capped,
since doubles are a genuine fluency skill rather than a trivial case.

## Verification

Every change above was checked against the actual generated output, not
just reasoned about:

- All three books re-validated at zero answer errors across their full
  problem sets (Multiplication: 4,660 problems; Division: 4,130;
  Addition & Subtraction: 2,288).
- Division re-verified for zero division-by-zero and zero remainders
  (both are structurally impossible by how `div_problem` is built, but
  checked directly rather than assumed).
- Duplicate-problem checks run per-page (the only scope that matters —
  a problem repeating *within a page* is the actual defect; repeating
  across different pages of a ~100-page book is normal and expected).
  Zero duplicates found on any mixed, Mad Minute, or fact-family page
  across all three books; the only repeats occur on focus pages, where
  they're unavoidable by design (a focus page has ~13 distinct facts but
  fills 40 problem slots).
- Mirrored margins, the title-page stopwatch, and the certificate award
  seal confirmed present and rendering correctly in all three refactored
  outputs by direct inspection of the generated PDFs.
