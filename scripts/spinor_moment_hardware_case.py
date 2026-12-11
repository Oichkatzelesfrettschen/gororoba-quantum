"""A gate-model case for the equality spinors of the sharp spinor-moment inequality (openai/math family 381).

The sharpness spinors of scripts/spinor_moment_inequality.py live on six qubits: qubit b holds tensor axis b, so
qubits 0 to 3 hold the doublets U_0 to U_3 and qubits 4 and 5 hold D with a = q4 + 2 q5 (little-endian, as in Qiskit
outcome strings). The case writes the preparation circuits, the qubit-wise commuting measurement settings that read
8|mu_r|^2 = t_01 + t_02 + t_03 + d_0, the exact outcome probabilities of every setting, and the shots a split-half
estimator needs. It computes from a statevector and a density matrix, draws no random numbers and submits nothing.
docs/evidence/spinor-moment-hardware-case/PREDICTIONS.md states each check and its falsifier:

H1. Each circuit prepares sharp_spinor(r) of the parent script.
H2. |mu_r|^2 rebuilt from the setting probabilities equals the parent's moment_squared: 0 at r = 4, 1/24 at r = 3.
H3. Qubits 0 to 3 are maximally mixed on the code space of X^(x4) and Z^(x4) at r = 4, and of rank 3 inside it at r = 3.
H4. Global depolarizing noise of fidelity F scales the reading by F^2.
H5. Arms + - - +: the r = 4 spinor, an S phase mutant, a rank-two spinor and a relabeled D register.
H6 and H7 (addendum after the first run): on the Bell-steered family sum_a c_a f_a (x) f_a (x) e_a the moment is blind
to the phases of c_a, and a stabilizer fidelity witness of the r = 4 state separates the arms.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from functools import cache
from itertools import product
from pathlib import Path
from typing import Any

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))
import spinor_moment_inequality as parent  # noqa: E402

import parallel  # noqa: E402

RECORD = ROOT / "docs" / "evidence" / "spinor-moment-hardware-case" / "record.json"
QUBITS = 6
TOLERANCE = 1e-12
FIDELITIES = (0.9, 0.8)
DAMPING = (0.01, 0.05)
SEPARATION = 5.0
SHOT_FIDELITIES = (1.0, 0.9, 0.8, 0.5, 0.2, 0.1)
WORD_CHUNK = 64
# Replay tolerance: the record rounds floats to nine significant digits, and x86-64 and aarch64 differ near 1e-17.
REPLAY_TOLERANCE = 1e-8
PAULI = {"I": np.eye(2, dtype=complex), "X": parent.SIGMA[0], "Y": parent.SIGMA[1], "Z": parent.SIGMA[2]}
LETTER = ("X", "Y", "Z")
THETA3 = 2 * float(np.arccos(np.sqrt(2 / 3)))
_H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
_S = np.diag([1, 1j]).astype(complex)
# A rotation that maps each measured basis onto Z before a computational readout.
ROTATION = {"X": _H, "Y": _H @ _S.conj().T, "Z": np.eye(2, dtype=complex)}

Gate = tuple[str, tuple[int, ...], float]
STEER: list[Gate] = [("cx", (5, 1), 0.0), ("cx", (5, 3), 0.0), ("cz", (4, 0), 0.0), ("cz", (4, 2), 0.0)]
PAIRS: list[Gate] = [("h", (0,), 0.0), ("cx", (0, 1), 0.0), ("h", (2,), 0.0), ("cx", (2, 3), 0.0)]
CIRCUITS: dict[str, list[Gate]] = {
    "r4": [*PAIRS, ("h", (4,), 0.0), ("z", (4,), 0.0), ("h", (5,), 0.0), ("z", (5,), 0.0), *STEER],
    "r3": [
        *PAIRS,
        ("ry", (5,), THETA3),
        ("x", (5,), 0.0),
        ("ch", (5, 4), 0.0),
        ("x", (5,), 0.0),
        ("z", (4,), 0.0),
        ("z", (5,), 0.0),
        *STEER,
    ],
}
ARMS: dict[str, tuple[int, list[Gate]]] = {
    "plus_r4": (4, CIRCUITS["r4"]),
    "minus_s_phase": (4, [*PAIRS, ("h", (4,), 0.0), ("s", (4,), 0.0), ("h", (5,), 0.0), ("z", (5,), 0.0), *STEER]),
    "minus_rank_two": (4, [*PAIRS, ("h", (4,), 0.0), ("z", (4,), 0.0), *STEER]),
    "plus_relabeled": (4, [*CIRCUITS["r4"], ("x", (4,), 0.0)]),
}
ARM_PREDICTION = {"plus_r4": "0", "minus_s_phase": "> 1e-3", "minus_rank_two": "1/8", "plus_relabeled": "0"}
WITNESS_PREDICTION = {"plus_r4": 1.0, "minus_s_phase": 0.5, "minus_rank_two": 0.5, "plus_relabeled": 0.0}
# H5's S-phase arm was predicted above 1e-3 and reads 0: on the Bell-steered family the moment is blind to D phases
# (PREDICTIONS.md, addendum).
# The record keeps that refuted prediction, and a replay must reproduce exactly this failure.
EXPECTED_FAILURES = ["H5_minus_s_phase"]
PHASES = ((0.0, 0.3, 1.1, 2.0), (0.0, np.pi / 2, np.pi, 3 * np.pi / 2))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def single(name: str, angle: float) -> np.ndarray:
    if name == "h":
        return _H
    if name == "ry":
        c, s = np.cos(angle / 2), np.sin(angle / 2)
        return np.array([[c, -s], [s, c]], dtype=complex)
    return {"x": PAULI["X"], "z": PAULI["Z"], "s": _S}[name]


def run(gates: list[Gate]) -> np.ndarray:
    """The statevector after the gates, as an array with one axis per qubit."""
    state = np.zeros((2,) * QUBITS, dtype=complex)
    state[(0,) * QUBITS] = 1
    for name, qubits, angle in gates:
        if name in ("cx", "cz", "ch"):
            control, target = qubits
            matrix = {"cx": PAULI["X"], "cz": PAULI["Z"], "ch": _H}[name]
            index: list[Any] = [slice(None)] * QUBITS
            index[control] = 1
            block = state[tuple(index)]
            axis = target if target < control else target - 1
            state[tuple(index)] = parent.apply(matrix, axis, block)
        else:
            state = parent.apply(single(name, angle), qubits[0], state)
    return state


def spinor(state: np.ndarray, rank: int) -> np.ndarray:
    """The parent's psi[i0, i1, i2, i3, a] with a = q4 + 2 q5."""
    psi = np.zeros((2, 2, 2, 2, rank), dtype=complex)
    for a in range(4):
        part = state[..., a & 1, a >> 1]
        if a < rank:
            psi[..., a] = part
        else:
            require(float(np.max(np.abs(part))) < TOLERANCE, f"the D state {a} is populated at r = {rank}")
    return psi


def padded(matrix: np.ndarray) -> np.ndarray:
    out = np.zeros((4, 4), dtype=complex)
    out[: matrix.shape[0], : matrix.shape[1]] = matrix
    return out


def d_expansion(matrix: np.ndarray) -> dict[str, float]:
    """Real coefficients of a Hermitian 4 x 4 operator on a = q4 + 2 q5 over the Pauli pairs P(q4) Q(q5)."""
    terms = {}
    for p, q in product("IXYZ", repeat=2):
        value = np.trace(np.kron(PAULI[q], PAULI[p]) @ matrix) / 4
        require(abs(value.imag) < TOLERANCE, "a Hermitian operator has a complex Pauli coefficient")
        if abs(value.real) > TOLERANCE:
            terms[p + q] = float(value.real)
    rebuilt = sum(c * np.kron(PAULI[k[1]], PAULI[k[0]]) for k, c in terms.items())
    require(np.allclose(rebuilt, matrix, atol=TOLERANCE), "the Pauli expansion does not rebuild the operator")
    return terms


def string(letters: dict[int, str]) -> str:
    return "".join(letters.get(b, "I") for b in range(QUBITS))


def terms(rank: int) -> list[dict[str, float]]:
    """Each squared term of 8|mu_r|^2 as a linear combination of six-qubit Pauli strings."""
    out = []
    for j in (1, 2, 3):
        for h, k in product(LETTER, repeat=2):
            out.append({string({0: h, j: k}): 1.0})
    for h in LETTER:
        for generator in parent.generators(rank):
            out.append({string({0: h, 4: pq[0], 5: pq[1]}): c for pq, c in d_expansion(padded(generator)).items()})
    return out


def settings(strings: list[str]) -> tuple[list[str], dict[str, int]]:
    """Greedy qubit-wise commuting groups; each string is read from the first setting that holds it."""
    groups: list[list[str]] = []
    home: dict[str, int] = {}
    for item in sorted(strings):
        for index, group in enumerate(groups):
            if all(g == "I" or c == "I" or g == c for basis in group for g, c in zip(basis, item, strict=True)):
                group.append(item)
                home[item] = index
                break
        else:
            groups.append([item])
            home[item] = len(groups) - 1
    bases = ["".join(next((s[b] for s in group if s[b] != "I"), "Z") for b in range(QUBITS)) for group in groups]
    return bases, home


def rotate(rho: np.ndarray, basis: str) -> np.ndarray:
    unitary = np.ones((1, 1), dtype=complex)
    for b in reversed(range(QUBITS)):
        unitary = np.kron(unitary, ROTATION[basis[b]])
    return unitary @ rho @ unitary.conj().T


def probabilities(rho: np.ndarray, basis: str) -> np.ndarray:
    """Outcome probabilities indexed by sum bit_b 2^b."""
    flat = np.real(np.diag(rotate(rho, basis)))
    # The density matrix is built with qubit 5 as the most significant tensor factor, so index = sum bit_b 2^b.
    return flat


def density(state: np.ndarray) -> np.ndarray:
    vector = np.transpose(state, tuple(reversed(range(QUBITS)))).reshape(-1)
    return np.outer(vector, vector.conj())


def parity(outcomes: np.ndarray, support: list[int]) -> np.ndarray:
    bits = np.zeros_like(outcomes)
    for b in support:
        bits ^= (outcomes >> b) & 1
    return 1 - 2 * bits


def read(rho: np.ndarray, rank: int) -> dict[str, Any]:
    """The setting probabilities, the rebuilt 8|mu_r|^2 and the split-half variance per shot."""
    combos = terms(rank)
    strings = sorted({s for combo in combos for s in combo})
    bases, home = settings(strings)
    probs = [probabilities(rho, basis) for basis in bases]
    outcomes = np.arange(2**QUBITS)
    sign = {s: parity(outcomes, [b for b in range(QUBITS) if s[b] != "I"]) for s in strings}
    mean = {s: float(probs[home[s]] @ sign[s]) for s in strings}
    values = np.array([sum(c * mean[s] for s, c in combo.items()) for combo in combos])
    # Single-shot covariance of the Pauli estimates: within one setting the product of two parities is a parity.
    index = {s: i for i, s in enumerate(strings)}
    cov = np.zeros((len(strings), len(strings)))
    for s in strings:
        for t in strings:
            if home[s] == home[t]:
                cov[index[s], index[t]] = float(probs[home[s]] @ (sign[s] * sign[t])) - mean[s] * mean[t]
    weights = np.zeros((len(combos), len(strings)))
    for k, combo in enumerate(combos):
        for s, c in combo.items():
            weights[k, index[s]] = c
    term_cov = weights @ cov @ weights.T
    return {
        "bases": bases,
        "probabilities": probs,
        "value": float(values @ values),
        "mean": values,
        "term_cov": term_cov,
    }


def split_half_sd(reading: dict[str, Any], shots: int) -> float:
    """Standard deviation of sum_k A_k B_k, with A and B the term estimates of two halves of shots per setting."""
    sigma = reading["term_cov"] / (shots / 2)
    mu = reading["mean"]
    return float(np.sqrt(2 * mu @ sigma @ mu + np.trace(sigma @ sigma)))


def shots_needed(target: dict[str, Any], null: dict[str, Any]) -> int:
    shots = 2
    while reading_gap(target, null, shots) < SEPARATION:
        shots *= 2
    low, high = shots // 2, shots
    while high - low > 2:
        middle = (low + high) // 4 * 2
        low, high = (middle, high) if reading_gap(target, null, middle) < SEPARATION else (low, middle)
    return high


def reading_gap(target: dict[str, Any], null: dict[str, Any], shots: int) -> float:
    spread = np.hypot(split_half_sd(target, shots), split_half_sd(null, shots))
    return (target["value"] - null["value"]) / spread


def shots_item(fidelity: float) -> dict[str, Any]:
    target = read(depolarized(density(run(CIRCUITS["r3"])), fidelity), 3)
    null = read(depolarized(density(run(CIRCUITS["r4"])), fidelity), 4)
    return {"fidelity": fidelity, "per_setting": shots_needed(target, null)}


def depolarized(rho: np.ndarray, fidelity: float) -> np.ndarray:
    return fidelity * rho + (1 - fidelity) * np.eye(2**QUBITS) / 2**QUBITS


def damped(rho: np.ndarray, gamma: float) -> np.ndarray:
    kraus = (np.array([[1, 0], [0, np.sqrt(1 - gamma)]], dtype=complex), np.array([[0, np.sqrt(gamma)], [0, 0]]))
    for b in range(QUBITS):
        out = np.zeros_like(rho)
        for k in kraus:
            full = np.ones((1, 1), dtype=complex)
            for c in reversed(range(QUBITS)):
                full = np.kron(full, k if c == b else np.eye(2))
            out += full @ rho @ full.conj().T
        rho = out
    return rho


def code_space_check(state: np.ndarray, rank: int) -> dict[str, Any]:
    matrix = state.reshape(16, 4)
    reduced = matrix @ matrix.conj().T
    x4 = np.kron(np.kron(np.kron(PAULI["X"], PAULI["X"]), PAULI["X"]), PAULI["X"])
    z4 = np.kron(np.kron(np.kron(PAULI["Z"], PAULI["Z"]), PAULI["Z"]), PAULI["Z"])
    code = (np.eye(16) + x4) @ (np.eye(16) + z4) / 4
    inside = float(np.max(np.abs(code @ reduced @ code - reduced)))
    eigen = np.linalg.eigvalsh(reduced)
    return {
        "rank": int(np.sum(eigen > 1e-9)),
        "outside_code_space": inside,
        "deviation_from_P_over_4": float(np.max(np.abs(reduced - code / 4))) if rank == 4 else None,
        "code_dimension": round(float(np.trace(code).real)),
    }


def pauli_matrix(letters: str) -> np.ndarray:
    full = np.ones((1, 1), dtype=complex)
    for b in reversed(range(QUBITS)):
        full = np.kron(full, PAULI[letters[b]])
    return full


def stabilizer_chunk(words: list[str]) -> list[tuple[str, int]]:
    """The words of the chunk with expectation +-1 on the r = 4 state, with their signs."""
    rho = density(run(CIRCUITS["r4"]))
    out = []
    for word in words:
        value = float(np.real(np.trace(pauli_matrix(word) @ rho)))
        if abs(abs(value) - 1) < TOLERANCE:
            out.append((word, 1 if value > 0 else -1))
    return out


@cache
def reference_group() -> tuple[tuple[str, int], ...]:
    """The 64 signed stabilizer strings of the r = 4 state, scanned once over all 4^6 Pauli words."""
    words = ["".join(letters) for letters in product("IXYZ", repeat=QUBITS)]
    chunks = [words[i : i + WORD_CHUNK] for i in range(0, len(words), WORD_CHUNK)]
    found = parallel.ordered_map(stabilizer_chunk, chunks)
    return tuple(pair for chunk in found for pair in chunk)


def witness(rho: np.ndarray, group: tuple[tuple[str, int], ...]) -> tuple[float, int]:
    """(1/|S|) sum_g sign_g <g> read from qubit-wise commuting settings, and the number of settings."""
    strings = [word for word, _ in group if word != "I" * QUBITS]
    bases, home = settings(strings)
    probs = [probabilities(rho, basis) for basis in bases]
    outcomes = np.arange(2**QUBITS)
    total = 0.0
    for word, sign in group:
        if word == "I" * QUBITS:
            total += sign
            continue
        support = [b for b in range(QUBITS) if word[b] != "I"]
        total += sign * float(probs[home[word]] @ parity(outcomes, support))
    return total / len(group), len(bases)


def phased(phases: tuple[float, ...]) -> np.ndarray:
    state = run(CIRCUITS["r4"]).copy()
    for a, phi in enumerate(phases):
        state[..., a & 1, a >> 1] *= np.exp(1j * phi)
    return state


def phase_item(phases: tuple[float, ...]) -> dict[str, Any]:
    return {"phases": list(phases), "moment_squared": read(density(phased(phases)), 4)["value"] / 8}


def arm_item(name: str) -> dict[str, Any]:
    rank, gates = ARMS[name]
    state = run(gates)
    fidelity, count = witness(density(state), reference_group())
    return {
        "arm": name,
        "prediction": ARM_PREDICTION[name],
        "moment_squared": read(density(state), rank)["value"] / 8,
        "witness": fidelity,
        "witness_prediction": WITNESS_PREDICTION[name],
        "witness_settings": count,
    }


def noise_item(item: tuple[str, int, float]) -> dict[str, Any]:
    kind, rank, level = item
    rho = density(run(CIRCUITS[f"r{rank}"]))
    noisy = depolarized(rho, level) if kind == "depolarizing" else damped(rho, level)
    row = {"noise": kind, "rank": rank, "level": level, "moment_squared": read(noisy, rank)["value"] / 8}
    if kind == "depolarizing" and rank == 4:
        row["witness"] = witness(noisy, reference_group())[0]
    return row


def circuit_row(name: str) -> dict[str, Any]:
    rank = int(name[1:])
    state = run(CIRCUITS[name])
    psi = spinor(state, rank)
    target = parent.sharp_spinor(rank)
    reading = read(density(state), rank)
    outcomes = []
    for basis, probs in zip(reading["bases"], reading["probabilities"], strict=True):
        support = {format(i, "06b")[::-1]: float(p) for i, p in enumerate(probs) if p > TOLERANCE}
        outcomes.append({"basis": basis, "probabilities": support})
    return {
        "circuit": name,
        "rank": rank,
        "gates": [[g, list(q), a] for g, q, a in CIRCUITS[name]],
        "two_qubit_gates": sum(g in ("cx", "cz", "ch") for g, _, _ in CIRCUITS[name]),
        "overlap_modulus": float(abs(np.vdot(target, psi))),
        "moment_squared": reading["value"] / 8,
        "parent_moment_squared": parent.moment_squared(target, rank),
        "settings": outcomes,
        "code_space": code_space_check(state, rank),
    }


def build() -> dict[str, Any]:
    circuits = parallel.ordered_map(circuit_row, sorted(CIRCUITS))
    arms = parallel.ordered_map(arm_item, list(ARMS))
    items = [("depolarizing", r, f) for r in (3, 4) for f in FIDELITIES] + [
        ("amplitude_damping", 4, g) for g in DAMPING
    ]
    noise = parallel.ordered_map(noise_item, items)
    phase_rows = parallel.ordered_map(phase_item, list(PHASES))
    by_fidelity = parallel.ordered_map(shots_item, list(SHOT_FIDELITIES))
    target = read(density(run(CIRCUITS["r3"])), 3)
    null = read(density(run(CIRCUITS["r4"])), 4)
    shots = shots_needed(target, null)
    record: dict[str, Any] = {
        "parent": "scripts/spinor_moment_inequality.py",
        "encoding": "qubit b holds tensor axis b; D index a = q4 + 2 q5; outcome strings list qubit 0 first",
        "circuits": circuits,
        "arms": arms,
        "phase_sweep": phase_rows,
        "stabilizer_size": len(reference_group()),
        "noise": noise,
        "shots": {
            "estimator": "split-half product of the term estimates, exact multinomial covariance per setting",
            "separation_sd": SEPARATION,
            "per_setting": shots,
            "settings_r3": len(target["bases"]),
            "settings_r4": len(null["bases"]),
            "total": shots * (len(target["bases"]) + len(null["bases"])),
            "per_setting_under_depolarizing": by_fidelity,
        },
    }
    record["verdicts"] = verdicts(record)
    return record


def verdicts(record: dict[str, Any]) -> dict[str, bool]:
    rows = {row["circuit"]: row for row in record["circuits"]}
    arms = {row["arm"]: row["moment_squared"] for row in record["arms"]}
    depolarizing = [row for row in record["noise"] if row["noise"] == "depolarizing"]
    ideal = {3: rows["r3"]["moment_squared"], 4: rows["r4"]["moment_squared"]}
    code3, code4 = rows["r3"]["code_space"], rows["r4"]["code_space"]
    return {
        "H1_prepares_sharp_spinor": all(abs(row["overlap_modulus"] - 1) <= TOLERANCE for row in rows.values()),
        "H2_matches_parent": all(
            abs(row["moment_squared"] - row["parent_moment_squared"]) <= TOLERANCE for row in rows.values()
        ),
        "H2_zero_at_r4": abs(ideal[4]) <= 1e-20,
        "H2_one_24th_at_r3": abs(ideal[3] - 1 / 24) <= TOLERANCE,
        "H3_code_space_r4": code4["code_dimension"] == 4
        and code4["outside_code_space"] <= TOLERANCE
        and code4["deviation_from_P_over_4"] <= TOLERANCE,
        "H3_rank_three_r3": code3["rank"] == 3 and code3["outside_code_space"] <= TOLERANCE,
        "H4_depolarizing_square_law": all(
            abs(row["moment_squared"] - row["level"] ** 2 * ideal[row["rank"]]) <= TOLERANCE for row in depolarizing
        ),
        "H5_plus_r4": abs(arms["plus_r4"]) <= 1e-20,
        "H5_minus_s_phase": arms["minus_s_phase"] > 1e-3,
        "H5_minus_rank_two": abs(arms["minus_rank_two"] - 1 / 8) <= TOLERANCE,
        "H5_plus_relabeled": abs(arms["plus_relabeled"]) <= 1e-20,
        "H6_phase_blind": all(abs(row["moment_squared"]) <= 1e-20 for row in record["phase_sweep"]),
        "H7_witness_arms": record["stabilizer_size"] == 64
        and all(abs(row["witness"] - row["witness_prediction"]) <= TOLERANCE for row in record["arms"]),
        "H7_witness_depolarizing": all(
            abs(row["witness"] - (row["level"] + (1 - row["level"]) / 64)) <= TOLERANCE
            for row in depolarizing
            if row["rank"] == 4
        ),
    }


def self_test() -> None:
    bell = run([("h", (0,), 0.0), ("cx", (0, 1), 0.0)])
    require(abs(bell[(0,) * QUBITS] - 1 / np.sqrt(2)) < TOLERANCE, "H CX does not make Phi+ (amplitude 00)")
    require(abs(bell[(1, 1, 0, 0, 0, 0)] - 1 / np.sqrt(2)) < TOLERANCE, "H CX does not make Phi+ (amplitude 11)")
    flipped = run([("x", (3,), 0.0), ("cx", (3, 5), 0.0)])
    require(abs(flipped[(0, 0, 0, 1, 0, 1)] - 1) < TOLERANCE, "CX does not flip its target on control 1")
    rho = density(flipped)
    probs = probabilities(rho, "ZZZZZZ")
    require(abs(probs[(1 << 3) | (1 << 5)] - 1) < TOLERANCE, "outcome index is not sum bit_b 2^b")
    plus = density(run([("h", (2,), 0.0)]))
    require(abs(probabilities(plus, "IIXIII".replace("I", "Z"))[0] - 1) < TOLERANCE, "the X rotation misreads |+>")
    phase = density(run([("h", (1,), 0.0), ("s", (1,), 0.0)]))
    require(abs(probabilities(phase, "ZYZZZZ")[0] - 1) < TOLERANCE, "the Y rotation misreads |+i>")
    for rank in (3, 4):
        for generator in parent.generators(rank):
            d_expansion(padded(generator))
    psi = np.zeros((2, 2, 2, 2, 2), dtype=complex)
    psi[0, 0, 0, 0] = [1, 1j]
    psi[1, 1, 1, 1] = [1, -1j]
    state = np.zeros((2,) * QUBITS, dtype=complex)
    state[..., 0, 0] = psi[..., 0]
    state[..., 1, 0] = psi[..., 1]
    require(abs(read(density(state), 2)["value"] - 112) < 1e-9, "8|mu_2|^2 != 112 at the parent's fixture spinor")


def compare(new: Any, old: Any, path: str = "") -> None:
    """Every float within REPLAY_TOLERANCE of max(1, abs(old)); every other value exactly."""
    if isinstance(new, dict):
        require(isinstance(old, dict) and new.keys() == old.keys(), f"keys differ at {path}")
        for key in new:
            compare(new[key], old[key], f"{path}.{key}")
    elif isinstance(new, list):
        require(isinstance(old, list) and len(new) == len(old), f"length differs at {path}")
        for i, (x, y) in enumerate(zip(new, old, strict=True)):
            compare(x, y, f"{path}[{i}]")
    elif isinstance(new, float) and isinstance(old, (int, float)) and not isinstance(old, bool):
        require(abs(new - old) <= REPLAY_TOLERANCE * max(1.0, abs(old)), f"value differs at {path}: {new} vs {old}")
    else:
        require(new == old and type(new) is type(old), f"value differs at {path}: {new!r} vs {old!r}")


def clean(value: Any) -> Any:
    """Floats below the tolerance are rounding noise of exact zeros and differ across platforms; they read 0."""
    if isinstance(value, float):
        return 0.0 if abs(value) < TOLERANCE else value
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, list):
        return [clean(v) for v in value]
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, nargs="?", const=RECORD, help="recompute and compare")
    mode.add_argument("--self-test", action="store_true", help="gate, readout and normalization fixtures")
    args = parser.parse_args(argv)
    self_test()
    if args.self_test:
        print("self-test passed")
        return 0
    built = build()
    failed = [name for name, held in built["verdicts"].items() if not held]
    require(failed == EXPECTED_FAILURES, f"failed verdicts {failed}, expected {EXPECTED_FAILURES}")
    text = parent.dump(clean(built))
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}; failed verdicts {failed}, as recorded")
        return 0
    compare(json.loads(text), json.loads(args.check.read_text(encoding="utf-8")))
    print(f"{args.check} replays")
    return 0


if __name__ == "__main__":
    sys.exit(main())
