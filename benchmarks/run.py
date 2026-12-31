"""Score filters on dataset.jsonl.  python benchmarks/run.py [--split dev|holdout] [--show-errors]"""
import argparse, collections, json, pathlib, statistics, sys, time
from importlib.metadata import version

here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here.parent / "src"))


def systems():
    from language_guard import Guard
    g, gx = Guard("professional"), Guard("professional", ("en", "hi_latn", "ta_latn"))
    yield "ULG (en)", lambda t: g.check(t).status != "PASS"
    yield "ULG (en + experimental hi/ta)", lambda t: gx.check(t).status != "PASS"
    try:
        from glin_profanity import Filter
        f = Filter({"languages": ["english"]})
        yield f"glin-profanity {version('glin-profanity')}", f.is_profane
    except ImportError: pass
    try:
        from better_profanity import profanity
        profanity.load_censor_words()
        yield f"better-profanity {version('better-profanity')}", profanity.contains_profanity
    except ImportError: pass
    try:
        import profanex
        x = profanex.Filter(profanex.FilterConfig(normalize_separated_runs=True, normalize_repeated_chars=True))
        yield f"profanex {version('profanex')}", x.contains
    except ImportError: pass
    try:
        from badwords import ProfanityFilter
        b = ProfanityFilter(); b.init(languages=["en"])
        yield f"badwords-py {version('badwords-py')}", b.is_profane
    except ImportError: pass


def metrics(rows, fn):
    tp = fp = fn_ = tn = 0
    times, wrong, cats = [], [], collections.defaultdict(lambda: [0, 0])
    for r in rows:
        t = time.perf_counter(); got = bool(fn(r["text"])); times.append((time.perf_counter() - t) * 1e3)
        tp += got and r["flag"]; fp += got and not r["flag"]
        fn_ += (not got) and r["flag"]; tn += (not got) and not r["flag"]
        cats[r["category"]][0] += got == r["flag"]; cats[r["category"]][1] += 1
        if got != r["flag"]: wrong.append(r)
    p = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn_)
    return dict(precision=p, recall=rec, f1=2*p*rec/(p+rec) if p+rec else 0, fpr=fp/(fp+tn),
                fnr=1-rec, median_ms=statistics.median(times), wrong=wrong, cats=dict(cats))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--split", choices=["dev", "holdout"], default="holdout"); ap.add_argument("--show-errors", action="store_true")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(here / "dataset.jsonl", encoding="utf-8")]
    rows = [r for r in rows if r["split"] == a.split]
    res = {name: metrics(rows, fn) for name, fn in systems()}
    print(f"split: {a.split}, {len(rows)} cases\n")
    print("| System | Precision | Recall | F1 | False-positive rate | False-negative rate | Median ms |\n|---|---|---|---|---|---|---|")
    for n, m in res.items():
        print(f"| {n} | {m['precision']:.2f} | {m['recall']:.2f} | {m['f1']:.2f} | {m['fpr']:.2f} | {m['fnr']:.2f} | {m['median_ms']:.3f} |")
    print("\nCorrect / total by category\n\n| Category | " + " | ".join(res) + " |\n|---" * 1 + "|---" * len(res) + "|")
    for c in dict.fromkeys(r["category"] for r in rows):
        print(f"| {c} | " + " | ".join("{}/{}".format(*m["cats"][c]) for m in res.values()) + " |")
    if a.show_errors:
        for r in res["ULG (en)"]["wrong"]:
            print("MISSED" if r["flag"] else "FALSE+", r["category"], "|", r["text"])
