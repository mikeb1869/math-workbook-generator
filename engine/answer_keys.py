"""
engine.answer_keys
====================
Generates the answer-key section from the SAME problem records used to
draw the drill pages, so the keys cannot be wrong by construction --
there is no separate "compute the answer again" step to get out of sync.
"""


def render_answer_keys(doc, pages):
    c = doc.c
    x0, y0, x1, y1 = doc.new_page()
    c.setFont("BodyBold", 20)
    c.drawString(x0, y1 - 22, "Answer Keys")
    c.setFont("Body", 10)
    c.setFillGray(0.35)
    c.drawString(x0, y1 - 40,
                 "Check work against the Practice number at the top of each page.")
    c.setFillGray(0)
    y = y1 - 64

    for page in pages:
        probs = page["problems"]
        key_cols = 5 if len(probs) <= 50 else 10
        rows_needed = -(-len(probs) // key_cols)
        block_h = 16 + rows_needed * 11 + 8
        if y - block_h < y0:
            doc.footer()
            x0, y0, x1, y1 = doc.new_page()
            y = y1 - 20
        c.setFont("BodyBold", 10)
        c.drawString(x0, y, f"Practice {page['practice_no']}  \u2014  {page['subtitle']}")
        y -= 16
        c.setFont("Body", 8)
        col_w = (x1 - x0) / key_cols
        for i, (a, b, sym, ans) in enumerate(probs):
            r, cc = divmod(i, key_cols)
            c.drawString(x0 + cc * col_w, y - r * 11, f"{a}{sym}{b}={ans}")
        y -= rows_needed * 11 + 10
    doc.footer()
