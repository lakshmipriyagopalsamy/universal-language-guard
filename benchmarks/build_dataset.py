"""Turn the readable case lists into dataset.jsonl.

cases.txt   -> split "dev": the cases the rules were written and tuned against.
holdout.txt -> split "holdout": written after the rules were frozen. Do not tune on it;
               once you have, it is dev data and a new holdout is needed.

Format: a `## category` header, then `FLAG|text` or `PASS|text` per line.
FLAG = should be WARN or BLOCK under the `professional` policy.
"""
import json, pathlib
here = pathlib.Path(__file__).parent
rows, seen = [], set()
for name, split in (("cases.txt", "dev"), ("holdout.txt", "holdout")):
    cat, n = None, 0
    for line in (here / name).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            cat, n = line[3:], 0
            continue
        label, text = line.split("|", 1)
        assert cat and label in ("FLAG", "PASS"), line
        assert text not in seen, f"duplicate: {text}"
        seen.add(text)
        rows.append({"id": f"{split}-{cat}-{n:03d}", "category": cat, "split": split,
                     "flag": label == "FLAG", "text": text})
        n += 1
with open(here / "dataset.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
for s in ("dev", "holdout"):
    x = [r for r in rows if r["split"] == s]
    print(s, len(x), "cases,", sum(r["flag"] for r in x), "flag /", sum(not r["flag"] for r in x), "pass")
