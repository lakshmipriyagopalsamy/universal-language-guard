"""Check that a rewrite is clean and still carries the original's hard facts."""
import re
from collections import Counter

from .guard import Guard

_FACTS = {
    "url": r"https?://[^\s<>\"')]+",
    "email": r"[\w.+-]+@[\w-]+\.[\w.-]*\w",
    "number": r"[$€£₹]?\d+(?:[.,:/-]\d+)*%?",
    "date word": r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\b|\b(?:today|tomorrow|tonight|noon|midnight)\b|"
                 r"\b(?:january|february|march|april|june|july|august|september|october|november|december)\b",
    "negation": r"\b(?:not|never|no|cannot|without)\b|n't\b",
}


def _facts(text):
    text = text.lower().replace("\u2019", "'")
    found = {}
    for kind, rx in _FACTS.items():
        items = re.findall(rx, text)
        text = re.sub(rx, " ", text) if kind in ("url", "email") else text
        found[kind] = Counter(items)
    return found


def check_rewrite(original, revised, guard=None):
    """Return {ok, status, missing, added, negation_changed}.

    This catches dropped or invented numbers, dates, links and addresses. It cannot prove
    that meaning is preserved: `negation_changed` is only a prompt for a person to look.
    """
    guard = guard or Guard()
    a, b = _facts(original), _facts(revised)
    neg_a, neg_b = sum(a.pop("negation").values()), sum(b.pop("negation").values())
    missing = [x for k in a for x in (a[k] - b[k])]
    added = [x for k in a for x in (b[k] - a[k])]
    status = guard.check(revised).status
    return {"ok": status == "PASS" and not missing and not added, "status": status,
            "missing": missing, "added": added, "negation_changed": neg_a != neg_b}
