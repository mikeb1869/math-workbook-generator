"""
engine.drill_page
==================
Renders one drill page: header (standard or Mad Minute) + the problem
grid, with each problem sized so there's guaranteed clear space to write
the answer.

This is shared logic, but the SIZING CONSTANTS are deliberately passed in
per book rather than hard-coded, because they encode real, hard-won
decisions that shouldn't be flattened into one number:

  - Grades 1-2 (Addition & Subtraction) need noticeably larger type and
    more writing room than Grades 3-5 -- younger kids have bigger
    handwriting and less developed fine motor control.
  - Division's dividends run to 3 digits (up to 144), so its problems
    need a wider column and a minimum gutter between adjacent problems,
    or dense pages visually smoosh together (see CHANGELOG).

min_write_in : inches of guaranteed clear space below the rule
gutter_in    : minimum clear space between adjacent problem columns
               (only matters for 3-digit books; harmless default elsewhere)
max_font/min_font : the font-size band to solve within
"""

from .drawing import draw_problem
from .headers import render_standard_header, render_mad_header
from reportlab.pdfbase import pdfmetrics

IN = 72.0


def render_drill_page(doc, page, min_write_in=0.30, gutter_in=0.0,
                      max_font=22, min_font=8, family_hairlines=True):
    c = doc.c
    x0, y0, x1, y1 = doc.new_page()
    W = x1 - x0

    if page["kind"] == "mad_minute":
        grid_top = render_mad_header(doc, page, x0, x1, y1)
    else:
        grid_top = render_standard_header(doc, page, x0, x1, y1)

    cols, rows = page["grid"]
    cell_w = W / cols
    cell_h = (grid_top - y0) / rows
    min_write = min_write_in * IN

    if gutter_in > 0:
        # width-constrained sizing (division): solve for the font size that
        # keeps a full problem block within the cell minus a fixed gutter.
        gutter = gutter_in * IN
        usable_w = cell_w - gutter
        probe = pdfmetrics.stringWidth(doc.max_num_str + "\u00f7", "Body", 1.0) + 0.40
        size_by_width = usable_w / probe
    else:
        size_by_width = cell_w * 0.34

    size_by_height = (cell_h - min_write) / 2.5
    size = min(size_by_width, size_by_height, max_font)
    size = max(min_font, size)

    for i, (a, b, sym, ans) in enumerate(page["problems"]):
        r, cc = divmod(i, cols)
        cx = x0 + cc * cell_w + cell_w * 0.5
        ctop = grid_top - r * cell_h - cell_h * 0.12
        draw_problem(c, cx, ctop, a, b, sym, size, doc.max_num_str)
        if (family_hairlines and page["kind"] == "family"
                and (i + 1) % cols == 0 and (i + 1) < len(page["problems"])):
            yy = grid_top - ((i // cols) + 1) * cell_h - 2
            c.setStrokeGray(0.82)
            c.setLineWidth(0.5)
            c.line(x0, yy, x1, yy)
            c.setStrokeGray(0)
    doc.footer()
