"""
engine.layout
=============
The Doc class: page geometry, mirrored margins, and footer/pagination —
identical across every book in the series, so it lives here once.

Mirrored margins put a wider "gutter" margin on the binding edge and
alternate it by page (odd pages: gutter on the left; even pages: gutter
on the right), which is what a physically bound book needs so text never
disappears into the spine. This was a deliberate choice over symmetric
margins — see the project README for the reasoning.
"""

from reportlab.pdfgen import canvas

IN = 72.0  # points per inch


class Doc:
    """Wraps a reportlab canvas with page geometry and footer numbering.

    `max_num_str` should be the widest number that will ever be rendered
    in a problem (e.g. "144" for a division book with 12x12 dividends).
    draw_problem() uses it to give every rule the same width, so problem
    columns line up regardless of how many digits a given answer has.
    """

    def __init__(self, cfg, max_num_str):
        self.cfg = cfg
        self.W, self.H = cfg["page"]
        self.c = canvas.Canvas(cfg["output"], pagesize=cfg["page"])
        self.pageno = 0
        self.max_num_str = max_num_str

    def content_box(self):
        """Mirrored margins: wider gutter on the binding edge, alternating by
        page. Odd pages (right-hand) -> gutter on LEFT; even -> gutter on
        RIGHT. Returns (x0, y0, x1, y1)."""
        cfg = self.cfg
        top = self.H - cfg["margin_top"] * IN
        bot = cfg["margin_bottom"] * IN
        gutter = cfg["margin_gutter"] * IN
        outer = cfg["margin_outer"] * IN
        if self.pageno % 2 == 1:
            return gutter, bot, self.W - outer, top
        else:
            return outer, bot, self.W - gutter, top

    def new_page(self):
        if self.pageno > 0:
            self.c.showPage()
        self.pageno += 1
        return self.content_box()

    def footer(self):
        x0, y0, x1, _ = self.content_box()
        self.c.setFont("Body", 8)
        self.c.setFillGray(0.45)
        self.c.drawCentredString((x0 + x1) / 2, y0 - 0.28 * IN, str(self.pageno))
        self.c.setFillGray(0)

    def save(self):
        self.c.showPage()
        self.c.save()
