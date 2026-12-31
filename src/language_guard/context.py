"""Decide how a match is being used: aimed at someone, quoted, denied, or self-directed."""
import re

_REPORT = re.compile(
    r"\b(wrote|writes|said|says|saying|shouted|yelled|called|calls|reported|reads|quot\w+|testif\w+|"
    r"asserts?|returns?|word|term|terms|phrase|slurs?|flagged|filter|policy|transcript|complaint|"
    r"message|comment|review)\b")
_MENTION = re.compile(r"\b(?:the )?(?:word|term|slur|phrase|expression)s?\s+[\"']?$")
_ADDRESS = re.compile(r"\b(?:you(?:'re| are)|your)\b[^.!?\"]*$")
_NEGATED = re.compile(
    r"(?:\bnot|\bnever|(?:is|are|was|were)n't)\s+(?:(?:a|an|the|that|being|really|at all)\s+)*$|"
    r"\b(?:nobody|no one)\b[^.!?;]*\b(?:calling|saying|thinks|said)\b[^.!?;]*$")
_SELF = re.compile(r"\b(?:i'm|i am|i was|i felt|i feel|makes me feel|made me feel)\b[^.!?;,]{0,25}$")


WINDOW = 200  # characters of context considered on each side


def quote_spans(text):
    spans = [m.span() for m in re.finditer(r'"[^"\n]*"', text)]
    pos = 0
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith(">"):
            spans.append((pos, pos + len(line)))
        pos += len(line)
    return spans


def _sentence_before(text, pos):
    return re.split(r"[.!?\n]", text[max(0, pos - WINDOW):pos])[-1]


def classify(text, start, end, quotes):
    """Return 'quoted', 'negated', 'self' or 'direct' for text[start:end]."""
    before = _sentence_before(text, start)
    if _MENTION.search(before):
        return "quoted"
    for qs, qe in quotes:
        if qs <= start and end <= qe:
            if text[qs] == ">":
                return "quoted"
            lead = _sentence_before(text, qs)
            rest = re.split(r"[.!?\n]", text[qe:qe + WINDOW], maxsplit=1)[0]
            # Quotation marks do not excuse an insult aimed at the reader.
            aimed = _ADDRESS.search(lead) or re.search(r"\b(?:about|like|of) you\b", rest)
            if not aimed and _REPORT.search(lead + " " + rest):
                return "quoted"
    if _NEGATED.search(before):
        return "negated"
    own = _SELF.search(before)
    if own and not re.search(r"\byou", own.group() + text[start:end]):
        return "self"
    return "direct"
