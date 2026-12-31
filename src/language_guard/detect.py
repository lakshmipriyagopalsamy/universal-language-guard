"""Compile a language pack into regexes and find raw matches."""
import re

LEET = {"a": "a4@", "b": "b8", "e": "e3", "g": "g9", "i": "i1!|", "l": "l1|", "o": "o0",
        "s": "s5$", "t": "t7+", "u": "uv", "c": "c("}
MASK = "*#%"


def _cls(ch, mask, digits=True):
    chars = "".join(c for c in LEET.get(ch, ch) if digits or not c.isdigit())
    return "[" + re.escape(chars + (MASK if mask else "")) + "]"


def word_regex(term):
    """Match a word plus stretched, leetspeak, masked and separated spellings of it."""
    if not re.fullmatch(r"[a-z]+", term):  # multi-word terms and other scripts: exact
        body = r"\s+".join(re.escape(p) for p in term.split())
        return re.compile(rf"(?<!\w){body}(?!\w)")
    last = len(term) - 1
    # Masks only inside the word. 3-letter words get no masks or digits: "a*s" is arithmetic
    # and "AS55" is an identifier. Repeats are capped so long runs cannot stall matching.
    cls = [_cls(c, len(term) > 3 and 0 < i < last, len(term) > 3) for i, c in enumerate(term)]
    joined = "".join(c + "{1,20}" for c in cls)
    separated = cls[0] + r"(?P<sep>[ ._\-])" + "(?P=sep)".join(cls[1:])
    return re.compile(rf"(?<![a-z0-9])(?:{joined}|{separated})(?![a-z0-9])")


class Pack:
    """One language's words and phrases."""

    def __init__(self, data):
        self.code = data["code"]
        self.rules = []
        for w in data.get("words", []):
            for term in w["terms"]:
                self.rules.append((word_regex(term), w, term))
        for p in data.get("phrases", []):
            self.rules.append((re.compile(p["pattern"]), p, None))
        self.names = set(data.get("names", []))
        self.safe = [re.compile(p) for p in data.get("safe", [])]

    def find(self, folded):
        safe = [m.span() for rx in self.safe for m in rx.finditer(folded)]
        for rx, entry, term in self.rules:
            for m in rx.finditer(folded):
                s, e = m.span()
                if term and s != e:
                    letters = sum(c.isalpha() for c in m.group())
                    if letters < 2:  # "455" is a number, not a leetspeak word
                        continue
                if any(a <= s and e <= b for a, b in safe):
                    continue
                yield s, e, entry
