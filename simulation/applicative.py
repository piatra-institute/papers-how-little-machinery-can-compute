"""Applicative terms and first-order rewriting with explicit rule sets.

A term is a constant (a str starting with an upper-case letter), a free
variable of the term being reduced (a str starting with a lower-case letter),
a rule variable (an int, only inside rules), or an application (f, x).
"""
from __future__ import annotations

from collections import deque
from itertools import product


def app(*xs):
    t = xs[0]
    for x in xs[1:]:
        t = (t, x)
    return t


def leaves(t) -> int:
    return leaves(t[0]) + leaves(t[1]) if isinstance(t, tuple) else 1


def occurrences(v, t) -> int:
    if isinstance(t, tuple):
        return occurrences(v, t[0]) + occurrences(v, t[1])
    return 1 if t == v else 0


def rule_vars(t) -> set:
    if isinstance(t, tuple):
        return rule_vars(t[0]) | rule_vars(t[1])
    return {t} if isinstance(t, int) else set()


def match(pat, t, sub: dict) -> bool:
    if isinstance(pat, int):
        if pat in sub:
            return sub[pat] == t
        sub[pat] = t
        return True
    if isinstance(pat, tuple):
        return isinstance(t, tuple) and match(pat[0], t[0], sub) and match(pat[1], t[1], sub)
    return pat == t


def instantiate(pat, sub: dict):
    if isinstance(pat, int):
        return sub[pat]
    if isinstance(pat, tuple):
        return (instantiate(pat[0], sub), instantiate(pat[1], sub))
    return pat


def one_step_all(t, rules):
    """All terms reachable from t in one contextual rewrite step."""
    out = []
    for lhs, rhs in rules:
        sub: dict = {}
        if match(lhs, t, sub):
            out.append(instantiate(rhs, sub))
    if isinstance(t, tuple):
        for f2 in one_step_all(t[0], rules):
            out.append((f2, t[1]))
        for x2 in one_step_all(t[1], rules):
            out.append((t[0], x2))
    return out


def reachable(start, target, rules, max_states=150, max_depth=8, max_leaves=24) -> bool:
    """Bounded breadth-first search: does start reduce to target?"""
    if start == target:
        return True
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        t, d = queue.popleft()
        if d >= max_depth:
            continue
        for u in one_step_all(t, rules):
            if u == target:
                return True
            if u in seen or leaves(u) > max_leaves:
                continue
            seen.add(u)
            if len(seen) > max_states:
                return False
            queue.append((u, d + 1))
    return False


def normal_order_nf(t, rules, max_steps=100000):
    """Leftmost-outermost reduction to normal form; returns (nf, steps) or (None, steps)."""
    def step(u):
        for lhs, rhs in rules:
            sub: dict = {}
            if match(lhs, u, sub):
                return instantiate(rhs, sub), True
        if isinstance(u, tuple):
            f2, ch = step(u[0])
            if ch:
                return (f2, u[1]), True
            x2, ch = step(u[1])
            if ch:
                return (u[0], x2), True
        return u, False
    for k in range(max_steps):
        t, changed = step(t)
        if not changed:
            return t, k
    return None, max_steps


def shapes(n):
    """All binary tree shapes with n leaves; a leaf is None."""
    if n == 1:
        return [None]
    out = []
    for k in range(1, n):
        for a in shapes(k):
            for b in shapes(n - k):
                out.append((a, b))
    return out


def fill(shape, labels):
    it = iter(labels)

    def go(s):
        if s is None:
            return next(it)
        return (go(s[0]), go(s[1]))
    return go(shape)


def canonical_labelings(n, const):
    """Leaf labelings with the constant or rule variables numbered by first occurrence."""
    def go(i, nvars, acc):
        if i == n:
            yield tuple(acc)
            return
        yield from go(i + 1, nvars, acc + [const])
        for v in range(nvars + 1):
            yield from go(i + 1, max(nvars, v + 1), acc + [v])
    yield from go(0, 0, [])
