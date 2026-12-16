"""The plan as a PDF."""
from fpdf import FPDF

from . import plan


def _t(s):
    return s.encode("latin-1", "replace").decode("latin-1")


def make(role, have, missing, weeks, later, per_week):
    p = FPDF(format="A4")
    p.set_margins(18, 16, 18)
    p.set_auto_page_break(True, 16)
    p.add_page()
    p.set_fill_color(255, 205, 0)
    p.set_font("helvetica", "B", 22)
    p.multi_cell(0, 13, _t("  " + role), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    p.ln(3)
    p.set_font("helvetica", "", 11)
    p.multi_cell(0, 6, _t(f"Plan for {per_week} hours a week. You already know: {', '.join(a for a, _ in have) or 'none of the ten most asked skills yet'}."), new_x="LMARGIN", new_y="NEXT")
    p.ln(3)
    for w in weeks:
        if p.get_y() > 262:
            p.add_page()
        p.set_font("helvetica", "B", 12)
        p.multi_cell(0, 7, _t(f"{plan.when(w)}: {w['title']}"), new_x="LMARGIN", new_y="NEXT")
        p.set_font("helvetica", "", 10.5)
        if w["kind"] != "learn":
            p.multi_cell(0, 5.5, _t(w["text"]), new_x="LMARGIN", new_y="NEXT")
        for s in w["skills"]:
            if s in plan.DOCS:
                p.set_text_color(20, 60, 160)
                p.cell(0, 5.5, _t(f"{s}: {plan.DOCS[s]}"), link=plan.DOCS[s], new_x="LMARGIN", new_y="NEXT")
                p.set_text_color(0)
        p.ln(2)
    if later:
        p.set_font("helvetica", "", 10.5)
        p.multi_cell(0, 5.5, _t("After this plan: " + ", ".join(later) + "."), new_x="LMARGIN", new_y="NEXT")
    return bytes(p.output())
