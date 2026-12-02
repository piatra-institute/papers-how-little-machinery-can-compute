# Brief

**Question.** How far can the primitive machinery of computation be reduced in Schönfinkel's combinatory setting, and in which senses can "only one operation" succeed?

**Claim to defend.** Exact combinatory completeness needs at least two rewrite rules, whatever the shape of the rules and the number of constants, because it needs a collapsing rule and a duplicating rule and no rule is both. One constant and two rules suffice. Turing universality through an encoding needs only one rule (Dauchet), and the one-rule construction pays with a term that keeps its whole history: its rewrites are injective on reachable terms and its size grows by an exactly computable amount per step.

**Kind of contribution.** A theorem with a short proof, a Lean 4 formalization (core library only) and an exhaustive bounded enumeration; an exact resource proposition for Dauchet's construction checked on every rewrite of every machine in two small classes.

**Strongest serious alternative.** The two-rule bound is a routine corollary of Bellot's 1985 proof of Craig's theorem and adds nothing. Reply: Bellot's statement and proof concern proper combinators; the obstruction for arbitrary single rules (nested left sides, constants on the right) is what separates Dauchet's one-rule universality from completeness, and it covers non-proper single generators such as a self-contained iota rule. The argument is elementary and the paper says so.

**Cornerstone literature.** Schönfinkel 1924; Curry 1930; Curry and Feys 1958 (Craig's sections); Bellot 1985; Barendregt 1984; Hindley and Seldin 2008; Barker (iota); Fokker 1992; Goldberg 2001; Dauchet 1989 and 1992; Waldmann 2000; Statman 2000 and the RTA open problems on S; Broda and Damas 1997; Cook 2004; Landauer 1961; Bennett 1973; Lloyd 2000.
