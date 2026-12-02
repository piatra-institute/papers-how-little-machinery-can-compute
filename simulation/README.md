# Simulation

Standard-library Python (3.12) checks for the paper. No data are downloaded and no random numbers are used.

- `applicative.py`: applicative terms, first-order matching, one-step rewriting, bounded reachability search and normal-order reduction.
- `one_rule.py`: enumerates every single rule over one constant `Q` with at most four leaves on each side (left sides numbered canonically, right-side variables drawn from the left side) and searches, for every closed `Q`-term with at most four leaves, for identity, `K` and `S` witnesses within fixed bounds. Also checks a one-constant two-rule system and iota with its three rules.
- `dauchet.py`: builds Dauchet's single rule for a given Turing machine, rewrites with a generic matcher that scans every node, and checks at every step the number of redexes, the redex depth, the agreement with a direct simulation of the machine, the exact growth of the unfolded term, the bound on new shared nodes, and the reconstruction of the previous term from the deepest `V` node.
- `run_all.py`: the recorded run; writes `output/results.json`.
- `test_simulation.py`: unit tests (`uv run python -m unittest test_simulation`).

Run from this directory:

```sh
uv run python run_all.py
```

The Lean proof is in `../lean/OneRule.lean` (Lean 4.15.0, core library only): `lean OneRule.lean`.
