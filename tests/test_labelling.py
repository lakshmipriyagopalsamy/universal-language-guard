import importlib.util
import json
import pathlib

import pytest

openpyxl = pytest.importorskip("openpyxl")
DIR = pathlib.Path(__file__).parent.parent / "benchmarks"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, DIR / "labelling" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sheets, score = _load("make_sheets"), _load("score")
ROWS = [r for r in map(json.loads, open(DIR / "dataset.jsonl", encoding="utf-8")) if r["split"] == "holdout"]
TEXTS = {r["text"]: r["flag"] for r in ROWS}


def _fill(tmp_path, code, flip=(), unsure=(), edit=None):
    wb = sheets.build(code, list(TEXTS))
    ws = wb["Label"]
    for r in range(2, ws.max_row + 1):
        t = ws.cell(r, 2).value
        ws.cell(r, 3).value = "Not sure" if t in unsure else ("Flag" if TEXTS[t] != (t in flip) else "Fine")
    if edit:
        ws.cell(2, 2).value = edit
    p = tmp_path / f"labelling_reviewer_{code}.xlsx"
    wb.save(p)
    return str(p)


def test_kappa_matches_worked_example():
    # 20 both yes, 5 yes/no, 10 no/yes, 15 both no: observed 0.70, chance 0.50, kappa 0.40
    pairs = [(True, True)] * 20 + [(True, False)] * 5 + [(False, True)] * 10 + [(False, False)] * 15
    assert score.kappa(pairs) == pytest.approx(0.4)
    assert score.kappa([]) is None and score.kappa([(True, True)]) is None


def test_sheets_are_blind_complete_and_differently_ordered(tmp_path):
    a, b = ([ws.cell(r, 2).value for r in range(2, ws.max_row + 1)]
            for ws in (sheets.build(c, list(TEXTS))["Label"] for c in "AB"))
    assert len(a) == 89 and set(a) == set(b) == set(TEXTS) and a != b
    wb = sheets.build("A", list(TEXTS))
    assert all(wb["Label"].cell(r, c).value is None for r in range(2, 91) for c in (3, 4, 5))
    cells = " ".join(str(c.value) for ws in wb for row in ws for c in row)
    assert "holdout" not in cells and "personal_attack" not in cells


def test_scoring_counts_disagreement(tmp_path, capsys):
    t = list(TEXTS)
    score.main([_fill(tmp_path, "A"), _fill(tmp_path, "B", flip=t[:2], unsure=t[5:6])])
    out = capsys.readouterr().out
    assert "| A and B | 88 | 98% |" in out
    assert "| A and current labels | 89 | 100% | 1.00 |" in out
    assert "(87 of 89 texts settled)" in out
    assert "To discuss: 3 texts" in out


def test_perfect_labels_reproduce_the_published_scores(tmp_path, capsys):
    score.main([_fill(tmp_path, "A")])
    out = capsys.readouterr().out
    assert "| Skill (stored run) | 1.00 | 0.93 | 0.00 |" in out
    assert "| Engine alone | 0.83 | 0.18 | 0.06 |" in out


def test_edited_sheet_is_refused(tmp_path):
    with pytest.raises(SystemExit, match="was it edited"):
        score.main([_fill(tmp_path, "A", edit="something else")])
