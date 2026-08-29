"""
engine.headers
===============
The two drill-page header styles, shared across all three books:

  render_standard_header  -- compact header for focus / mixed pages
  render_mad_header       -- the elevated Mad Minute header with the
                              stopwatch and the "1 Minute!" goal

Both read their label text from `page["title"]` rather than a global
per-book operation constant, which is what makes them shareable: a
single-operation book (Multiplication) and a mixed-operation book
(Division's x/-:-, Addition & Subtraction's +/-) both just set the
right title string per page.
"""

from .drawing import draw_stopwatch, draw_fillin_row


def render_standard_header(doc, page, x0, x1, y1):
    """Clean header for focus / mid / endurance pages. Returns grid_top."""
    c = doc.c
    c.setFont("BodyBold", 14)
    c.drawString(x0, y1 - 14, f"{page['title']}  \u00b7  Practice {page['practice_no']}")
    c.setFont("Body", 10)
    c.setFillGray(0.3)
    c.drawString(x0, y1 - 28, page["subtitle"])
    c.setFillGray(0)
    fy = y1 - 45
    draw_fillin_row(c, x0, x1, fy, len(page["problems"]))
    return fy - 16


def render_mad_header(doc, page, x0, x1, y1):
    """Elevated, distinctive header for the Mad Minute page. Returns grid_top."""
    c = doc.c
    r = 22
    sw_cx = x0 + r + 4
    sw_cy = y1 - r - 14
    draw_stopwatch(c, sw_cx, sw_cy, r)
    tx = sw_cx + r + 16
    c.setFont("BodyBold", 26)
    c.drawString(tx, y1 - 26, "Mad Minute")
    c.setFont("Body", 11)
    c.setFillGray(0.35)
    c.drawString(tx, y1 - 43,
                 f"{page['title']}  \u00b7  Practice {page['practice_no']}  \u00b7  "
                 f"{len(page['problems'])} Problems")
    c.setFillGray(0)
    c.setFont("BodyBold", 16)
    c.drawRightString(x1, y1 - 22, "1 Minute!")
    c.setFont("Body", 9.5)
    c.setFillGray(0.4)
    c.drawRightString(x1, y1 - 38, "How many can you finish?")
    c.setFillGray(0)
    div_y = y1 - 2 * r - 22
    c.setLineWidth(1.2)
    c.setStrokeGray(0.25)
    c.line(x0, div_y, x1, div_y)
    c.setStrokeGray(0)
    fy = div_y - 20
    draw_fillin_row(c, x0, x1, fy, len(page["problems"]))
    return fy - 18
