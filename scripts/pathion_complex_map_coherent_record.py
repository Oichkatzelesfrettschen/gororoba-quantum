"""Coherent-phase test of the pathion complex kernel map on one ibm_kingston placement: readings and two checks.

Three retained runs share one placement (8 identical replicas): no suppression, XX dynamical decoupling (DD) and DD
with Pauli twirling of gates and measurements. The record derives from each run's collect.json and record.json:

- the twin estimators N_C_hat = 16 c_C / (c_C + c_R) of pair A (e_1 + i e_3 beside e_1 + e_3, ideal 16) and pair B
  (e_1 +- i e_26 beside e_1 + e_26, ideal 12), pooled over replicas and as replica intervals (Student t, 95 percent);
- the real-twin contrast c(e_1 + e_3) (ideal 0), the twins' per-output visibility correlation and the bin-dependence
  index B of the case readout.

It adds two checks that need no QPU time:

1. Per-bin deltas. For each run the per-output visibility v(y) of pair B, the mean of the sign-corrected twin output
   contrasts, is divided by its replica's pooled visibility and averaged over replicas. The baseline-to-DD and
   DD-to-twirl deltas over the 32 output bins are regressed on two structural models: the ideal sign classes of the
   twins (U: both +, L_M: complex +, real -, L_A: complex -, real +) and the five output bits of y. The same
   placement carries the same replica index in every run, so the class contrasts K_U = (v_U - v_0) / v_out and
   K_M = (v_M - v_A) / v_out, with v_0 = (12 v_M + 4 v_A) / 16, also enter paired replica intervals.
2. Template diff. The submitted programs of the DD run (submitted-isa.qpy) and the twirled run (its templates) are
   compared per PUB and per measured qubit: two-qubit gate sequence, DD pulse count (x), delay count, total and longest
   delay. A twirled template is boxed into layers before DD pads it, so a difference in the DD schedule between the two
   arms confounds the twirl with a change of the decoupling itself.

Predictions written before the first run of this record:

- P1: the baseline-to-DD delta loads on the sign classes (F test p < 0.05) more than on the output bits (larger R^2).
- P2: the DD-to-twirl delta of K_U is smaller in magnitude than the baseline-to-DD delta of K_U.
- P3: the twirled templates keep the DD run's two-qubit gate sequence on every PUB.
- P4: the twirled templates carry more DD pulses and a shorter longest delay per measured qubit than the DD run's.

Each prediction enters the record as held or failed; a failed prediction is a finding, not an error. P3 as written
compares the global instruction order of the two-qubit gates. P3b, added after the first run showed P3 failed, compares
each measured qubit's own ordered sequence of cz partners. P3c, added with P3b, allows a reordering of a qubit's cz
gates within a run that only diagonal gates on that qubit separate in the unpadded ISA circuit (isa.qpy), since cz
gates that share a qubit commute; it is a necessary condition for equivalence, checked qubit by qubit, each submitted
program against its own run's ISA circuit. The three arms were transpiled in separate dry runs, so the record also
reports, for each pair of arms, on how many PUBs their ISA circuits share every qubit's cz partner order. P1b, added
after review, repeats P1 on profiles normalized by the replicas' mean visibility instead of each replica's own, since a
replica whose pair-B visibility is near zero dominates a per-replica normalization. The template diff requires every
counts as a decoupling pulse only an x with a delay beside it on its own qubit, and reports the other x gates, which
belong to the circuit, apart.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import QuantumCircuit, qpy
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "results" / "live"
RUNS: dict[str, str] = {
    "baseline": "2026-11-30T013833.990255Z",
    "dd": "2026-11-30T014017.250890Z",
    "dd_twirl": "2026-11-30T014308.566921Z",
}
PROGRAMS: dict[str, str] = {"dd": "submitted-isa.qpy", "dd_twirl": "submitted-isa.qpy"}
BINS = 32
PLACES = 6


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"error: {message}")


def r6(x: float) -> float:
    return round(float(x), PLACES)


def interval(values: list[float]) -> dict[str, Any]:
    require(len(values) >= 2, f"interval over {len(values)} values")
    mean = statistics.fmean(values)
    half = float(stats.t.ppf(0.975, len(values) - 1)) * statistics.stdev(values) / math.sqrt(len(values))
    return {"mean": r6(mean), "low": r6(mean - half), "high": r6(mean + half), "n": len(values)}


def conditional(law: np.ndarray) -> np.ndarray:
    total = law[:BINS] + law[BINS:]
    return np.divide(law[:BINS], total, out=np.zeros(BINS), where=total > 0)


def output_contrast(plus: Any, minus: Any) -> np.ndarray:
    return conditional(np.asarray(plus, dtype=float)) - conditional(np.asarray(minus, dtype=float))


def sign_classes(ideal: dict[str, np.ndarray]) -> np.ndarray:
    ic = np.sign(output_contrast(ideal["ckmap_e1pie26_plus"], ideal["ckmap_e1pie26_minus"]))
    ir = np.sign(output_contrast(ideal["ckmap_e1pe26_plus"], ideal["ckmap_e1pe26_minus"]))
    labels = np.full(BINS, "", dtype=object)
    labels[(ic == 1) & (ir == 1)] = "U"
    labels[(ic == 1) & (ir == -1)] = "L_M"
    labels[(ic == -1) & (ir == 1)] = "L_A"
    require(all(label for label in labels), "a bin outside the classes U, L_M and L_A")
    return labels


def ols(y: np.ndarray, design: np.ndarray) -> dict[str, Any]:
    """Least squares of y on design (intercept included), with R^2 and the overall F test."""
    n, p = design.shape
    beta, *_ = np.linalg.lstsq(design, y, rcond=None)
    resid = y - design @ beta
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot
    df1, df2 = p - 1, n - p
    f = (r2 / df1) / ((1.0 - r2) / df2)
    return {"r2": r6(r2), "f": r6(f), "df": [df1, df2], "p": r6(float(stats.f.sf(f, df1, df2)))}


def class_design(labels: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(BINS), labels == "L_M", labels == "L_A"]).astype(float)


def bit_design() -> np.ndarray:
    bits = [[(y >> b) & 1 for b in range(5)] for y in range(BINS)]
    return np.column_stack([np.ones(BINS), np.array(bits, dtype=float)])


def arm_compilation(tag: str) -> dict[str, Any]:
    record = json.loads((LIVE / RUNS[tag] / "record.json").read_text(encoding="utf-8"))
    return {
        "seed_transpiler": record["policy"]["seed_transpiler"],
        "pubs": [
            pub["name"] + ":" + ",".join(c["member"] for c in pub["components"]) for pub in record["execution_pubs"]
        ],
    }


def run_reading(tag: str) -> dict[str, Any]:
    run = LIVE / RUNS[tag]
    collect = json.loads((run / "collect.json").read_text(encoding="utf-8"))[1]
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))
    ideal = {m["name"]: np.asarray(m["ideal"], dtype=float) for m in record["groups"][0]["members"]}
    labels = sign_classes(ideal)
    ic = np.sign(output_contrast(ideal["ckmap_e1pie26_plus"], ideal["ckmap_e1pie26_minus"]))
    ir = np.sign(output_contrast(ideal["ckmap_e1pe26_plus"], ideal["ckmap_e1pe26_minus"]))
    per = collect["measured_statistics"]["summary_per_replica"]
    measured = collect["measured"]

    def con(row: dict[str, Any], key: str) -> float:
        return float(row[f"ckmap_{key}_contrast"])

    void = [i for i, row in enumerate(per) if con(row, "e1pie3") + con(row, "e1pe3") <= 0]
    good = [i for i in range(len(per)) if i not in void]
    corr, b_index, n_bp, n_bm, n_a, c_r3, k_u, k_m, profiles = [], [], [], [], [], [], [], [], []
    raw_profiles: list[np.ndarray] = []
    v_outs: list[float] = []
    for i in good:
        vc = output_contrast(measured["ckmap_e1pie26_plus"][i], measured["ckmap_e1pie26_minus"][i]) * ic
        vr = output_contrast(measured["ckmap_e1pe26_plus"][i], measured["ckmap_e1pe26_minus"][i]) * ir
        corr.append(float(np.corrcoef(vc, vr)[0, 1]))
        v = (vc + vr) / 2.0
        v_u, v_m, v_a = (float(v[labels == c].mean()) for c in ("U", "L_M", "L_A"))
        v_0 = (12.0 * v_m + 4.0 * v_a) / 16.0
        v_out = float(v.mean())
        if abs(v_out) > 1e-6:
            b_index.append((abs(v_u - v_0) + abs(v_m - v_a)) / v_out)
        k_u.append((i, (v_u - v_0) / v_out))
        k_m.append((i, (v_m - v_a) / v_out))
        profiles.append(v / v_out)
        raw_profiles.append(v)
        v_outs.append(v_out)
        row = per[i]
        n_bp.append(16 * con(row, "e1pie26") / (con(row, "e1pie26") + con(row, "e1pe26")))
        n_bm.append(16 * con(row, "e1mie26") / (con(row, "e1mie26") + con(row, "e1pe26")))
        n_a.append(16 * con(row, "e1pie3") / (con(row, "e1pie3") + con(row, "e1pe3")))
        c_r3.append(con(row, "e1pe3"))

    def pooled(key: str) -> float:
        return statistics.fmean(con(per[i], key) for i in good)

    vis_a = pooled("e1pie3") + pooled("e1pe3")
    vis_b = pooled("e1pie26") + pooled("e1pe26")
    job = next(p.name for p in (run / "raw").iterdir() if p.is_dir())
    return {
        "reading": {
            "run": f"results/live/{RUNS[tag]}",
            "job": job,
            "replicas": len(per),
            "void": void,
            "visibility_pair_a": r6(vis_a),
            "visibility_pair_b": r6(vis_b),
            "twin_correlation_min_median": [r6(min(corr)), r6(statistics.median(corr))],
            "b_index": interval(b_index),
            "n_c_hat_pair_b_pooled": [
                r6(16 * pooled("e1pie26") / vis_b),
                r6(16 * pooled("e1mie26") / (pooled("e1mie26") + pooled("e1pe26"))),
            ],
            "n_c_hat_pair_b_interval": [interval(n_bp), interval(n_bm)],
            "n_c_hat_pair_a_pooled": r6(16 * pooled("e1pie3") / vis_a),
            "c_e1pe3": interval(c_r3),
            "pair_b_v_out_per_replica": [r6(x) for x in v_outs],
        },
        "labels": labels,
        "profile": np.mean(profiles, axis=0),
        "profile_pooled": np.mean(raw_profiles, axis=0) / statistics.fmean(v_outs),
        "k_u": dict(k_u),
        "k_m": dict(k_m),
    }


def paired(before: dict[int, float], after: dict[int, float]) -> dict[str, Any]:
    keys = sorted(set(before) & set(after))
    return interval([after[k] - before[k] for k in keys])


def delta_models(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    labels = before["labels"]
    delta = after["profile"] - before["profile"]
    pooled = after["profile_pooled"] - before["profile_pooled"]
    means = {c: r6(float(delta[labels == c].mean())) for c in ("U", "L_M", "L_A")}
    return {
        "class_means": means,
        "classes": ols(delta, class_design(labels)),
        "bits": ols(delta, bit_design()),
        "pooled_normalization": {
            "class_means": {c: r6(float(pooled[labels == c].mean())) for c in ("U", "L_M", "L_A")},
            "classes": ols(pooled, class_design(labels)),
            "bits": ols(pooled, bit_design()),
        },
        "k_u": paired(before["k_u"], after["k_u"]),
        "k_m": paired(before["k_m"], after["k_m"]),
    }


def qubit_profile(circuit: QuantumCircuit) -> dict[int, dict[str, float]]:
    """Per measured qubit: x count, x gates beside a delay on that qubit, and delay count, total and maximum.

    A decoupling pass inserts its x pulses into idle windows, so each one has a delay on its own qubit as a
    neighbor (delay-x-delay, or x-delay-x inside a twirling box); an x without one is a gate of the circuit.
    """
    measured = {
        circuit.find_bit(q).index for inst in circuit.data if inst.operation.name == "measure" for q in inst.qubits
    }
    out = {q: {"x": 0, "x_beside_delay": 0, "delays": 0, "delay_total": 0.0, "delay_max": 0.0} for q in measured}
    timeline: dict[int, list[str]] = {q: [] for q in measured}
    for inst in circuit.data:
        name = inst.operation.name
        for qubit in inst.qubits:
            q = circuit.find_bit(qubit).index
            if q not in out:
                continue
            timeline[q].append(name)
            if name == "x":
                out[q]["x"] += 1
            elif name == "delay":
                duration = float(inst.operation.duration)
                out[q]["delays"] += 1
                out[q]["delay_total"] += duration
                out[q]["delay_max"] = max(out[q]["delay_max"], duration)
    for q, names in timeline.items():
        out[q]["x_beside_delay"] = sum(
            name == "x" and "delay" in names[max(index - 1, 0) : index + 2] for index, name in enumerate(names)
        )
    return out


def two_qubit_sequence(circuit: QuantumCircuit) -> list[tuple[int, ...]]:
    return [
        tuple(circuit.find_bit(q).index for q in inst.qubits) for inst in circuit.data if inst.operation.name == "cz"
    ]


def per_qubit_partners(circuit: QuantumCircuit) -> dict[int, list[int]]:
    out: dict[int, list[int]] = {}
    for inst in circuit.data:
        if inst.operation.name != "cz":
            continue
        a, b = (circuit.find_bit(q).index for q in inst.qubits)
        out.setdefault(a, []).append(b)
        out.setdefault(b, []).append(a)
    return out


DIAGONAL = frozenset({"rz", "delay", "barrier", "cz"})


def commuting_blocks(circuit: QuantumCircuit) -> dict[int, list[list[int]]]:
    """Per qubit, its cz partners in runs that only diagonal gates on that qubit separate, so each run commutes."""
    out: dict[int, list[list[int]]] = {}
    for inst in circuit.data:
        indices = [circuit.find_bit(q).index for q in inst.qubits]
        if inst.operation.name == "cz":
            a, b = indices
            for q, partner in ((a, b), (b, a)):
                runs = out.setdefault(q, [[]])
                runs[-1].append(partner)
        elif inst.operation.name not in DIAGONAL:
            for q in indices:
                if q in out and out[q][-1]:
                    out[q].append([])
    return {q: [sorted(run) for run in runs if run] for q, runs in out.items()}


def reorder_within_blocks(logical: QuantumCircuit, template: QuantumCircuit) -> bool:
    """True when each qubit's cz partner order in template is its order in logical up to reordering within runs."""
    blocks = commuting_blocks(logical)
    partners = per_qubit_partners(template)
    if set(blocks) != set(partners):
        return False
    for q, runs in blocks.items():
        sequence, position = partners[q], 0
        for run in runs:
            if sorted(sequence[position : position + len(run)]) != run:
                return False
            position += len(run)
        if position != len(sequence):
            return False
    return True


def load_logical(tag: str) -> list[QuantumCircuit]:
    with (LIVE / RUNS[tag] / "isa.qpy").open("rb") as handle:
        return qpy.load(handle)


def load_programs(tag: str) -> list[QuantumCircuit]:
    with (LIVE / RUNS[tag] / PROGRAMS[tag]).open("rb") as handle:
        return qpy.load(handle)


def template_diff(
    logical: dict[str, list[QuantumCircuit]], dd: list[QuantumCircuit], twirl: list[QuantumCircuit]
) -> dict[str, Any]:
    require(len(dd) == len(twirl), f"{len(dd)} DD programs against {len(twirl)} templates")
    require(all(len(v) == len(dd) for v in logical.values()), "logical program counts differ")
    pubs, same_cz, same_partners, within, logical_equal, x_ratio, max_ratio, total_ratio = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    for index, (a, b) in enumerate(zip(dd, twirl, strict=True)):
        units = {inst.operation.unit for c in (a, b) for inst in c.data if inst.operation.name == "delay"}
        require(len(units) == 1, f"pub {index}: delay units {units}")
        pa, pb = qubit_profile(a), qubit_profile(b)
        require(set(pa) == set(pb), f"pub {index}: measured qubits differ")
        sa, sb = two_qubit_sequence(a), two_qubit_sequence(b)
        same_cz.append(sa == sb)
        same_partners.append(per_qubit_partners(a) == per_qubit_partners(b))
        within.append(
            reorder_within_blocks(logical["dd"][index], a) and reorder_within_blocks(logical["dd_twirl"][index], b)
        )
        arms = {tag: per_qubit_partners(logical[tag][index]) for tag in RUNS}
        logical_equal.append(
            {
                "baseline_dd": arms["baseline"] == arms["dd"],
                "dd_dd_twirl": arms["dd"] == arms["dd_twirl"],
                "baseline_dd_twirl": arms["baseline"] == arms["dd_twirl"],
                "baseline_dd_within_commuting_runs": reorder_within_blocks(
                    logical["baseline"][index], logical["dd"][index]
                ),
                "cz_counts": [len(two_qubit_sequence(logical[tag][index])) for tag in RUNS],
            }
        )
        xa = sum(v["x_beside_delay"] for v in pa.values())
        xb = sum(v["x_beside_delay"] for v in pb.values())
        circuit_x = [sum(v["x"] - v["x_beside_delay"] for v in p.values()) for p in (pa, pb)]
        da = sum(v["delay_total"] for v in pa.values())
        db = sum(v["delay_total"] for v in pb.values())
        total_ratio.append(db / da)
        shorter = sum(pb[q]["delay_max"] < pa[q]["delay_max"] for q in pa)
        more = sum(pb[q]["x_beside_delay"] > pa[q]["x_beside_delay"] for q in pa)
        x_ratio.append(xb / xa if xa else math.inf)
        max_ratio.append(
            statistics.fmean(pb[q]["delay_max"] / pa[q]["delay_max"] for q in pa if pa[q]["delay_max"] > 0)
        )
        pubs.append(
            {
                "pub": index,
                "measured_qubits": len(pa),
                "cz": [len(sa), len(sb)],
                "cz_sequence_equal": sa == sb,
                "cz_partner_order_equal": same_partners[-1],
                "cz_reorder_within_commuting_runs": within[-1],
                "logical_cz_partner_order_equal_across_arms": logical_equal[-1],
                "ops_dd": dict(sorted(Counter(i.operation.name for i in a.data).items())),
                "ops_twirl": dict(sorted(Counter(i.operation.name for i in b.data).items())),
                "dd_pulses_measured_qubits": [xa, xb],
                "circuit_x_measured_qubits": circuit_x,
                "delay_total_measured_qubits": [
                    r6(sum(v["delay_total"] for v in pa.values())),
                    r6(sum(v["delay_total"] for v in pb.values())),
                ],
                "qubits_with_more_pulses": more,
                "qubits_with_shorter_longest_delay": shorter,
                "mean_longest_delay_ratio": r6(max_ratio[-1]),
                "delay_unit": units.pop(),
            }
        )
    return {
        "pubs": pubs,
        "cz_sequence_equal_all": all(same_cz),
        "cz_partner_order_equal_all": all(same_partners),
        "cz_reorder_within_commuting_runs_all": all(within),
        "logical_cz_partner_order_equal_pubs": {
            pair: sum(row[pair] for row in logical_equal)
            for pair in ("baseline_dd", "dd_dd_twirl", "baseline_dd_twirl")
        },
        "dd_pulse_ratio_range": [r6(min(x_ratio)), r6(max(x_ratio))],
        "longest_delay_ratio_range": [r6(min(max_ratio)), r6(max(max_ratio))],
        "delay_total_ratio_range": [r6(min(total_ratio)), r6(max(total_ratio))],
    }


def compute() -> dict[str, Any]:
    readings = {tag: run_reading(tag) for tag in RUNS}
    first = readings["baseline"]["labels"]
    require(all((r["labels"] == first).all() for r in readings.values()), "sign classes differ between runs")
    to_dd = delta_models(readings["baseline"], readings["dd"])
    to_twirl = delta_models(readings["dd"], readings["dd_twirl"])
    diff = template_diff({tag: load_logical(tag) for tag in RUNS}, load_programs("dd"), load_programs("dd_twirl"))
    predictions = {
        "P1_baseline_to_dd_loads_on_classes": to_dd["classes"]["p"] < 0.05
        and to_dd["classes"]["r2"] > to_dd["bits"]["r2"],
        "P1b_pooled_profile_loads_on_classes": to_dd["pooled_normalization"]["classes"]["p"] < 0.05
        and to_dd["pooled_normalization"]["classes"]["r2"] > to_dd["pooled_normalization"]["bits"]["r2"],
        "P2_twirl_moves_k_u_less_than_dd": abs(to_twirl["k_u"]["mean"]) < abs(to_dd["k_u"]["mean"]),
        "P3_twirl_keeps_cz_sequence": diff["cz_sequence_equal_all"],
        "P3b_twirl_keeps_cz_partner_order": diff["cz_partner_order_equal_all"],
        "P3c_reorders_only_within_commuting_runs": diff["cz_reorder_within_commuting_runs_all"],
        "P4_twirl_densifies_dd": all(
            p["qubits_with_more_pulses"] == p["measured_qubits"]
            and p["qubits_with_shorter_longest_delay"] == p["measured_qubits"]
            for p in diff["pubs"]
        ),
    }
    return freeze(
        {
            "schema": "pathion-complex-map-coherent-phase/1",
            "runs": {tag: r["reading"] for tag, r in readings.items()},
            "class_sizes": {c: int((first == c).sum()) for c in ("U", "L_M", "L_A")},
            "per_bin_deltas": {"baseline_to_dd": to_dd, "dd_to_twirl": to_twirl},
            "template_diff": diff,
            "compilation": {tag: arm_compilation(tag) for tag in RUNS},
            "predictions": predictions,
        }
    )


def validate(result: dict[str, Any]) -> None:
    require(set(result["runs"]) == set(RUNS), "runs")
    require(sum(result["class_sizes"].values()) == BINS, f"class sizes {result['class_sizes']}")
    for tag, row in result["runs"].items():
        require(row["replicas"] == 8 and row["void"] == [], f"{tag}: replicas {row['replicas']}, void {row['void']}")
    for name, value in result["predictions"].items():
        require(isinstance(value, bool), f"prediction {name} is not a verdict")


def self_test() -> None:
    labels = np.array(["U"] * 8 + ["L_M"] * 16 + ["L_A"] * 8, dtype=object)
    noise = 0.01 * np.sin(1.7 * np.arange(BINS))
    planted_class = noise + 0.1 * (labels == "U")
    planted_bit = noise + 0.1 * np.array([y & 1 for y in range(BINS)])
    a, b = ols(planted_class, class_design(labels)), ols(planted_bit, class_design(labels))
    require(a["p"] < 1e-6 and b["p"] > 1e-3, f"class model control: planted class {a}, planted bit {b}")
    c, d = ols(planted_bit, bit_design()), ols(planted_class, bit_design())
    require(c["r2"] > 0.9 and d["r2"] < c["r2"], f"bit model control: planted bit {c}, planted class {d}")
    base = QuantumCircuit(2, 2)
    base.cz(0, 1)
    base.delay(400, 0, unit="dt")
    base.x(0)
    base.delay(400, 0, unit="dt")
    base.measure([0, 1], [0, 1])
    dense = QuantumCircuit(2, 2)
    dense.cz(0, 1)
    for _ in range(4):
        dense.delay(200, 0, unit="dt")
        dense.x(0)
    dense.measure([0, 1], [0, 1])
    pa, pb = qubit_profile(base), qubit_profile(dense)
    require(pa[0]["x"] == 1 and pb[0]["x"] == 4, f"pulse count control {pa} {pb}")
    require(pb[0]["delay_max"] < pa[0]["delay_max"] and pa[0]["delay_total"] == pb[0]["delay_total"], "delay control")
    require(two_qubit_sequence(base) == two_qubit_sequence(dense), "cz sequence control")
    swapped = QuantumCircuit(2, 2)
    swapped.cz(1, 0)
    swapped.measure([0, 1], [0, 1])
    require(two_qubit_sequence(swapped) != two_qubit_sequence(base), "cz sequence mutant")
    first, second = QuantumCircuit(4), QuantumCircuit(4)
    first.cz(0, 1)
    first.cz(2, 3)
    second.cz(2, 3)
    second.cz(0, 1)
    require(two_qubit_sequence(first) != two_qubit_sequence(second), "commuting reorder changes the global order")
    require(per_qubit_partners(first) == per_qubit_partners(second), "commuting reorder keeps the partner order")
    third = QuantumCircuit(4)
    third.cz(0, 2)
    third.cz(1, 3)
    require(per_qubit_partners(third) != per_qubit_partners(first), "partner order mutant")
    logical = QuantumCircuit(3)
    logical.cz(0, 1)
    logical.cz(0, 2)
    logical.sx(0)
    logical.cz(0, 1)
    inside, across = QuantumCircuit(3), QuantumCircuit(3)
    inside.cz(0, 2)
    inside.cz(0, 1)
    inside.sx(0)
    inside.cz(0, 1)
    across.cz(0, 1)
    across.sx(0)
    across.cz(0, 1)
    across.cz(0, 2)
    require(reorder_within_blocks(logical, inside), "reorder inside a commuting run")
    require(not reorder_within_blocks(logical, across), "reorder across a non-diagonal gate")


def freeze(value: Any) -> Any:
    """The record's numbers as fixed six-decimal strings, so the replayed JSON is float-free."""
    if isinstance(value, float):
        return f"{value:.{PLACES}f}"
    if isinstance(value, dict):
        return {key: freeze(item) for key, item in value.items()}
    if isinstance(value, list):
        return [freeze(item) for item in value]
    return value


def dumps(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test: 6 paired controls pass")
        return 0
    result = compute()
    validate(result)
    text = dumps(result)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")
        return 0
    if args.check.read_text(encoding="utf-8") != text:
        print("record differs from its recomputation", file=sys.stderr)
        return 1
    print("record matches its recomputation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
