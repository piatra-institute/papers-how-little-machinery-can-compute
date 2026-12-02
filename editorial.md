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
