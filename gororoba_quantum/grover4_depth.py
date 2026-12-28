"""Four-qubit Grover search at zero to three iterations, read for the depth law of its retention.

The marked probability after k iterations is P_k = sin^2((2k + 1) theta) with sin(theta) = 1/4, so 0.0625, 0.4727,
0.9084 and 0.9613 at k = 0 to 3. The retention lambda_k = (p_k - 1/16) / (P_k - 1/16) is one at every depth without
noise. A noise process that removes the same fraction of the search plane in every iteration gives
lambda_k = A r^k, and f = lambda_3 - lambda_2^2 / lambda_1 is then zero; a coherent error or a depth-dependent loss
moves f. The two marks complement each other bit by bit, so the asymmetric part of a wire's readout error enters
them with opposite signs, and a mark-dependent f separates the oracle from that part of the readout.

The oracle carries its marked string, so the circuits search nothing unknown: they measure how a chip executes the
iteration (Smolin, Smith and Vargo, arXiv:1301.7007, on compiled demonstrations).
"""

import hashlib
from math import asin, sin, sqrt
from typing import Any

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

import qrng_seeds
from experiments import Group, Member
from gram_decoder import require

FAMILY = "grover4_depth"
N = 4
MARKS = ("1011", "0100")
DEPTHS = (0, 1, 2, 3)
READOUT = ("0000", "1111")
DRAW = "docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json"
DRAW_SHA256 = "99615f1b641b791629b22fec6fabc317f362cc3d1b91f337d9a2174af82a3314"
# Index 0 seeds the transpiler and index 1 the simulator (live_run flags); the member order takes values from index 2
# and stops before ORDER_END, the Garnet case's transpiler seed (scripts/iqm_grover4_depth_case.py SEED_REF).
ORDER_START = 2
ORDER_END = 40
THETA = asin(1 / 4)
UNIFORM = 1 / 2**N
# Exposure: 20 circuits x 26,624 shots = 532,480 executions at the default 250 us repetition delay. The 23 settled
# jobs at that delay in results/live/qpu-job-inventory.json fit 2.10 s + 269.5 us per execution (largest residual
# 0.51 s), so 145.6 s. Disjoint placements fuse into each PUB, so the replica count leaves the charge unchanged.
SHOTS = 26624
REPLICAS = 5
PREDICTED_SECONDS = 145.6
REP_DELAY_SECONDS = 0.00025


def ideal_marked(k: int) -> float:
    return sin((2 * k + 1) * THETA) ** 2


def bit(mark: str, q: int) -> bool:
    return mark[q] == "1"


def outcome(bits: str) -> int:
    """Outcome index sum(bit_q << q), bit q being character q of the string."""
    return sum(1 << q for q in range(N) if bits[q] == "1")


def _mcz(circuit: QuantumCircuit) -> None:
    circuit.h(N - 1)
    circuit.mcx(list(range(N - 1)), N - 1)
    circuit.h(N - 1)


def logical(mark: str, k: int) -> QuantumCircuit:
    """Uniform superposition, then k iterations of phase oracle on mark and inversion about the mean."""
    circuit = QuantumCircuit(N, N, name=f"m{mark}_k{k}")
    circuit.h(range(N))
    zeros = [q for q in range(N) if not bit(mark, q)]
    for _ in range(k):
        circuit.barrier()
        if zeros:
            circuit.x(zeros)
        _mcz(circuit)
        if zeros:
            circuit.x(zeros)
        circuit.h(range(N))
        circuit.x(range(N))
        _mcz(circuit)
        circuit.x(range(N))
        circuit.h(range(N))
    circuit.barrier()
    circuit.measure(range(N), range(N))
    return circuit


def readout(bits: str) -> QuantumCircuit:
    circuit = QuantumCircuit(N, N, name=f"ro{bits}")
    ones = [q for q in range(N) if bits[q] == "1"]
    if ones:
        circuit.x(ones)
    circuit.barrier()
    circuit.measure(range(N), range(N))
    return circuit


def law(circuit: QuantumCircuit) -> np.ndarray:
    """Exact outcome probabilities by index sum(bit_q << q)."""
    body = circuit.remove_final_measurements(inplace=False)
    return np.asarray(Statevector(body).probabilities(), dtype=float)


def cells() -> list[tuple[str, str, int]]:
    """(kind, string, k) of every member: the eight search circuits, then the readout pair."""
    return [("search", m, k) for m in MARKS for k in DEPTHS] + [("readout", b, 0) for b in READOUT]


def name(cell: tuple[str, str, int], copy: str) -> str:
    kind, string, k = cell
    return f"{'m' if kind == 'search' else 'ro'}{string}_k{k}_{copy}" if kind == "search" else f"ro{string}_{copy}"


def order() -> list[tuple[str, str, int]]:
    """The cells shuffled by descending Fisher-Yates on the draw, then mirrored, so a linear drift over the job
    adds the same total to both copies of every cell.

    The first member fixes the layout every other member compiles onto (live_run.select_candidates), so the first
    three-iteration cell of the shuffle trades places with position zero: a member without two-qubit gates there
    lets the compiler place the register on qubits that share no couplers."""
    require(hashlib.sha256((qrng_seeds.ROOT / DRAW).read_bytes()).hexdigest() == DRAW_SHA256, "draw digest")
    record = qrng_seeds.read_record(DRAW)
    require(record["type"] == "uint16", "draw type")
    values = iter(record["values"][ORDER_START:ORDER_END])
    shuffled = cells()
    for n in range(len(shuffled), 1, -1):
        while True:
            x = next(values, -1)
            require(type(x) is int and 0 <= x < 65536, "order entropy")
            if x < 65536 - 65536 % n:
                break
        j = x % n
        shuffled[n - 1], shuffled[j] = shuffled[j], shuffled[n - 1]
    first = next(i for i, (kind, _, k) in enumerate(shuffled) if kind == "search" and k == max(DEPTHS))
    shuffled[0], shuffled[first] = shuffled[first], shuffled[0]
    return shuffled + shuffled[::-1]


def exposure_holds(args: Any) -> bool:
    """Whether live_run's parsed flags are the exposure the written case prices and compiles: one backend, the shots,
    delay, ceilings and reserve of the price, no suppression, and the draw's one transpiler seed, which fixes the CZ
    count the predictions use."""
    seed = qrng_seeds.read_record(DRAW)["values"][0]
    fixed = {
        "backends": ["ibm_kingston"],
        "max_replicas": REPLICAS,
        "shots": SHOTS,
        "seeds": 1,
        "seed_transpiler": seed,
        "rep_delay": REP_DELAY_SECONDS,
        "max_execution_seconds": 160,
        "max_total_execution_seconds": 160,
        "reserve_seconds": 60,
        "exclude_qubits": {"ibm_kingston": frozenset({0, 1, 2, 3, 4, 16})},
    }
    return not (args.dd or args.twirl or args.isolated_reference) and all(
        getattr(args, name) == value for name, value in fixed.items()
    )


def members() -> list[Member]:
    out = []
    seen: set[str] = set()
    for cell in order():
        copy = "b" if name(cell, "a") in seen else "a"
        label = name(cell, copy)
        seen.add(label)
        kind, string, k = cell
        circuit = logical(string, k) if kind == "search" else readout(string)
        circuit.name = label
        out.append(Member(label, circuit, law(circuit)))
    return out


def group() -> Group:
    def summary(dist: dict[str, np.ndarray]) -> dict[str, float]:
        result = {}
        for key, values in dist.items():
            stem = key.rsplit("_", 1)[0]
            string = stem[1:5] if stem.startswith("m") else stem[2:6]
            result[key] = float(values[outcome(string)])
        return result

    return Group(FAMILY, tuple(members()), summary)


def retention(p: float, k: int) -> float:
    return (p - UNIFORM) / (ideal_marked(k) - UNIFORM)


def depth_statistic(p: dict[int, float], n: dict[int, int]) -> dict[str, float]:
    """f = lambda_3 - lambda_2^2 / lambda_1 from marked frequencies at k = 1, 2, 3, with its delta-method standard
    error under independent binomial shots."""
    lam = {k: retention(p[k], k) for k in (1, 2, 3)}
    var = {k: p[k] * (1 - p[k]) / n[k] / (ideal_marked(k) - UNIFORM) ** 2 for k in (1, 2, 3)}
    require(lam[1] > 0, "first-iteration retention must be positive")
    f = lam[3] - lam[2] ** 2 / lam[1]
    grad = {3: 1.0, 2: -2 * lam[2] / lam[1], 1: lam[2] ** 2 / lam[1] ** 2}
    se = sqrt(sum(grad[k] ** 2 * var[k] for k in (1, 2, 3)))
    return {"lambda_1": lam[1], "lambda_2": lam[2], "lambda_3": lam[3], "f": f, "se": se}


def counting_estimate(p: dict[int, float], n: dict[int, int], grid: int = 200001) -> dict[str, float]:
    """Maximum-likelihood amplitude estimation without phase estimation (Suzuki et al., arXiv:1904.10246): the angle
    theta maximizing the binomial likelihood of the marked frequencies at every depth under the noiseless law
    sin^2((2k + 1) theta). The device reads theta = asin(1/4); the difference is the noise bias of the estimator."""
    theta = np.linspace(1e-6, np.pi / 2 - 1e-6, grid)
    loglik = np.zeros_like(theta)
    for k in p:
        q = np.clip(np.sin((2 * k + 1) * theta) ** 2, 1e-15, 1 - 1e-15)
        loglik += n[k] * (p[k] * np.log(q) + (1 - p[k]) * np.log(1 - q))
    best = float(theta[int(np.argmax(loglik))])
    return {"theta": best, "theta_true": THETA, "bias": best - THETA}


def self_test() -> None:
    for m in MARKS:
        for k in DEPTHS:
            dist = law(logical(m, k))
            require(abs(dist[outcome(m)] - ideal_marked(k)) < 1e-12, f"ideal {m} {k}")
            require(abs(dist.sum() - 1) < 1e-12, "normalized")
    for b in READOUT:
        require(law(readout(b))[outcome(b)] > 1 - 1e-12, "readout")
    geometric = {k: UNIFORM + 0.9 * 0.93**k * (ideal_marked(k) - UNIFORM) for k in (1, 2, 3)}
    require(abs(depth_statistic(geometric, {1: 10**6, 2: 10**6, 3: 10**6})["f"]) < 1e-12, "geometric f")
    kinked = dict(geometric)
    kinked[3] -= 0.05
    require(depth_statistic(kinked, {1: 10**6, 2: 10**6, 3: 10**6})["f"] < -0.04, "kinked f")
    exact = {k: ideal_marked(k) for k in DEPTHS}
    require(abs(counting_estimate(exact, dict.fromkeys(DEPTHS, 10**5))["bias"]) < 1e-4, "noiseless counting")
    labels = [x.name for x in members()]
    require(len(labels) == 20 and len(set(labels)) == 20, "twenty distinct members")
    require(labels[0].endswith(f"_k{max(DEPTHS)}_a"), "the layout-fixing member is a deepest search circuit")
