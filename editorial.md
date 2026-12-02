# Editorial record

**Contribution.** Theorem A: every combinatorially complete rule set contains a collapsing rule and a duplicating rule, which are distinct; so no single rewrite rule of any shape is complete, and one constant with two rules suffices. This extends Bellot's proof of Craig's theorem from proper combinators to arbitrary rules and separates exact completeness (two rules) from universality through an encoding (one rule, Dauchet). Proposition B: exact accounting for Dauchet's rule (unique redex at depth 2t, h+1 rewrites to halt, exact size increment, injective rewrites on reachable terms, sharing bound).

**Strongest rival.** The theorem is an easy corollary of Bellot's lemma. The paper states that the argument is Bellot's first lemma applied without properness, and argues that the extension matters because it covers nested left sides, constants on the right and self-contained one-point generators.

**Reverse outline.**
1. Variables as machinery: what Schönfinkel did, why rewriting replaces substitution, what completeness does and does not give.
2. Four meanings of one operation: application, one generator (J, iota, X, Goldberg), one proper combinator (Craig, Bellot), one rule (Dauchet); two success criteria.
3. Theorem A with proof, sharpness, Lean and enumeration.
4. Proposition B for Dauchet's rule with proof and exhaustive checks; link to Bennett's history-keeping stage; rule size carries the program.
5. Physical computation: unbounded resources, Lloyd's bounds, Landauer and Bennett on erasure.

**Decisions.** No figure: the results are a theorem and exact counts. Dauchet is cited at identity depth and the analysed rule is stated in full. Lloyd's numerical bounds are described qualitatively so that every numeral in the prose comes from the recorded run. Section headings are unnumbered so that headings carry no digits.

## Revision 1 (December 2026): referee findings and fixes

| Finding | Severity | Fix |
|---|---|---|
| F1: end-marker instructions could only extend outward, so the head never returned inward; simulator and rewriter shared the classifier | blocker | `dauchet.py` now distinguishes outward extensions from inward ordinary moves (which write the marker back) at both markers; enumeration includes both; configurations are checked against an independent tape-array interpreter (`oracle_step`) that does not use `Machine.kind`. Rerun: 16,023 machines, 150,192 runs, 988,438 rewrites, 0 violations; inward moves onto working cells in 52,852 runs. Proposition B is unchanged in form; s_R and s_L now count extension instructions only, and the variable-preservation condition reads "an instruction that does not extend the tape". |
| F2: one-rule universality presented as requiring the program in the rule | major | Necessity claims removed from abstract and text. The paper distinguishes a rule compiled for one machine from a fixed universal rule whose program is on the input tape; growing history is stated as a property of this construction and representation. |
| F3: abstract dropped the variable-preservation hypothesis | major | Hypothesis restored in abstract and section intro. Injectivity reported separately: 16,003 variable-preserving machines, 987,670 rewrites recovered exactly; each of the 20 other machines has two starting configurations with the same first contractum. |
| F4: "proportional to the tape length" overclaimed | major | Clause (b) now gives the exact coefficients 2(m-1-s_L) on l_t and 2(m-1-s_R) on r_t; the physical section states an upper bound linear in tape length, noting a coefficient can vanish. |
| F5: storage/heat conclusion too general | major | Restricted to the explicit tree and shared graph. Added Bennett 1989 (time/space trade-off) and Lange, McKenzie and Tapp 2000 (reversible space equals deterministic space); Landauer applied only to bits actually discarded; uncomputation discards none. |
| F6: reversible term rewriting literature missing | major | Added Nishida, Palacios and Vidal 2018 (trace terms; no bindings for non-erasing rules) and Abramsky 2005. The construction-specific increment is stated: one rule and the deepest V make rule identity and position recoverable from the term without a separate trace. |
| F7: roadmap paragraph | minor | Deleted. |
| Date | n/a | Set to December 2026 in PAPER.md and metadata.yaml. |
| Closure N1 / gate coverage: number words and standalone math numerals unbound | minor | Added paragraph-level definition, interpretation and source claims covering every listed passage and headings, plus a definition claim for "$3$ nodes"; `scripts/audit_numbers.py` now fails on unbound number words and standalone math numerals; audit at 0 unbound. |
| Closure N2: "every deterministic machine" excluded empty tables | minor | Prose now says "with a nonempty instruction table"; counts 399 and 15,624 unchanged; no rerun needed. |
