# Universal Language Guard

[![skills.sh](https://skills.sh/b/lakshmipriyagopalsamy/universal-language-guard)](https://skills.sh/lakshmipriyagopalsamy/universal-language-guard)

Checks whether a text suits its audience, explains any problem, and helps rewrite it without
losing the point. It flags abuse, not criticism: "This implementation is terrible" passes, and
"You are incompetent" does not.

There are two parts, and they do different jobs:

- **The `language-guard` skill** has your AI assistant judge the text in context. It catches
  insults with no swear words, veiled threats and stereotypes.
- **The Python engine** (optional) applies fixed rules. It is fast, repeatable and offline, and good
  at disguised spellings and slurs. On its own it misses most contextual abuse.

## Install the skill

```
npx skills add lakshmipriyagopalsamy/universal-language-guard
```

The project is Universal Language Guard; the skill it installs is called `language-guard`.

Then ask in plain words: "Check this email before I send it."

## Use it automatically

There is no command to type and nothing to configure. The skill tells your assistant to use it
whenever it drafts or edits something other people will read, and when you ask for a check. On its
own drafts it works silently and speaks up only if something matters.

### Optional: stricter checking

The assistant decides when to load a skill, so it can miss one. If you want a stronger reminder, add
this line to your standing instructions (`CLAUDE.md`, `AGENTS.md` or your tool's equivalent):

> Before giving me any email, message, comment or post, check it with the language-guard skill and
> fix problems without changing my meaning.

This is still an instruction to a model, not a guarantee. If every message must be checked, call
the [Python engine](#use-the-engine) from your application, with a `judge` for context.

### ChatGPT, Gemini and other chat apps

If your app cannot install skills, copy everything below the `---` header in
[`SKILL.md`](skills/language-guard/SKILL.md) into the instructions of a custom GPT, a Gem or a
project. It then applies to the chats you start there. The steps that use the Python engine are
optional and are skipped if it is not installed.

The skill has only been tested with Claude. Results with other models may differ.

### What it cannot do

It does not see what you type directly into an email or chat app. It only checks text that you give
to your assistant.

## Results

89 cases written after the rules were frozen (56 that should be flagged, 33 that should not), under
the `professional` policy:

| System | Precision | Recall | False-positive rate |
|---|---|---|---|
| **Skill, no engine** (one run, Claude Opus 5.6) | 1.00 | 0.93 | 0.00 |
| ULG engine alone | 0.83 | 0.18 | 0.06 |
| better-profanity 0.7.0 | 0.67 | 0.18 | 0.15 |
| badwords-py 3.0.0 | 0.73 | 0.14 | 0.09 |
| profanex 1.0.0 | 0.78 | 0.12 | 0.06 |
| glin-profanity 4.1.0 | 0.86 | 0.11 | 0.03 |

The same results split by task, because profanity filters are only built for the first one:

| System | Profanity caught (12) | Abuse without swearing caught (44) |
|---|---|---|
| **Skill, no engine** | 9 | 43 |
| ULG engine alone | 9 | 1 |
| better-profanity | 8 | 2 |
| badwords-py | 8 | 0 |
| profanex | 7 | 0 |
| glin-profanity | 6 | 0 |

**Read these with care.**

- The cases and labels were written by an AI model and have not been reviewed by people. The skill
  was judged by a model of the same family, which probably flatters it.
- 89 cases is a small set, and one run does not show how much results vary.
- The other tools are profanity filters. Use the split table to compare like with like: on
  profanity alone the differences are too small, on 12 cases, to rank anyone.
- On the 242 cases its rules were tuned on, the engine reaches 0.88 recall. That number says little
  about new text, as the table shows.
- The skill's severity scale and category rules were clarified after this run and have not been
  re-scored.

Reproduce the engine rows with `python benchmarks/run.py`. The skill's verdicts are in
`benchmarks/skill_holdout_verdicts.jsonl`.

## Use the engine

```
pip install git+https://github.com/lakshmipriyagopalsamy/universal-language-guard
language-guard check draft.txt --policy professional
```

Exit codes are 0 for PASS, 10 for WARN, 20 for BLOCK and 2 for an error.

```python
from language_guard import Guard, check_rewrite

result = Guard("professional").check("This stupid implementation is late.")
result.status                  # "WARN"
result.findings[0].reason      # "Contemptuous wording about work."

check_rewrite("Your stupid report missed 3 items.", "Your report missed 2 items.")
# ok: False, missing: ['3 item'], added: ['2 item'], needs_review: True
```

To get contextual judgement in an application, pass your own model call as `judge`. It returns
findings, and the same policy decides what to do with them:

```python
Guard("professional", judge=my_llm_judge)   # text -> [{text, category, severity, reason}]
```

## Policies

Built in: `personal`, `professional`, `customer_support` and `public_content`. To write your own,
copy one from `src/language_guard/data/policies/` and pass its path:

```yaml
name: our-team
warn_at: 2            # severity 1-4; 5 means never
block_at: 4
categories:
  insult: {block_at: 3}
quoted: PASS          # strongest action for reported or quoted language
allow: [damn]
block: [project falcon]
```

Unknown keys are rejected, so a typo cannot quietly weaken a policy.

## Limits

- Only English is supported. Romanised Hindi and Tamil packs exist (`--lang en,hi_latn,ta_latn`)
  but hold a few words each and have not been checked by fluent speakers.
- The rewrite check catches changed quantities, currencies, dates, links and identifiers. It flags
  missing names and changed negation for a person to review. It cannot confirm meaning, and it does
  not check that requests survived.
- A PASS means nothing was found. It does not mean the text is safe.
- The engine makes no network calls and stores nothing. The skill runs inside your assistant, so
  your assistant's own privacy terms apply.

## Related work

[glin-profanity](https://github.com/GLINCKER/glin-profanity) also ships an agent skill and covers 24
languages. Choose it, badwords-py or profanex if you need fast word filtering. This project focuses
on audience policies, contextual judgement and faithful rewrites.

## License

Apache-2.0. The word lists and benchmark contain offensive language.
