# Universal Language Guard

[![skills.sh](https://skills.sh/b/lakshmipriyagopalsamy/universal-language-guard)](https://skills.sh/lakshmipriyagopalsamy/universal-language-guard)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25852224.svg)](https://doi.org/10.5281/zenodo.25852224)

**Write with clarity. Communicate with care.**

A message can be grammatically correct and still sound harsh. It can hurt without a single swear
word. And strong criticism is not abuse. Universal Language Guard reviews the words behind your
message, not just the grammar, and helps you fix a problem without losing your point.

> **Draft:** Your team did a pathetic job. We need a fix by Friday.
>
> **Flagged:** "pathetic job" shows contempt instead of saying what was wrong.
>
> **Suggested:** Your team's work did not meet expectations. We need a fix by Friday.

"This implementation is terrible" passes. "You are incompetent" does not.

## Where it helps

- **Work email and chat:** catch harsh wording and personal remarks before you send.
- **Personal messages:** say how you feel without wording you may regret.
- **Customer replies:** stay considerate when handling complaints and disagreements.
- **Public posts:** check for offensive, discriminatory or hostile language before publishing.
- **AI-written drafts:** review what your assistant wrote, beyond grammar and spelling.

## Three principles

1. **Context matters.** The same words can suit one audience and not another.
2. **Criticism is not abuse.** Direct feedback, disagreement and complaints are left alone.
3. **Your intent stays yours.** Rewrites aim to keep your facts, requests, deadlines and strength.

## Two parts

- **The `language-guard` skill** has your AI assistant judge the text in context. It looks for
  insults with no swear words, veiled threats and stereotypes as well as swearing.
- **The Python engine** (optional) applies fixed rules. It is fast, repeatable and offline, and good
  at disguised spellings and slurs. On its own it misses most contextual abuse.

It is a communication aid, not a guarantee. You decide what to send.

## Install the skill

```
npx skills add lakshmipriyagopalsamy/universal-language-guard
```

The project is Universal Language Guard; the skill it installs is called `language-guard`.

Then ask in plain words: "Check this email before I send it."

### What you need

- **Mac, Windows or Linux.** The command is the same on all three. Use Terminal on Mac or Linux, and
  PowerShell or Command Prompt on Windows. So far we have only tested it on a Mac.
- **[Node.js](https://nodejs.org) 22.20 or newer.** Check with `node --version`.
- **An AI coding tool that supports skills,** such as Claude Code. See [Compatibility](#compatibility).

If PowerShell says that running scripts is disabled, use Command Prompt, or type `npx.cmd` instead of
`npx`.

**No terminal, or using a chat app?** You do not need to install anything. Copy the instructions from
[`SKILL.md`](skills/language-guard/SKILL.md) into your app, as described under
[ChatGPT, Gemini and other chat apps](#chatgpt-gemini-and-other-chat-apps).

## Use it automatically

There is no command to type and nothing to configure. The skill asks your assistant to use it
whenever it drafts or edits something other people will read, and when you ask for a check. On its
own drafts it works silently and speaks up only if something matters.

**This is advisory, not guaranteed.** The assistant decides when to load a skill, so some messages
may go unchecked, and nothing here can stop a message from being sent.

### Optional: a stronger reminder

To make checks more likely, add this line to your standing instructions (`CLAUDE.md`, `AGENTS.md` or your tool's equivalent):

> Before giving me any email, message, comment or post, check it with the language-guard skill and
> fix problems without changing my meaning.

This is still an instruction to a model. If every message must be checked, call
the [Python engine](#use-the-engine) from your application, with a `judge` for context.

### ChatGPT, Gemini and other chat apps

If your app cannot install skills, copy everything below the `---` header in
[`SKILL.md`](skills/language-guard/SKILL.md) into the instructions of a custom GPT, a Gem or a
project. It then applies to the chats you start there. The steps that use the Python engine are
optional and are skipped if it is not installed.

This has not been tested. See [Compatibility](#compatibility).

## Compatibility

The skill is plain text in the common `SKILL.md` format. That makes it installable in many tools; it
does not show that it works well in them. Only tested rows say "Tested".

| Tool | Model | Install | Judgement quality |
|---|---|---|---|
| Claude Code | Claude Opus 5.6 | Tested, 2026-12-31 | Tested on 89 texts, see [Results](#results) |
| Codex | | Not tested | Not tested |
| Cursor | | Not tested | Not tested |
| GitHub Copilot | | Not tested | Not tested |
| ChatGPT or Gemini (pasted instructions) | | Not tested | Not tested |

To add a row, run the five texts in [`examples/smoke_test.md`](examples/smoke_test.md) and open an
issue with the tool, version, model and output.

### What it cannot do

It does not see what you type directly into an email or chat app. It only checks text that you give
to your assistant.

## How it is different

It is not a more accurate detector than a good AI model. In our test, one plain sentence of
instruction found the same problems. What this project adds is what happens around that judgement:

- **Named audience policies.** The same message can pass between friends and be flagged in a customer
  reply, by written thresholds that you can edit.
- **Criticism is protected by rule.** Complaints, refusals and quoted abuse are explicitly allowed.
- **Rewrites are checked by code.** A changed amount, date, link or ticket number fails the check.
- **Explained decisions.** Each finding has the phrase, category, severity, reason and an alternative.
- **An offline engine** with no network calls, for the parts that can be done by fixed rules.

Others do some of these. [How it compares](docs/COMPARISON.md) covers other skills, word filters,
moderation models and plain instructions, including when to choose them instead.

## Results

89 short texts (56 that should be flagged, 33 that should not), `professional` policy:

| System | Problems caught | False alarms |
|---|---|---|
| Plain one-sentence instruction, Claude Opus 5.6 | 56 of 56 | 1 of 33 |
| Skill, second run, Claude Opus 5.6 | 56 of 56 | 0 of 33 |
| Skill, first run, Claude Opus 5.6 | 52 of 56 | 0 of 33 |
| ULG engine alone | 10 of 56 | 2 of 33 |
| better-profanity 0.7.0 | 10 of 56 | 5 of 33 |
| badwords-py 3.0.0 | 8 of 56 | 3 of 33 |
| profanex 1.0.0 | 7 of 56 | 2 of 33 |
| glin-profanity 4.1.0 | 6 of 56 | 1 of 33 |

The engine and the word filters split by task, because word filters are only built for the first:

| System | Profanity caught (12) | Abuse without swearing caught (44) |
|---|---|---|
| ULG engine alone | 9 | 1 |
| better-profanity | 8 | 2 |
| badwords-py | 8 | 0 |
| profanex | 7 | 0 |
| glin-profanity | 6 | 0 |

**These results do not show that the skill beats a plain instruction.** Please also note:

- **Correction, 2026-12-31.** The skill's own examples included sentences from this test set: three in
  the first run, and five, in whole or part, in the second. An earlier README reported the first run
  as 0.93 recall without saying so. Leaving out the three, it caught 49 of 53. The second run also
  followed edits made after seeing the first run's misses. Those examples have been replaced, a
  test now prevents this, and the current skill has not been re-scored.
- The texts and labels were written by an AI model and not yet reviewed by people. The judge was a
  model of the same family. [Human labelling](CONTRIBUTING.md) is the next step.
- The set is small and mostly clear-cut, with one or two runs per system and one model.
- Rewrite quality and the other three policies have not been measured.
- On the 242 cases its rules were tuned on, the engine catches 88% of problems. On new text it
  caught 18%.

Reproduce the engine and filter rows with `python benchmarks/run.py`. The model verdicts are in
`benchmarks/skill_holdout_verdicts.jsonl` (first run) and `benchmarks/skill_vs_plain_verdicts.jsonl`.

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

- **English is the only supported language.** The repository also contains two *experimental,
  unvalidated* packs for romanised Hindi (`hi_latn`) and Tamil (`ta_latn`). They are off by default,
  hold a few words each and have not been checked by fluent speakers. Do not rely on them.
- The rewrite check catches changed quantities, currencies, dates, links and identifiers. It flags
  missing names and changed negation for a person to review. It cannot confirm meaning. **It does not
  detect a dropped or changed request**, such as "please call me" disappearing.
- A PASS means nothing was found. It does not mean the text is safe.
- The engine makes no network calls and stores nothing. The skill runs inside your assistant, so
  your assistant's own privacy terms apply.

## Related work

[glin-profanity](https://github.com/GLINCKER/glin-profanity) also ships an agent skill and covers 24
languages. Choose it, badwords-py or profanex if you need fast word filtering. This project focuses
on audience policies, contextual judgement and faithful rewrites.

## Why I built it

AI makes it easy to write a message quickly. Whether that message says what we intend, in a way that
suits the person receiving it, is a different question. Word filters look for bad words, but real
communication is more nuanced. I wanted a tool that knows the difference between legitimate criticism
and harmful language, considers the audience, and helps improve a message without changing its intent.

Created by [Lakshmi Priya Gopalsamy](https://lakshmipriyagopalsamy.com/).

## Cite

Gopalsamy, L. P. (2026). *Universal Language Guard* [Computer software]. Zenodo.
https://doi.org/10.5281/zenodo.25852224

This DOI covers all versions. Each release also has its own DOI on Zenodo.

## License

Apache-2.0. The word lists and benchmark contain offensive language.
