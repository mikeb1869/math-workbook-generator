#!/usr/bin/env python3
"""
Division Practice Workbook  —  Grades 3-5, Facts 0-12
=============================================================
The companion to the Multiplication book. Same structure, same layout
engine, same page-size ladder (30 / 50 / 100), so a parent who buys
Multiplication finds an identical experience here.

Structure:
  Section 1  Focus Pages     one divisor per page (div by 1 .. div by 12)
  Section 2  Fact Families   the multiplication/division inverse
                             (7x8=56 -> 56/8=7) -- the series differentiator
  Section 3  Mixed Practice  all divisors shuffled (30 / 50 / 100 rotation)

Division rules enforced by construction:
  * CLEAN QUOTIENTS ONLY  -- no remainders (a FACTS book, not long division)
  * NO DIVISION BY ZERO   -- divisors are 1..12
  * Dividends run 0..144  (the inverse of the 0-12 multiplication table)

See multiplication.py's module docstring for the shared-engine rationale.
"""

import random
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from engine.layout import Doc, IN
from engine.drawing import draw_stopwatch, draw_award_seal
from engine.answer_keys import render_answer_keys
from engine.drill_page import render_drill_page as _render_drill_page

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
CONFIG = {
    "grade_label":   "Grades 3\u20135",
    "div_min":       1,          # smallest divisor (NEVER 0 - no division by zero)
    "div_max":       12,
    "quot_min":      0,
    "quot_max":      12,         # -> dividends reach 144

    "n_focus_pages": 12,
    "n_family":      10,
    "n_mixed":       60,

    "problems_focus": 40,
    "problems_mad":   30,
    "problems_mid":   50,
    "problems_end":   100,
    "problems_fam":   20,

    "mix_pattern":   ["mid", "mad", "mid", "end"],

    "seed":          777,
    "output":        "division_workbook_grades3-5_interior.pdf",

    "page":          letter,
    "margin_gutter": 0.75,
    "margin_outer":  0.5,
    "margin_top":    0.5,
    "margin_bottom": 0.55,
}

SYM_DIV = "\u00f7"
SYM_MUL = "\u00d7"

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Body",     F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("BodyBold", F + "DejaVuSans-Bold.ttf"))


# ---------------------------------------------------------------------------
# Problem generation. Each problem = (dividend, divisor, symbol, quotient).
# ---------------------------------------------------------------------------
def div_problem(divisor, quotient):
    """Built FROM the answer, so the quotient is always clean and exact."""
    dividend = divisor * quotient
    return (dividend, divisor, SYM_DIV, quotient)


def gen_focus(divisor, cfg, rng):
    """One page drilling a single divisor. Covers every quotient, then fills."""
    qlo, qhi = cfg["quot_min"], cfg["quot_max"]
    base = [div_problem(divisor, q) for q in range(qlo, qhi + 1)]
    out = list(base)
    while len(out) < cfg["problems_focus"]:
        out.append(div_problem(divisor, rng.randint(qlo, qhi)))
    rng.shuffle(out)
    return out[:cfg["problems_focus"]]


def gen_mixed(n, cfg, rng, zero_frac=0.10):
    """Mixed division drills with variety controls: cap zero-dividend problems
    (0 / d = 0) at ~zero_frac of the page, and no duplicate problems on a page.
    (Focus pages drill a small fact set and are generated separately -- their
    intentional repetition is left untouched.)"""
    out, seen = [], set()
    zeros = 0
    zero_cap = max(1, round(n * zero_frac))
    guard = 0
    while len(out) < n and guard < n * 400:
        guard += 1
        divisor  = rng.randint(cfg["div_min"], cfg["div_max"])
        quotient = rng.randint(cfg["quot_min"], cfg["quot_max"])
        p = div_problem(divisor, quotient)
        key = (p[0], p[1])
        is_zero = (quotient == 0)
        if key in seen:
            continue
        if is_zero and zeros >= zero_cap:
            continue
        seen.add(key)
        if is_zero:
            zeros += 1
        out.append(p)
    while len(out) < n:
        out.append(div_problem(rng.randint(cfg["div_min"], cfg["div_max"]),
                               rng.randint(cfg["quot_min"], cfg["quot_max"])))
    return out


def family_quad(cfg, rng):
    """The multiplication/division inverse: a x b = p, so p/a = b and p/b = a.

    THE DIFFERENTIATOR. Competitors sell reps; this teaches the relationship.
    a and b must differ -- if a==b the four facts collapse into two
    duplicates (5x5, 5x5, 25/5, 25/5), which isn't a real fact family.
    """
    a = rng.randint(2, cfg["div_max"])          # avoid 0 & 1 (trivial families)
    while True:
        b = rng.randint(2, cfg["div_max"])
        if b != a:
            break
    p = a * b
    return [
        (a, b, SYM_MUL, p),
        (b, a, SYM_MUL, p),
        (p, a, SYM_DIV, b),
        (p, b, SYM_DIV, a),
    ]


def build_pages(cfg):
    rng = random.Random(cfg["seed"])
    pages = []

    for d in range(cfg["div_min"], cfg["div_min"] + cfg["n_focus_pages"]):
        pages.append({
            "kind": "standard",
            "title": "Division",
            "subtitle": (f"Focus: Dividing by {d}  \u00b7  "
                         f"{cfg['problems_focus']} Problems"),
            "grid": (5, 8),
            "problems": gen_focus(d, cfg, rng),
        })

    for _ in range(cfg["n_family"]):
        probs = []
        for _ in range(cfg["problems_fam"] // 4):
            probs.extend(family_quad(cfg, rng))
        pages.append({
            "kind": "family",
            "title": "Fact Families",
            "subtitle": (f"How \u00d7 and \u00f7 Work Together  \u00b7  "
                         f"{len(probs)} Problems"),
            "grid": (4, 5),
            "problems": probs,
        })

    specs = {
        "mad": {"kind": "mad_minute", "grid": (5, 6),   "n": cfg["problems_mad"]},
        "mid": {"kind": "standard",   "grid": (5, 10),  "n": cfg["problems_mid"]},
        "end": {"kind": "standard",   "grid": (10, 10), "n": cfg["problems_end"]},
    }
    pat = cfg["mix_pattern"]
    for i in range(cfg["n_mixed"]):
        s = specs[pat[i % len(pat)]]
        pages.append({
            "kind": s["kind"],
            "title": "Mixed Practice",
            "subtitle": f"Dividing by 1\u201312  \u00b7  {s['n']} Problems",
            "grid": s["grid"],
            "problems": gen_mixed(s["n"], cfg, rng),
        })

    for i, p in enumerate(pages, start=1):
        p["practice_no"] = i
    return pages


def render_drill_page(doc, page):
    # Dividends reach 144 (3 digits), so use the width-aware, gutter-safe
    # sizing formula -- without it, dense pages visually smoosh together
    # (see CHANGELOG for the original bug this fixed).
    _render_drill_page(doc, page, min_write_in=0.30, gutter_in=0.16,
                       max_font=22, min_font=8)


# ---------------------------------------------------------------------------
# Front / back matter (this book's own content)
# ---------------------------------------------------------------------------
def render_front_matter(doc):
    c = doc.c
    cfg = doc.cfg

    x0, y0, x1, y1 = doc.new_page()
    cx = (x0 + x1) / 2
    draw_stopwatch(c, cx, doc.H * 0.72, 30)
    c.setFont("BodyBold", 34)
    c.drawCentredString(cx, doc.H * 0.60, "Division")
    c.setFont("BodyBold", 26)
    c.drawCentredString(cx, doc.H * 0.60 - 44, "Practice Workbook")
    c.setFont("Body", 15)
    c.setFillGray(0.3)
    c.drawCentredString(cx, doc.H * 0.60 - 76,
                        f"{cfg['grade_label']}  \u00b7  Facts 0\u201312  \u00b7  With Answer Key")
    c.setFillGray(0)
    c.setStrokeGray(0.45)
    c.setLineWidth(0.8)
    c.line(cx - 55, doc.H * 0.60 - 104, cx + 55, doc.H * 0.60 - 104)
    c.setStrokeGray(0)
    c.setFont("Body", 12)
    c.drawCentredString(cx, doc.H * 0.30, "by E. M. Porter")
    c.setFont("Body", 11)
    c.drawCentredString(cx, doc.H * 0.21, "This book belongs to")
    c.line(cx - 130, doc.H * 0.12, cx + 130, doc.H * 0.12)

    x0, y0, x1, y1 = doc.new_page()
    c.setFont("BodyBold", 20)
    c.drawString(x0, y1 - 22, "How to Use This Book")
    c.setFont("Body", 11)
    lines = [
        "",
        "This workbook builds fast, automatic recall of the division facts.",
        "",
        "1.  Start with the Focus pages. Each one drills a single divisor, so your",
        "     child masters dividing by 2, then by 3, and so on \u2014 one at a time.",
        "",
        "2.  Fact Families. These pages show how multiplication and division work",
        "     together: if 7 \u00d7 8 = 56, then 56 \u00f7 8 = 7. Understanding this connection",
        "     is the biggest shortcut in learning division \u2014 a child who knows their",
        "     times tables already knows their division facts. They just need to see",
        "     the link.",
        "",
        "3.  Mixed Practice. All divisors shuffled together. This is where real",
        "     fluency is built, because your child can no longer rely on a pattern.",
        "",
        "4.  The 30-problem Mad Minute is a classic fluency benchmark \u2014 the goal is",
        "     to finish in one minute. Treat it as a target to work toward, not a",
        "     day-one expectation. Beginners take longer, and the time drops with",
        "     practice. That steady improvement is exactly what you want to see.",
        "",
        "5.  Use the Progress Tracker to log each attempt, and the Answer Keys at",
        "     the back to check the work.",
        "",
        "Every problem in this book divides evenly \u2014 there are no remainders \u2014 so",
        "your child can focus purely on recalling the facts.",
        "",
        "A few minutes a day beats one long session. Keep it short and positive.",
    ]
    ty = y1 - 44
    for ln in lines:
        c.drawString(x0, ty, ln)
        ty -= 15

    x0, y0, x1, y1 = doc.new_page()
    c.setFont("BodyBold", 20)
    c.drawString(x0, y1 - 22, "My Progress Tracker")
    c.setFont("Body", 10)
    c.setFillGray(0.35)
    c.drawString(x0, y1 - 40,
                 "Record each practice so you can watch your time drop and your score climb.")
    c.setFillGray(0)
    headers = ["Date", "Practice #", "Time", "Score", "My Best?"]
    n_rows = 24
    tbl_top = y1 - 58
    col_w = (x1 - x0) / len(headers)
    row_h = (tbl_top - y0) / (n_rows + 1)
    c.setLineWidth(0.6)
    c.setFont("BodyBold", 10)
    for i, h in enumerate(headers):
        c.drawString(x0 + i * col_w + 4, tbl_top - row_h + 6, h)
    for r in range(n_rows + 2):
        yy = tbl_top - r * row_h
        c.line(x0, yy, x1, yy)
    for i in range(len(headers) + 1):
        xx = x0 + i * col_w
        c.line(xx, tbl_top, xx, tbl_top - (n_rows + 1) * row_h)

    x0, y0, x1, y1 = doc.new_page()
    c.setFont("BodyBold", 20)
    c.drawString(x0, y1 - 22, "Division Facts Table")
    c.setFont("Body", 10)
    c.setFillGray(0.35)
    c.drawString(x0, y1 - 40,
                 "Find the divisor on the left, then its dividend in that row \u2014 "
                 "the quotient is at the top of the column.")
    c.setFillGray(0)
    n = 13
    grid_top = y1 - 56
    size = min((x1 - x0) / (n + 1), (grid_top - y0) / (n + 1))
    ox, oy = x0, grid_top
    for i in range(n + 1):
        for j in range(n + 1):
            xx = ox + j * size
            yy = oy - i * size
            c.rect(xx, yy - size, size, size, stroke=1, fill=0)
            if i == 0 and j == 0:
                val = SYM_DIV
            elif i == 0:
                val = str(j - 1)
            elif j == 0:
                val = str(i - 1)
            else:
                val = str((i - 1) * (j - 1))
            bold = (i == 0 or j == 0)
            c.setFont("BodyBold" if bold else "Body", size * 0.38)
            c.drawCentredString(xx + size / 2, yy - size * 0.66, val)
    doc.footer()


def render_back_matter(doc):
    c = doc.c
    x0, y0, x1, y1 = doc.new_page()
    cx = (x0 + x1) / 2
    c.setLineWidth(3)
    c.rect(x0 + 10, y0 + 10, (x1 - x0) - 20, (y1 - y0) - 20, stroke=1, fill=0)
    c.setFont("BodyBold", 30)
    c.drawCentredString(cx, doc.H * 0.66, "Certificate of")
    c.drawCentredString(cx, doc.H * 0.66 - 38, "Achievement")
    c.setFont("Body", 14)
    c.drawCentredString(cx, doc.H * 0.50, "Awarded to")
    c.line(cx - 150, doc.H * 0.50 - 54, cx + 150, doc.H * 0.50 - 54)
    c.drawCentredString(cx, doc.H * 0.37, "for mastering the math facts. Great work!")
    draw_award_seal(c, cx, doc.H * 0.21, 44)
    doc.footer()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    cfg = CONFIG
    pages = build_pages(cfg)
    max_num_str = str(cfg["div_max"] * cfg["quot_max"])
    doc = Doc(cfg, max_num_str)

    render_front_matter(doc)
    n_front = doc.pageno

    for p in pages:
        render_drill_page(doc, p)
    n_drills = doc.pageno - n_front

    ks = doc.pageno
    render_answer_keys(doc, pages)
    n_keys = doc.pageno - ks

    render_back_matter(doc)
    total = doc.pageno
    doc.save()

    from collections import Counter
    kinds = Counter(p["title"] for p in pages)
    print(f"Front matter : {n_front} pages")
    print(f"Drill pages  : {n_drills} pages")
    for k, v in kinds.items():
        print(f"   {k:<16}: {v}")
    print(f"Answer keys  : {n_keys} pages")
    print(f"Back matter  : 1 page")
    print(f"TOTAL        : {total} pages   (target <=108 for the flat print tier)")
    print(f"Saved -> {cfg['output']}")


if __name__ == "__main__":
    main()
