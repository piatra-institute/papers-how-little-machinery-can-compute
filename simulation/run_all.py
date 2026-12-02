"""Recorded run: one-rule enumeration, controls, and Dauchet single-rule accounting."""
from __future__ import annotations

import json
import platform
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import dauchet
import one_rule

OUT = Path(__file__).parent / "output" / "results.json"
MAX_REWRITES = 10
MAX_WORD = 2


def _machine_job(job):
    states, work, ins = job
    m = dauchet.Machine(states, ["#L"] + list(work) + ["#R"], ins)
    vp = dauchet.variable_preserving(m)
    out = {"runs": 0, "rewrites": 0, "halted": 0, "inverse_checked": 0, "injective": 0,
           "violations": 0, "shared_max": 0, "shared_min": None, "inward": 0,
           "runs_with_inward": 0, "vp": vp, "vp_rewrites": 0, "nonvp_collision": False}
    confs = dauchet.initial_configs(states, work, MAX_WORD)
    for conf in confs:
        rec = dauchet.run(m, conf, MAX_REWRITES)
        out["runs"] += 1
        out["rewrites"] += rec["rewrites"]
        if vp:
            out["vp_rewrites"] += rec["rewrites"]
        out["halted"] += rec["halted"]
        out["inverse_checked"] += rec["inverse_checked"]
        out["injective"] += rec["injective_steps"]
        out["violations"] += len(rec["violations"])
        out["inward"] += rec["inward_marker_moves"]
        out["runs_with_inward"] += rec["inward_marker_moves"] > 0
        if rec["shared_increments"]:
            out["shared_max"] = max(out["shared_max"], max(rec["shared_increments"]))
            lo = min(rec["shared_increments"])
            out["shared_min"] = lo if out["shared_min"] is None else min(out["shared_min"], lo)
    if not vp:
        keys = {}
        for conf in confs:
            k = dauchet.first_contractum_key(m, conf)
            if k in keys and keys[k] != conf:
                out["nonvp_collision"] = True
                break
            keys[k] = conf
    return out


def dauchet_class(states, work):
    jobs = [(states, work, m.instructions) for m in dauchet.all_machines(states, work)]
    with Pool(8) as pool:
        parts = pool.map(_machine_job, jobs, chunksize=64)
    shared_mins = [p["shared_min"] for p in parts if p["shared_min"] is not None]
    vp_parts = [p for p in parts if p["vp"]]
    return {"states": len(states), "working_letters": len(work), "machines": len(parts),
            "variable_preserving_machines": len(vp_parts),
            "non_variable_preserving_machines": len(parts) - len(vp_parts),
            "non_variable_preserving_with_first_step_collision": sum(p["nonvp_collision"] for p in parts),
            "initial_configurations": len(dauchet.initial_configs(states, work, MAX_WORD)),
            "runs": sum(p["runs"] for p in parts),
            "rewrites_checked": sum(p["rewrites"] for p in parts),
            "variable_preserving_rewrites": sum(p["vp_rewrites"] for p in parts),
            "halted_runs": sum(p["halted"] for p in parts),
            "inverse_checked": sum(p["inverse_checked"] for p in parts),
            "injective_steps": sum(p["injective"] for p in parts),
            "violations": sum(p["violations"] for p in parts),
            "inward_marker_moves": sum(p["inward"] for p in parts),
            "runs_with_inward_marker_move": sum(p["runs_with_inward"] for p in parts),
            "max_shared_increment": max(p["shared_max"] for p in parts),
            "min_shared_increment": min(shared_mins)}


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
                                  "variable_preserving_machines", "non_variable_preserving_machines",
                                  "non_variable_preserving_with_first_step_collision",
                                  "variable_preserving_rewrites", "inward_marker_moves",
                                  "runs_with_inward_marker_move"]}
    results["seconds"] = round(time.time() - t0, 1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"one_rule": results["one_rule"]["counts"],
                      "dauchet_totals": results["dauchet_totals"]}, indent=2))


if __name__ == "__main__":
    main()
