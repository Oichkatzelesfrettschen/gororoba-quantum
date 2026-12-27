"""Response of the A_5 complex-kernel readings to a pulse error under the PRX rule of IQM's compiler (exploratory).

Garnet's default PRX implementation is drag_crf_sx. iqm-pulse 14.0.3, 15.0.0 and 16.1.1 (gates/prx.py,
PRX_CustomWaveformsSX and _normalize_params) fold a negative angle to its absolute value with the phase moved by pi,
play one SX pulse for a quarter turn and two SX pulses of one phase for a half turn, and use
Rz(phi - pi/2) SX Rz(pi - theta) SX Rz(-phi - pi/2) for any other angle. The rule "approved" is the decomposition behind
the numbers of the approved case text; it agrees with the compiler only without an error.

The model is a 16-dimensional density matrix with the calibrated depolarizing, idle and readout errors. "shifts" applies
one relative SX error to all four qubits of the second star. "held_out" fits an SX error per qubit, three phases per
coupler, a CZ loss factor and a T2 factor to the retained outcome counts of a first-star run without s124, and predicts
s124.

Usage: "$PYTHON" scripts/iqm_a5_pulse_model.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_complex_kernel_case as builder  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_signed_probe import DURATIONS  # noqa: E402

import iqm_records  # noqa: E402
from parallel import ordered_map  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Key = tuple[str, str, str]
CASES = ROOT / "results/iqm/cases"
STAR = "a5-complex-kernel-garnet-star"
RUNS = {
    "first": ("a5-complex-kernel-garnet", "2026-11-28T034418Z-garnet-a5-complex-kernel-garnet-kernel"),
    "second": (
        "a5-complex-kernel-garnet-replicate",
        "2026-11-30T212019Z-garnet-a5-complex-kernel-garnet-replicate-kernel",
    ),
}
CENTER, LEAVES = 2, (0, 1, 3)
PARAMETERS = 15  # SX error per qubit, then conditional, leaf and center phase per coupler, log CZ loss, log T2 factor
PRIOR = np.array([0.03] * 4 + [0.3] * 9 + [1.5] * 2)
STEP = np.array([0.001] * 4 + [0.0025] * 9 + [0.0125] * 2)
SIZES = (-0.02, -0.01, 0.0, 0.01, 0.02)
BIT = np.array([[(i >> q) & 1 for i in range(16)] for q in range(4)])
PAULIS = [np.array(m, dtype=complex) for m in ([[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]])]


def rx(angle: float) -> Array:
    c, s = math.cos(angle / 2), math.sin(angle / 2)
    return np.array([[c, -1j * s], [-1j * s, c]])


def rz(angle: float) -> Array:
    return np.diag([np.exp(-0.5j * angle), np.exp(0.5j * angle)])


def compiler_prx(angle: float, phase: float, error: float) -> Array:
    """PRX(angle, phase) as iqm-pulse plays it, every SX pulse turning by (1 + error) pi/2."""
    angle = (angle - math.pi) % (-2 * math.pi) + math.pi
    if angle < 0:
        angle, phase = -angle, phase + math.pi
    sx = rx(math.pi / 2 * (1 + error))
    if np.isclose(angle, 0, atol=1e-8):
        return np.eye(2, dtype=complex)
    if np.isclose(angle, math.pi / 2, atol=1e-8):
        return np.asarray(rz(phase) @ sx @ rz(-phase))
    if np.isclose(angle, math.pi, atol=1e-8):
        return np.asarray(rz(phase) @ sx @ sx @ rz(-phase))
    return np.asarray(rz(phase - math.pi / 2) @ sx @ rz(math.pi - angle) @ sx @ rz(-phase - math.pi / 2))


def approved_prx(angle: float, phase: float, error: float) -> Array:
    sx = rx(math.pi / 2 * (1 + error))
    core = sx
    if abs(angle - math.pi / 2) >= 1e-6:
        core = rz(math.pi / 2) @ sx @ rz(angle + math.pi) @ sx @ rz(math.pi / 2)
    return np.asarray(rz(phase) @ core @ rz(-phase))


RULES: dict[str, Callable[[float, float, float], Array]] = {"compiler": compiler_prx, "approved": approved_prx}


def on_qubit(rho: Array, gate: Array, qubit: int) -> Array:
    low, high = 2**qubit, 2 ** (3 - qubit)
    rho = np.einsum("ij,ajb->aib", gate, rho.reshape(high, 2, low * 16)).reshape(16 * high, 2, low)
    return np.asarray(np.einsum("ij,ajb->aib", gate.conj(), rho).reshape(16, 16))


def depolarized(rho: Array, qubit: int) -> Array:
    return np.asarray(0.25 * (rho + sum(on_qubit(rho, p, qubit) for p in PAULIS)))


class Device:
    """One patch with its calibration and the circuits of one case, a circuit per operand, kind and orientation."""

    def __init__(self, case: str) -> None:
        directory = CASES / case
        self.patch = tuple(json.loads((directory / "prediction.json").read_text())["patch"])
        cal = iqm_sim.Calibration.from_directory(directory / "calibration")
        center = self.patch[CENTER]
        self.prx = [cal.prx_p(q) for q in self.patch]
        self.cz = {leaf: 4 * (1 - cal.cz[frozenset((center, self.patch[leaf]))]) / 3 for leaf in LEAVES}
        self.t1 = [cal.values[f"characterization.model.{q}.t1_time"] for q in self.patch]
        self.t2 = [cal.values[f"characterization.model.{q}.t2_time"] for q in self.patch]
        self.readout = [cal.readout(q, True) for q in self.patch]
        self.quarter, self.cz_time = DURATIONS["r"], DURATIONS["cz"]
        self.start = 0  # basis state before the first gate, bit q for qubit q of the patch
        self.dephasing: dict[int, tuple[float, float, float]] = {}  # per CZ: kept coherence of leaf, center and parity
        self.switching = 0.0  # depolarizing share that a CZ adds when the CZ before it played another coupler
        self.count_pulses = False  # True times a PRX by its SX pulses; the retained record times each PRX as one
        self.circuits: dict[Key, list[dict[str, Any]]] = {}
        for operand in builder.OPERANDS:
            for kind in operand.kinds:
                for sign in ("plus", "minus") if kind != "sent" else ():
                    path = directory / "circuits" / f"{builder.circuit_name(operand.name, kind, sign, 0)}.json"
                    self.circuits[(operand.name, kind, sign)] = json.loads(path.read_text())["instructions"]

    def idle(self, rho: Array, qubit: int, time: float, t2_factor: float) -> Array:
        if time <= 1e-12:
            return rho
        t2 = min(self.t2[qubit] / t2_factor, 2 * self.t1[qubit])
        decay, keep = 1 - math.exp(-time / self.t1[qubit]), math.exp(-time / t2)
        low = np.flatnonzero(BIT[qubit] == 0)
        high = low + 2**qubit
        out = rho.copy()
        out[np.ix_(low, low)] += decay * rho[np.ix_(high, high)]
        out[np.ix_(high, high)] *= 1 - decay
        out[np.ix_(low, high)] *= keep
        out[np.ix_(high, low)] *= keep
        return out

    def pulses(self, step: dict[str, Any]) -> int:
        """SX pulses of a PRX under the compiler's rule: one for a quarter turn, two for any other angle."""
        quarter = math.isclose(abs(step["args"]["angle"]), math.pi / 2, abs_tol=1e-6)
        return 2 if self.count_pulses and not quarter else 1

    def law(self, key: Key, x: Array, rule: str) -> Array:
        """Outcome law of the measured bits under the errors x. Entries past PARAMETERS plant errors that no fit
        here holds: the share of |11> that leaks at a CZ of each coupler, after which the center reads 1 and the leaf
        0, and a ZZ phase between the two leaves outside each CZ."""
        leakage, crosstalk = x[PARAMETERS : PARAMETERS + 3], x[PARAMETERS + 3 :]
        rho = np.zeros((16, 16), dtype=complex)
        rho[self.start, self.start] = 1
        clock, measured = [0.0] * 4, list[int]()
        before: int | None = None
        for step in self.circuits[key]:
            qubits = [self.patch.index(q) for q in step["locus"]]
            if step["name"] == "measure":
                measured = qubits
                continue
            start = max(clock[q] for q in qubits)
            for q in qubits:
                rho = self.idle(rho, q, start - clock[q], math.exp(x[14]))
                clock[q] = start + (self.pulses(step) * self.quarter if step["name"] == "prx" else self.cz_time)
            if step["name"] == "prx":
                q = qubits[0]
                rho = on_qubit(rho, RULES[rule](step["args"]["angle"], step["args"]["phase"], x[q]), q)
                rho = (1 - self.prx[q]) * rho + self.prx[q] * depolarized(rho, q)
                continue
            leaf = qubits[0] if qubits[1] == CENTER else qubits[1]
            n = LEAVES.index(leaf)
            a, c = BIT[leaf], BIT[CENTER]
            phase = np.exp(1j * ((math.pi + x[4 + n]) * a * c + x[7 + n] * a + x[10 + n] * c))
            rho = rho * np.outer(phase, phase.conj())
            if len(crosstalk):
                near, far = (BIT[q] for q in LEAVES if q != leaf)
                phase = np.exp(1j * crosstalk[0] * near * far)
                rho = rho * np.outer(phase, phase.conj())
            if len(leakage):
                both = np.flatnonzero(a * c == 1)
                keep = np.where(a * c == 1, math.sqrt(1 - leakage[n]), 1.0)
                lost = leakage[n] * rho[np.ix_(both, both)]
                rho = rho * np.outer(keep, keep)
                rho[np.ix_(both - 2**leaf, both - 2**leaf)] += lost
            loss = min(0.5, self.cz[leaf] * math.exp(x[13]))
            if self.switching and before not in (None, leaf):
                loss = 1 - (1 - loss) * (1 - self.switching)
            before = leaf
            rho = (1 - loss) * rho + loss * depolarized(depolarized(rho, leaf), CENTER)
            if leaf in self.dephasing:
                for bit, kept in zip((a, c, a ^ c), self.dephasing[leaf], strict=True):
                    rho = rho * np.where(bit[:, None] != bit[None, :], kept, 1.0)
        for q in measured:
            rho = self.idle(rho, q, max(clock) - clock[q], math.exp(x[14]))
        law = np.zeros(2 ** len(measured))
        np.add.at(law, sum(BIT[q] << n for n, q in enumerate(measured)), np.real(np.diag(rho)))
        for n, q in enumerate(measured):
            e01, e10 = self.readout[q]
            pairs = law.reshape(-1, 2, 2**n)
            law = np.einsum("ij,ajb->aib", np.array([[1 - e01, e10], [e01, 1 - e10]]), pairs).reshape(-1)
        return law


EXACT_READINGS = {"s808": 8.0, "s124": 4.0, "s412": 12.0, "s016": 16.0}


def nullities(laws: dict[Key, Array]) -> dict[str, float]:
    """The reading 8 + 8 r per operand after the subtraction of the null operand, and s124 before it."""

    def ratio(operand: str) -> float:
        difference = {}
        for kind in ("cplx", "real"):
            zero = [laws[(operand, kind, s)][: len(laws[(operand, kind, s)]) // 2].sum() for s in ("plus", "minus")]
            difference[kind] = zero[0] - zero[1]
        return float((difference["cplx"] - difference["real"]) / (difference["cplx"] + difference["real"]))

    out = {name: 8 + 8 * (ratio(name) - ratio("s808")) for name in ("s016", "s412", "s124")}
    return {**out, "s124_before": 8 + 8 * ratio("s124")}


def law_of(item: tuple[str, Key, Array, str]) -> Array:
    case, key, x, rule = item
    if case not in DEVICES:
        DEVICES[case] = Device(case)
    return DEVICES[case].law(key, x, rule)


DEVICES: dict[str, Device] = {}


def counts_of(run: str) -> dict[Key, Array]:
    record = iqm_records.read_run(ROOT / "results/iqm/runs" / run)
    out: dict[Key, Array] = {}
    for entry, circuit in zip(record.row["circuits"], record.completed_measurements(), strict=True):
        operand, kind, sign, _ = Path(entry["file"]).stem.split("-")
        shots = np.array(circuit["m"])
        table = out.setdefault((operand, "real" if kind == "sent" else kind, sign), np.zeros(2 ** shots.shape[1]))
        np.add.at(table, shots @ (1 << np.arange(shots.shape[1])), 1)
    return out


def held_out(case: str, run: str, rule: str) -> dict[str, Any]:
    """Damped least squares on the outcome frequencies of the operands other than s124."""
    counts, device = counts_of(run), Device(case)
    keys = [k for k in device.circuits if k[0] != "s124"]

    def residuals(points: list[Array]) -> list[Array]:
        laws = ordered_map(law_of, [(case, k, x, rule) for x in points for k in keys])
        rows = []
        for n, x in enumerate(points):
            parts = [
                (counts[k] / counts[k].sum() - law) / np.sqrt(np.maximum(law, 1e-3) / counts[k].sum())
                for k, law in zip(keys, laws[n * len(keys) :], strict=False)
            ]
            rows.append(np.concatenate([*parts, x / PRIOR]))
        return rows

    x, damping = np.zeros(PARAMETERS), 1e-2
    r = residuals([x])[0]
    for _ in range(25):
        moved = residuals([x + STEP * (np.arange(PARAMETERS) == n) for n in range(PARAMETERS)])
        jacobian = np.stack([(m - r) / STEP[n] for n, m in enumerate(moved)], 1)
        normal, gain = jacobian.T @ jacobian, 0.0
        for _ in range(7):
            trial = x - np.linalg.solve(normal + damping * np.diag(np.diag(normal)), jacobian.T @ r)
            after = residuals([trial])[0]
            if after @ after < r @ r:
                gain = float(1 - (after @ after) / (r @ r))
                x, r, damping = trial, after, max(damping / 8, 1e-7)
                break
            damping *= 6
        if gain < 1e-3:
            break
    reading = nullities({k: device.law(k, x, rule) for k in device.circuits})
    freedom = len(r) - PARAMETERS - len(keys) - PARAMETERS
    return {
        "s124_predicted": round(reading["s124"], 2),
        "chi_square_per_degree": round(float(r @ r) / freedom, 1),
        "sx_errors": [round(float(v), 3) for v in x[:4]],
        "cz_loss_factor": round(math.exp(x[13]), 1),
    }


def shift(item: tuple[str, float]) -> dict[str, float]:
    rule, size = item
    x = np.zeros(PARAMETERS)
    x[:4] = size
    keys = Device(STAR).circuits
    return {k: round(v, 2) for k, v in nullities({k: law_of((STAR, k, x, rule)) for k in keys}).items()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    record: dict[str, Any] = {"shifts": {}, "held_out": {}}
    for rule in RULES:
        rows = ordered_map(shift, [(rule, size) for size in SIZES], min_items=1)
        record["shifts"][rule] = {f"{size:+.2f}": row for size, row in zip(SIZES, rows, strict=True)}
        record["held_out"][rule] = {name: held_out(*RUNS[name], rule) for name in RUNS}
    text = json.dumps(record, indent=1) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
