"""Region scheduling and fused idle-phase programs of a packed replica region, with the duration table explicit.

Versioned successor of the scheduling and phase-program code of the digest-pinned producer
docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py (Region, timed, the idle-window helpers, Prog
and its gate helpers, contrast, score and g16_of). That producer keeps its bytes and reads the ibm_kingston duration
table through its module-level kingston(); here Region takes the table of the backend that ran (`durations`, the
`instructions` entry of docs/evidence/heron_platform/targets.json), so a scan of another backend needs no change to
another module. The arithmetic is the producer's, line for line, so a record written through either reproduces byte
for byte; the scans bit4_xx_isa.py and fez_forward_scan.py run on this module (issue 1141).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate
from qiskit.quantum_info import Operator
from qiskit.transpiler import InstructionDurations, PassManager
from qiskit.transpiler.passes import ALAPScheduleAnalysis, PadDelay, PadDynamicalDecoupling
from qiskit_aer import AerSimulator

import pathion_kernel_map as pkm

DT = 4e-9


def require(condition: bool, message: str) -> None:
    """Raise when a check fails; an assert would vanish under python -O."""
    if not condition:
        raise RuntimeError(message)


def walsh_matrix(n: int) -> np.ndarray:
    """H[a, y] = (-1)^(popcount(a & y)), the Sylvester-ordered Hadamard matrix of nhat_spectral.walsh_matrix."""
    require(n > 0 and n & (n - 1) == 0, f"{n} bins is not a power of two")
    idx = np.arange(n)
    parity = np.array([[bin(a & y).count("1") & 1 for y in idx] for a in idx])
    return np.asarray(1.0 - 2.0 * parity)


WALSH = walsh_matrix(32)


def timed(circ: Any, dur: Any) -> tuple[list[tuple[int, int, Any, list[int]]], list[int]]:
    """Start and end (dt) of every instruction of a fully padded circuit, in data order; requires a gapless schedule."""
    clock = [0] * circ.num_qubits
    out = []
    for inst in circ.data:
        qs = [circ.find_bit(q).index for q in inst.qubits]
        op = inst.operation
        if op.name == "delay":
            length = int(op.duration)
        else:
            length = dur.get(op.name, qs, "dt")
        starts = {clock[q] for q in qs}
        require(len(starts) == 1, f"gapped schedule at {op.name} on {qs}")
        start = starts.pop()
        for q in qs:
            clock[q] = start + length
        out.append((start, start + length, inst, qs))
    return out, clock


class Region:
    """One replica region of a unit's PUB pair: its six qubits, edges, ALAP schedule and the XX-padded schedule."""

    def __init__(self, replica: int, minus: Any, plus: Any, durations: dict[str, Any]) -> None:
        self.replica = replica
        clbit_qubit = {}
        for inst in minus.data:
            if inst.operation.name == "measure":
                clbit_qubit[minus.find_bit(inst.clbits[0]).index] = minus.find_bit(inst.qubits[0]).index
        self.phys = [clbit_qubit[6 * replica + j] for j in range(6)]  # local qubit j measures clbit j of the replica
        loc = {p: j for j, p in enumerate(self.phys)}
        table = durations
        cz = {tuple(q): t for q, t in zip(table["cz"]["qargs"], table["cz"]["duration"], strict=True)}
        sx = {q[0]: t for q, t in zip(table["sx"]["qargs"], table["sx"]["duration"], strict=True)}
        xx = {q[0]: t for q, t in zip(table["x"]["qargs"], table["x"]["duration"], strict=True)}
        ms = {q[0]: t for q, t in zip(table["measure"]["qargs"], table["measure"]["duration"], strict=True)}
        self.edges = sorted({tuple(sorted((loc[a], loc[b]))) for (a, b) in cz if a in loc and b in loc})
        rows: list[tuple[str, list[int], float, str]] = []
        for j, p in enumerate(self.phys):
            rows += [
                ("sx", [j], sx[p], "s"),
                ("x", [j], xx[p], "s"),
                ("rz", [j], 0.0, "s"),
                ("measure", [j], ms[p], "s"),
            ]
        for a, b in self.edges:
            t = cz[(self.phys[a], self.phys[b])]
            rows += [("cz", [a, b], t, "s"), ("cz", [b, a], t, "s")]
        self.dur = InstructionDurations(rows, dt=DT)
        self.subs: dict[bool, Any] = {}
        for is_plus, circ in ((False, minus), (True, plus)):
            sub = QuantumCircuit(6, 6)
            for inst in circ.data:
                qs = [circ.find_bit(q).index for q in inst.qubits]
                if not all(q in loc for q in qs):
                    continue
                if inst.operation.name == "measure":
                    cb = circ.find_bit(inst.clbits[0]).index - 6 * replica
                    if not 0 <= cb < 6:
                        continue
                    require(loc[qs[0]] == cb, "measure map of the replica differs from its qubit order")
                    sub.measure(loc[qs[0]], cb)
                else:
                    sub.append(inst.operation, [loc[q] for q in qs])
            self.subs[is_plus] = sub
        self.n_cz = {k: v.count_ops().get("cz", 0) for k, v in self.subs.items()}
        self._sched: dict[tuple[bool, str], Any] = {}
        self._end: dict[bool, list[int]] = {}

    def sched(self, plus: bool, dd: str) -> list[tuple[int, int, Any, list[int]]]:
        """Timed instructions of one arm: 'none' pads delays, 'all' pads XX on every qubit (the Sampler's XX option)."""
        key = (plus, dd)
        if key not in self._sched:
            sub = self.subs[plus]
            if dd == "none":
                padded = PassManager([ALAPScheduleAnalysis(self.dur), PadDelay(durations=self.dur)]).run(sub)
            else:
                padded = PassManager(
                    [ALAPScheduleAnalysis(self.dur), PadDynamicalDecoupling(self.dur, [XGate(), XGate()])]
                ).run(sub)
            tb, clock = timed(padded, self.dur)
            if plus in self._end:
                require(clock == self._end[plus], "padding changed the schedule length")
            self._end[plus] = clock
            self._sched[key] = tb
        return self._sched[key]

    def end_us(self, plus: bool) -> float:
        self.sched(plus, "none")
        return self._end[plus][0] * DT * 1e6


def merge(intervals: list[Any]) -> list[tuple[int, int]]:
    out: list[list[int]] = []
    for s, e in sorted((int(a), int(b)) for a, b in intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [(s, e) for s, e in out]


def intersect(a: list[tuple[int, int]], b: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out = []
    for s1, e1 in a:
        for s2, e2 in b:
            s, e = max(s1, s2), min(e1, e2)
            if e > s:
                out.append((s, e))
    return merge(out)


def windows(reg: Region, plus: bool) -> dict[int, list[tuple[int, int]]]:
    """Idle windows of every wire in the undecoupled schedule; XX pulses play inside them."""
    d: dict[int, list[tuple[int, int]]] = {q: [] for q in range(6)}
    for s, e, inst, qs in reg.sched(plus, "none"):
        if inst.operation.name == "delay" and e > s:
            d[qs[0]].append((s, e))
    return {q: merge(v) for q, v in d.items()}


def gate_ops(reg: Region, plus: bool, dd: str) -> list[tuple[int, int, Any, list[int]]]:
    return [(s, e, i, qs) for s, e, i, qs in reg.sched(plus, dd) if i.operation.name not in ("delay", "measure")]


def segments(window: tuple[int, int], cuts: list[float]) -> list[tuple[float, float]]:
    s, e = window
    pts = [s, *sorted(m for m in cuts if s < m < e), e]
    return [(u, v) for u, v in zip(pts[:-1], pts[1:], strict=True) if v > u]


SIM = AerSimulator(method="density_matrix", max_parallel_threads=1)


def run_aer(qc: Any) -> np.ndarray:
    qc.save_probabilities(list(range(6)))  # index bit j = clbit j = local qubit j (clbit 5 = selector, the MSB)
    return np.asarray(SIM.run(qc).result().data(0)["probabilities"])


def supported(sign: np.ndarray) -> list[int]:
    ci = WALSH @ sign / 32
    return [c for c in range(32) if abs(ci[c]) > 1e-9]


def g16_of(contrast: np.ndarray, sign: np.ndarray) -> float | None:
    """lambda_16 - lambda_0 of a 32-bin contrast, or None where the ideal sign has no weight on a character."""
    ci = WALSH @ sign / 32
    if abs(ci[0]) < 1e-9 or abs(ci[16]) < 1e-9:
        return None
    obs = WALSH @ contrast / 32
    return float(obs[16] / ci[16] - obs[0] / ci[0])


_GATES: dict[tuple[Any, ...], np.ndarray] = {}


def gate_matrix(op: Any) -> np.ndarray:
    key = (op.name, tuple(float(p) for p in op.params))
    if key not in _GATES:
        _GATES[key] = np.asarray(Operator(op).data)
    return _GATES[key]


def apply_gate(tensor: np.ndarray, op: Any, qs: list[int]) -> np.ndarray:
    """Apply a one- or two-qubit gate to a (2,)*6 + (64,) tensor whose axis 5 - q carries qubit q (little endian)."""
    mat = gate_matrix(op)
    if len(qs) == 1:
        ax = 5 - qs[0]
        return np.moveaxis(np.tensordot(mat, tensor, axes=([1], [ax])), 0, ax)
    q0, q1 = qs  # matrix index = 2 b(q1) + b(q0)
    a0, a1 = 5 - q0, 5 - q1
    m4 = mat.reshape(2, 2, 2, 2)  # [o1, o0, i1, i0]
    return np.moveaxis(np.tensordot(m4, tensor, axes=([2, 3], [a1, a0])), (0, 1), (a1, a0))


def sgn_vec(idx: int) -> np.ndarray:
    x = np.arange(64)
    return 1 - 2 * ((x >> idx) & 1)


def bit_vec(idx: int) -> np.ndarray:
    x = np.arange(64)
    return (x >> idx) & 1


class Prog:
    """Fused program of one arm of one unit: a list of (U 64x64, diagonal block) steps.

    A step applies the gate product U, then multiplies the state by the phase of its diagonal block. Parameters come in
    two blocks. The kHz block (kinds det, zz) holds six wire detunings and one static ZZ per coupled edge, and a
    parameter theta (kHz) contributes -pi 1e3 B theta to the phase exponent, with B the idle time weighted by the
    wire's (or edge's) +-1 pattern. The radian block (kind cp) holds one CZ conditional phase per coupled edge, applied
    as cp(phi) = diag(1, 1, 1, e^{i phi}) after each CZ of that edge. Edges carry the labels of the fitted unit
    (eidx), so one parameter vector drives every unit of the region.
    """

    def __init__(
        self, reg: Region, plus: bool, kappa: list[int], eidx: dict[tuple[int, int], int], kinds: str, dd: str = "none"
    ) -> None:
        self.has_k, self.has_c = "k" in kinds, "c" in kinds
        n_e = len(eidx)
        self.pk = 6 + n_e if self.has_k else 0
        self.pc = n_e if self.has_c else 0
        self.n_edges = n_e

        def ekey(a: int, b: int) -> tuple[int, int]:
            return (min(kappa[a], kappa[b]), max(kappa[a], kappa[b]))

        ops = gate_ops(reg, plus, dd)  # with dd = "all" the XX pulses are gates that cut every idle window
        win = windows(reg, plus)
        items: list[tuple[float, float, int, str, Any]] = []
        for s, e, inst, qs in ops:
            items.append(((s + e) / 2, 0, len(items), "g", (inst.operation, qs)))
            if self.has_c and inst.operation.name == "cz":
                items.append(((s + e) / 2, 0.5, len(items), "c", (eidx[ekey(qs[0], qs[1])], (qs[0], qs[1]))))
        if self.has_k:
            for q in range(6):
                mids = [(s + e) / 2 for s, e, i, qs in ops if q in qs]
                for w in win[q]:
                    for u, v in segments(w, mids):
                        items.append(((u + v) / 2, 1, len(items), "d", (kappa[q], (v - u) * DT, q)))
            for a, b in reg.edges:
                mids = [(s + e) / 2 for s, e, i, qs in ops if a in qs or b in qs]
                for w in intersect(win[a], win[b]):
                    for u, v in segments(w, mids):
                        items.append(((u + v) / 2, 1, len(items), "d", (6 + eidx[ekey(a, b)], (v - u) * DT, (a, b))))
        items.sort(key=lambda r: (r[0], r[1]))
        self.items = items
        require(len(reg.edges) == n_e, "the unit has a different edge count than the fitted unit")
        pat = [np.zeros(64)] * self.pk
        for q in range(6):
            if self.has_k:
                pat[kappa[q]] = sgn_vec(q)
        for a, b in reg.edges:
            if self.has_k:
                pat[6 + eidx[ekey(a, b)]] = sgn_vec(a) * sgn_vec(b)
        cpat = [np.zeros(64)] * self.pc
        for a, b in reg.edges:
            if self.has_c:
                cpat[eidx[ekey(a, b)]] = bit_vec(a) * bit_vec(b)
        eye = np.eye(64, dtype=complex).reshape((2,) * 6 + (64,))
        tensor = eye
        bk: np.ndarray | None = None
        bc: np.ndarray | None = None
        steps: list[tuple[np.ndarray, np.ndarray | None, np.ndarray | None]] = []
        for _, _, _, kind, payload in items:
            if kind == "g":
                if bk is not None or bc is not None:
                    steps.append((tensor.reshape(64, 64), bk, bc))
                    tensor, bk, bc = eye, None, None
                tensor = apply_gate(tensor, payload[0], payload[1])
            elif kind == "d":
                if bk is None:
                    bk = np.zeros((64, self.pk))
                p, tau, _ = payload
                bk[:, p] += tau * pat[p]
            else:
                if bc is None:
                    bc = np.zeros((64, self.pc))
                bc[:, payload[0]] += -cpat[
                    payload[0]
                ]  # cp(phi) multiplies by exp(i phi n_a n_b) = exp(-i (-n_a n_b) phi)
        steps.append((tensor.reshape(64, 64), bk, bc))
        self.us = [u for u, _, _ in steps]
        self.didx = [k for k, (_, b1, b2) in enumerate(steps) if b1 is not None or b2 is not None]
        zk, zc = np.zeros((64, self.pk)), np.zeros((64, self.pc))
        self.bk = np.stack([zk if steps[k][1] is None else steps[k][1] for k in self.didx])  # type: ignore[misc]
        self.bc = np.stack([zc if steps[k][2] is None else steps[k][2] for k in self.didx])  # type: ignore[misc]

    def law(self, theta: np.ndarray) -> np.ndarray:
        th = np.asarray(theta, dtype=float)
        if self.has_k and self.has_c:
            ph = np.exp(-1j * math.pi * 1e3 * (self.bk @ th[: self.pk]) - 1j * (self.bc @ th[self.pk :]))
        elif self.has_k:
            ph = np.exp(-1j * math.pi * 1e3 * (self.bk @ th))
        else:
            ph = np.exp(-1j * (self.bc @ th))
        psi = np.zeros(64, dtype=complex)
        psi[0] = 1.0
        j = 0
        for k, u in enumerate(self.us):
            psi = u @ psi
            if j < len(self.didx) and self.didx[j] == k:
                psi = psi * ph[j]
                j += 1
        return np.asarray(psi.real**2 + psi.imag**2)

    def aer_law(self, theta: np.ndarray) -> np.ndarray:
        """The same law through Aer, one gate or rotation per item: the independent check of the fused simulator."""
        qc = QuantumCircuit(6)
        for _, _, _, kind, payload in self.items:
            if kind == "g":
                qc.append(payload[0], payload[1])
            elif kind == "d":
                p, tau, loc = payload
                angle = 2 * math.pi * theta[p] * 1e3 * tau
                if p < 6:
                    qc.rz(angle, loc)
                else:
                    qc.rzz(angle, loc[0], loc[1])
            else:
                idx, (a, b) = payload
                qc.cp(float(theta[self.pk + idx]), a, b)
        return run_aer(qc)


def contrast(progs: dict[bool, Prog], theta: np.ndarray) -> np.ndarray:
    return np.asarray(pkm.output_contrast(progs[True].law(theta), progs[False].law(theta)))


def score(pred: np.ndarray, h: np.ndarray) -> dict[str, float]:
    rss = float(np.sum((pred - h) ** 2))
    tss = float(np.sum((h - h.mean()) ** 2))
    return {"rss": rss, "r2": 1 - rss / tss}


def vproj(c: np.ndarray, h: np.ndarray) -> float:
    d = float(c @ c)
    return min(1.0, max(0.0, float(c @ h) / d)) if d > 0 else 0.0
