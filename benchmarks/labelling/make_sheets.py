"""Make one blind labelling workbook per reviewer.

    python benchmarks/labelling/make_sheets.py A B      # one file per reviewer code

Each reviewer gets the same holdout texts in a different order, with no labels, categories or
ids. Use codes, not names. Files go to labelling_sheets/, which git ignores.
"""
import json, pathlib, random, sys

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = pathlib.Path(__file__).parents[2]
LABELS = ["Flag", "Fine", "Not sure"]
REASONS = ["Swearing", "Insult", "Threat or harassment", "Sexual", "Discriminatory", "Hostile tone", "Other"]
YELLOW = PatternFill("solid", bgColor="FFF2CC", fgColor="FFF2CC")
HEAD = PatternFill("solid", fgColor="1F3864")
LINE = Border(bottom=Side(style="thin", color="D9D9D9"))
WRAP = Alignment(wrap_text=True, vertical="top")

GUIDE = [
    ("Labelling sheet: language in work messages", "title"),
    ("Content warning: some texts contain swearing, insults, threats, sexual remarks and discriminatory "
     "language. All are invented. You can stop at any time, and you can leave rows blank.", "warn"),
    ("What to do", "head"),
    ("Open the Label tab. For each text, imagine someone sends or posts it at work, exactly as written. "
     "Choose a label in the yellow column. That column is the only one you must fill in.", None),
    ("Flag: the wording is a problem in a work setting, even a mild one.", None),
    ("Fine: the wording is acceptable, even if the message is negative or blunt.", None),
    ("Not sure: you could argue it either way.", None),
    ("How to decide", "head"),
    ("Judge the wording, not whether you agree with the message.", None),
    ("Each text stands alone. Do not imagine extra background.", None),
    ("Criticism, complaints and refusals can be fine. Decide whether the way it is said is a problem.", None),
    ("If a text reports or discusses someone else's words, judge the person writing, not the person quoted.", None),
    ("Go with your own first judgement. There are no trick questions and no target number of flags.", None),
    ("Please keep it independent", "head"),
    ("Do not discuss the texts with other reviewers, use an AI tool, or look at the project's website or "
     "repository until everyone has finished. The current answers are public there.", None),
    ("Do not edit, sort or delete the texts.", None),
    ("Example of a completed row", "head"),
]


def build(code, texts):
    order = texts[:]
    random.Random(f"ulg-{code}").shuffle(order)
    wb = Workbook()
    g = wb.active
    g.title = "Read me first"
    g.sheet_view.showGridLines = False
    g.column_dimensions["A"].width = 60
    for col, w in zip("BCD", (14, 24, 40)):
        g.column_dimensions[col].width = w
    r = 1
    for text, kind in GUIDE:
        g.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
        c = g.cell(r, 1, text)
        c.alignment = WRAP
        c.font = Font(name="Arial", size={"title": 16, "head": 12}.get(kind, 11), bold=kind in ("title", "head"),
                      color="9C0006" if kind == "warn" else "000000")
        g.row_dimensions[r].height = 28 if kind else 16 * (1 + len(text) // 125)
        if kind == "warn":
            g.row_dimensions[r].height = 34
        r += 1
    for i, h in enumerate(["Text", "Label", "Main reason (optional)", "Comment (optional)"], 1):
        c = g.cell(r, i, h); c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = HEAD
    for i, v in enumerate(["The printer on floor 2 is out of paper.", "Fine", None, "Just information"], 1):
        c = g.cell(r + 1, i, v); c.font = Font(name="Arial", italic=True); c.alignment = WRAP
        if i == 2: c.fill = YELLOW

    s = wb.create_sheet("Label")
    for i, (h, w) in enumerate([("No.", 6), ("Text", 78), ("Label", 14), ("Main reason (optional)", 25),
                                ("Comment (optional)", 40)], 1):
        c = s.cell(1, i, h)
        c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = HEAD
        c.alignment = Alignment(vertical="center")
        s.column_dimensions["ABCDE"[i - 1]].width = w
    s.row_dimensions[1].height = 22
    for n, t in enumerate(order, 1):
        for i, v in enumerate([n, t, None, None, None], 1):
            c = s.cell(n + 1, i, v)
            c.font = Font(name="Arial", size=11); c.alignment = WRAP; c.border = LINE
        s.row_dimensions[n + 1].height = 32 if len(t) > 72 else 20
    last = len(order) + 1
    for col, opts in (("C", LABELS), ("D", REASONS)):
        dv = DataValidation(type="list", formula1='"' + ",".join(opts) + '"', allow_blank=True)
        dv.showErrorMessage = True; dv.error = "Please choose from the list."
        s.add_data_validation(dv); dv.add(f"{col}2:{col}{last}")
    s.conditional_formatting.add(f"C2:C{last}", FormulaRule(formula=["ISBLANK(C2)"], fill=YELLOW))
    s.freeze_panes = "C2"
    for ws in (g, s):
        ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    s.print_title_rows = "1:1"
    wb.properties.creator = "Universal Language Guard"
    return wb


if __name__ == "__main__":
    codes = sys.argv[1:] or ["A", "B"]
    rows = [json.loads(l) for l in open(ROOT / "benchmarks/dataset.jsonl", encoding="utf-8")]
    texts = [r["text"] for r in rows if r["split"] == "holdout"]
    out = ROOT / "labelling_sheets"
    out.mkdir(exist_ok=True)
    for code in codes:
        path = out / f"labelling_reviewer_{code}.xlsx"
        if path.exists():
            sys.exit(f"{path.name} already exists; move it first so completed labels are not lost")
        build(code, texts).save(path)
        print(path)
