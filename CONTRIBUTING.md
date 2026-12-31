# Contributing

    python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
    .venv/bin/python -m pytest

**Most useful right now**

- Independent test cases. Add them to `benchmarks/holdout.txt` *without* running the engine on them first.
- Fluent speakers to review `hi_latn.yaml` and `ta_latn.yaml`, or to start a new language pack.
- False positives: harmless text that was flagged. These matter as much as missed abuse.

**Human labels.** `python benchmarks/labelling/make_sheets.py A B` makes one blind sheet per reviewer
code. Reviewers work alone and without AI tools. Score the completed files with
`python benchmarks/labelling/score.py labelling_sheets/*.xlsx`. Completed sheets are not committed.

**Changing rules.** Rules live in `src/language_guard/data/languages/`. Every new rule needs a
case that it should catch and a harmless near-miss that it should not. Add both to
`benchmarks/cases.txt`, then run `python benchmarks/build_dataset.py`.

**The holdout.** Never tune rules against `holdout.txt`. Once someone has, move those cases to
`cases.txt` and write new ones. Report holdout scores, not dev scores.

This repository contains offensive language as test data and word lists. Keep it to what detection
needs, and do not include real people's messages.
