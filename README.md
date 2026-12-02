# How Little Machinery Can Compute: Single Rewrite Rules and Combinatory Completeness

No single rewrite rule, of any shape and over any number of constants, is combinatorially complete in the exact sense of combinatory logic: completeness needs a collapsing rule and a duplicating rule, and these must be different rules. One constant with two rules suffices. Dauchet's single rule nonetheless simulates any Turing machine through an encoding; the paper gives an exact accounting of what that rule costs and shows that its rewrites keep the computation's whole history.

[Read the paper](https://piatra.institute/papers/how-little-machinery-can-compute.pdf)

## Contents

- `paper/PAPER.md`: the manuscript.
- `lean/OneRule.lean`: Lean 4.15.0 proof of the main theorem, core library only. Check with `lean OneRule.lean` inside `lean/`.
- `simulation/`: exhaustive enumeration of single rules and of small Turing machines under Dauchet's rule; `uv run python run_all.py` writes `output/results.json`.
- `scripts/audit_numbers.py`: lists every digit and number word in the manuscript and checks that each prose numeral is bound in `claims.yaml`.

## Build

```bash
uv run build.py
```

Requires `pandoc` and `xelatex` on PATH. From the workspace, `papers build how-little-machinery-can-compute` does the same.
