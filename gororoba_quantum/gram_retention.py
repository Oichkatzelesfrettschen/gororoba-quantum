"""Matched second moments, rotated readout and a computational decision oracle."""

from typing import Any

import numpy as np
from qiskit import QuantumCircuit

import gram_phase
import parallel
import pathion_gram_moment_tower as tower
from experiments import Group, Member
from gram_decoder import WALSH, require

FAMILY = "pathion_gram_retention"
SHOTS = 8192
WIDTH = 8
EXCLUDED = [0, 1, 2, 3, 4, 16, 113, 121, 124, 146]


def coordinates(block: tower.Block) -> tuple[complex, int, bool]:
    a, b, _, d = tower.block_matrix(block).ravel()
    return complex(b / a), int((d / a).real), tower.aligned(block)


def design() -> list[tuple[tower.Block, str]]:
    """Use the anomalous negative imaginary implementation as the isolated anchor."""
    require((tower.DATA, tower.REFERENCE, tower.SELECTOR_B, tower.SELECTOR_BT) == (0, 1, 2, 3), "logical wires")
    blocks = tower.basis_blocks()
    require(len(gram_phase.partners(blocks)) == 8, "phase cube")
    blocks.sort(key=lambda x: coordinates(x) != (-1j, 1, True))
    require(coordinates(blocks[0]) == (-1j, 1, True), "missing anchor")
    return [
        (b, arm)
        for b in blocks
        for arm in (("rot", "comp", "null") if gram_phase.witness(b)[0] == "Y" else ("rot", "comp"))
    ]


def member(task: tuple[tower.Block, str]) -> Member:
    block, arm = task
    qc = tower.moment_circuit(block, 2)
    if arm == "rot":
        qc = gram_phase.witness_circuit(block)
    elif arm == "null":
        require(gram_phase.witness(block)[0] == "Y", "duplicate Z control")
        qc = qc.remove_final_measurements(inplace=False)
        qc.sdg(tower.SELECTOR_B)
        qc.h(tower.SELECTOR_B)
        qc.measure_all()
    else:
        require(arm == "comp", "unknown arm")
    # Give every measurement the same four-bit register after basis rotation.
    qc = qc.remove_final_measurements(inplace=False)
    qc.add_register(QuantumCircuit(4, 4).cregs[0])
    qc.measure(range(4), range(4))
    qc.name = f"{block.name}_{arm}"
    law = tower.law(qc)
    expected = gram_phase.witness(block)[2] if arm == "rot" else 0
    require(abs(law @ WALSH[5] - expected) < 1e-12, "wrong ideal product")
    return Member(qc.name, qc, law)


def preparation(word: int) -> str:
    require(0 <= word < 16, "preparation")
    return {0: "gram_readout_0", 15: "gram_readout_1"}.get(word, f"gram_prepare_{word}")


def control(word: int) -> Member:
    qc = QuantumCircuit(4, 4, name=preparation(word))
    for bit in range(4):
        if word & (1 << bit):
            qc.x(bit)
    qc.measure(range(4), range(4))
    return Member(qc.name, qc, tower.law(qc))


def group() -> Group:
    science = parallel.ordered_map(member, design(), min_items=2)
    controls = parallel.ordered_map(control, list(range(16)), min_items=2)

    def summarize(dist: dict[str, np.ndarray]) -> dict[str, float]:
        diff = dist["gram_readout_1"] - dist["gram_readout_0"]
        result = {f"assignment_{k}": float(diff @ ((np.arange(16) >> k) & 1)) for k in range(4)}
        result.update({m.name: float(dist[m.name] @ WALSH[5]) for m in science})
        return result

    return Group(FAMILY, (*science, *controls), summarize)


def names() -> tuple[set[str], str]:
    tasks = design()
    isolated = tasks[0][0].name + "_rot_isolated"
    return {f"{b.name}_{arm}" for b, arm in tasks} | {isolated, *(preparation(i) for i in range(16))}, isolated


def decision(x: np.ndarray, y: np.ndarray, signed_x: int, signed_y: int) -> dict[str, int | bool]:
    """Compare the fixed parity rule with the best label per computational word."""
    require(x.shape == y.shape == (16,) and x.dtype.kind == y.dtype.kind == "i", "histograms")
    require(all(min(h) >= 0 and sum(map(int, h)) == SHOTS for h in (x, y)), "population")
    require(all(abs(z) <= SHOTS and z % 2 == 0 for z in (signed_x, signed_y)), "signed totals")
    oracle = int(np.maximum(x, y).sum())
    rotated = SHOTS + (signed_x + signed_y) // 2
    return dict(oracle=oracle, rotated=rotated, separates=8 * (rotated - oracle) > SHOTS)


def site(item: tuple[int, dict[str, np.ndarray]]) -> dict[str, Any]:
    index, samples = item
    hist = {k: np.bincount(v[index], minlength=16) for k, v in samples.items() if not k.endswith("_isolated")}
    diff = hist["gram_readout_1"] - hist["gram_readout_0"]
    assignment = [int(diff @ ((np.arange(16) >> k) & 1)) for k in range(4)]
    response = np.stack([hist[preparation(j)] for j in range(16)])
    parity_response = response @ WALSH[5]
    diagnostics = {}
    signed = {}
    nulls = {}
    common = {}
    blocks = tower.basis_blocks()
    for block in blocks:
        key = block.name
        selector, _, sign = gram_phase.witness(block)
        series = np.asarray(WALSH[5], dtype=np.int64)[samples[key + "_rot"][index]]
        diagnostics[key] = dict(
            data=int(hist[key + "_rot"] @ WALSH[1]),
            selector=int(hist[key + "_rot"] @ WALSH[4]),
            half_difference=int(series[: SHOTS // 2].sum() - series[SHOTS // 2 :].sum()) * sign,
            lag_product=int(series[:-1] @ series[1:]),
        )
        signed[key] = int(hist[key + "_rot"] @ WALSH[5]) * sign
        nulls[key] = int(hist[key + ("_null" if selector == "Y" else "_comp")] @ WALSH[5])
        common[key] = int(hist[key + "_comp"] @ (np.array(WALSH[5]) + WALSH[9])) // 2
    pairs = {}
    for plus, minus, _ in gram_phase.partners(blocks):
        require(plus.endswith("_p2") and minus.endswith("_p2"), "phase label")
        p, m = plus.removesuffix("_p2"), minus.removesuffix("_p2")
        pairs[p] = decision(hist[p + "_comp"], hist[m + "_comp"], signed[p], signed[m])
    lookup = {coordinates(b): common[b.name] for b in blocks}
    delta = [lookup[z, 1, True] - lookup[z, -1, True] for z in (1j, -1j)]
    return dict(
        assignment=assignment,
        response=response.tolist(),
        parity_response=parity_response.tolist(),
        mixed_parity_min=int(min(parity_response * WALSH[5])),
        signed=signed,
        diagnostics=diagnostics,
        nulls=nulls,
        common=common,
        pairs=pairs,
        delta=delta,
        phase_by_factor_numerator=delta[0] - delta[1],
        healthy=5 * min(assignment) >= 4 * SHOTS,
        supports=min(signed.values()) * 20 > SHOTS
        and max(map(abs, nulls.values())) * 10 <= SHOTS
        and all(r["separates"] for r in pairs.values()),
    )


def evaluate(samples: dict[str, np.ndarray]) -> dict[str, Any]:
    expected, isolated = names()
    require(expected == samples.keys(), "membership")
    for k, v in samples.items():
        require(
            v.shape == (1 if k == isolated else WIDTH, SHOTS)
            and v.dtype.kind in "ui"
            and int(v.min()) >= 0
            and int(v.max()) < 16,
            "register",
        )
    sites = parallel.ordered_map(site, [(j, samples) for j in range(WIDTH)], min_items=2)
    anchor = design()[0][0]
    alone = int(np.bincount(samples[isolated][0], minlength=16) @ WALSH[5]) * gram_phase.witness(anchor)[2]
    gap = sites[0]["signed"][anchor.name] - alone
    healthy = all(s["healthy"] for s in sites)
    supports = all(s["supports"] for s in sites)
    return interpret(
        dict(
            status="void" if not healthy else "support" if supports else "unresolved",
            sites=sites,
            shots=SHOTS,
            isolated_signed=alone,
            packed_minus_isolated=gap,
            context_resolved=healthy and abs(gap) * 10 > SHOTS,
            delta_totals=[sum(s["delta"][k] for s in sites) for k in (0, 1)],
        )
    )


def interpret(report: dict[str, Any]) -> dict[str, Any]:
    """Resolve the reverse simultaneous bounds and keep diagnostics separate from health."""
    n = report["shots"]
    for row in report["sites"]:
        row["contradiction"] = (
            min(row["signed"].values()) * 20 < -n
            or max(map(abs, row["nulls"].values())) * 5 > n
            or any(8 * (pair["oracle"] - pair["rotated"]) > n for pair in row["pairs"].values())
        )
    if report["status"] == "unresolved" and any(row["contradiction"] for row in report["sites"]):
        report["status"] = "refuted"
    plus, minus = report["delta_totals"]
    exposure = n * len(report["sites"])
    valid = report["status"] != "void"
    report["fixed_state_resolved"] = valid and 10 * minus > exposure
    report["interaction_resolved"] = valid and 5 * (minus - plus) > exposure
    report["reverse_interaction_resolved"] = valid and 5 * (plus - minus) > exposure
    report["reverse_fixed_state_resolved"] = valid and -10 * minus > exposure
    return report
