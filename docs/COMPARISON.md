# How Universal Language Guard compares

Checked on 2026-12-31 from each project's public pages, linked below. "Not stated" means the page we
read did not mention it, not that the feature is missing. Corrections are welcome as issues.

## In short

Most tools here answer "is this harmful?" or "write this for me". Universal Language Guard answers
"does this suit its audience, and how do I fix it without losing my point?" Its parts are not new one
by one. The contribution is putting them together: written audience policies, protection for honest
criticism, explained findings, and a rewrite that code checks for changed facts.

**What we do not claim:** that it is the first such skill, that it detects abuse better than a good AI
model, or that it works equally well with every model.

## Compared with just asking an AI

This is the most important comparison, so we tested it. One run each, same model (Claude Opus 5.6),
same 89 texts.

| | Plain instruction | Skill |
|---|---|---|
| Problems caught | 56 of 56 | 56 of 56 |
| False alarms | 1 of 33 | 0 of 33 |

**On detection there is no meaningful difference.** One false alarm is not evidence, and the skill had
an unfair advantage: parts of five test sentences appeared among its examples
([details](../README.md#results)).

What the skill adds is structure that a one-off prompt leaves open:

| | Plain instruction | Skill |
|---|---|---|
| What counts as a problem | Decided afresh each time | Written categories and severity levels |
| Different audiences | You describe them each time | Four named policies, or your own file |
| Criticism and quoted abuse | Up to the model | Explicitly allowed |
| Rewriting | Up to the model | Must keep facts and strength, and add nothing |
| Checking the rewrite | None | Optional code check for changed facts |
| Remembering to check | You | The assistant is asked to, without a guarantee |

We have not yet measured whether this structure gives better rewrites or steadier verdicts. **If you
only need an occasional check, a plain instruction is probably enough.**

## Compared with other agent skills

| | Universal Language Guard | [glin-profanity](https://github.com/GLINCKER/glin-profanity) (skill and MCP server) | [response-tone-polisher](https://tessl.io/registry/skills/github/aipoch/medical-research-skills/response-tone-polisher) | [professional-communication](https://github.com/softaworks/agent-toolkit/blob/main/skills/professional-communication/SKILL.md) |
|---|---|---|---|---|
| Main purpose | Check and repair wording for an audience | Detect and mask profanity | Soften replies to peer reviewers | Guidance on writing at work |
| Insults and threats without swear words | Yes, by the AI model | Not stated for the skill; the library has an optional ML model with an insult category | Confrontational phrasing in reviewer replies | Not stated |
| Audience policies | Four, editable, with thresholds | Strictness levels and content domains | Polish level and response type | Audience advice, no thresholds |
| Explains findings | Yes | Yes, in the MCP server | Yes | Not applicable |
| Rewrites | Yes | Suggests alternatives, in the MCP server | Yes | Example rewrites only |
| Code check that facts survived | Yes: amounts, dates, links, identifiers | Not stated | Not stated; has a "preserve meaning" option | Not stated |
| Languages | English | 24 | Not stated | Not stated |
| Published test results | Yes, small and AI-labelled | Yes, maintainers' own set | None found | Not stated |

## Compared with word filters

better-profanity, badwords-py, profanex and glin-profanity look for listed words. They are fast and
predictable, and most take well under a millisecond per text here. They are not built to notice an
insult or threat made of ordinary words: on 44 such texts they caught between 0 and 2.

**Our own engine has the same weakness and caught 1.** It adds policies, quotation handling and the
rewrite check, but it is not a replacement for a model's judgement.

## Compared with moderation models and services

| | Built to find | Insults named as a category | Explanation or rewrite | Where it runs |
|---|---|---|---|---|
| [OpenAI moderation](https://developers.openai.com/api/docs/guides/moderation) | Harmful content, including harassment and hate | Not by name; harassment is the closest | Category scores; no rewrite | Hosted |
| [Amazon Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-content-filters.html) | Hate, insults, sexual, violence, misconduct | Yes | Detection details; no rewrite | Hosted |
| [Azure AI Content Safety](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/overview) | Hate, sexual, violence, self-harm; profanity by blocklist | Not stated | Severity levels; explanation and rewrite not stated | Hosted |
| [Llama Guard 4](https://huggingface.co/meta-llama/Llama-Guard-4-12B) | 14 hazard types, including hate | No | Category code; no rewrite | Your own hardware |
| [LLM Guard](https://github.com/protectai/llm-guard) | Scanners for LLM apps, including toxicity | Not stated | Not stated | Your own hardware; archived July 2026 |
| [Perspective API](https://perspectiveapi.com/) | Toxicity in comments | See its documentation | Not stated | Hosted; service ends after December 31, 2026 |
| **Universal Language Guard** | Wording unsuited to an audience | Yes | Both | Skill: inside your assistant. Engine: your machine |

These services suit platforms that must screen large volumes of other people's content automatically.
Universal Language Guard helps someone fix their own message before sending it. We have not run these
services on our test set, so we make no accuracy comparison with them.

## Which should you use?

| You need | Use |
|---|---|
| An occasional tone check | A plain instruction to your AI assistant |
| Fast word filtering, or many languages | glin-profanity, badwords-py or profanex |
| Automatic moderation of user content at scale | A hosted moderation service |
| A shared, written standard for outgoing messages, with explained and checked rewrites | Universal Language Guard |
| A guarantee that every message is checked | Your own application code, calling a service or this engine with a `judge` |
