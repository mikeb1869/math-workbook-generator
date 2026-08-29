#!/usr/bin/env python3
"""
Multiplication Practice Workbook  —  Grades 3-5, Facts 0-12
=============================================================
Generates a complete, print-ready 8.5x11 PDF interior. Structure:
  Section 1  Focus Pages     one factor per page (x0 through x12)
  Section 2  Mixed Practice  all factors shuffled (30 / 50 / 100 rotation)

Answer keys CANNOT be wrong: every problem and its answer come from the
same generated record, rendered once as a blank on the drill page and
once as a solution in the key.

This file is intentionally thin -- the rendering engine (page layout,
drawing primitives, headers, answer keys) lives in engine/ and is shared
with the Division and Addition & Subtraction generators. What's here is
just this book's own math (problem generation) and its own content
(front/back matter).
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
    "grade_label":       "Grades 3\u20135",
    "fact_min":          0,
    "fact_max":          12,
    "num_mixed_drills":  72,

    "problems_mad":    30,                              # 5 x 6
    "problems_mid":    50,                               # 5 x 10
    "problems_end":    100,                              # 10 x 10
    "mix_pattern":     ["mid", "mad", "mid", "end"],
    "problems_focus":  40,                                # 5 x 8

    "seed":    42,
    "output":  "multiplication_practice_workbook_grades3-5_interior.pdf",

    "page":           letter,
    "margin_gutter":  0.75,   # binding-side margin (mirrored, alternates by page)
    "margin_outer":   0.5,
    "margin_top":     0.5,
    "margin_bottom":  0.55,
}

SYM = "\u00d7"

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Body",     F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("BodyBold", F + "DejaVuSans-Bold.ttf"))


# ---------------------------------------------------------------------------
# Problem generation. Each problem = (a, b, symbol, answer) -- the 4-tuple
# format shared with Division and Addition & Subtraction, which is what
# lets this book use the same header/answer-key renderers as the others.
# ---------------------------------------------------------------------------
def make_problem(a, b):
    return (a, b, SYM, a * b)


def gen_focus_problems(focus, lo, hi, count, rng):
    """One factor family (e.g. all x6). Cover each fact, then fill by shuffling."""
    base = [make_problem(focus, k) for k in range(lo, hi + 1)]
    out = list(base)
    while len(out) < count:
        out.append(make_problem(focus, rng.randint(lo, hi)))
    rng.shuffle(out)
    return out[:count]


def gen_mixed_problems(lo, hi, count, rng, zero_frac=0.10):
    """Mixed drills with variety controls: cap zero-operand problems (xN = 0)
    at ~zero_frac of the page, and no duplicate problems on the same page.
    (The x0 focus page is generated separately and stays intentionally
    all-zero -- that's its whole point.)"""
    out, seen = [], set()
    zeros = 0
    zero_cap = max(1, round(count * zero_frac))
    guard = 0
    while len(out) < count and guard < count * 400:
        guard += 1
        a, b = rng.randint(lo, hi), rng.randint(lo, hi)
        prob = make_problem(a, b)
        key = (a, b)
        is_zero = (a == 0 or b == 0)
        if key in seen:
            continue
        if is_zero and zeros >= zero_cap:
            continue
        seen.add(key)
        if is_zero:
            zeros += 1
        out.append(prob)
    while len(out) < count:
        out.append(make_problem(rng.randint(lo, hi), rng.randint(lo, hi)))
    return out


def build_pages(cfg):
    rng = random.Random(cfg["seed"])
    lo, hi = cfg["fact_min"], cfg["fact_max"]
    pages = []

    for f in range(lo, hi + 1):
        pages.append({
            "title": "Multiplication",
            "kind": "focus",
            "subtitle": f"Focus: {SYM} {f}  \u00b7  {cfg['problems_focus']} Problems",
            "grid": (5, 8),
            "problems": gen_focus_problems(f, lo, hi, cfg["problems_focus"], rng),
        })

    specs = {
        "mad": {"kind": "mad_minute", "grid": (5, 6),   "n": cfg["problems_mad"]},
        "mid": {"kind": "standard",   "grid": (5, 10),  "n": cfg["problems_mid"]},
        "end": {"kind": "standard",   "grid": (10, 10), "n": cfg["problems_end"]},
    }
    pattern = cfg["mix_pattern"]
    for i in range(cfg["num_mixed_drills"]):
        s = specs[pattern[i % len(pattern)]]
        pages.append({
            "title": "Multiplication",
            "kind": s["kind"],
            "subtitle": f"Mixed Facts {lo}\u2013{hi}  \u00b7  {s['n']} Problems",
            "grid": s["grid"],
            "problems": gen_mixed_problems(lo, hi, s["n"], rng),
        })

    for idx, p in enumerate(pages, start=1):
        p["practice_no"] = idx
    return pages


def render_drill_page(doc, page):
    # NOTE: multiplication's dividends/products reach 144 (12x12), the same
    # width as Division's, so this book uses Division's width-aware,
    # gutter-safe sizing (gutter_in=0.16) rather than the simpler
    # height-only formula. This guarantees write-room the way Division and
    # Addition & Subtraction already do. See CHANGELOG for why this
    # matters -- the pre-refactor version of this book did NOT have that
    # guarantee and could in principle produce a cramped dense page.
    _render_drill_page(doc, page, min_write_in=0.30, gutter_in=0.16,
                       max_font=22, min_font=8)


# ---------------------------------------------------------------------------
# Front / back matter (this book's own content -- not shared)
# ---------------------------------------------------------------------------
def render_front_matter(doc):
    c = doc.c
    cfg = doc.cfg

    x0, y0, x1, y1 = doc.new_page()
    cx = (x0 + x1) / 2
    draw_stopwatch(c, cx, doc.H * 0.72, 30)
    c.setFont("BodyBold", 34)
    c.drawCentredString(cx, doc.H * 0.60, "Multiplication")
    c.setFont("BodyBold", 26)
    c.drawCentredString(cx, doc.H * 0.60 - 44, "Practice Workbook")
    c.setFont("Body", 15)
    c.setFillGray(0.3)
    c.drawCentredString(cx, doc.H * 0.60 - 76,
                        f"{cfg['grade_label']}  \u00b7  Facts {cfg['fact_min']}\u2013{cfg['fact_max']}  \u00b7  With Answer Key")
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
        "This workbook builds fast, automatic recall of the multiplication facts.",
        "",
        "1.  Start with the Focus pages. Each one drills a single fact family so",
        "     your child masters it before mixing facts together.",
        "",
        "2.  Move on to the Mixed drills (30, 50, and 100 problems). Set a timer,",
        "     write the answers, then log the time and score at the top of the page.",
        "",
        "3.  The 30-problem Mad Minute is a classic fluency benchmark \u2014 the goal is",
        "     to finish in one minute. Treat it as a target to work toward, not a",
        "     day-one expectation. Beginners take longer, and the time drops with",
        "     practice. That steady improvement is exactly what you want to see.",
        "",
        "4.  Use the Progress Tracker on the next page to record each attempt.",
        "     Watching the time drop is the whole point \u2014 it keeps kids motivated.",
        "",
        "5.  Check answers using the Answer Keys at the back. Every key is labeled",
        "     with the same Practice number shown on the drill page.",
        "",
        "A few minutes a day beats one long session. Keep it short, keep it",
        "positive, and celebrate the improving times.",
    ]
    ty = y1 - 44
    for ln in lines:
        c.drawString(x0, ty, ln)
        ty -= 16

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
    c.drawString(x0, y1 - 22, "Multiplication Table")
    c.setFont("Body", 10)
    c.setFillGray(0.35)
    c.drawString(x0, y1 - 40, "Keep this handy while you learn. Cover it once the facts feel automatic.")
    c.setFillGray(0)
    lo, hi = cfg["fact_min"], cfg["fact_max"]
    n = hi - lo + 1
    grid_top = y1 - 52
    size = min((x1 - x0) / (n + 1), (grid_top - y0) / (n + 1))
    ox, oy = x0, grid_top
    for i in range(n + 1):
        for j in range(n + 1):
            xx = ox + j * size
            yy = oy - i * size
            c.rect(xx, yy - size, size, size, stroke=1, fill=0)
            if i == 0 and j == 0:
                val = SYM
            elif i == 0:
                val = str(lo + j - 1)
            elif j == 0:
                val = str(lo + i - 1)
            else:
                val = str((lo + i - 1) * (lo + j - 1))
            bold = (i == 0 or j == 0)
            c.setFont("BodyBold" if bold else "Body", size * 0.4)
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
    max_num_str = str(max(max(a, b) for p in pages for (a, b, sym, ans) in p["problems"]))
    doc = Doc(cfg, max_num_str)

    render_front_matter(doc)
    n_front = doc.pageno

    for p in pages:
        render_drill_page(doc, p)
    n_drills = doc.pageno - n_front

    key_start = doc.pageno
    render_answer_keys(doc, pages)
    n_keys = doc.pageno - key_start

    render_back_matter(doc)
    total = doc.pageno
    doc.save()

    print(f"Front matter   : {n_front} pages")
    print(f"Drill pages    : {n_drills} pages "
          f"({cfg['fact_max']-cfg['fact_min']+1} focus + {cfg['num_mixed_drills']} mixed)")
    print(f"Answer keys    : {n_keys} pages")
    print(f"Back matter    : 1 page")
    print(f"TOTAL PAGES    : {total}   (target: <=108 for the flat print tier)")
    print(f"Saved -> {cfg['output']}")


if __name__ == "__main__":
    main()
