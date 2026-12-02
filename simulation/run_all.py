"""Recorded run: one-rule enumeration, controls, and Dauchet single-rule accounting."""
from __future__ import annotations

import json
import platform
import sys
import time
from pathlib import Path

import dauchet
import one_rule

OUT = Path(__file__).parent / "output" / "results.json"
MAX_REWRITES = 10
MAX_WORD = 2


def dauchet_class(states, work):
    machines = runs = rewrites = halted = inverse_checked = injective = 0
    vp_machines = 0
    violations = 0
    shared_max = 0
    shared_min = None
    for m in dauchet.all_machines(states, work):
        machines += 1
        vp_machines += dauchet.variable_preserving(m)
        for conf in dauchet.initial_configs(states, work, MAX_WORD):
            rec = dauchet.run(m, conf, MAX_REWRITES)
            runs += 1
            rewrites += rec["rewrites"]
            halted += rec["halted"]
            inverse_checked += rec["inverse_checked"]
            injective += rec["injective_steps"]
            violations += len(rec["violations"])
            if rec["shared_increments"]:
                shared_max = max(shared_max, max(rec["shared_increments"]))
                lo = min(rec["shared_increments"])
                shared_min = lo if shared_min is None else min(shared_min, lo)
    return {"states": len(states), "working_letters": len(work), "machines": machines,
            "variable_preserving_machines": vp_machines, "initial_configurations":
            len(dauchet.initial_configs(states, work, MAX_WORD)), "runs": runs,
            "rewrites_checked": rewrites, "halted_runs": halted,
            "inverse_checked": inverse_checked, "injective_steps": injective,
            "violations": violations, "max_shared_increment": shared_max,
            "min_shared_increment": shared_min}


def main():
    t0 = time.time()
    results = {"environment": {"python": sys.version.split()[0], "platform": platform.platform()},
               "max_rewrites_per_run": MAX_REWRITES, "max_initial_working_cells": MAX_WORD}
    results["one_rule"] = one_rule.search(max_lhs=4, max_rhs=4, max_x=4, processes=8)
    results["two_rule_control"] = one_rule.two_rule_control()
    results["iota"] = one_rule.iota_check()
    results["fokker"] = one_rule.fokker_check()

    m, conf = dauchet.dauchet_example()
    rec = dauchet.run(m, conf, MAX_REWRITES)
    closed = [2 * t * t + 42 * t + 29 for t in range(len(rec["sizes"]))]
    halt = dauchet.run(m, (["#L", "#L"], "q", "a", ["a", "#R", "#R"]), MAX_REWRITES)
    results["dauchet_example"] = {
        "instructions": len(m.instructions), "states": len(m.states), "letters": len(m.letters),
        "initial_size": rec["sizes"][0], "sizes": rec["sizes"],
        "shared_sizes": rec["shared_sizes"], "shared_increments": rec["shared_increments"],
        "skeleton_bound": dauchet.skeleton_bound(m),
        "seed_closed_form_holds_from_t2": all(rec["sizes"][t] == closed[t] for t in range(2, len(closed))),
        "seed_n1": rec["sizes"][1],
        "violations": len(rec["violations"]), "injective_steps": rec["injective_steps"],
        "halting_example": {"transitions": halt["transitions"], "rewrites": halt["rewrites"],
                            "halted": halt["halted"], "violations": len(halt["violations"])}}
    classes = [dauchet_class(["q0"], ["a", "b"]), dauchet_class(["q0", "q1"], ["a"])]
    results["dauchet_classes"] = classes
    results["dauchet_totals"] = {k: sum(c[k] for c in classes) for k in
                                 ["machines", "runs", "rewrites_checked", "halted_runs",
                                  "inverse_checked", "injective_steps", "violations",
                                  "variable_preserving_machines"]}
    results["seconds"] = round(time.time() - t0, 1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"one_rule": results["one_rule"]["counts"],
                      "dauchet_totals": results["dauchet_totals"]}, indent=2))


if __name__ == "__main__":
    main()
