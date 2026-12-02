"""Exhaustive bounded search over single-rule applicative systems with one constant Q.

For every rule l -> r in the enumerated class and every closed Q-term X in the
candidate set, the search asks whether X a ->* a (identity), X a b ->* a (K) and
X a b c ->* a c (b c) (S) hold within the search bounds. The theorem predicts
that identity witnesses occur only for collapsing rules, S witnesses only for
duplicating rules, and no rule has both.
"""
from __future__ import annotations

from applicative import (app, canonical_labelings, fill, normal_order_nf, occurrences,
                         reachable, rule_vars, shapes)

Q = "Q"
TARGET_I = ("a", "a")
GOAL_K = "a"
GOAL_S = app("a", "c", ("b", "c"))


def closed_terms(max_leaves):
    out = []
    for n in range(1, max_leaves + 1):
        for s in shapes(n):
            out.append(fill(s, [Q] * n))
    return out


def lhs_terms(max_leaves):
    out = []
    for n in range(1, max_leaves + 1):
        for s in shapes(n):
            for lab in canonical_labelings(n, Q):
                t = fill(s, lab)
                if not isinstance(t, int):
                    out.append(t)
    return out


def rhs_terms(variables, max_leaves):
    alphabet = [Q] + sorted(variables)
    out = []

    def labelings(n):
        if n == 0:
            yield ()
            return
        for rest in labelings(n - 1):
            for a in alphabet:
                yield rest + (a,)
    for n in range(1, max_leaves + 1):
        for s in shapes(n):
            for lab in labelings(n):
                out.append(fill(s, lab))
    return out


def classify(lhs, rhs):
    collapsing = isinstance(rhs, int)
    duplicating = any(occurrences(v, rhs) > occurrences(v, lhs) for v in rule_vars(lhs))
    return collapsing, duplicating


def enumerate_rules(max_lhs, max_rhs):
    for lhs in lhs_terms(max_lhs):
        for rhs in rhs_terms(rule_vars(lhs), max_rhs):
            yield lhs, rhs


COUNT_KEYS = ["rules", "collapsing", "duplicating", "with_identity", "with_k", "with_s",
              "with_identity_and_s", "with_k_and_s", "identity_noncollapsing", "s_nonduplicating"]
DEFAULT_BOUNDS = {"max_states": 150, "max_depth": 8, "max_leaves": 24}


def _search_lhs(job):
    lhs, max_rhs, xs, bounds = job
    counts = dict.fromkeys(COUNT_KEYS, 0)
    examples = {"identity": None, "k": None, "s": None}
    for rhs in rhs_terms(rule_vars(lhs), max_rhs):
        rules = [(lhs, rhs)]
        counts["rules"] += 1
        collapsing, duplicating = classify(lhs, rhs)
        counts["collapsing"] += collapsing
        counts["duplicating"] += duplicating
        has_i = has_k = has_s = False
        for x in xs:
            if not has_i and reachable((x, "a"), "a", rules, **bounds):
                has_i = True
                examples["identity"] = examples["identity"] or [repr(lhs), repr(rhs), repr(x)]
            if not has_k and reachable(app(x, "a", "b"), GOAL_K, rules, **bounds):
                has_k = True
                examples["k"] = examples["k"] or [repr(lhs), repr(rhs), repr(x)]
            if not has_s and reachable(app(x, "a", "b", "c"), GOAL_S, rules, **bounds):
                has_s = True
                examples["s"] = examples["s"] or [repr(lhs), repr(rhs), repr(x)]
        counts["with_identity"] += has_i
        counts["with_k"] += has_k
        counts["with_s"] += has_s
        counts["with_identity_and_s"] += has_i and has_s
        counts["with_k_and_s"] += has_k and has_s
        counts["identity_noncollapsing"] += has_i and not collapsing
        counts["s_nonduplicating"] += has_s and not duplicating
    return counts, examples


def search(max_lhs=3, max_rhs=4, max_x=4, bounds=None, processes=1):
    bounds = bounds or dict(DEFAULT_BOUNDS)
    xs = closed_terms(max_x)
    jobs = [(lhs, max_rhs, xs, bounds) for lhs in lhs_terms(max_lhs)]
    if processes > 1:
        from multiprocessing import Pool
        with Pool(processes) as pool:
            parts = pool.map(_search_lhs, jobs, chunksize=1)
    else:
        parts = [_search_lhs(j) for j in jobs]
    counts = dict.fromkeys(COUNT_KEYS, 0)
    examples = {"identity": None, "k": None, "s": None}
    for c, e in parts:
        for k in COUNT_KEYS:
            counts[k] += c[k]
        for k in examples:
            examples[k] = examples[k] or e[k]
    return {"bounds": {"max_lhs_leaves": max_lhs, "max_rhs_leaves": max_rhs,
                       "max_candidate_leaves": max_x, "candidates": len(xs),
                       "left_sides": len(jobs), **bounds},
            "counts": counts, "first_examples": examples}


def two_rule_control():
    """One constant, two rules: QQ behaves as K and Q(QQ) as S, each in one step."""
    k_lhs = app(Q, Q, 0, 1)
    s_lhs = app(Q, (Q, Q), 0, 1, 2)
    rules = [(k_lhs, 0), (s_lhs, app(0, 2, (1, 2)))]
    k_nf, k_steps = normal_order_nf(app((Q, Q), "a", "b"), rules)
    s_nf, s_steps = normal_order_nf(app((Q, (Q, Q)), "a", "b", "c"), rules)
    # identity as S K K
    kk = (Q, Q)
    ss = (Q, (Q, Q))
    i_nf, i_steps = normal_order_nf(app(ss, kk, kk, "a"), rules)
    return {"k_ok": k_nf == "a", "k_steps": k_steps,
            "s_ok": s_nf == GOAL_S, "s_steps": s_steps,
            "i_ok": i_nf == "a", "i_steps": i_steps}


def iota_check():
    """Iota with rule iota x -> x S K plus the S and K rules (three rules, three constants)."""
    rules = [(("Iota", 0), app(0, "S", "K")),
             (app("K", 0, 1), 0),
             (app("S", 0, 1, 2), app(0, 2, (1, 2)))]
    i = "Iota"
    ii = (i, i)
    k_term = (i, (i, ii))
    s_term = (i, (i, (i, ii)))
    res = {}
    for name, term, goal in [("identity", app(ii, "a"), "a"),
                             ("k", app(k_term, "a", "b"), "a"),
                             ("s", app(s_term, "a", "b", "c"), GOAL_S)]:
        nf, steps = normal_order_nf(term, rules)
        res[name] = {"ok": nf == goal, "steps": steps}
    # The same iota rule made self-contained (S, K replaced by iota terms) is non-collapsing:
    lhs, rhs = ("Iota", 0), app(0, s_term, k_term)
    collapsing, duplicating = classify(lhs, rhs)
    res["self_contained_rule"] = {"collapsing": collapsing, "duplicating": duplicating}
    return res


def fokker_check():
    """Fokker's X = (lambda f. f S (lambda x y z. x)) as the rule X f -> f S P, P x y z -> x."""
    rules = [(("X", 0), app(0, "S", "P")),
             (app("P", 0, 1, 2), 0),
             (app("S", 0, 1, 2), app(0, 2, (1, 2)))]
    k_term = ("X", "X")
    s_term = ("X", ("X", "X"))
    res = {}
    for name, term, goal in [("k", app(k_term, "a", "b"), "a"),
                             ("s", app(s_term, "a", "b", "c"), GOAL_S)]:
        nf, steps = normal_order_nf(term, rules)
        res[name] = {"ok": nf == goal, "steps": steps}
    return res
