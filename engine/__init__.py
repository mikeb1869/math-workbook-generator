"""
engine
======
The shared rendering engine behind every book in the series.

Originally, each book's generator (multiplication.py, division.py,
addition_subtraction.py) carried its own copy-pasted version of the Doc
class, draw_problem, draw_stopwatch, draw_award_seal, the two header
styles, and the answer-key renderer. That worked for building the first
book fast, but by the third book the copies had quietly drifted --
draw_problem in particular had a real bug in two of the three copies
(see CHANGELOG). This package is the result of pulling that logic out
once, fixing it once, and having all three books import it.

What's deliberately NOT in here: problem generation (each book's math is
its own domain logic), front/back matter (title pages, reference tables,
and certificates differ in real content per book), and the per-book
sizing constants used by drill_page.render_drill_page -- those encode
real decisions (audience, number width) that are inputs to the shared
function, not things the function should assume.
"""
