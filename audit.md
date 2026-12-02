# Audit

## 2026-12-02: first version

Built: paper, references (21 entries, identities checked against Crossref, OpenLibrary or the cited pages), claims (73: 47 computation, 16 source, 10 other), simulation (standard-library Python, recorded run `main`), Lean proof `lean/OneRule.lean` (compiles with Lean 4.15.0, core only; axioms reported: propext, Quot.sound, and Classical.choice for the general theorem), numeral audit `scripts/audit_numbers.py` (no unaccounted prose digit). Source claims remain unverified pending independent review.

Checks on 2026-12-02: `papers standards` PASS (249-word abstract); `papers refs --verify` PASS with no mismatch (cook2004 carries a URL instead of its DOI because the Crossref record lists an empty first author); `papers claims`: all 47 computation claims PASS, 16 source claims NEEDS_REVIEW (unverified by design); `papers check`: no FAIL, NEEDS_REVIEW for source claims, coverage, editorial and visual review. All 10 PDF pages rendered and inspected by the author; no missing glyphs in the build log.
