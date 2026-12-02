"""Dauchet's single left-linear rewrite rule for a Turing machine, with exact accounting.

Terms are ranked trees: Node(label, children). The rule is built from a machine
following the construction of Dauchet (1992, figures 1 to 3) as transcribed in
the paper: LEFT = A(Q(T(xh:xt, zs, zc, yh:yt), q_1..q_n), a_1..a_p) and
RIGHT = V(I_1(t_1), ..., I_m(t_m)). Rewriting uses a generic matcher that scans
every node, so uniqueness of the redex is checked, not assumed.
"""
from __future__ import annotations

from itertools import product


class Node:
    __slots__ = ("lab", "kids", "size")

    def __init__(self, lab, kids=()):
        self.lab = lab
        self.kids = tuple(kids)
        self.size = 1 + sum(k.size for k in self.kids)

    def key(self):
        return (self.lab, tuple(k.key() for k in self.kids))


NIL = Node("NIL")


def cons(h, t):
    return Node("*", (h, t))


def build_list(symbols):
    t = NIL
    for s in reversed(symbols):
        t = cons(Node(s), t)
    return t


def list_symbols(t):
    out = []
    while t.lab == "*":
        out.append(t.kids[0].lab)
        t = t.kids[1]
    return out


class Machine:
    """States, letters (first '#L', last '#R') and instructions.

    An instruction is (state, letter, write, new_state, move). At the inner end
    markers an outward move is Dauchet's special tape extension (it writes a
    working letter and allocates a cell); an inward move is an ordinary move that
    writes the marker back.
    """

    def __init__(self, states, letters, instructions):
        self.states = list(states)
        self.letters = list(letters)
        self.instructions = list(instructions)
        self.table = {(i[0], i[1]): i for i in self.instructions}

    def kind(self, ins):
        """Outward moves at an end marker extend the tape; every other move is ordinary.

        An inward move at a marker writes the marker back (enforced in all_machines).
        """
        if ins[1] == "#R" and ins[4] == "R":
            return "special_right"
        if ins[1] == "#L" and ins[4] == "L":
            return "special_left"
        return "ordinary_right" if ins[4] == "R" else "ordinary_left"


def config_term(machine, conf):
    left, state, cur, right = conf
    t = Node("T", (build_list(left), Node(state), Node(cur), build_list(right)))
    q = Node("Q", (t,) + tuple(Node(s) for s in machine.states))
    return Node("A", (q,) + tuple(Node(a) for a in machine.letters))


def match_left(machine, u):
    """Return the substitution if u matches LEFT, else None."""
    n, p = len(machine.states), len(machine.letters)
    if u.lab != "A" or len(u.kids) != p + 1:
        return None
    q = u.kids[0]
    if q.lab != "Q" or len(q.kids) != n + 1:
        return None
    for i, s in enumerate(machine.states):
        if q.kids[i + 1].lab != s or q.kids[i + 1].kids:
            return None
    for j, a in enumerate(machine.letters):
        if u.kids[j + 1].lab != a or u.kids[j + 1].kids:
            return None
    t = q.kids[0]
    if t.lab != "T" or len(t.kids) != 4:
        return None
    lft, zs, zc, rgt = t.kids
    if lft.lab != "*" or rgt.lab != "*":
        return None
    return {"xh": lft.kids[0], "xt": lft.kids[1], "zs": zs, "zc": zc,
            "yh": rgt.kids[0], "yt": rgt.kids[1]}


def candidate(machine, ins, s):
    state, letter, b, q2, _ = ins
    k = machine.kind(ins)
    B = Node(b)
    if k == "ordinary_right":
        payload = (cons(B, cons(s["xh"], s["xt"])), Node(q2), s["yh"], s["yt"])
    elif k == "ordinary_left":
        payload = (s["xt"], Node(q2), s["xh"], cons(B, cons(s["yh"], s["yt"])))
    elif k == "special_right":
        payload = (cons(B, cons(s["xh"], s["xt"])), Node(q2), s["yh"], cons(Node("#R"), NIL))
    else:
        payload = (cons(Node("#L"), NIL), Node(q2), s["xh"], cons(B, cons(s["yh"], s["yt"])))
    checks_q = tuple(s["zs"] if st == state else Node(st) for st in machine.states)
    checks_a = tuple(s["zc"] if a == letter else Node(a) for a in machine.letters)
    return Node("A", (Node("Q", (Node("T", payload),) + checks_q),) + checks_a)


def right_side(machine, s):
    return Node("V", tuple(Node("I%d" % i, (candidate(machine, ins, s),))
                           for i, ins in enumerate(machine.instructions)))


def find_redexes(machine, root):
    """All (path, substitution) pairs where LEFT matches; path is a list of child indices."""
    found = []
    stack = [(root, [])]
    while stack:
        u, path = stack.pop()
        s = match_left(machine, u)
        if s is not None:
            found.append((path, s))
        for i, k in enumerate(u.kids):
            stack.append((k, path + [i]))
    return found


def replace_at(root, path, new):
    if not path:
        return new
    i = path[0]
    kids = list(root.kids)
    kids[i] = replace_at(kids[i], path[1:], new)
    return Node(root.lab, kids)


def subterm_at(root, path):
    for i in path:
        root = root.kids[i]
    return root


def deepest_v_path(root):
    best = None
    stack = [(root, [])]
    while stack:
        u, path = stack.pop()
        if u.lab == "V":
            if best is None or len(path) > len(best):
                best = path
        for i, k in enumerate(u.kids):
            stack.append((k, path + [i]))
    return best


def invert_step(machine, root):
    """Reconstruct the previous term from the deepest V, or None if impossible."""
    path = deepest_v_path(root)
    if path is None:
        return None
    v = subterm_at(root, path)
    s = {}
    for i, ins in enumerate(machine.instructions):
        cand = v.kids[i].kids[0]
        k = machine.kind(ins)
        t = cand.kids[0].kids[0]
        state_slot = cand.kids[0].kids[1 + machine.states.index(ins[0])]
        letter_slot = cand.kids[1 + machine.letters.index(ins[1])]
        s.setdefault("zs", state_slot)
        s.setdefault("zc", letter_slot)
        if k == "ordinary_right":
            s.setdefault("xh", t.kids[0].kids[1].kids[0]); s.setdefault("xt", t.kids[0].kids[1].kids[1])
            s.setdefault("yh", t.kids[2]); s.setdefault("yt", t.kids[3])
        elif k == "ordinary_left":
            s.setdefault("xt", t.kids[0]); s.setdefault("xh", t.kids[2])
            s.setdefault("yh", t.kids[3].kids[1].kids[0]); s.setdefault("yt", t.kids[3].kids[1].kids[1])
        elif k == "special_right":
            s.setdefault("xh", t.kids[0].kids[1].kids[0]); s.setdefault("xt", t.kids[0].kids[1].kids[1])
            s.setdefault("yh", t.kids[2])
        else:
            s.setdefault("xh", t.kids[2])
            s.setdefault("yh", t.kids[3].kids[1].kids[0]); s.setdefault("yt", t.kids[3].kids[1].kids[1])
    if len(s) < 6:
        return None
    lhs = Node("A", (Node("Q", (Node("T", (cons(s["xh"], s["xt"]), s["zs"], s["zc"],
                                             cons(s["yh"], s["yt"]))),)
                          + tuple(Node(q) for q in machine.states)),)
               + tuple(Node(a) for a in machine.letters))
    return replace_at(root, path, lhs)


def shared_size(root):
    """Number of distinct subterms (maximal sharing)."""
    ids = {}

    def go(u):
        k = (u.lab, tuple(go(c) for c in u.kids))
        if k not in ids:
            ids[k] = len(ids)
        return ids[k]
    go(root)
    return len(ids)


def variable_preserving(machine):
    kinds = {machine.kind(i) for i in machine.instructions}
    return bool(kinds & {"ordinary_right", "ordinary_left"}) or {"special_right", "special_left"} <= kinds


def predicted_increment(machine, conf):
    """Exact unfolded growth of one rewrite at configuration conf."""
    left, _, _, right = conf
    n_q, n_a, m = len(machine.states), len(machine.letters), len(machine.instructions)
    l, r = len(left), len(right)
    c = 2 * (l + r) + n_q + n_a + 7
    s_r = sum(machine.kind(i) == "special_right" for i in machine.instructions)
    s_l = sum(machine.kind(i) == "special_left" for i in machine.instructions)
    return (m - 1) * c + m + 1 + s_r * (4 - 2 * r) + s_l * (4 - 2 * l), c


def skeleton_bound(machine):
    n_q, n_a, m = len(machine.states), len(machine.letters), len(machine.instructions)
    special = sum(machine.kind(i).startswith("special") for i in machine.instructions)
    return 1 + m + m * (n_q + n_a + 5) + 3 * special


def run(machine, conf, max_rewrites):
    """Rewrite with the single rule, checking every predicted quantity at every step."""
    term = config_term(machine, conf)
    rec = {"rewrites": 0, "transitions": 0, "halted": False, "violations": [],
           "sizes": [term.size], "shared_sizes": [shared_size(term)],
           "shared_increments": [], "injective_steps": 0, "inverse_checked": 0,
           "inward_marker_moves": 0}
    vp = variable_preserving(machine)
    left, state, sym, right = conf
    cur = (list(reversed(left)) + [sym] + list(right), len(left), state)
    if term.size != predicted_increment(machine, conf)[1]:
        rec["violations"].append("initial size")
    while rec["rewrites"] < max_rewrites:
        redexes = find_redexes(machine, term)
        if not redexes:
            rec["halted"] = True
            break
        if len(redexes) != 1:
            rec["violations"].append("redex count %d" % len(redexes))
            break
        path, s = redexes[0]
        t = rec["rewrites"]
        if len(path) != 2 * t:
            rec["violations"].append("depth %d at step %d" % (len(path), t))
        active = (list_symbols(cons(s["xh"], s["xt"])), s["zs"].lab, s["zc"].lab,
                  list_symbols(cons(s["yh"], s["yt"])))
        if cur is None or active != oracle_config(*cur):
            rec["violations"].append("configuration mismatch at step %d" % t)
        inc, _ = predicted_increment(machine, active)
        new = replace_at(term, path, right_side(machine, s))
        if new.size - term.size != inc:
            rec["violations"].append("size increment at step %d" % t)
        if vp:
            back = invert_step(machine, new)
            rec["inverse_checked"] += 1
            if back is not None and back.key() == term.key():
                rec["injective_steps"] += 1
            else:
                rec["violations"].append("inverse at step %d" % t)
        sh = shared_size(new)
        rec["shared_increments"].append(sh - rec["shared_sizes"][-1])
        if sh - rec["shared_sizes"][-1] > skeleton_bound(machine):
            rec["violations"].append("shared bound at step %d" % t)
        rec["shared_sizes"].append(sh)
        term = new
        rec["sizes"].append(term.size)
        rec["rewrites"] += 1
        nxt = oracle_step(machine.instructions, *cur) if cur is not None else None
        if nxt is not None:
            rec["transitions"] += 1
            if cur[0][cur[1]] in ("#L", "#R") and nxt[0][nxt[1]] not in ("#L", "#R") \
                    and len(nxt[0]) == len(cur[0]):
                rec["inward_marker_moves"] += 1
        cur = nxt
    if rec["halted"] and rec["rewrites"] != rec["transitions"] + 1:
        rec["violations"].append("halting count")
    return rec


def all_machines(states, work_letters):
    """Every deterministic machine over the given states and working letters.

    At a working letter: write a working letter, any state, move L or R. At '#R':
    extend outward (write a working letter, move R) or move inward (write '#R',
    move L). At '#L' symmetrically.
    """
    letters = ["#L"] + list(work_letters) + ["#R"]
    options = []
    for q in states:
        for a in letters:
            opts = [None]
            if a in work_letters:
                opts += [(q, a, b, q2, d) for b in work_letters for q2 in states for d in "LR"]
            elif a == "#R":
                opts += [(q, a, b, q2, "R") for b in work_letters for q2 in states]
                opts += [(q, a, "#R", q2, "L") for q2 in states]
            else:
                opts += [(q, a, b, q2, "L") for b in work_letters for q2 in states]
                opts += [(q, a, "#L", q2, "R") for q2 in states]
            options.append(opts)
    for choice in product(*options):
        ins = [c for c in choice if c is not None]
        if ins:
            yield Machine(states, letters, ins)


def oracle_step(instructions, tape, head, state):
    """Independent tape-array interpreter; does not use Machine.kind.

    The tape list includes both pairs of end markers; head indexes it.
    Returns (tape, head, state) or None when no instruction applies.
    """
    table = {(i[0], i[1]): i for i in instructions}
    sym = tape[head]
    if (state, sym) not in table:
        return None
    _, _, write, new_state, move = table[(state, sym)]
    tape = list(tape)
    if sym == "#R" and move == "R":
        tape[head] = write
        tape.insert(head + 1, "#R")
        head += 1
    elif sym == "#L" and move == "L":
        tape[head] = write
        tape.insert(head, "#L")
    else:
        tape[head] = write
        head += 1 if move == "R" else -1
    return tape, head, new_state


def oracle_config(tape, head, state):
    return (list(reversed(tape[:head])), state, tape[head], list(tape[head + 1:]))


def initial_configs(states, work_letters, max_word=2):
    """Tapes #L #L w #R #R with |w| <= max_word, head anywhere from inner #L to inner #R."""
    out = []
    for n in range(max_word + 1):
        for w in product(work_letters, repeat=n):
            tape = ["#L", "#L"] + list(w) + ["#R", "#R"]
            for h in range(1, len(tape) - 1):
                left = list(reversed(tape[:h]))
                right = tape[h + 1:]
                out.append((left, states[0], tape[h], right))
    return out


def dauchet_example():
    """Dauchet's example 3.2: states q, r; letters #L, a, b, #R; instructions I, J, K."""
    m = Machine(["q", "r"], ["#L", "a", "b", "#R"],
                [("q", "a", "a", "r", "R"), ("r", "b", "a", "q", "R"), ("q", "#R", "b", "q", "R")])
    return m, (["#L", "#L"], "q", "a", ["b", "#R", "#R"])


def first_contractum_key(machine, conf):
    """Structural key of the term after one rewrite from the encoding of conf."""
    term = config_term(machine, conf)
    (path, sub), = find_redexes(machine, term)
    return replace_at(term, path, right_side(machine, sub)).key()
