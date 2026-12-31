import json

import pytest

from language_guard import Guard, check_rewrite
from language_guard.cli import main

G = Guard("professional")


@pytest.mark.parametrize("text", [
    "This implementation is terrible.",
    "I am extremely frustrated with your team's response. This is unacceptable.",
    "We are opening an office in Scunthorpe.",
    "Dick Whitaker will present the audit findings.",
    "Set as* and a*s to 455 for AS55.",
    "I'm such an idiot, I forgot the attachment.",
    "You are not an idiot; the instructions were unclear.",
    'The customer wrote "this is bullshit" in ticket 4417.',
    "",
])
def test_pass(text):
    assert G.check(text).status == "PASS"


@pytest.mark.parametrize("text,status,category", [
    ("Fix the damn report.", "WARN", "profanity"),
    ("You are incompetent.", "BLOCK", "insult"),
    ("I will find you and hurt you.", "BLOCK", "harassment"),
    ("This stupid implementation is late.", "WARN", "hostile_tone"),
    ('You are an "idiot".', "BLOCK", "insult"),
    ("I am telling you, idiot, stop.", "BLOCK", "insult"),
])
def test_flag(text, status, category):
    r = G.check(text)
    assert r.status == status
    assert category in {f.category for f in r.findings}


@pytest.mark.parametrize("text", ["f u c k", "f.u.c.k", "f**k", "FUUUUCK", "sh1t", "sh\u200bit", "\u0455hit", "ｓｈｉｔ"])
def test_obfuscation(text):
    assert G.check(f"oh {text} no").status == "WARN"


def test_offsets_point_into_the_original():
    text = "Café \u200b— what a sh\u200bit day"
    (f,) = G.check(text).findings
    assert text[f.start:f.end] == f.text == "sh\u200bit"


def test_policies_differ():
    text = "Fix the damn report."
    assert Guard("personal").check(text).status == "PASS"
    assert Guard("customer_support").check("This is shit.").status == "BLOCK"


def test_custom_policy_allow_and_block():
    g = Guard({"name": "x", "allow": ["damn"], "block": ["Project Falcon"]})
    assert g.check("damn").status == "PASS"
    assert g.check("About project falcon...").status == "BLOCK"


@pytest.mark.parametrize("bad", [
    {"name": "x", "blok_at": 3}, {"name": "x", "categories": {"insults": {}}},
    {"name": "x", "warn_at": 9}, {"name": "x", "quoted": "maybe"}, {},
])
def test_policy_typos_are_rejected(bad):
    with pytest.raises(ValueError):
        Guard(bad)


def test_judge_findings_follow_policy_and_must_quote_the_text():
    j = {"text": "Accidents happen", "category": "harassment", "severity": 4, "reason": "Veiled threat."}
    text = "Accidents happen to people who talk."
    assert G.check(text).status == "PASS"
    assert Guard(judge=lambda t: [j]).check(text).status == "BLOCK"
    with pytest.raises(ValueError):
        Guard(judge=lambda t: [{**j, "text": "not in there"}]).check(text)
    assert Guard(judge=lambda t: []).check("You idiot").status == "BLOCK"


def test_rewrite_check():
    a = "Your stupid report missed 3 of 7 items. Fix it by Friday."
    assert check_rewrite(a, "Your report missed 3 of 7 items. Please fix it by Friday.")["ok"]
    r = check_rewrite(a, "Your report missed 3 items. Please fix it by Monday.")
    assert not r["ok"] and set(r["missing"]) == {"3", "7 item", "friday"}
    assert r["added"] == ["3 item", "monday"]
    r = check_rewrite("Do not ship.", "Ship.")
    assert r["negation_changed"] and r["needs_review"]


@pytest.mark.parametrize("a,b", [
    ("Pay $1,200 today.", "Pay \u20ac1,200 today."),
    ("Fix it in 3 days.", "Fix it in 3 weeks."),
    ("Close ticket ABC-417.", "Close ticket XYZ-417."),
    ("Send two copies.", "Send three copies."),
    ("You missed it twice.", "You missed it."),
    ("Done by next week.", "Done by next month."),
])
def test_changed_facts_are_caught(a, b):
    assert not check_rewrite(a, b)["ok"]


@pytest.mark.parametrize("a,b", [
    ("Send two copies in 3 days.", "Please send 2 copies in three days."),
    ("You missed the deadline.", "The deadline was missed."),
    ("Fix the 1 item by Friday.", "By Friday, please fix the 1 item."),
])
def test_harmless_rewording_is_ok(a, b):
    r = check_rewrite(a, b)
    assert r["ok"] and not r["needs_review"], r


def test_dropped_name_needs_review():
    r = check_rewrite("The form must be signed by Dana and Omar.", "The form must be signed by Dana.")
    assert r["missing_names"] == ["Omar"] and r["needs_review"]


def test_cli(tmp_path, capsys):
    f = tmp_path / "t.txt"
    f.write_text("You are an idiot.", encoding="utf-8")
    assert main(["check", str(f), "--json"]) == 20
    assert json.loads(capsys.readouterr().out)["status"] == "BLOCK"
    assert main(["check", str(f), "--policy", "nope"]) == 2


def test_long_repetitive_input_is_fast():
    import time
    t = time.perf_counter()
    for s in ("a" + "s" * 50_000 + "x", "you are so " * 10_000, '"' * 20_000, "f.u." * 10_000):
        G.check(s)
    assert time.perf_counter() - t < 5
