"""Audit every digit and number word in paper/PAPER.md against claims.yaml.

No numeral or number word is exempted by value. Rules, by location:
- front matter and citation brackets are listed and not checked;
- a digit in prose, or a numeral standing alone in a math span (such as `$3$`),
  passes only if it is the `reported` value of a computation claim whose passage
  covers it, or lies inside the passage of a definition claim;
- a digit inside a larger math expression or inline code passes only if some
  claim passage covers it;
- a number word passes only if some claim passage covers it.
Exit status 1 if anything is unbound.

Usage: python3 scripts/audit_numbers.py   (from the repository root)
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
body = (ROOT / "paper" / "PAPER.md").read_text()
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


fm_end = body.index("\n---", 3) + 4
refs_start = body.index("## References")
math_spans = spans(r"\$\$.*?\$\$", body) + spans(r"(?<!\$)\$(?!\$)[^$]+?\$", body)
lone_math = [m.span() for m in re.finditer(r"(?<!\$)\$(\d[\d,.]*)\$", body)]
skip = {"front matter": [(0, fm_end)], "citation": spans(r"\[@[^\]]+\]", body)}
code_spans = spans(r"`[^`]+`", body)

claim_spans = []
for c in claims:
    start = body.find(c["passage"])
    if start < 0:
        print(f"PASSAGE NOT FOUND: {c['id']}")
        continue
    while start >= 0:
        claim_spans.append((start, start + len(c["passage"]), c))
        start = body.find(c["passage"], start + 1)


def covering(pos):
    return [c for a, b, c in claim_spans if a <= pos < b]


failures = 0
print("== digit tokens")
for m in DIGIT.finditer(body[:refs_start]):
    tok = m.group(0).rstrip(".,")
    pos = m.start()
    line = body.count("\n", 0, pos) + 1
    where = next((k for k, r in skip.items() if inside(pos, r)), None)
    if where:
        print(f"line {line:4d}  {tok:>10}  {where}")
        continue
    cov = covering(pos)
    strict = not inside(pos, math_spans + code_spans) or inside(pos, lone_math)
    if strict:
        bound = [c["id"] for c in cov if c["kind"] == "computation" and c["evidence"]["reported"] == tok]
        named = [c["id"] for c in cov if c["kind"] == "definition"]
        status = ("bound: " + ",".join(bound)) if bound else ("definition: " + ",".join(named)) if named else "UNBOUND"
    else:
        status = ("in math/code, covered by: " + ",".join(c["id"] for c in cov)) if cov else "UNBOUND (math/code)"
    if status.startswith("UNBOUND"):
        failures += 1
    print(f"line {line:4d}  {tok:>10}  {status}")

print("== number words")
for m in WORD.finditer(body[:refs_start]):
    pos = m.start()
    line = body.count("\n", 0, pos) + 1
    if inside(pos, skip["front matter"]) or inside(pos, skip["citation"]):
        continue
    cov = [c["id"] for c in covering(pos)]
    if not cov:
        failures += 1
    print(f"line {line:4d}  {m.group(0):>8}  {'covered by: ' + ','.join(cov) if cov else 'UNBOUND'}")

print(f"unbound tokens: {failures}")
sys.exit(1 if failures else 0)
