#!/usr/bin/env python3
"""
Addition & Subtraction Practice Workbook  —  Grades 1-2, Facts Within 20
========================================================================
A companion to the Multiplication and Division books, built for TWO
operations and a YOUNGER audience.

Structure (a deliberate hybrid):
  Section 1  Build Addition       (progressive: within 10 -> within 20)
  Section 2  Build Subtraction    (progressive: within 10 -> within 20)
  Section 3  Fact Families        (the inverse relationship: 8+5=13, 13-5=8)
  Section 4  Mixed Practice       (+ and - shuffled on the same page)

Key differences from the other two books, all deliberate:
  * Facts WITHIN 20 (not a 0-12 factor table) -- no per-factor focus pages,
    since "fact family" for addition doesn't mean the same thing it does
    for multiplication.
  * BIGGER type / FEWER problems per page -- Grades 1-2 have larger
    handwriting and weaker fine-motor control than the Grades 3-5 audience,
    so this book calls the shared drill-page renderer with different
    sizing constants (see render_drill_page below).
  * Reference page is an addition table (not a multiplication/division grid)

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
    "grade_label":  "Grades 1\u20132",
    "within":       20,
    "easy_within":  10,

    "n_add":        16,
    "n_sub":        16,
    "n_family":     10,
    "n_mixed":      44,

    # page sizes -- SMALLER than the other books. Younger kids, bigger writing.
    "problems_mad":   20,        # 4 x 5
    "problems_mid":   30,        # 5 x 6
    "problems_end":   40,        # 5 x 8  (was 50 -- too dense for G1-2, see CHANGELOG)
    "problems_build": 24,        # 4 x 6
    "problems_fam":   20,

    "mix_pattern":  ["mid", "mad", "mid", "end"],

    "seed":         2026,
    "output":       "addition_subtraction_workbook_grades1-2_interior.pdf",

    "page":          letter,
    "margin_gutter": 0.75,
    "margin_outer":  0.5,
    "margin_top":    0.5,
    "margin_bottom": 0.55,
}

SYM_ADD = "+"
SYM_SUB = "\u2212"

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Body",     F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("BodyBold", F + "DejaVuSans-Bold.ttf"))


# ---------------------------------------------------------------------------
# Problem generation. Each problem = (top, bottom, symbol, answer).
# Carrying the symbol per-problem is what lets a single page MIX + and -.
# ---------------------------------------------------------------------------
def add_problem(within, rng):
    # uniform over all valid pairs (a,b >= 0, a+b <= within) via rejection.
    # a naive `b = randint(0, within-a)` massively over-produces "large + 0"
    # -- see CHANGELOG for the bug this replaced.
    while True:
        a = rng.randint(0, within)
        b = rng.randint(0, within)
        if a + b <= within:
            return (a, b, SYM_ADD, a + b)


def sub_problem(within, rng):
    # uniform over all valid pairs (0 <= b <= total <= within) via rejection.
    while True:
        total = rng.randint(0, within)
        b = rng.randint(0, within)
        if b <= total:
            return (total, b, SYM_SUB, total - b)


def gen_drill_page(gens, within, n, rng, trivial_frac=0.12):
    """Build one page of n problems with variety controls:
      * cap 'trivial' problems -- a zero operand, OR a subtraction that
        equals zero (X - X) -- at ~trivial_frac of the page, combined
      * no exact-duplicate problems on the same page
      * never the trivial 0+0 / 0-0
    Addition doubles (X + X, e.g. 3+3=6) are NOT trivial -- doubles are a
    useful fluency skill -- so they're left uncapped.
    `gens` is a list of problem-generators to sample from (add, sub, or both)."""
    out, seen = [], set()
    trivial = 0
    trivial_cap = max(1, round(n * trivial_frac))
    guard = 0
    while len(out) < n and guard < n * 400:
        guard += 1
        p = rng.choice(gens)(within, rng)
        a, b, sym, ans = p
        if a == 0 and b == 0:
            continue
        is_trivial = (a == 0 or b == 0) or (sym == SYM_SUB and ans == 0)
        key = (a, b, sym)
        if key in seen:
            continue
        if is_trivial and trivial >= trivial_cap:
            continue
        seen.add(key)
        if is_trivial:
            trivial += 1
        out.append(p)
    while len(out) < n:
        out.append(rng.choice(gens)(within, rng))
    return out


def family_quad(within, rng):
    """One fact family: a+b, b+a, sum-a, sum-b. Teaches the inverse relationship.
    a and b must differ -- if a==b the four facts collapse into two
    duplicates (10+10, 10+10, 20-10, 20-10), which isn't a real fact family."""
    while True:
        a = rng.randint(1, within - 1)
        b = rng.randint(1, within - a)
        if a != b:
            break
    s = a + b
    return [
        (a, b, SYM_ADD, s),
        (b, a, SYM_ADD, s),
        (s, a, SYM_SUB, b),
        (s, b, SYM_SUB, a),
    ]


def build_pages(cfg):
    rng = random.Random(cfg["seed"])
    pages = []
    easy, full = cfg["easy_within"], cfg["within"]

    for i in range(cfg["n_add"]):
        within = easy if i < cfg["n_add"] // 2 else full
        pages.append({
            "kind": "standard",
            "title": "Addition",
            "subtitle": f"Build Addition  \u00b7  Within {within}  \u00b7  {cfg['problems_build']} Problems",
            "grid": (4, 6),
            "problems": gen_drill_page([add_problem], within, cfg["problems_build"], rng),
        })

    for i in range(cfg["n_sub"]):
        within = easy if i < cfg["n_sub"] // 2 else full
        pages.append({
            "kind": "standard",
            "title": "Subtraction",
            "subtitle": f"Build Subtraction  \u00b7  Within {within}  \u00b7  {cfg['problems_build']} Problems",
            "grid": (4, 6),
            "problems": gen_drill_page([sub_problem], within, cfg["problems_build"], rng),
        })

    for _ in range(cfg["n_family"]):
        probs = []
        for _ in range(cfg["problems_fam"] // 4):
            probs.extend(family_quad(full, rng))
        pages.append({
            "kind": "family",
            "title": "Fact Families",
            "subtitle": f"How + and \u2212 Work Together  \u00b7  Within {full}  \u00b7  {len(probs)} Problems",
            "grid": (4, 5),
            "problems": probs,
        })

    specs = {
        "mad": {"kind": "mad_minute", "grid": (4, 5), "n": cfg["problems_mad"]},
        "mid": {"kind": "standard",   "grid": (5, 6), "n": cfg["problems_mid"]},
        "end": {"kind": "standard",   "grid": (5, 8), "n": cfg["problems_end"]},
    }
    pat = cfg["mix_pattern"]
    for i in range(cfg["n_mixed"]):
        s = specs[pat[i % len(pat)]]
        probs = gen_drill_page([add_problem, sub_problem], full, s["n"], rng)
        pages.append({
            "kind": s["kind"],
            "title": "Mixed Practice",
            "subtitle": f"Addition & Subtraction  \u00b7  Within {full}  \u00b7  {s['n']} Problems",
            "grid": s["grid"],
            "problems": probs,
        })

    for i, p in enumerate(pages, start=1):
        p["practice_no"] = i
    return pages


def render_drill_page(doc, page):
    # Grades 1-2: keep numerals large (up to 26pt) and guarantee 0.40in of
    # clear writing room under every rule -- a bigger reservation than the
    # Grades 3-5 books use, because younger kids write bigger and need more
    # room. No width-based gutter needed here (numbers only run to 2 digits).
    _render_drill_page(doc, page, min_write_in=0.40, gutter_in=0.0,
                       max_font=26, min_font=14)


# ---------------------------------------------------------------------------
# Front / back matter (this book's own content)
# ---------------------------------------------------------------------------
def render_front_matter(doc):
    c = doc.c
    cfg = doc.cfg

    x0, y0, x1, y1 = doc.new_page()
    cx = (x0 + x1) / 2
    draw_stopwatch(c, cx, doc.H * 0.77, 26)
    c.setFont("BodyBold", 32)
    c.drawCentredString(cx, doc.H * 0.64, "Addition &")
    c.drawCentredString(cx, doc.H * 0.64 - 40, "Subtraction")
    c.setFont("BodyBold", 26)
    c.drawCentredString(cx, doc.H * 0.64 - 78, "Practice Workbook")
    c.setFont("Body", 15)
    c.setFillGray(0.3)
    c.drawCentredString(cx, doc.H * 0.64 - 112,
                        f"{cfg['grade_label']}  \u00b7  Facts Within {cfg['within']}  \u00b7  With Answer Key")
    c.setFillGray(0)
    c.setStrokeGray(0.45)
    c.setLineWidth(0.8)
    c.line(cx - 55, doc.H * 0.64 - 140, cx + 55, doc.H * 0.64 - 140)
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
        "This workbook builds fast, confident recall of the addition and",
        f"subtraction facts within {cfg['within']}.",
        "",
        "1.  Build Addition. Start here. Pages begin with facts within 10 and",
        f"     grow to facts within {cfg['within']} as your child gains confidence.",
        "",
        "2.  Build Subtraction. Same progression, one operation at a time.",
        "",
        "3.  Fact Families. These pages show how addition and subtraction work",
        "     together: if 8 + 5 = 13, then 13 \u2212 5 = 8. Understanding this",
        "     connection means learning both operations at once \u2014 and it makes",
        "     subtraction far less intimidating.",
        "",
        "4.  Mixed Practice. Addition and subtraction shuffled together. This is",
        "     where real fluency is built, because your child must decide which",
        "     operation each problem needs.",
        "",
        "5.  The 20-problem Mad Minute is a classic fluency benchmark \u2014 the goal",
        "     is to finish in one minute. Treat it as a target to work toward, not",
        "     a day-one expectation. Beginners take longer, and the time drops with",
        "     practice. That steady improvement is exactly what you want to see.",
        "",
        "6.  Use the Progress Tracker to log each attempt, and the Answer Keys at",
        "     the back to check the work.",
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
    c.drawString(x0, y1 - 40, "Record each practice so you can watch your time drop and your score climb.")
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
    c.drawString(x0, y1 - 22, "Addition Table")
    c.setFont("Body", 10)
    c.setFillGray(0.35)
    c.drawString(x0, y1 - 40, "Keep this handy while you learn. Cover it once the facts feel automatic.")
    c.setFillGray(0)
    n = 11
    grid_top = y1 - 52
    size = min((x1 - x0) / (n + 1), (grid_top - y0) / (n + 1))
    ox, oy = x0, grid_top
    for i in range(n + 1):
        for j in range(n + 1):
            xx = ox + j * size
            yy = oy - i * size
            c.rect(xx, yy - size, size, size, stroke=1, fill=0)
            if i == 0 and j == 0:
                val = "+"
            elif i == 0:
                val = str(j - 1)
            elif j == 0:
                val = str(i - 1)
            else:
                val = str((i - 1) + (j - 1))
            bold = (i == 0 or j == 0)
            c.setFont("BodyBold" if bold else "Body", size * 0.40)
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
    max_num_str = str(cfg["within"])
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
