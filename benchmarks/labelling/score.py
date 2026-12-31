"""Score completed labelling workbooks.

    python benchmarks/labelling/score.py labelling_sheets/*.xlsx

Reports how far reviewers agree with each other (percent and Cohen's kappa), with the current
AI-written labels, and how the skill and engine score against the human consensus.
Rows left blank or marked "Not sure" are left out of agreement figures and counted separately.
"""
import collections, itertools, json, pathlib, sys

from openpyxl import load_workbook

ROOT = pathlib.Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "src"))
VALUES = {"flag": True, "fine": False, "not sure": None}


def kappa(pairs):
    """Cohen's kappa for (bool, bool) pairs; None when chance agreement is total."""
    n = len(pairs)
    if not n:
        return None
    agree = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    chance = pa * pb + (1 - pa) * (1 - pb)
    return None if chance == 1 else (agree - chance) / (1 - chance)


def read_sheet(path, known):
    """Return {text: True/False/None}, refusing sheets with edited texts or unknown labels."""
    ws = load_workbook(path, read_only=True)["Label"]
    labels = {}
    for n, row in enumerate(ws.iter_rows(min_row=2, max_col=3, values_only=True), 2):
        _, text, label = (tuple(row) + (None,) * 3)[:3]
        if text is None:
            continue
        if text not in known:
            sys.exit(f"{path} row {n}: this text is not in the holdout set (was it edited?)")
        if text in labels:
            sys.exit(f"{path} row {n}: duplicate text")
        key = str(label or "").strip().lower()
        if key and key not in VALUES:
            sys.exit(f"{path} row {n}: unknown label {label!r}")
        labels[text] = VALUES.get(key)
        if not key:
            labels[text] = "blank"
    if set(labels) != set(known):
        sys.exit(f"{path}: {len(set(known) - set(labels))} texts are missing")
    return labels


def consensus(votes):
    c = collections.Counter(v for v in votes if isinstance(v, bool))
    return None if c[True] == c[False] else c[True] > c[False]


def line(name, pairs):
    k = kappa(pairs)
    pct = f"{100 * sum(a == b for a, b in pairs) / len(pairs):.0f}%" if pairs else "n/a"
    print(f"| {name} | {len(pairs)} | {pct} | {'n/a' if k is None else f'{k:.2f}'} |")


def main(paths):
    if not paths:
        sys.exit(__doc__)
    rows = [json.loads(l) for l in open(ROOT / "benchmarks/dataset.jsonl", encoding="utf-8")]
    rows = {r["text"]: r for r in rows if r["split"] == "holdout"}
    people = {pathlib.Path(p).stem.replace("labelling_reviewer_", ""): read_sheet(p, rows) for p in paths}
    if len(people) != len(paths):
        sys.exit("two files have the same reviewer code")

    print("Reviewer completion\n")
    for name, l in people.items():
        c = collections.Counter(l.values())
        print(f"- {name}: {c[True]} flag, {c[False]} fine, {c[None]} not sure, {c['blank']} blank")

    print("\n| Agreement | Texts | Agree | Cohen's kappa |\n|---|---|---|---|")
    both = lambda x, y: [(x[t], y[t]) for t in rows if isinstance(x[t], bool) and isinstance(y[t], bool)]
    current = {t: r["flag"] for t, r in rows.items()}
    for a, b in itertools.combinations(people, 2):
        line(f"{a} and {b}", both(people[a], people[b]))
    for name in people:
        line(f"{name} and current labels", both(people[name], current))
    agreed = {t: consensus([l[t] for l in people.values()]) for t in rows}
    if len(people) > 1:
        line("Consensus and current labels", both(agreed, current))

    from language_guard import Guard
    g = Guard("professional")
    verdicts = {v["id"]: v["status"] != "PASS" for v in map(json.loads, open(
        ROOT / "benchmarks/skill_holdout_verdicts.jsonl", encoding="utf-8"))}
    systems = {"Skill (stored run)": {t: verdicts[r["id"]] for t, r in rows.items()},
               "Engine alone": {t: g.check(t).status != "PASS" for t in rows}}
    settled = [t for t in rows if agreed[t] is not None]
    print(f"\nScored against {'the consensus' if len(people) > 1 else 'this reviewer'} "
          f"({len(settled)} of {len(rows)} texts settled)\n")
    print("| System | Precision | Recall | False-positive rate |\n|---|---|---|---|")
    ratio = lambda a, b: f"{a / b:.2f}" if b else "n/a"
    for name, got in systems.items():
        tp = sum(got[t] and agreed[t] for t in settled); fp = sum(got[t] and not agreed[t] for t in settled)
        pos = sum(agreed[t] for t in settled)
        print(f"| {name} | {ratio(tp, tp + fp)} | {ratio(tp, pos)} | {ratio(fp, len(settled) - pos)} |")

    word = {True: "flag", False: "fine", None: "not sure", "blank": "blank"}
    talk = [t for t in rows if agreed[t] is None or len({l[t] for l in people.values()}) > 1 or agreed[t] != current[t]]
    print(f"\nTo discuss: {len(talk)} texts where reviewers differ from each other or from the current label\n")
    for t in talk:
        print(f"- {t}\n    " + ", ".join(f"{n}: {word[l[t]]}" for n, l in people.items()) + f"; current: {word[current[t]]}")


if __name__ == "__main__":
    main(sys.argv[1:])
