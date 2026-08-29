# Math Workbook Generator

A small, config-driven publishing engine that generates print-ready KDP
paperback interiors for a series of elementary math practice workbooks —
Multiplication, Division, and Addition & Subtraction — from a shared
rendering system in [`engine/`](./engine).

Each book is ~100 pages, thousands of arithmetic problems, a
guaranteed-correct answer key, and KDP-compliant print specs (trim size,
mirrored binding margins, embedded fonts). All three are live, published
titles on Amazon.

## Why this exists

I self-publish a small series of children's math workbooks. Rather than
laying out ~100 pages by hand in a design tool, I built a Python/ReportLab
generator: describe a book in a config dict, and it produces a
print-ready PDF — every problem, every answer key entry, every page of
front and back matter — deterministically, from a seed.

The interesting engineering problem wasn't "generate a PDF." It was:
three books that are clearly the same *product family* (same layout
language, same print specs, same series motifs) but with real,
non-negotiable differences — different operations, different audiences,
different number ranges — and figuring out where to draw the line
between *shared* and *book-specific* without either duplicating
everything or forcing a false uniformity.

## Architecture

```
engine/
  layout.py        Doc class: page geometry, mirrored margins, pagination
  drawing.py        draw_problem, draw_stopwatch, draw_award_seal, draw_fillin_row
  headers.py        the two page-header styles (standard / "Mad Minute")
  drill_page.py     renders one problem grid, parameterized per-book
  answer_keys.py    generates the answer key from the same problem records
                     used to draw the drill pages -- it cannot go out of sync

multiplication.py   book-specific: problem generation, front/back matter, CONFIG
division.py         same
addsub.py            same
```

Each book file is intentionally thin. It owns three things that are
*genuinely* specific to that title and shouldn't be forced into a shared
abstraction:

- **Problem generation** — the actual math and the variety rules (see
  below). Multiplication draws factor pairs; Division builds a problem
  *from* its answer so a remainder is structurally impossible; Addition &
  Subtraction generates two operations and interleaves them.
- **Front/back matter content** — title pages, reference tables (a
  multiplication grid vs. a division facts table vs. an addition table),
  and the certificate. The *shapes* are shared (`draw_stopwatch`,
  `draw_award_seal`); the content isn't.
- **Sizing constants** passed into the shared `render_drill_page` —
  Grades 1–2 need larger type and more guaranteed writing room than
  Grades 3–5; a book with 3-digit answers needs a wider, gutter-safe
  column that a book with 2-digit answers doesn't. These are real,
  audience-driven decisions, not accidental duplication — see
  `drill_page.py`'s docstring for the reasoning.

Everything else — page layout, margins, the two header styles, the
drawing primitives, the answer-key renderer — is shared, because it was
either byte-identical or functionally identical across all three books
before the refactor. See [CHANGELOG.md](./CHANGELOG.md) for what that
refactor found and fixed.

## What each book does differently, on purpose

| | Multiplication | Division | Addition & Subtraction |
|---|---|---|---|
| Audience | Grades 3–5 | Grades 3–5 | Grades 1–2 |
| Range | Facts 0–12 | Facts 0–12, no remainders | Facts within 20 |
| Structure | Focus → Mixed | Focus → **Fact Families** → Mixed | Build Add → Build Sub → **Fact Families** → Mixed |
| Differentiator | Timed "Mad Minute" drills | Teaches the ×/÷ inverse relationship | Teaches the +/− inverse relationship |

The "Fact Families" section is the actual product decision this project
is built around: instead of just drilling repetitions, several sections
explicitly teach the inverse relationship between operations (7 × 8 = 56,
so 56 ÷ 8 = 7). That's implemented as its own page `kind` in the shared
drill-page renderer, with a hairline rule every 4 problems to visually
group each fact family — a small rendering detail that only matters
because it's teaching a relationship, not just presenting problems.

## Correctness, by construction

Every problem is generated *with* its answer — there is no separate "now
compute the key" step that could drift out of sync with the drill page.
`engine/answer_keys.py` renders the key straight from the same records
used to draw the blanks. A generated book is validated before publishing:

```python
pages = multiplication.build_pages(CONFIG)
assert all(a * b == ans for p in pages for (a, b, sym, ans) in p["problems"])
```

Division additionally guarantees no remainders and no division by zero
by construction — a problem is built *from* a clean quotient
(`dividend = divisor * quotient`), so an unclean one is structurally
impossible rather than merely unlikely.

## Running it

```bash
pip install reportlab
python3 multiplication.py   # or division.py / addsub.py
```

Each script prints a page-count breakdown and writes a print-ready PDF.
Sample output for all three is in [`samples/`](./samples).

To retarget a book — a different seed, a different problem mix, a
different page count — edit the `CONFIG` dict at the top of its file.
Nothing else needs to change.

## What I'd do next

- Extract `engine.problems`, a small shared toolkit for the
  "generate N problems for a page, with variety controls (cap trivial
  answers, no duplicates, respect a target count)" pattern that
  currently has three independent implementations. It's closer to
  shareable than the other book-specific code, but the three books'
  variety rules (what counts as "trivial") differ enough that I didn't
  want to force it without a fourth book to validate the abstraction
  against.
- A `--validate` CLI flag that runs the correctness assertions above and
  exits non-zero on failure, instead of a separate script.
