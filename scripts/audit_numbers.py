"""Audit every digit and number word in paper/PAPER.md against claims.yaml.

No numeral is exempted by value. Each token is classified by where it occurs:
front matter, a math span, an inline code span, a citation bracket, or prose.
A prose digit token passes only if it is the `reported` value of a computation
claim whose passage covers it, or lies inside the passage of a definition claim
(names and versions). Every number word is listed with its claim coverage.
Exit status 1 if any prose digit token is unaccounted for.

Usage: python3 scripts/audit_numbers.py   (from the repository root)
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
paper = (ROOT / "paper" / "PAPER.md").read_text()
claims = yaml.safe_load((ROOT / "claims.yaml").read_text())["claims"]

WORDS = ("zero one two three four five six seven eight nine ten eleven twelve twenty thirty forty "
         "fifty hundred thousand million first second third fourth fifth single double half twice "
         "once").split()
DIGIT = re.compile(r"\d[\d,.]*\d%?|\d%?")
WORD = re.compile(r"\b(" + "|".join(WORDS) + r")\b", re.I)


def spans(pattern, text):
    return [m.span() for m in re.finditer(pattern, text, re.S)]


def inside(pos, ranges):
    return any(a <= pos < b for a, b in ranges)


fm_end = paper.index("\n---", 3) + 4
body = paper
special = {
    "front matter": [(0, fm_end)],
    "display math": spans(r"\$\$.*?\$\$", body),
    "inline math": spans(r"(?<!\$)\$(?!\$)[^$]+?\$", body),
    "code": spans(r"`[^`]+`", body),
    "citation": spans(r"\[@[^\]]+\]", body),
}
claim_spans = []
for c in claims:
    start = body.find(c["passage"])
    if start < 0:
        print(f"PASSAGE NOT FOUND: {c['id']}")
        continue
    claim_spans.append((start, start + len(c["passage"]), c))

failures = 0
print("== digit tokens")
for m in DIGIT.finditer(body):
    tok = m.group(0).rstrip(".,")
    pos = m.start()
    where = next((k for k, r in special.items() if inside(pos, r)), "prose")
    status = where
    if where == "prose":
        cov = [c for a, b, c in claim_spans if a <= pos < b]
        bound = [c["id"] for c in cov if c["kind"] == "computation" and c["evidence"]["reported"] == tok]
        named = [c["id"] for c in cov if c["kind"] == "definition"]
        if bound:
            status = "bound: " + ",".join(bound)
        elif named:
            status = "definition: " + ",".join(named)
        else:
            status = "UNACCOUNTED"
            failures += 1
    line = body.count("\n", 0, pos) + 1
    print(f"line {line:4d}  {tok:>10}  {status}")

print("== number words")
for m in WORD.finditer(body):
    pos = m.start()
    line = body.count("\n", 0, pos) + 1
    cov = [c["id"] for a, b, c in claim_spans if a <= pos < b]
    ctx = body[max(0, pos - 30):pos + 30].replace("\n", " ")
    print(f"line {line:4d}  {m.group(0):>8}  claims={cov or '-'}  ...{ctx}...")

print(f"unaccounted prose digit tokens: {failures}")
sys.exit(1 if failures else 0)
