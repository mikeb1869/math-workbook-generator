"""
engine.drawing
===============
Shared vector-drawing primitives used by every book: the arithmetic
problem block, the stopwatch motif, the certificate award seal, and the
Name/Date/Time/Score fill-in row.

These were originally copy-pasted into each book's generator file and
had drifted slightly out of sync (see README: "What the refactor fixed").
draw_problem() below is the corrected version — the operator is anchored
to the bottom number rather than the block's left edge, which is what
keeps problems visually grouped correctly on dense pages (see
CHANGELOG / the division-book fix for the full story).
"""

import math


def draw_problem(c, cx, top, top_num, bot_num, sym, size, ref_num_str,
                 show_answer=False, answer=None):
    """Vertical problem block, centered at cx, with a UNIFORM rule width.

    The rule spans a fixed width (set by ref_num_str, the widest number in
    the book) so every rule matches regardless of how many digits a given
    problem has. The operator is placed relative to the BOTTOM NUMBER's
    actual left edge -- not the block edge -- so the gap inside a problem
    stays small even when that number is short (e.g. "7" under "144").
    Getting this wrong makes the eye group the wrong digits together on
    dense pages -- the bug that originally motivated this fix.
    """
    c.setFont("Body", size)
    gap = size * 1.15
    w_ref = c.stringWidth(ref_num_str, "Body", size)   # uniform number column
    w_op = c.stringWidth(sym, "Body", size)
    op_gap = size * 0.40
    block_w = w_op + op_gap + w_ref
    right = cx + block_w / 2
    left = cx - block_w / 2

    c.drawRightString(right, top - size, str(top_num))
    bot_str = str(bot_num)
    w_bot = c.stringWidth(bot_str, "Body", size)
    c.drawRightString(right, top - size - gap, bot_str)

    op_x = max(left, right - w_bot - op_gap - w_op)
    c.drawString(op_x, top - size - gap, sym)

    line_y = top - size - gap - size * 0.35
    c.setLineWidth(max(0.6, size * 0.04))
    c.line(left, line_y, right, line_y)

    if show_answer:
        c.setFont("BodyBold", size)
        c.drawRightString(right, line_y - size, str(answer))


def draw_stopwatch(c, cx, cy, r):
    """A clean vector stopwatch centered at (cx, cy) with body radius r."""
    lw = max(1.2, r * 0.09)
    c.saveState()
    c.setStrokeGray(0)
    c.setLineWidth(lw)
    c.setLineCap(1)
    # crown (stem) on top
    stem_w, stem_h = r * 0.5, r * 0.30
    c.roundRect(cx - stem_w / 2, cy + r + r * 0.06, stem_w, stem_h, stem_h * 0.3,
                stroke=1, fill=0)
    c.line(cx, cy + r + r * 0.06 + stem_h, cx, cy + r + r * 0.06 + stem_h + r * 0.16)
    # start/stop buttons at ~45 degrees
    for ang in (48, 132):
        a = math.radians(ang)
        c.line(cx + r * math.cos(a), cy + r * math.sin(a),
               cx + (r + r * 0.22) * math.cos(a), cy + (r + r * 0.22) * math.sin(a))
    # body
    c.circle(cx, cy, r, stroke=1, fill=0)
    # tick marks
    for k in range(12):
        a = math.radians(k * 30)
        c.setLineWidth(max(0.7, lw * 0.55))
        c.line(cx + r * 0.80 * math.cos(a), cy + r * 0.80 * math.sin(a),
               cx + r * 0.92 * math.cos(a), cy + r * 0.92 * math.sin(a))
    # hand
    c.setLineWidth(lw)
    ha = math.radians(62)
    c.line(cx, cy, cx + r * 0.6 * math.cos(ha), cy + r * 0.6 * math.sin(ha))
    c.circle(cx, cy, r * 0.07, stroke=0, fill=1)
    c.restoreState()


def draw_award_seal(c, cx, cy, r):
    """B&W award medallion: sunburst ring, double ring, stopwatch center, ribbon tails."""
    c.saveState()
    c.setStrokeGray(0)
    # ribbon tails (behind the medallion; the white-filled rings cover their tops)
    c.setLineWidth(1.4)
    for s in (-1, 1):
        top_y = cy - r * 0.30
        bot_y = cy - r - 42
        p = c.beginPath()
        p.moveTo(cx + s * 4 - 8, top_y)
        p.lineTo(cx + s * 4 + 8, top_y)
        p.lineTo(cx + s * 20 + 8, bot_y)
        p.lineTo(cx + s * 20, bot_y + 10)
        p.lineTo(cx + s * 20 - 8, bot_y)
        p.close()
        c.setFillGray(1)
        c.drawPath(p, stroke=1, fill=1)
    # sunburst ticks around the rim
    c.setLineWidth(1.1)
    for k in range(24):
        a = math.radians(k * 15)
        c.line(cx + r * 1.02 * math.cos(a), cy + r * 1.02 * math.sin(a),
               cx + r * 1.13 * math.cos(a), cy + r * 1.13 * math.sin(a))
    # double ring (white fill hides the ribbon tops)
    c.setFillGray(1)
    c.setLineWidth(2.4)
    c.circle(cx, cy, r, stroke=1, fill=1)
    c.setLineWidth(1.1)
    c.circle(cx, cy, r * 0.80, stroke=1, fill=0)
    # the series stopwatch, centered inside
    draw_stopwatch(c, cx, cy - r * 0.05, r * 0.46)
    c.restoreState()


def draw_fillin_row(c, x0, x1, fy, n):
    """The shared Name / Date / Time / Score line used on every drill page."""
    c.setLineWidth(0.6)
    c.setFillGray(0)

    def field(x, label, w):
        c.setFont("Body", 10)
        c.drawString(x, fy, label)
        lx = x + c.stringWidth(label, "Body", 10) + 4
        c.line(lx, fy - 1, lx + w, fy - 1)
        return lx + w + 12

    fx = field(x0, "Name:", 130)
    fx = field(fx, "Date:", 68)
    fx = field(fx, "Time:", 58)
    c.setFont("Body", 10)
    c.drawString(fx, fy, "Score:")
    sx = fx + c.stringWidth("Score:", "Body", 10) + 4
    c.line(sx, fy - 1, sx + 44, fy - 1)
    c.drawString(sx + 48, fy, f"/ {n}")
