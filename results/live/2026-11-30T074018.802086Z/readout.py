"""Readout of the twirl-target case under its preregistered rules 0 to 6 (CASE.md), from the six collected runs.

Each run's per-replica contrasts come from collect.json (measured_statistics.summary_per_replica), with the void rule
and estimators of scripts/pathion_complex_map_coherent_record.py. Intervals are Student t at 95 percent over the
non-void replicas; a paired difference pairs the same replica index, which same_placement.py bound to the same qubits
in every job. Rule 0 compares each run's compiled archive with the baseline's, qubit by qubit (per_qubit_partners).
Rule 1 reads "pooled standard error" as the standard error of the replica mean of c_C + c_R. Writes readout.json
beside this file; submits nothing.
"""

from __future__ import annotations

import io
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]

import pathion_complex_map_coherent_record as rec  # noqa: E402
from qiskit import qpy  # noqa: E402

import run_archive  # noqa: E402

JOBS = {
    "1": "2026-11-30T190654.033086Z",
    "2": "2026-11-30T190902.960695Z",
    "4": "2026-11-30T191025.779596Z",
    "3": "2026-11-30T191214.401663Z",
    "5": "2026-11-30T191420.408613Z",
    "6": "2026-11-30T191603.857846Z",
}
OPTIONS = {
    "1": "none",
    "2": "--dd XX",
    "3": "--dd XX --twirl gates",
    "4": "--dd XX --twirl measure",
    "5": "--dd XX --twirl",
    "6": "--dd XX (repeat of job 2)",
}


def contrasts(stamp: str) -> tuple[dict[int, dict[str, float]], list[int]]:
    collect = json.loads((rec.LIVE / stamp / "collect.json").read_text(encoding="utf-8"))[1]
    per = collect["measured_statistics"]["summary_per_replica"]
    rows = {
        i: {k[len("ckmap_") : -len("_contrast")]: float(v) for k, v in row.items() if k.endswith("_contrast")}
        for i, row in enumerate(per)
    }
    void = [i for i, r in rows.items() if r["e1pie3"] + r["e1pe3"] <= 0]
    return {i: r for i, r in rows.items() if i not in void}, void


def se(values: list[float]) -> float:
    return statistics.stdev(values) / math.sqrt(len(values))


def partners(stamp: str) -> list[dict[int, list[int]]]:
    run = rec.LIVE / stamp
    circuits = qpy.load(io.BytesIO(run_archive.read_archive(run, expected_sha256=run_archive.pointer_digest(run))))
    return rec.parallel.ordered_map(rec.per_qubit_partners, list(circuits), min_items=2)


def paired(a: dict[int, dict[str, float]], b: dict[int, dict[str, float]], key: str) -> dict[str, Any]:
    keys = sorted(set(a) & set(b))
    return rec.interval([b[k][key] - a[k][key] for k in keys])


def excludes_zero(iv: dict[str, Any]) -> bool:
    return iv["low"] > 0 or iv["high"] < 0


def main() -> int:
    good, void, out = {}, {}, {"jobs": {}, "rules": {}}
    order0 = partners(JOBS["1"])
    for job, stamp in JOBS.items():
        good[job], void[job] = contrasts(stamp)
        rows = list(good[job].values())
        c3 = [r["e1pe3"] for r in rows]
        vis_pooled = {}
        res = {}
        for name, (c, r) in {
            "A": ("e1pie3", "e1pe3"),
            "B+": ("e1pie26", "e1pe26"),
            "B-": ("e1mie26", "e1pe26"),
        }.items():
            vis = [x[c] + x[r] for x in rows]
            res[name] = rec.r6(statistics.fmean(vis) / se(vis))
            vis_pooled[name] = rec.r6(statistics.fmean(vis))
        pc = statistics.fmean(r["e1pie26"] for r in rows)
        pr = statistics.fmean(r["e1pe26"] for r in rows)
        same = [o == r for o, r in zip(partners(stamp), order0, strict=True)]
        out["jobs"][job] = {
            "run": f"results/live/{stamp}",
            "options": OPTIONS[job],
            "void": void[job],
            "replicas_used": len(rows),
            "c_e1pe3": rec.interval(c3),
            "c_e1pe3_se": rec.r6(se(c3)),
            "resolution_mean_over_se": res,
            "visibility_pooled": vis_pooled,
            "n_c_hat_pair_b_plus_pooled": rec.r6(16 * pc / (pc + pr)),
            "cz_partner_order_equals_job1": all(same),
        }
    j = out["jobs"]
    resolved = {k: all(v > 4 for v in j[k]["resolution_mean_over_se"].values()) for k in j}
    usable = {k for k in j if j[k]["cz_partner_order_equals_job1"] and resolved[k]}
    r = out["rules"]
    r["0_compilation"] = {k: j[k]["cz_partner_order_equals_job1"] for k in j}
    r["1_resolution"] = resolved
    m2, s2 = j["2"]["c_e1pe3"]["mean"], j["2"]["c_e1pe3_se"]
    r["2_offset_present"] = {"job2_mean": m2, "two_se": rec.r6(2 * s2), "holds": m2 > 2 * s2}
    d42 = paired(good["2"], good["4"], "e1pe3")
    drift = paired(good["2"], good["6"], "e1pe3")
    near4 = abs(j["4"]["c_e1pe3"]["mean"]) <= 2 * j["4"]["c_e1pe3_se"]
    drift_ok = not excludes_zero(drift) and abs(drift["mean"]) < abs(d42["mean"]) / 2
    if not {"2", "4", "6"} <= usable:
        verdict = "not decided: a job failed rule 0 or 1"
    elif not excludes_zero(d42):
        verdict = "measurement twirling does not remove the offset"
    elif not drift_ok:
        verdict = "undecided (drift)"
    elif d42["high"] < 0:
        verdict = (
            "a measurement-channel term carries the offset"
            if near4
            else "a measurement-channel term carries part of the offset"
        )
    else:
        verdict = "measurement twirling raises the offset (surprise)"
    decided = r["2_offset_present"]["holds"] and "2" in usable
    r["3_measurement_term"] = {
        "job4_minus_job2": d42,
        "drift_job6_minus_job2": drift,
        "job4_within_2se": near4,
        "decided": decided,
        "verdict": verdict if decided else f"reported, not decided: {verdict}",
    }
    d53 = paired(good["3"], good["5"], "e1pe3")
    near3 = abs(j["3"]["c_e1pe3"]["mean"]) <= 2 * j["3"]["c_e1pe3_se"]
    r["4_dense_schedule"] = {
        "job3_within_2se": near3,
        "job5_minus_job3": d53,
        "measurement_term_on_dense_schedule": excludes_zero(d53),
        "decided": decided and {"3", "5"} <= usable,
    }
    r["5_replication"] = {
        "job1": j["1"]["n_c_hat_pair_b_plus_pooled"],
        "job2": j["2"]["n_c_hat_pair_b_plus_pooled"],
        "job2_closer_to_12": abs(j["2"]["n_c_hat_pair_b_plus_pooled"] - 12)
        < abs(j["1"]["n_c_hat_pair_b_plus_pooled"] - 12),
        "decided": {"1", "2"} <= usable,
    }
    # Rule 1 names a "pooled standard error" without a formula. The reading above takes the replica scatter of
    # c_C + c_R. PR 1088's case read it over pooled shots: a contrast of +-1 outcomes over n = shots x replicas has
    # standard error at most sqrt(2 / n), so c_C + c_R has at most twice that.
    shots = json.loads((rec.LIVE / JOBS["1"] / "record.json").read_text(encoding="utf-8"))["shots"]
    shot_se = {k: 2 * math.sqrt(2 / (shots * j[k]["replicas_used"])) for k in j}
    shot_resolved = {k: all(v > 4 * shot_se[k] for v in j[k]["visibility_pooled"].values()) for k in j}
    r["1_resolution_shot_noise_reading"] = {
        "standard_error_bound": {k: rec.r6(v) for k, v in shot_se.items()},
        "resolved": shot_resolved,
        "rule_5_under_this_reading": r["5_replication"]["job2_closer_to_12"] if shot_resolved["1"] else None,
    }
    out["exploratory"] = {
        "note": "not preregistered; paired by replica index",
        "job3_minus_job2": paired(good["2"], good["3"], "e1pe3"),
        "job3_minus_job6": paired(good["6"], good["3"], "e1pe3"),
        "job5_minus_job2": paired(good["2"], good["5"], "e1pe3"),
    }
    # A prediction on a rule the case did not decide is not scored (None); its reported reading stays above.
    out["predictions"] = {
        "rule_3_fails": (verdict == "measurement twirling does not remove the offset") if decided else None,
        "jobs_3_and_5_within_2se": (near3 and abs(j["5"]["c_e1pe3"]["mean"]) <= 2 * j["5"]["c_e1pe3_se"])
        if r["4_dense_schedule"]["decided"]
        else None,
        "job5_minus_job3_contains_0": (not excludes_zero(d53)) if r["4_dense_schedule"]["decided"] else None,
        "rule_5_holds": r["5_replication"]["job2_closer_to_12"] if r["5_replication"]["decided"] else None,
        "drift_contains_0": not excludes_zero(drift),
    }
    (HERE / "readout.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
