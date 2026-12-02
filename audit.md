# Audit

## 2026-12-02: first version

Built: paper, references (21 entries, identities checked against Crossref, OpenLibrary or the cited pages), claims (73: 47 computation, 16 source, 10 other), simulation (standard-library Python, recorded run `main`), Lean proof `lean/OneRule.lean` (compiles with Lean 4.15.0, core only; axioms reported: propext, Quot.sound, and Classical.choice for the general theorem), numeral audit `scripts/audit_numbers.py` (no unaccounted prose digit). Source claims remain unverified pending independent review.

Checks on 2026-12-02: `papers standards` PASS (249-word abstract); `papers refs --verify` PASS with no mismatch (cook2004 carries a URL instead of its DOI because the Crossref record lists an empty first author); `papers claims`: all 47 computation claims PASS, 16 source claims NEEDS_REVIEW (unverified by design); `papers check`: no FAIL, NEEDS_REVIEW for source claims, coverage, editorial and visual review. All 10 PDF pages rendered and inspected by the author; no missing glyphs in the build log.

## 2026-12-02: revision 1 (referee Codex gpt-6-astra)

Fixed the Dauchet machine model (inward moves at end markers; independent tape interpreter as oracle), re-recorded run `main` (16,023 machines, 150,192 runs, 988,438 rewrites, 0 violations; one-rule search unchanged at 165,744 rules), separated the injectivity check (16,003 variable-preserving machines, 987,670 rewrites; 20 non-preserving machines all non-injective at the first rewrite), removed necessity claims, restricted the physical discussion, added four verified references (Nishida, Palacios and Vidal 2018; Abramsky 2005; Bennett 1989; Lange, McKenzie and Tapp 2000), deleted the roadmap paragraph, set the date to December 2026. Lean file recompiled under 4.15.0 with unchanged axioms. Claims rebound (84); numeral audit: 0 unaccounted prose digits. Rebuilt; all 11 pages inspected.

## 2026-12-02: closure round 1 follow-up

Bound every passage in the gate's unbound list (115 claims in total), tightened the numeral audit to cover number words and standalone math numerals (0 unbound), stated the nonempty-instruction-table restriction of the enumeration (N2; numbers unchanged), rebuilt.
