# Changelog

## 0.1.0 (2026-12-31)

First release.

- `language-guard` agent skill: judges text in context, explains findings and suggests rewrites.
- Python engine and command line: four audience policies, custom policies, disguised-spelling
  detection, and a `judge` hook for adding a model's judgement.
- Rewrite check for changed amounts, dates, links and identifiers.
- Benchmark of 331 texts, blind labelling sheets and agreement scoring.

Known limits: English only. Benchmark texts and labels are AI-written and not yet reviewed by people.
In a test on 89 texts the skill did not detect more than a plain instruction to the same model. The
rewrite check does not detect dropped requests. Tested only with Claude.
