"""Check that a rewrite is clean and still carries the original's hard facts."""
import re
from collections import Counter

from .guard import Guard

_WORDS = {w: str(n) for n, w in enumerate(
    "two three four five six seven eight nine ten eleven twelve".split(), 2)}
_UNITS = (r"(?:minute|hour|day|week|month|quarter|year|dollar|euro|pound|rupee|percent|copy|item|page|"
          r"user|person|kg|km|gb|mb|ms)")
# Order matters: each kind is removed from the text before the next is searched.
_FACTS = {
    "url": r"https?://[^\s<>\"')]+",
    "email": r"[\w.+-]+@[\w-]+\.[\w.-]*\w",
    "identifier": r"\b(?=[\w-]*[a-z])(?=[\w-]*\d)[a-z][\w-]*\w\b",  # ABC-417, v2, q3
    "quantity": rf"[$€£₹]?\d+(?:[.,:/-]\d+)*%?(?:[ -]{_UNITS}\b)?",
    "time": r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\b|"
            r"\b(?:january|february|march|april|june|july|august|september|october|november|december)\b|"
            r"\b(?:today|tomorrow|tonight|noon|midnight|eod|asap|twice|(?:this|next|last) (?:week|month|year))\b",
}
_NEGATION = re.compile(r"\b(?:not|never|no|cannot|without)\b|n't\b")


def _plain(text):
    return text.replace("\u2019", "'")


def _facts(text):
    text = _plain(text).lower()
    text = re.sub(r"\b(?:" + "|".join(_WORDS) + r")\b", lambda m: _WORDS[m.group()], text)
    text = re.sub(r"\bcopies\b", "copy", re.sub(r"\bpeople\b", "person", text))
    text = re.sub(rf"\b({_UNITS})s\b", r"\1", text)
    found = Counter()
    for rx in _FACTS.values():
        found.update(re.findall(rx, text))
        text = re.sub(rx, " ", text)
    return found


def _names(text):
    """Capitalised words that are not simply starting a sentence. A heuristic, not a name finder."""
    words = re.findall(r"(?<![.!?:\n\"'] )(?<![\n\"'])(?<!^)\b[A-Z][a-z]+\b", _plain(text))
    return {w for w in words if not re.fullmatch(_FACTS["time"], w.lower())}


def check_rewrite(original, revised, guard=None):
    """Compare a rewrite with its original.

    ok               revised text passes the policy, and no quantity, date, link, address or
                     identifier was dropped, changed or invented
    missing, added   those facts
    missing_names    capitalised words that disappeared (heuristic)
    negation_changed the number of negations differs
    needs_review     a person should compare the two, even if ok is true

    Known limitation: requests are NOT checked. If the original asks the reader to do something
    and the rewrite drops or changes that request, this function can still return ok=True and
    needs_review=False. None of this proves that meaning or tone is preserved.
    """
    guard = guard or Guard()
    a, b = _facts(original), _facts(revised)
    missing, added = sorted((a - b).elements()), sorted((b - a).elements())
    kept = set(re.findall(r"\w+", _plain(revised).lower()))
    missing_names = sorted(n for n in _names(original) if n.lower() not in kept)
    count = lambda t: len(_NEGATION.findall(_plain(t).lower()))
    negation_changed = count(original) != count(revised)
    status = guard.check(revised).status
    ok = status == "PASS" and not missing and not added
    return {"ok": ok, "status": status, "missing": missing, "added": added,
            "missing_names": missing_names, "negation_changed": negation_changed,
            "needs_review": not ok or negation_changed or bool(missing_names)}
