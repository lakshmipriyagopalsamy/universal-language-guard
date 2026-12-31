"""Policy evaluation and the public Guard API."""
import re
from dataclasses import asdict, dataclass, field
from importlib import resources
from pathlib import Path

import yaml

from .context import classify, quote_spans
from .detect import Pack
from .normalize import fold

ACTIONS = ("PASS", "WARN", "BLOCK")
CATEGORIES = ("profanity", "insult", "harassment", "sexual", "discriminatory", "hostile_tone")
_KEYS = {"name", "description", "warn_at", "block_at", "categories", "quoted", "allow", "block"}


@dataclass
class Finding:
    text: str
    start: int
    end: int
    category: str
    severity: int
    context: str
    action: str
    reason: str
    suggestion: str | None = None


@dataclass
class Result:
    status: str
    policy: str
    findings: list = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


def _load(kind, name):
    path = Path(str(name))
    if path.suffix in (".yaml", ".yml"):
        raw = path.read_text(encoding="utf-8")
    else:
        file = resources.files("language_guard") / "data" / kind / f"{name}.yaml"
        if not file.is_file():
            raise ValueError(f"unknown {kind[:-1]}: {name!r}")
        raw = file.read_text(encoding="utf-8")
    try:
        return yaml.safe_load(raw)  # safe_load: a policy file can never run code
    except yaml.YAMLError:
        raise ValueError(f"{name}: not a valid policy or language file") from None


def _check_policy(p):
    """Reject typos: a misspelled key must not silently weaken a policy."""
    if not isinstance(p, dict) or "name" not in p:
        raise ValueError("policy must be a mapping with a name")
    unknown = set(p) - _KEYS
    unknown |= set(p.get("categories") or {}) - set(CATEGORIES)
    for levels in [p, *(p.get("categories") or {}).values()]:
        if levels is not p:
            unknown |= set(levels) - {"warn_at", "block_at"}
        for key in ("warn_at", "block_at"):
            if key in levels and levels[key] not in (1, 2, 3, 4, 5):
                raise ValueError(f"policy {p['name']!r}: {key} must be 1-5 (5 = never)")
    if unknown:
        raise ValueError(f"policy {p['name']!r}: unknown keys {sorted(unknown)}")
    if p.get("quoted", "PASS") not in ACTIONS:
        raise ValueError(f"policy {p['name']!r}: quoted must be one of {ACTIONS}")
    return p


class Guard:
    """Guard(policy="professional").check(text) -> Result

    policy: a built-in name (personal, professional, customer_support, public_content),
            a path to a YAML file, or a dict.
    languages: language packs to load. Only "en" is supported. "hi_latn" and "ta_latn"
               are experimental, unvalidated packs; do not rely on them.
    judge: optional callable(text) -> list of {text, category, severity, reason, suggestion?}
           for what rules cannot see, such as veiled threats and sarcasm. Usually an LLM call.
           Its findings go through the same policy. Rule findings are never removed by it.
    """

    def __init__(self, policy="professional", languages=("en",), judge=None):
        self.judge = judge
        self.policy = _check_policy(policy if isinstance(policy, dict) else _load("policies", policy))
        self.packs = [Pack(_load("languages", code)) for code in languages]
        extra = [{"terms": [t.lower()], "category": "profanity", "severity": 4, "org": True,
                  "reason": "Blocked by this policy's own word list."}
                 for t in self.policy.get("block") or []]
        if extra:
            self.packs.append(Pack({"code": "policy", "words": extra}))
        self.allow = {fold(t)[0] for t in self.policy.get("allow") or []}

    def _action(self, category, severity):
        levels = {**self.policy, **(self.policy.get("categories") or {}).get(category, {})}
        if severity >= levels.get("block_at", 4):
            return "BLOCK"
        return "WARN" if severity >= levels.get("warn_at", 2) else "PASS"

    def _judged(self, text, j):
        """Validate one judge finding. Quotes that are not in the text are rejected."""
        start = text.find(j["text"]) if j.get("text") else -1
        if start < 0 or j.get("category") not in CATEGORIES or j.get("severity") not in (1, 2, 3, 4):
            raise ValueError("judge returned an invalid finding (bad quote, category or severity)")
        return Finding(j["text"], start, start + len(j["text"]), j["category"], j["severity"], "judged",
                       self._action(j["category"], j["severity"]), j["reason"], j.get("suggestion"))

    def check(self, text):
        folded, offsets = fold(text)
        quotes = quote_spans(folded)
        findings = []
        for pack in self.packs:
            for s, e, entry in pack.find(folded):
                if s == e or folded[s:e] in self.allow:
                    continue
                start, end = offsets[s], offsets[e - 1] + 1
                if folded[s:e] in pack.names and re.match(r"[A-Z][a-z]+ [A-Z][a-z]", text[start:]):
                    continue
                context = classify(folded, s, e, quotes)
                severity = entry["severity"]
                if context == "negated" and entry["category"] in ("insult", "hostile_tone"):
                    continue
                if context == "self" and entry["category"] in ("insult", "hostile_tone"):
                    severity = 1
                action = "BLOCK" if entry.get("org") else self._action(entry["category"], severity)
                if context == "quoted":
                    action = min(action, self.policy.get("quoted", "PASS"), key=ACTIONS.index)
                findings.append(Finding(text[start:end], start, end, entry["category"], severity,
                                        context, action, entry["reason"], entry.get("suggest")))
        if self.judge:
            findings += [self._judged(text, j) for j in self.judge(text)]
        findings = _drop_nested(findings)
        status = max((f.action for f in findings), key=ACTIONS.index, default="PASS")
        return Result(status, self.policy["name"], findings)


def _drop_nested(findings):
    """Keep the strongest, then longest, finding where several cover the same words."""
    kept = []
    order = lambda f: (-ACTIONS.index(f.action), -f.severity, f.start - f.end)
    for f in sorted(findings, key=order):
        if not any(k.start <= f.start and f.end <= k.end for k in kept):
            kept.append(f)
    return sorted(kept, key=lambda f: f.start)
