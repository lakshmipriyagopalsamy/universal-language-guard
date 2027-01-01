# Changelog

## Unreleased

- The skill is stricter about hidden instructions in reviewed text, and uses a custom policy file only
  when the user has chosen it. `SECURITY.md` explains the remaining risk.

## 1.0.1 (2026-12-31)

Same skill and engine as 1.0.0.

- Version numbers now match in the package, citation file and release. In 1.0.0 they said 0.1.0.
- Clearer README, and the project DOI: https://doi.org/10.5281/zenodo.25852224.
- Replaces a release tagged 0.1.0, which was published by mistake after 1.0.0 and has been withdrawn
  from GitHub.

## 1.0.0 (2026-12-31)

First release.

- `language-guard` agent skill: judges text in context, explains findings and suggests rewrites.
- Python engine and command line: four audience policies, custom policies, disguised-spelling
  detection, and a `judge` hook for adding a model's judgement.
- Rewrite check for changed amounts, dates, links and identifiers.
- Benchmark of 331 texts, blind labelling sheets and agreement scoring.

Known limits: English only. Benchmark texts and labels are AI-written and not yet reviewed by people.
In a test on 89 texts the skill did not detect more than a plain instruction to the same model. The
rewrite check does not detect dropped requests. Tested only with Claude.
