"""Command line: text comes from stdin or a file, never from arguments, so it stays out of
shell history and process lists."""
import argparse
import json
import sys
from pathlib import Path

from .guard import Guard
from .rewrite import check_rewrite

EXIT = {"PASS": 0, "WARN": 10, "BLOCK": 20}


def _read(name):
    return sys.stdin.read() if name == "-" else Path(name).read_text(encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="language-guard", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    check = sub.add_parser("check", help="check text; exit code 0 PASS, 10 WARN, 20 BLOCK")
    check.add_argument("file", nargs="?", default="-", help="file to check, or - for stdin")
    verify = sub.add_parser("verify", help="check a rewrite against its original; exit 0 ok, 1 not ok")
    verify.add_argument("original")
    verify.add_argument("revised")
    for p in (check, verify):
        p.add_argument("--policy", default="professional", help="built-in name or path to a YAML file")
        p.add_argument("--lang", default="en", help="comma-separated language packs; only en is supported, hi_latn and ta_latn are experimental and unvalidated")
        p.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        guard = Guard(a.policy, tuple(a.lang.split(",")))
        if a.cmd == "verify":
            out = check_rewrite(_read(a.original), _read(a.revised), guard)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0 if out["ok"] else 1
        result = guard.check(_read(a.file))
    except (OSError, ValueError) as err:
        print(f"language-guard: {err}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"{result.status} (policy: {result.policy})")
        for f in result.findings:
            print(f'- [{f.action}] {f.category}, severity {f.severity}, {f.context}: "{f.text}"')
            print(f"    {f.reason}" + (f" Suggestion: {f.suggestion}" if f.suggestion else ""))
    return EXIT[result.status]


if __name__ == "__main__":
    sys.exit(main())
