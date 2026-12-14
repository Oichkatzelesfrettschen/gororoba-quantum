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


def group() -> Group:
    science = parallel.ordered_map(member, design(), min_items=2)
    controls = []
    for value in range(2):
        qc = QuantumCircuit(4, 4, name=f"gram_readout_{value}")
        if value:
            qc.x(range(4))
        qc.measure(range(4), range(4))
        controls.append(Member(qc.name, qc, tower.law(qc)))

    def summarize(dist: dict[str, np.ndarray]) -> dict[str, float]:
        diff = dist["gram_readout_1"] - dist["gram_readout_0"]
        result = {f"assignment_{k}": float(diff @ ((np.arange(16) >> k) & 1)) for k in range(4)}
        result.update({m.name: float(dist[m.name] @ WALSH[5]) for m in science})
        return result

    return Group(FAMILY, (*science, *controls), summarize)


def names() -> tuple[set[str], str]:
    tasks = design()
    isolated = tasks[0][0].name + "_rot_isolated"
    return {f"{b.name}_{arm}" for b, arm in tasks} | {"gram_readout_0", "gram_readout_1", isolated}, isolated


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
    signed = {}
    nulls = {}
    common = {}
    blocks = tower.basis_blocks()
    for block in blocks:
        key = block.name
        selector, _, sign = gram_phase.witness(block)
        signed[key] = int(hist[key + "_rot"] @ WALSH[5]) * sign
        nulls[key] = int(hist[key + ("_null" if selector == "Y" else "_comp")] @ WALSH[5])
        common[key] = int(hist[key + "_comp"] @ (np.array(WALSH[5]) + WALSH[9])) // 2
    pairs = {}
    for plus, minus, _ in gram_phase.partners(blocks):
        p, m = plus[:-3], minus[:-3]
        pairs[p] = decision(hist[p + "_comp"], hist[m + "_comp"], signed[p], signed[m])
    lookup = {coordinates(b): common[b.name] for b in blocks}
    delta = [lookup[z, 1, True] - lookup[z, -1, True] for z in (1j, -1j)]
    return dict(
        assignment=assignment,
        signed=signed,
        nulls=nulls,
        common=common,
        pairs=pairs,
        delta=delta,
        interaction_numerator=delta[0] - delta[1],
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
    return dict(
        status="void" if not healthy else "support" if supports else "unresolved",
        sites=sites,
        shots=SHOTS,
        isolated_signed=alone,
        packed_minus_isolated=gap,
        context_resolved=healthy and abs(gap) * 10 > SHOTS,
        delta_totals=[sum(s["delta"][k] for s in sites) for k in (0, 1)],
    )
