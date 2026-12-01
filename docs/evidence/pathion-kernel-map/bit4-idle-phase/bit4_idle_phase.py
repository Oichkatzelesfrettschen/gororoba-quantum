"""Idle-phase producer for the bit-4 character gap G16 of ckmap_e1pe26 on the PR 1088 baseline compile.

The ibm_kingston case results/live/2026-11-30T013833.990255Z compiled the complex kernel map to one packed ISA
(isa.qpy, 8 replica regions of 6 qubits) and measured G16 = lambda_16 - lambda_0 of e1 + e26 at -0.165, where the ideal
circuit reads 0. This producer asks which coherent idle or gate phase on that compile reproduces the gap, and which of
two phase models predicts held-out units of the same regions. Exact density matrices and exact statevectors only: no
provider job, no random draw (the quasi-static detuning averages over Gauss-Hermite nodes).

Modes of the records (README.md holds the method, controls and tables):

  wires.json   per-wire quasi-static detuning and per-edge static ZZ over the idle windows of replica region 0, with and
               without XX decoupling on every qubit, and the Walsh fingerprint against the baseline hardware arm
  extend.json  families D to G on region 0: static ZZ on every edge, readout asymmetry, T1 damping, sx over-rotation and
               a CZ conditional phase, each with and without XX
  oos.json     out-of-sample fits on all 8 regions, each fitted on ckmap_e1pe26 and scored on four held-out units:
               M0 visibility only; M1 six wire detunings + edge ZZ + V; M2 a CZ conditional phase per coupled edge + V;
               M3 = M1 + M2 jointly

Prediction on M2, written before the first run of the competitor (parent, 2026-11-30): M2 fits e1pe26 as well as M1
but predicts the complex twins worse than M1 on at least 5 of 8 regions, because a CZ phase is not refocused by XX and
the hardware DD arm reads +0.004. Operational reading, fixed before the run:
  fit parity   R^2 of M2 on e1pe26 is at least R^2 of M1 minus 0.05 in at least 5 of 8 regions;
  twin loss    the summed squared residual of the two twin units (ckmap_e1pie26, ckmap_e1mie26) is larger under M2
               than under M1 in at least 5 of 8 regions;
  the prediction holds when both hold. M2 takes a bound of +-pi rad (one full period of the phase), so it carries no
  regularization advantage for M1; a +-0.25 rad bound is reported beside it.

Every fit start is one pool item. --out and --check compare every mapped table value with the retained sweep records
(out_wires, out_extend, out_oos of the noise-sweep directory) before they write or compare bytes.

Usage: "$PYTHON" -B -W error docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py
           (--out DIR | --check DIR | --self-test)
Run with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 (the Qiskit Rust and Aer OpenMP extensions need it).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import brentq, least_squares

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "pathion-kernel-map" / "nhat-bias"))
import nhat_spectral as ns  # noqa: E402
from qiskit import QuantumCircuit, qpy  # noqa: E402
from qiskit.circuit.library import RXGate, XGate  # noqa: E402
from qiskit.quantum_info import Operator  # noqa: E402
from qiskit.transpiler import InstructionDurations, PassManager  # noqa: E402
from qiskit.transpiler.passes import ALAPScheduleAnalysis, PadDelay, PadDynamicalDecoupling  # noqa: E402
from qiskit_aer import AerSimulator  # noqa: E402
from qiskit_aer.noise import amplitude_damping_error  # noqa: E402

import pathion_complex_kernel_map as pck  # noqa: E402
import pathion_kernel_map as pkm  # noqa: E402
from parallel import ordered_map  # noqa: E402

SCHEMA = "bit4-idle-phase-v1"
LIVE = ROOT / "results" / "live"
RUNS = {
    "baseline": "2026-11-30T013833.990255Z",
    "dd_xx": "2026-11-30T014017.250890Z",
    "dd_xx_twirl": "2026-11-30T014308.566921Z",
}
RUN = RUNS["baseline"]
TARGETS = ROOT / "docs" / "evidence" / "heron_platform" / "targets.json"
RETAINED = ROOT / "docs" / "archive" / "reviews" / "a5-242-redesign" / "noise-sweep"
# Bytes the records were computed from; a mismatch ends the run before any number is produced.
PINS = {
    "isa.qpy": "9b0b0e5c8f4ebf25cfd4f33f3e885ec6764a43b75511d9872709c15836e2a0b7",
    "collect.json": "ec8e1ffaa969c04df78d96c539d47425efc6d0ea59dff0e07beba1d793cc7a53",
    "record.json": "3bbb223526a9cbe43bc8e1835f2027b24405016a4c99f25f7e28461d46c07b78",
    "collect_dd_xx.json": "e0e8f2fdd06cc2520942c27ec8ddc2efc044eb4b7698454a8d6ee3df826a88b5",
    "collect_dd_xx_twirl.json": "23d96cae1a5826f5068a54d5d544b978cb04dbdc9c0691176ddd493a23c60c44",
    "kingston_durations": "465fa94c81cd4c916c466c0ff200239c62e547bfd3f9d8073b876f3f29324df3",
}
UNIT = "ckmap_e1pe26"
HELD = ["ckmap_e1pie26", "ckmap_e1mie26", "ckmap_e1pe3", "ckmap_e1pie3"]
TWINS = ["ckmap_e1pie26", "ckmap_e1mie26"]
UNITS = [UNIT, *HELD]
# PUB order of isa.qpy (ibm_kingston_static_pub_1 to _11).
PUBS = [
    "ckmap_e1pie3_minus",
    "ckmap_e1pie3_minus_isolated",
    "ckmap_e1pie3_plus",
    "ckmap_e1pie26_minus",
    "ckmap_e1pie26_plus",
    "ckmap_e1mie26_minus",
    "ckmap_e1mie26_plus",
    "ckmap_e1pe3_minus",
    "ckmap_e1pe3_plus",
    "ckmap_e1pe26_minus",
    "ckmap_e1pe26_plus",
]
DT = 4e-9
KHZ = 1e3
# A G16 below this magnitude is numerical zero for sign agreement: M0 predicts exactly zero, and the Walsh
# arithmetic leaves roundoff of about 1e-16.
SIGN_ZERO = 1e-9
NODES = 121
BIT4 = 4
DDS = ("none", "all")
K_BOUND = 100.0  # kHz, |detuning| and |ZZ| of M1 and M3
C_BOUND = math.pi  # rad, |CZ conditional phase| of M2 and M3
C_BOUND_TIGHT = 0.25
MAX_NFEV = 200  # model evaluations of one least_squares start (the Jacobian steps do not count)
KINDS = {"M1": "k", "M2": "c", "M3": "kc"}
WALSH = ns.walsh_matrix(32)


def require(condition: bool, message: str) -> None:
    """Raise when a check fails; an assert would vanish under python -O."""
    if not condition:
        raise RuntimeError(message)


def dec(value: float, places: int = 6) -> str:
    """A fixed-decimal string, so the record holds no JSON float and replays byte for byte across platforms."""
    text = f"{value:.{places}f}"
    return text[1:] if text.startswith("-") and float(text) == 0.0 else text


def decs(values: Any, places: int = 6) -> list[str]:
    return [dec(float(v), places) for v in values]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8").replace("NaN", "null"))


# ---------------------------------------------------------------------------------------------- inputs


def input_digests() -> dict[str, str]:
    """sha256 of every input byte, checked against PINS."""
    run = LIVE / RUN
    found = {
        "isa.qpy": sha256(run / "isa.qpy"),
        "collect.json": sha256(run / "collect.json"),
        "record.json": sha256(run / "record.json"),
        "collect_dd_xx.json": sha256(LIVE / RUNS["dd_xx"] / "collect.json"),
        "collect_dd_xx_twirl.json": sha256(LIVE / RUNS["dd_xx_twirl"] / "collect.json"),
        "kingston_durations": kingston_digest(),
    }
    for name, digest in found.items():
        require(digest == PINS[name], f"{name} differs from the pinned bytes: {digest}")
    return found


def kingston() -> dict[str, Any]:
    return read_json(TARGETS)["backends"]["ibm_kingston"]["instructions"]


def kingston_digest() -> str:
    table = kingston()
    return hashlib.sha256(
        json.dumps({k: table[k] for k in ("cz", "sx", "x", "measure")}, sort_keys=True).encode()
    ).hexdigest()


_CIRCUITS: dict[str, Any] = {}


def circuits() -> dict[str, Any]:
    if not _CIRCUITS:
        with open(LIVE / RUN / "isa.qpy", "rb") as handle:
            loaded = qpy.load(handle)
        require(len(loaded) == len(PUBS), "isa.qpy holds an unexpected number of PUBs")
        _CIRCUITS.update(dict(zip(PUBS, loaded, strict=True)))
    return _CIRCUITS


def ideal_unit(unit: str) -> tuple[np.ndarray, np.ndarray]:
    members = {m.name: np.asarray(m.ideal, dtype=float) for m in pck.pathion_complex_kernel_map_group().members}
    return members[f"{unit}_plus"], members[f"{unit}_minus"]


def ideal_sign(unit: str = UNIT) -> np.ndarray:
    plus, minus = ideal_unit(unit)
    return np.asarray(np.sign(pkm.output_contrast(plus, minus)))


# ---------------------------------------------------------------------------------------------- schedule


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

    def __init__(self, replica: int, minus: Any, plus: Any) -> None:
        self.replica = replica
        clbit_qubit = {}
        for inst in minus.data:
            if inst.operation.name == "measure":
                clbit_qubit[minus.find_bit(inst.clbits[0]).index] = minus.find_bit(inst.qubits[0]).index
        self.phys = [clbit_qubit[6 * replica + j] for j in range(6)]  # local qubit j measures clbit j of the replica
        loc = {p: j for j, p in enumerate(self.phys)}
        table = kingston()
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


_REGIONS: dict[tuple[int, str], Region] = {}


def region(replica: int, unit: str = UNIT) -> Region:
    key = (replica, unit)
    if key not in _REGIONS:
        circ = circuits()
        _REGIONS[key] = Region(replica, circ[f"{unit}_minus"], circ[f"{unit}_plus"])
    return _REGIONS[key]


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


# ---------------------------------------------------------------------------------------------- estimator


SIM = AerSimulator(method="density_matrix", max_parallel_threads=1)


def run_aer(qc: Any) -> np.ndarray:
    qc.save_probabilities(list(range(6)))  # index bit j = clbit j = local qubit j (clbit 5 = selector, the MSB)
    return np.asarray(SIM.run(qc).result().data(0)["probabilities"])


def lam_vec(plus_law: np.ndarray, minus_law: np.ndarray, sign: np.ndarray, chars: list[int]) -> list[float]:
    ci = WALSH @ sign / 32
    obs = WALSH @ pkm.output_contrast(plus_law, minus_law) / 32
    return [float(obs[c] / ci[c]) for c in chars]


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


def gauss_hermite(n: int) -> tuple[np.ndarray, np.ndarray]:
    x, w = np.polynomial.hermite.hermgauss(n)
    return x, w / math.sqrt(math.pi)


# ---------------------------------------------------------------------------------------------- mode 1: wires


def build_wires(reg: Region, plus: bool, dd: str, mech: tuple[Any, ...]) -> Any:
    """detw: rz(2 pi delta tau) on the chosen wires over their idle windows, cut at the midpoints of the wire's own
    operations (the XX pulses). zze: rzz(2 pi xi tau) on one edge over the windows where both qubits idle ('both') or
    where either idles ('union'), cut at the midpoints of every operation that touches either endpoint."""
    ops = gate_ops(reg, plus, dd)
    win = windows(reg, plus)
    items: list[tuple[float, int, str, Any]] = [((s + e) / 2, 0, "g", (i.operation, qs)) for s, e, i, qs in ops]
    if mech[0] == "detw":
        _, delta, ws = mech
        for q in ws:
            mids = [(s + e) / 2 for s, e, i, qs in ops if q in qs]
            for w in win[q]:
                for u, v in segments(w, mids):
                    items.append(((u + v) / 2, 1, "rz", (2 * math.pi * delta * (v - u) * DT, q)))
    else:
        _, xi, (a, b), scope = mech
        ivs = intersect(win[a], win[b]) if scope == "both" else merge(win[a] + win[b])
        mids = [(s + e) / 2 for s, e, i, qs in ops if a in qs or b in qs]
        for w in ivs:
            for u, v in segments(w, mids):
                items.append(((u + v) / 2, 1, "zz", (2 * math.pi * xi * KHZ * (v - u) * DT, a, b)))
    items.sort(key=lambda r: (r[0], r[1]))
    qc = QuantumCircuit(6)
    for _, _, tag, p in items:
        if tag == "g":
            qc.append(p[0], p[1])
        elif tag == "rz":
            qc.rz(p[0], p[1])
        else:
            qc.rzz(p[0], p[1], p[2])
    return qc


def wires_law(plus: bool, dd: str, mech: tuple[Any, ...]) -> np.ndarray:
    return run_aer(build_wires(region(0), plus, dd, mech))


def law_task(item: tuple[bool, str, tuple[Any, ...]]) -> np.ndarray:
    plus, dd, mech = item
    return wires_law(plus, dd, mech)


def wires_rows(specs: list[tuple[str, str, tuple[Any, ...]]]) -> list[dict[str, Any]]:
    """One pool item per simulated law: every Gauss-Hermite node and arm of a detuning spec is its own item, and the
    weighted node sums are reduced here in node order, the order of the former in-item sum."""
    jobs: list[tuple[bool, str, tuple[Any, ...]]] = []
    plan: list[tuple[str, str, int, list[float] | None]] = []
    for label, dd, cfg in specs:
        start = len(jobs)
        if cfg[0] == "detw":
            _, sigma, ws = cfg
            x, w = gauss_hermite(NODES)
            d = [math.sqrt(2) * sigma * KHZ * xi for xi in x]
            jobs += [(True, dd, ("detw", di, ws)) for di in d]
            jobs += [(False, dd, ("detw", di, ws)) for di in d]
            plan.append((label, dd, start, [float(wi) for wi in w]))
        else:
            jobs += [(True, dd, cfg), (False, dd, cfg)]
            plan.append((label, dd, start, None))
    laws = ordered_map(law_task, jobs, min_items=1)
    sign = ideal_sign()
    chars = supported(sign)
    rows: list[dict[str, Any]] = []
    for label, dd, s, wts in plan:
        if wts is None:
            pl, mi = laws[s], laws[s + 1]
        else:
            n = len(wts)
            pl = sum(wi * laws[s + i] for i, wi in enumerate(wts))
            mi = sum(wi * laws[s + n + i] for i, wi in enumerate(wts))
        lv = lam_vec(pl, mi, sign, chars)
        rows.append(
            {"label": label, "dd": dd, "lambda": lv, "lambda_0": lv[chars.index(0)], "lambda_16": lv[chars.index(16)]}
        )
    return rows


def wires_specs(reg: Region) -> list[tuple[str, str, tuple[Any, ...]]]:
    specs: list[tuple[str, str, tuple[Any, ...]]] = []
    for dd in DDS:
        specs.append(("zero", dd, ("detw", 0.0, (0,))))
        specs.append(("zero", dd, ("zze", 0.0, (0, 3), "both")))
        for sg in (20.0, 50.0):
            for w in range(6):
                specs.append((f"detw/wire{w}/sigma{sg}", dd, ("detw", sg, (w,))))
            specs.append((f"detw/allwires/sigma{sg}", dd, ("detw", sg, tuple(range(6)))))
        for edge in reg.edges:
            for scope in ("both", "union"):
                for xi in (-100.0, -50.0, -20.0, 20.0, 50.0, 100.0):
                    specs.append((f"zze/{edge[0]}-{edge[1]}/{scope}/xi{xi}", dd, ("zze", xi, tuple(edge), scope)))
    return specs


def wires_fit_specs(reg: Region) -> list[tuple[str, str, tuple[Any, ...]]]:
    specs: list[tuple[str, str, tuple[Any, ...]]] = []
    for w in range(6):
        for sg in [5.0 * i for i in range(1, 21)]:
            specs.append((f"fit/detw/wire{w}/sigma{sg}", "none", ("detw", sg, (w,))))
    for edge in reg.edges:
        for xi in [5.0 * i for i in range(-20, 21) if i]:
            specs.append((f"fit/zze/{edge[0]}-{edge[1]}/both/xi{xi}", "none", ("zze", xi, tuple(edge), "both")))
            specs.append((f"fit/zze/{edge[0]}-{edge[1]}/union/xi{xi}", "none", ("zze", xi, tuple(edge), "union")))
    return specs


def hardware_fingerprint(chars: list[int]) -> dict[str, dict[str, Any]]:
    """lambda_c of every replica of the three hardware arms of the case, over the supported characters."""
    sign = ideal_sign()
    out: dict[str, dict[str, Any]] = {}
    for arm, run in RUNS.items():
        entry = read_json(LIVE / run / "collect.json")[1]
        plus = np.asarray(entry["measured"][f"{UNIT}_plus"], dtype=float)
        minus = np.asarray(entry["measured"][f"{UNIT}_minus"], dtype=float)
        rows = np.array([lam_vec(p, m, sign, chars) for p, m in zip(plus, minus, strict=True)])
        out[arm] = {
            "rows": rows,
            "mean": rows.mean(axis=0),
            "se": rows.std(axis=0, ddof=1) / math.sqrt(len(rows)),
            "g16": rows[:, chars.index(16)] - rows[:, chars.index(0)],
        }
    return out


def fingerprint_distance(model: np.ndarray, hw_mean: np.ndarray, hw_se: np.ndarray) -> dict[str, float]:
    """rms and chi2 of model minus hardware over the supported characters. The scaled fit multiplies the model by one
    global visibility v = <m, h> / <m, m>, the depolarizing-like loss the single-mechanism models lack."""
    v = float(model @ hw_mean / (model @ model)) if model @ model > 0 else 0.0
    d, ds = model - hw_mean, v * model - hw_mean
    return {
        "rms": float(np.sqrt(np.mean(d**2))),
        "chi2": float(np.sum((d / hw_se) ** 2)),
        "v": v,
        "rms_scaled": float(np.sqrt(np.mean(ds**2))),
        "chi2_scaled": float(np.sum((ds / hw_se) ** 2)),
    }


def build_wires_record() -> dict[str, Any]:
    reg = region(0)
    sign = ideal_sign()
    chars = supported(sign)
    c0, c16 = chars.index(0), chars.index(16)
    idle: dict[str, Any] = {}
    for plus in (False, True):
        win = windows(reg, plus)
        idle[f"plus={plus}"] = {
            "wire_idle_us": {str(q): dec(sum(e - s for s, e in v) * DT * 1e6, 4) for q, v in win.items()},
            "wire_windows": {str(q): len(v) for q, v in win.items()},
            "edge_both_idle_us": {
                f"{a}-{b}": dec(sum(e - s for s, e in intersect(win[a], win[b])) * DT * 1e6, 4) for a, b in reg.edges
            },
            "edge_union_idle_us": {
                f"{a}-{b}": dec(sum(e - s for s, e in merge(win[a] + win[b])) * DT * 1e6, 4) for a, b in reg.edges
            },
            "end_us": dec(reg.end_us(plus), 4),
        }
    hw = hardware_fingerprint(chars)
    table = wires_rows(wires_specs(reg))
    fits = wires_rows(wires_fit_specs(reg))
    for row in table:
        if row["label"] == "zero":
            require(abs(row["lambda_16"] - row["lambda_0"]) < 1e-10, f"noiseless G16 reads {row}")
    base = hw["baseline"]
    rank = []
    for row in fits + [r for r in table if r["dd"] == "none" and r["label"] != "zero"]:
        m = np.asarray(row["lambda"])
        rank.append(
            {
                "label": row["label"],
                "g16": row["lambda"][c16] - row["lambda"][c0],
                "lambda": m,
                **fingerprint_distance(m, base["mean"], base["se"]),
            }
        )
    rank.sort(key=lambda r: r["rms_scaled"])
    per_family: dict[str, Any] = {}
    for r in rank:  # rank is sorted: the first row of each family is its best fit
        per_family.setdefault("/".join(r["label"].split("/")[:3]).replace("fit/", ""), r)

    def compact(r: dict[str, Any]) -> dict[str, Any]:
        return {
            "label": r["label"],
            "g16": dec(r["g16"]),
            "rms_scaled": dec(r["rms_scaled"]),
            "chi2_scaled": dec(r["chi2_scaled"], 4),
            "v": dec(r["v"], 4),
            "lambda": decs(r["lambda"]),
        }

    ideal_fp = fingerprint_distance(np.ones(len(chars)), base["mean"], base["se"])
    return {
        "schema": SCHEMA,
        "mode": "wires",
        "inputs_sha256": input_digests(),
        "phys": reg.phys,
        "edges": [list(e) for e in reg.edges],
        "gauss_hermite_nodes": NODES,
        "supported_characters": chars,
        "idle": idle,
        "hardware": {
            arm: {
                "mean": decs(v["mean"]),
                "se": decs(v["se"]),
                "g16_replicas": decs(v["g16"]),
                "g16_mean": dec(float(v["g16"].mean())),
                "replicas": [decs(row) for row in v["rows"]],
            }
            for arm, v in hw.items()
        },
        "ideal_vs_baseline": {k: dec(v, 4) for k, v in ideal_fp.items()},
        "table": [
            {
                "label": r["label"],
                "dd": r["dd"],
                "g16": dec(r["lambda_16"] - r["lambda_0"]),
                "lambda_0": dec(r["lambda_0"]),
                "lambda_16": dec(r["lambda_16"]),
            }
            for r in table
        ],
        "rank_by_rms_scaled": [compact(r) for r in rank[:40]],
        "best_per_family": {k: compact(v) for k, v in sorted(per_family.items())},
    }


# ---------------------------------------------------------------------------------------------- mode 2: families D to G


_CAL: list[Any] = []


def calibration(reg: Region) -> list[dict[str, Any]]:
    """Per-qubit T1 (us) and readout flip probabilities recorded with the run, never refetched."""
    if not _CAL:
        _CAL.append(read_json(LIVE / RUN / "record.json")["groups"][0]["placed_qubit_calibration"])
    cal = _CAL[0]
    return [
        {
            "local": j,
            "phys": p,
            "T1_us": cal[str(p)]["T1"],
            "p10": cal[str(p)]["prob_meas1_prep0"],
            "p01": cal[str(p)]["prob_meas0_prep1"],
        }
        for j, p in enumerate(reg.phys)
    ]


_AD: dict[float, Any] = {}


def amp_damp(gamma: float) -> Any:
    key = round(gamma, 16)
    if key not in _AD:
        _AD[key] = amplitude_damping_error(gamma).to_instruction()
    return _AD[key]


def build_family(reg: Region, plus: bool, dd: str, mech: tuple[Any, ...]) -> Any:
    ops = gate_ops(reg, plus, dd)
    # Idle windows are those of the undecoupled schedule: the XX pulses play inside them,
    # and static ZZ and T1 act through the pulses.
    dels = [(s, e, qs[0]) for s, e, i, qs in reg.sched(plus, "none") if i.operation.name == "delay" and e > s]
    kind = mech[0]
    items: list[tuple[float, int, str, Any]] = []
    for s, e, inst, qs in ops:
        op, name = inst.operation, inst.operation.name
        extra = None
        if kind == "sxo":
            _, eps, wires, inc_x = mech
            if name == "sx" and qs[0] in wires:
                op = RXGate(math.pi / 2 * (1 + eps))
            elif name == "x" and inc_x and qs[0] in wires:
                op = RXGate(math.pi * (1 + eps))
        elif kind in ("czp", "czp_dec") and name == "cz":
            extra = (kind, mech[1])
        items.append(((s + e) / 2, 0, "g", (op, qs, extra)))
    if kind == "zz" and mech[1] != 0:
        _, xi, scope = mech
        edges: list[tuple[int, ...]]
        if scope == "wire4":
            edges = [(a, b) for a, b in reg.edges if BIT4 in (a, b)]
            ivs = {ed: merge([(s, e) for s, e, q in dels if q == BIT4]) for ed in edges}
        else:
            edges = list(reg.edges)
            ivs = {(a, b): merge([(s, e) for s, e, q in dels if q in (a, b)]) for a, b in edges}
        for a, b in edges:
            mids = [(s + e) / 2 for s, e, i, qs in ops if a in qs or b in qs]
            for w in ivs[(a, b)]:
                for u, v in segments(w, mids):
                    items.append(((u + v) / 2, 1, "zz", (2 * math.pi * xi * KHZ * (v - u) * DT, a, b)))
    elif kind == "t1":
        t1 = mech[2]
        for s, e, q in dels:
            mids = [(s2 + e2) / 2 for s2, e2, i, qs in ops if q in qs]
            for u, v in segments((s, e), mids):
                items.append(((u + v) / 2, 1, "ad", (1 - math.exp(-(v - u) * DT / (t1[q] * mech[1])), q)))
    items.sort(key=lambda r: (r[0], r[1]))
    qc = QuantumCircuit(6)
    for _, _, tag, p in items:
        if tag == "g":
            qc.append(p[0], p[1])
            if p[2] is not None and p[2][0] == "czp":
                qc.cp(p[2][1], p[1][0], p[1][1])
            elif p[2] is not None:  # control: cp(d) = rz(d/2) x rz(d/2) . rzz(-d/2) up to a global phase
                qc.rz(p[2][1] / 2, p[1][0])
                qc.rz(p[2][1] / 2, p[1][1])
                qc.rzz(-p[2][1] / 2, p[1][0], p[1][1])
        elif tag == "zz":
            qc.rzz(p[0], p[1], p[2])
        else:
            qc.append(amp_damp(p[0]), [p[1]])
    return qc


def confuse(p: np.ndarray, p10: Any, p01: Any) -> np.ndarray:
    """Exact readout channel on a 64-outcome law: bit j flips 0 to 1 with p10[j] and 1 to 0 with p01[j]."""
    t = np.asarray(p, dtype=float).reshape((2,) * 6)  # axis a carries bit 5 - a
    for j in range(6):
        ax = 5 - j
        m = np.array([[1 - p10[j], p01[j]], [p10[j], 1 - p01[j]]])
        t = np.moveaxis(np.tensordot(m, t, axes=([1], [ax])), 0, ax)
    return t.reshape(64)


_BASE: dict[tuple[bool, str], np.ndarray] = {}


def family_law(plus: bool, dd: str, mech: tuple[Any, ...]) -> np.ndarray:
    reg = region(0)
    if mech[0] == "ro":
        key = (plus, dd)
        if key not in _BASE:
            _BASE[key] = run_aer(build_family(reg, plus, dd, ("none",)))
        return confuse(_BASE[key], mech[1], mech[2])
    return run_aer(build_family(reg, plus, dd, mech))


def family_gap(dd: str, mech: tuple[Any, ...]) -> dict[str, Any]:
    sign = ideal_sign()
    chars = supported(sign)
    pl, mi = family_law(True, dd, mech), family_law(False, dd, mech)
    lv = lam_vec(pl, mi, sign, chars)
    l0, l16 = lv[chars.index(0)], lv[chars.index(16)]
    return {
        "dd": dd,
        "lambda_0": l0,
        "lambda_16": l16,
        "g16": l16 - l0,
        "norm_err": float(max(abs(pl.sum() - 1), abs(mi.sum() - 1))),
    }


def family_task(spec: tuple[str, str, tuple[Any, ...]]) -> dict[str, Any]:
    label, dd, mech = spec
    row = family_gap(dd, mech)
    row["label"] = label
    row["mech"] = describe(mech)
    return row


def describe(mech: tuple[Any, ...]) -> str:
    """The scalar parameters of a mechanism as text; the per-qubit calibration tables stay out of the record."""
    parts = []
    for x in mech:
        if isinstance(x, tuple):
            if all(isinstance(i, int) for i in x):
                parts.append("w" + ",".join(str(i) for i in x))
        else:
            parts.append(str(x))
    return "/".join(parts)


def asym(base: float, d: float) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """Bit-4 qubit alone: P(0|1) - P(1|0) = d with the smaller of the two equal to base; every other wire ideal."""
    q10, q01 = [0.0] * 6, [0.0] * 6
    q10[BIT4], q01[BIT4] = (base, base + d) if d >= 0 else (base - d, base)
    return tuple(q10), tuple(q01)


def family_tables(reg: Region) -> tuple[list[dict[str, Any]], tuple[float, ...], tuple[float, ...], tuple[float, ...]]:
    cal = calibration(reg)
    t1 = tuple(c["T1_us"] * 1e-6 for c in cal)
    p10 = tuple(c["p10"] for c in cal)
    p01 = tuple(c["p01"] for c in cal)
    return cal, t1, p10, p01


def family_specs(reg: Region) -> list[tuple[str, str, tuple[Any, ...]]]:
    cal, t1, p10, p01 = family_tables(reg)
    allw = tuple(range(6))
    specs: list[tuple[str, str, tuple[Any, ...]]] = []
    for dd in DDS:
        specs += [
            ("zero/none", dd, ("none",)),
            ("zero/zz", dd, ("zz", 0.0, "all")),
            ("zero/ro", dd, ("ro", (0.0,) * 6, (0.0,) * 6)),
            ("zero/sxo", dd, ("sxo", 0.0, allw, True)),
            ("zero/czp", dd, ("czp", 0.0)),
            ("ctrl/czp_direct", dd, ("czp", 0.05)),
            ("ctrl/czp_decomposed", dd, ("czp_dec", 0.05)),
            ("zero/t1inf", dd, ("t1", 1e12, t1)),
            ("ctrl/wire4_zz100", dd, ("zz", 100.0, "wire4")),
            ("D/zz100_all_edges", dd, ("zz", 100.0, "all")),
        ]
        for xi in (-100, -50, -20, 20, 50, 100):
            specs.append(("D", dd, ("zz", float(xi), "all")))
        specs.append(("E/calibrated", dd, ("ro", p10, p01)))
        for base_name, base in (("base0", 0.0), ("base_cal117", cal[BIT4]["p10"])):
            for d in (-0.05, -0.03, -0.01, 0.01, 0.03, 0.05):
                q10, q01 = asym(base, d)
                specs.append((f"E/asym_{base_name}/d{d}", dd, ("ro", q10, q01)))
        specs += [("F/calibrated", dd, ("t1", 1.0, t1)), ("F/half", dd, ("t1", 0.5, t1))]
        for eps in (-0.02, -0.01, 0.01, 0.02):
            specs.append((f"G/sx_all/eps{eps}", dd, ("sxo", eps, allw, False)))
            specs.append((f"G/sx+x_all/eps{eps}", dd, ("sxo", eps, allw, True)))
            for w in range(6):
                specs.append((f"G/sx_wire{w}/eps{eps}", dd, ("sxo", eps, (w,), False)))
                specs.append((f"G/sx+x_wire{w}/eps{eps}", dd, ("sxo", eps, (w,), True)))
        for dl in (-0.05, 0.05):
            specs.append((f"G/cz_phase/delta{dl}", dd, ("czp", dl)))
    return specs


def scan_builders(reg: Region) -> dict[str, tuple[Any, list[float], str]]:
    cal, t1, p10, p01 = family_tables(reg)
    allw = tuple(range(6))

    def ro(base: float) -> Any:
        return lambda x: ("ro", *asym(base, x))

    return {
        "D": (lambda x: ("zz", x, "all"), [2.5 * i for i in range(-80, 81)], "kHz xi"),
        "E_base0": (ro(0.0), [0.01 * i for i in range(-30, 31)], "P(0|1)-P(1|0) on bit 4, smaller error 0"),
        "E_cal117": (
            ro(cal[BIT4]["p10"]),
            [0.01 * i for i in range(-30, 31)],
            "P(0|1)-P(1|0) on bit 4, smaller error at calibration",
        ),
        "F": (
            lambda x: ("t1", x, t1),
            [1.0, 0.5, 0.25, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001],
            "T1 scale on every wire",
        ),
        "G_sx": (
            lambda x: ("sxo", x, allw, False),
            [0.0025 * i for i in range(-40, 41)],
            "sx over-rotation fraction, all wires",
        ),
        "G_sx+x": (
            lambda x: ("sxo", x, allw, True),
            [0.0025 * i for i in range(-40, 41)],
            "sx and x over-rotation fraction, all wires",
        ),
        "G_cz": (lambda x: ("czp", x), [0.0025 * i for i in range(-40, 41)], "cz conditional-phase error rad"),
    }


EXTEND_TARGETS = {"-0.126": -0.126, "-0.165": -0.165}


def root_task(job: tuple[str, str, float, float, float]) -> dict[str, Any]:
    name, tname, target, a, b = job
    build = scan_builders(region(0))[name][0]
    logx = name == "F"

    def f(u: float) -> float:
        return family_gap("none", build(10**u if logx else u))["g16"] - target

    lo, hi = (math.log10(a), math.log10(b)) if logx else (a, b)
    u = brentq(f, lo, hi, xtol=1e-9, rtol=1e-10)
    x = 10**u if logx else u
    m = build(x)
    return {
        "family": name,
        "target": tname,
        "strength": x,
        "g16_none": family_gap("none", m)["g16"],
        "g16_all": family_gap("all", m)["g16"],
    }


def build_extend_record() -> dict[str, Any]:
    reg = region(0)
    cal = calibration(reg)
    table = ordered_map(family_task, family_specs(reg), min_items=1)
    builders = scan_builders(reg)
    scan_jobs = [(n, x, dd) for n, (build, grid, _) in builders.items() for x in grid for dd in DDS]
    values = ordered_map(
        family_task, [(f"scan/{n}/{x!r}", dd, builders[n][0](x)) for n, x, dd in scan_jobs], min_items=1
    )
    scan: dict[str, dict[float, dict[str, float]]] = {}
    for (n, x, dd), v in zip(scan_jobs, values, strict=True):
        scan.setdefault(n, {}).setdefault(x, {})[dd] = v["g16"]
    jobs = []
    for n, (_, grid, _) in builders.items():
        for tname, target in EXTEND_TARGETS.items():
            for a, b in zip(grid[:-1], grid[1:], strict=True):
                if (scan[n][a]["none"] - target) * (scan[n][b]["none"] - target) < 0:
                    jobs.append((n, tname, target, a, b))
    roots = ordered_map(root_task, jobs, min_items=1)
    extremes = {}
    for n, d in scan.items():
        for dd in DDS:
            vals = {x: d[x][dd] for x in d}
            lo, hi = min(vals, key=vals.__getitem__), max(vals, key=vals.__getitem__)
            extremes[f"{n}/{dd}"] = {
                "min_g16": dec(vals[lo]),
                "at_min": repr(lo),
                "max_g16": dec(vals[hi]),
                "at_max": repr(hi),
            }
    for row in table:
        if row["label"].startswith("zero"):
            require(abs(row["g16"]) < 1e-10, f"noiseless family row {row['label']} reads {row['g16']}")
    return {
        "schema": SCHEMA,
        "mode": "extend",
        "inputs_sha256": input_digests(),
        "phys": reg.phys,
        "edges": [list(e) for e in reg.edges],
        "calibration": [
            {
                "local": c["local"],
                "phys": c["phys"],
                "T1_us": dec(c["T1_us"], 3),
                "p10": dec(c["p10"], 5),
                "p01": dec(c["p01"], 5),
            }
            for c in cal
        ],
        "table": [
            {
                "label": r["label"],
                "dd": r["dd"],
                "mech": r["mech"],
                "g16": dec(r["g16"]),
                "lambda_0": dec(r["lambda_0"]),
                "lambda_16": dec(r["lambda_16"]),
            }
            for r in table
        ],
        "scan_units": {n: u for n, (_, _, u) in builders.items()},
        "scan": {n: {repr(x): {dd: dec(v) for dd, v in d[x].items()} for x in sorted(d)} for n, d in scan.items()},
        "roots": [
            {
                "family": r["family"],
                "target": r["target"],
                "strength": dec(r["strength"], 6),
                "g16_none": dec(r["g16_none"]),
                "g16_all": dec(r["g16_all"]),
            }
            for r in roots
        ],
        "extremes": extremes,
    }


# ----------------------------------------------------------------------------- modes 3 and 4: held-out fits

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


def starts_k(p: int) -> list[np.ndarray]:
    """Fixed starts of the kHz block: zero, then +-s on every wire, alternating, and +-s on every edge."""
    out = [np.zeros(p)]
    for s in (15.0, 40.0):
        for sg in (1.0, -1.0):
            t = np.zeros(p)
            t[:6] = sg * s
            out.append(t)
        t = np.zeros(p)
        t[:6] = [s * (-1.0) ** q for q in range(6)]
        out.append(t)
        for sg in (1.0, -1.0):
            t = np.zeros(p)
            t[6:] = sg * s
            out.append(t)
    return out


def starts_c(p: int) -> list[np.ndarray]:
    """Fixed starts of the CZ-phase block: zero; +-s on every edge and alternating, s = 0.02, 0.06, 0.2 rad; then, for
    s = 0.1, 0.3, 0.6, 1.0 rad, each edge alone at +-s, both alternations and +-s on every edge."""
    out = [np.zeros(p)]
    for s in (0.02, 0.06, 0.2):
        out += [np.full(p, s), np.full(p, -s), np.array([s * (-1.0) ** e for e in range(p)])]
    for s in (0.1, 0.3, 0.6, 1.0):
        for e in range(p):
            for sg in (1.0, -1.0):
                t = np.zeros(p)
                t[e] = sg * s
                out.append(t)
        alt = np.array([s * (-1.0) ** e for e in range(p)])
        out += [alt, -alt, np.full(p, s), np.full(p, -s)]
    return out


class Model:
    """One fitted model: which parameter blocks it carries and its bounds, scales and start list."""

    def __init__(self, name: str, kinds: str, n_edges: int, c_bound: float) -> None:
        self.name, self.kinds = name, kinds
        self.pk = 6 + n_edges if "k" in kinds else 0
        self.pc = n_edges if "c" in kinds else 0
        self.p = self.pk + self.pc
        self.lo = np.r_[-K_BOUND * np.ones(self.pk), -c_bound * np.ones(self.pc), 0.0]
        self.hi = np.r_[K_BOUND * np.ones(self.pk), c_bound * np.ones(self.pc), 1.0]
        self.scale = np.r_[20.0 * np.ones(self.pk), 0.05 * np.ones(self.pc), 0.2]

    def starts(self, extra: list[np.ndarray]) -> list[np.ndarray]:
        """The fixed start list, clipped into the bounds and without repeats (a tight bound folds starts together)."""
        k = starts_k(self.pk) if self.pk else [np.zeros(0)]
        c = starts_c(self.pc) if self.pc else [np.zeros(0)]
        if self.pk and self.pc:
            raw = [np.r_[t, np.zeros(self.pc)] for t in k] + extra
        else:
            raw = (k if self.pk else c) + extra
        out: list[np.ndarray] = []
        seen: set[bytes] = set()
        for t in raw:
            t = np.clip(t, self.lo[: self.p], self.hi[: self.p])
            if t.tobytes() not in seen:
                seen.add(t.tobytes())
                out.append(t)
        return out


def fit_start(model: Model, progs: dict[bool, Prog], h: np.ndarray, th0: np.ndarray) -> dict[str, Any]:
    """One least_squares start of one model on one contrast, with the termination state it ended in."""

    def resid(z: np.ndarray) -> np.ndarray:
        return z[model.p] * contrast(progs, z[: model.p]) - h

    r = least_squares(
        resid,
        np.r_[th0, 0.5],
        bounds=(model.lo, model.hi),
        method="trf",
        x_scale=model.scale,
        diff_step=1e-5,
        max_nfev=MAX_NFEV,
        ftol=1e-10,
        xtol=1e-10,
        gtol=1e-10,
    )
    return {
        "theta": r.x[: model.p],
        "v": float(r.x[model.p]),
        "rss": float(2 * r.cost),
        "status": int(r.status),  # 0 evaluation limit, 1 gtol, 2 ftol, 3 xtol, 4 ftol and xtol
        "nfev": int(r.nfev),
        "optimality": float(r.optimality),
        "success": bool(r.success),
    }


class Lazy(dict[Any, Any]):
    """A dict that builds a missing entry on first use."""

    def __init__(self, build: Any) -> None:
        super().__init__()
        self.build = build

    def __missing__(self, key: Any) -> Any:
        self[key] = self.build(key)
        return self[key]


class RegionData:
    """One replica region with the laws, ideal contrasts and hardware contrasts of the five units. The fused programs
    of a model are built on first use."""

    def __init__(self, r: int) -> None:
        self.r = r
        circ = circuits()
        ideal = {m.name: np.asarray(m.ideal, dtype=float) for m in pck.pathion_complex_kernel_map_group().members}
        collected = read_json(LIVE / RUN / "collect.json")[1]["measured"]
        self.reg: dict[str, Region] = {}
        self.kappa: dict[str, list[int]] = {}
        self.ideal: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        self.c0: dict[str, np.ndarray] = {}
        self.sign: dict[str, np.ndarray] = {}
        self.hw: dict[str, np.ndarray] = {}
        phys_ref: list[int] | None = None
        eidx: dict[tuple[int, int], int] = {}
        for u in UNITS:
            reg = Region(r, circ[f"{u}_minus"], circ[f"{u}_plus"])
            if phys_ref is None:
                phys_ref = reg.phys
                eidx = {(min(e), max(e)): i for i, e in enumerate(reg.edges)}
            require(sorted(reg.phys) == sorted(phys_ref), f"unit {u} has another region than {UNIT}")
            self.kappa[u] = [phys_ref.index(p) for p in reg.phys]
            self.reg[u] = reg
            ip, im = ideal[f"{u}_plus"], ideal[f"{u}_minus"]
            self.ideal[u] = (ip, im)
            self.c0[u] = np.asarray(pkm.output_contrast(ip, im))
            self.sign[u] = np.sign(self.c0[u])
            pl = np.asarray(collected[f"{u}_plus"][r], dtype=float)
            mi = np.asarray(collected[f"{u}_minus"][r], dtype=float)
            self.hw[u] = np.asarray(pkm.output_contrast(pl, mi))
        require(phys_ref is not None, "no unit")
        self.phys = phys_ref
        self.eidx = eidx
        self.n_edges = len(eidx)
        self.progs: dict[str, dict[str, dict[bool, Prog]]] = Lazy(
            lambda model: {
                u: {plus: Prog(self.reg[u], plus, self.kappa[u], eidx, KINDS[model]) for plus in (True, False)}
                for u in UNITS
            }
        )
        # the fit unit under XX on every qubit: the same parameters, the pulses cut every idle window
        self.progs_xx: dict[str, dict[bool, Prog]] = Lazy(
            lambda model: {
                plus: Prog(self.reg[UNIT], plus, self.kappa[UNIT], eidx, KINDS[model], "all") for plus in (True, False)
            }
        )


_RD: dict[int, RegionData] = {}


def region_data(r: int) -> RegionData:
    """The region's data of this process; one region is held at a time, since the fused programs are large."""
    if r not in _RD:
        _RD.clear()
        _RD[r] = RegionData(r)
    return _RD[r]


# ---------------------------------------------------------------------------------------------- fit scenarios

V_GOOD = 0.65
V_BAD = 0.6
SCENARIOS = ("hardware", "good:M1", "good:M2", "bad", "corner")


def theta_corner(p: int, r: int) -> np.ndarray:
    """A synthetic M1 truth beyond the bound: wire 2 at +140 kHz and edge 1 at -130 kHz, the rest as theta_k_true."""
    t = theta_k_true(p, r)
    t[2], t[6 + 1] = 1.4 * K_BOUND, -1.3 * K_BOUND
    return t


_H: dict[tuple[int, str], dict[str, np.ndarray]] = {}


def scenario_h(d: RegionData, scenario: str) -> dict[str, np.ndarray]:
    """The contrast of every unit that a scenario fits and scores: the hardware, or synthetic data of a known cause."""
    key = (d.r, scenario)
    if key not in _H:
        n_e = d.n_edges
        if scenario == "hardware":
            h = d.hw
        elif scenario in ("good:M1", "good:M2", "corner"):
            gen = "M2" if scenario == "good:M2" else "M1"
            if scenario == "corner":
                truth = theta_corner(6 + n_e, d.r)
            else:
                truth = theta_k_true(6 + n_e, d.r) if gen == "M1" else theta_c_true(n_e, d.r)
            h = {u: V_GOOD * contrast(d.progs[gen][u], truth) for u in UNITS}
        elif scenario == "bad":
            # the ideal contrast plus a perturbation that differs per unit, so nothing fitted on one unit transfers
            h = {
                u: V_BAD * d.c0[u] + 0.03 * np.sin(1.7 * np.arange(32) + 0.9 * i + 0.37 * d.r)
                for i, u in enumerate(UNITS)
            }
        else:
            raise RuntimeError(f"unknown scenario {scenario}")
        _H[key] = h
    return _H[key]


Request = tuple[int, str, float, tuple[str, ...]]  # region, scenario, M2 and M3 phase bound (rad), models to fit


def region_edges(r: int) -> int:
    return region_data(r).n_edges


def fit_job(job: tuple[int, str, str, float, np.ndarray]) -> dict[str, Any]:
    """One start of one model: the unit of work of every fit."""
    r, scenario, name, c_bound, th0 = job
    d = region_data(r)
    model = Model(name, KINDS[name], d.n_edges, c_bound)
    return fit_start(model, d.progs[name][UNIT], scenario_h(d, scenario)[UNIT], th0)


def fit_requests(requests: list[Request]) -> list[dict[str, list[dict[str, Any]]]]:
    """The fits of every requested model, best residual first. Every start of every request is one pool item (the
    complete (region, model, start) list), and the reduction per region and model runs in start order. M3 starts from
    the best M1 and M2 fits, so it runs as a second map. A start shared by two requests runs once."""
    regions = sorted({r for r, _, _, _ in requests})
    n_edges = dict(zip(regions, ordered_map(region_edges, regions, min_items=1), strict=True))
    fits: list[dict[str, list[dict[str, Any]]]] = [{} for _ in requests]

    def stage(entries: list[tuple[int, str, list[np.ndarray]]]) -> None:
        entries = sorted(entries, key=lambda e: requests[e[0]][0])  # a worker meets one region at a time
        index: dict[tuple[Any, ...], int] = {}
        jobs: list[tuple[int, str, str, float, np.ndarray]] = []
        keyed: list[list[int]] = []
        for i, name, starts in entries:
            r, scenario, c_bound, _ = requests[i]
            row = []
            for th0 in starts:
                key = (r, scenario, name, 0.0 if name == "M1" else c_bound, th0.tobytes())
                if key not in index:
                    index[key] = len(jobs)
                    jobs.append((r, scenario, name, c_bound, th0))
                row.append(index[key])
            keyed.append(row)
        results = ordered_map(fit_job, jobs, min_items=1)
        for (i, name, _), row in zip(entries, keyed, strict=True):
            fits[i][name] = sorted((results[j] for j in row), key=lambda f: f["rss"])

    def model_of(i: int, name: str) -> Model:
        r, _, c_bound, _ = requests[i]
        return Model(name, KINDS[name], n_edges[r], c_bound)

    stage(
        [(i, name, model_of(i, name).starts([])) for i, req in enumerate(requests) for name in req[3] if name != "M3"]
    )
    third = []
    for i, req in enumerate(requests):
        if "M3" in req[3]:
            n_e = n_edges[req[0]]
            b1, b2 = fits[i]["M1"][0]["theta"], fits[i]["M2"][0]["theta"]
            third.append((i, "M3", model_of(i, "M3").starts([np.r_[b1, b2], np.r_[np.zeros(6 + n_e), b2]])))
    stage(third)
    return fits


def evaluate_models(
    d: RegionData, h_by: dict[str, np.ndarray], fits: dict[str, list[dict[str, Any]]]
) -> dict[str, Any]:
    """Score every unit of the best fit of each model with the parameters frozen."""
    h = h_by[UNIT]
    v0 = vproj(d.c0[UNIT], h)
    out: dict[str, Any] = {"V0": v0, "models": {}}
    for name, fl in fits.items():
        best = fl[0]
        require(best["success"], f"the selected {name} fit ends unsuccessfully: {best['status']} after {best['nfev']}")
        near = [f for f in fl if f["rss"] <= 1.05 * best["rss"] + 1e-12]
        units = {}
        for u in UNITS:
            pred = best["v"] * contrast(d.progs[name][u], best["theta"])
            units[u] = {**score(pred, h_by[u]), "g16": g16_of(pred, d.sign[u])}
        spread = {}
        for u in HELD:
            rs = [float(np.sum((f["v"] * contrast(d.progs[name][u], f["theta"]) - h_by[u]) ** 2)) for f in near]
            spread[u] = (min(rs), max(rs))
        out["models"][name] = {
            "theta": best["theta"],
            "v": best["v"],
            "fit_rss": best["rss"],
            "n_near": len(near),
            "units": units,
            "spread": spread,
            "g16_xx": g16_of(best["v"] * contrast(d.progs_xx[name], best["theta"]), d.sign[UNIT]),
            "g16_xx_unit_visibility": g16_of(contrast(d.progs_xx[name], best["theta"]), d.sign[UNIT]),
            "convergence": {
                "status": best["status"],
                "success": best["success"],
                "nfev": best["nfev"],
                "optimality": best["optimality"],
                "n_starts": len(fl),
                "n_starts_at_limit": sum(1 for f in fl if f["status"] == 0),
            },
        }
    out["M0"] = {u: {**score(v0 * d.c0[u], h_by[u]), "g16": g16_of(v0 * d.c0[u], d.sign[u])} for u in UNITS}
    out["hw"] = {u: {"g16": g16_of(h_by[u], d.sign[u])} for u in UNITS}
    return out


def evaluate_job(job: tuple[int, str, tuple[str, ...], dict[str, list[dict[str, Any]]]]) -> dict[str, Any]:
    r, scenario, _, fits = job
    d = region_data(r)
    h_by = scenario_h(d, scenario)
    res = evaluate_models(d, h_by, fits)
    res["region"] = r
    res["phys"] = d.phys
    res["edges"] = [list(e) for e in d.reg[UNIT].edges]
    res["cz"] = {u: d.reg[u].n_cz for u in UNITS}
    if scenario == "corner":  # the residual of the truth moved onto the bound, for the corner control
        clipped = np.clip(theta_corner(6 + d.n_edges, r), -K_BOUND, K_BOUND)
        res["corner_clipped_truth_rss"] = float(
            np.sum((V_GOOD * contrast(d.progs["M1"][UNIT], clipped) - h_by[UNIT]) ** 2)
        )
        res["corner_truth"] = theta_corner(6 + d.n_edges, r)
    return res


def fit_and_evaluate(requests: list[Request]) -> list[dict[str, Any]]:
    fits = fit_requests(requests)
    jobs = [(r, scenario, names, fits[i]) for i, (r, scenario, _, names) in enumerate(requests)]
    return ordered_map(evaluate_job, jobs, min_items=1)


def param_names(phys: list[int], edges: list[list[int]]) -> dict[str, list[str]]:
    wires = [f"D{phys[q]}" for q in range(6)]
    zz = [f"Z{phys[a]}-{phys[b]}" for a, b in edges]
    return {
        "M1": wires + zz,
        "M2": [f"C{phys[a]}-{phys[b]}" for a, b in edges],
        "M3": wires + zz + [f"C{phys[a]}-{phys[b]}" for a, b in edges],
    }


def region_record(res: dict[str, Any]) -> dict[str, Any]:
    names = param_names(res["phys"], res["edges"])
    models: dict[str, Any] = {}
    for name, m in res["models"].items():
        kh = 6 + len(res["edges"]) if name != "M2" else 0
        theta = {
            n: dec(float(t), 4 if i < kh else 6) for i, (n, t) in enumerate(zip(names[name], m["theta"], strict=True))
        }
        models[name] = {
            "theta": theta,
            "v": dec(m["v"], 4),
            "fit_rss": dec(m["fit_rss"]),
            "n_near_degenerate": m["n_near"],
            "units": {
                u: {"rss": dec(x["rss"]), "r2": dec(x["r2"]), "g16": None if x["g16"] is None else dec(x["g16"])}
                for u, x in m["units"].items()
            },
            "near_spread_rss": {u: [dec(lo), dec(hi)] for u, (lo, hi) in m["spread"].items()},
            "g16_under_xx": dec(m["g16_xx"]),
            "g16_under_xx_unit_visibility": dec(m["g16_xx_unit_visibility"]),
            "convergence": {
                "status": m["convergence"]["status"],
                "success": m["convergence"]["success"],
                "nfev": m["convergence"]["nfev"],
                "optimality": f"{m['convergence']['optimality']:.2e}",
                "n_starts": m["convergence"]["n_starts"],
                "n_starts_at_limit": m["convergence"]["n_starts_at_limit"],
            },
        }
    return {
        "region": res["region"],
        "phys": res["phys"],
        "edges": res["edges"],
        "cz": res["cz"],
        "V0": dec(res["V0"], 4),
        "M0": {u: {"rss": dec(x["rss"]), "r2": dec(x["r2"])} for u, x in res["M0"].items()},
        "hardware_g16": {u: None if x["g16"] is None else dec(x["g16"]) for u, x in res["hw"].items()},
        "models": models,
    }


def regions_where(results: list[dict[str, Any]], better: str, worse: str, units: list[str]) -> list[int]:
    """Regions where the summed squared residual of units under model 'better' is below that under 'worse'."""

    def total(res: dict[str, Any], name: str) -> float:
        src = res["M0"] if name == "M0" else res["models"][name]["units"]
        return float(sum(src[u]["rss"] for u in units))

    return [res["region"] for res in results if total(res, better) < total(res, worse)]


def bound_binding(results: list[dict[str, Any]], name: str, bound: float, block: str) -> int:
    count = 0
    for res in results:
        if name not in res["models"]:
            continue
        theta = res["models"][name]["theta"]
        n_k = 6 + len(res["edges"]) if name != "M2" else 0
        part = theta[:n_k] if block == "k" else theta[n_k:]
        count += int(len(part) > 0 and float(np.max(np.abs(part))) >= bound - 1e-6)
    return count


def convergence_counts(results: list[dict[str, Any]], name: str) -> dict[str, int]:
    """How the selected fits of one model ended: the least_squares status of the best start of every region."""
    conv = [res["models"][name]["convergence"] for res in results if name in res["models"]]
    return {
        "selected_fits": len(conv),
        "selected_at_evaluation_limit": sum(1 for c in conv if c["status"] == 0),
        "selected_unsuccessful": sum(1 for c in conv if not c["success"]),
        "selected_max_nfev": max(c["nfev"] for c in conv),
        "starts": sum(c["n_starts"] for c in conv),
        "starts_at_evaluation_limit": sum(c["n_starts_at_limit"] for c in conv),
    }


def oos_summary(
    primary: list[dict[str, Any]], tight: list[dict[str, Any]], hardware: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    wins: dict[str, Any] = {}
    for u in HELD:
        wins[u] = {
            "M1_beats_M0": regions_where(primary, "M1", "M0", [u]),
            "M2_beats_M0": regions_where(primary, "M2", "M0", [u]),
            "M3_beats_M0": regions_where(primary, "M3", "M0", [u]),
            "M1_beats_M2": regions_where(primary, "M1", "M2", [u]),
            "M2_beats_M1": regions_where(primary, "M2", "M1", [u]),
        }
    twin_m2_worse = regions_where(primary, "M1", "M2", TWINS)
    twin_m2_worse_tight = regions_where(tight, "M1", "M2", TWINS)
    parity = [
        res["region"]
        for res in primary
        if res["models"]["M2"]["units"][UNIT]["r2"] >= res["models"]["M1"]["units"][UNIT]["r2"] - 0.05
    ]
    parity_tight = [
        res["region"]
        for res in tight
        if res["models"]["M2"]["units"][UNIT]["r2"] >= res["models"]["M1"]["units"][UNIT]["r2"] - 0.05
    ]
    g16: dict[str, Any] = {}
    for u in UNITS:
        row: dict[str, Any] = {}
        for name in ("M0", "M1", "M2", "M3"):
            agree, errs = 0, []
            for res in primary:
                hw = res["hw"][u]["g16"]
                md = res["M0"][u]["g16"] if name == "M0" else res["models"][name]["units"][u]["g16"]
                if hw is None or md is None:
                    continue
                agree += int((hw > 0) == (md > 0) and abs(hw) > SIGN_ZERO and abs(md) > SIGN_ZERO)
                errs.append(abs(hw - md))
            row[name] = {
                "sign_agree": agree,
                "of": len(errs),
                "mean_abs_error": dec(float(np.mean(errs))) if errs else None,
            }
        g16[u] = row
    xx = {
        name: dec(float(np.mean([res["models"][name]["g16_xx"] for res in primary])), 4) for name in ("M1", "M2", "M3")
    }
    xx_unit = {
        name: dec(float(np.mean([res["models"][name]["g16_xx_unit_visibility"] for res in primary])), 4)
        for name in ("M1", "M2", "M3")
    }
    return {
        "xx_arm_g16": {
            "model_mean_over_regions_scaled_by_fitted_visibility": xx,
            "model_mean_over_regions_unit_visibility": xx_unit,
            "hardware_baseline_mean": dec(float(hardware["baseline"]["g16"].mean()), 4),
            "hardware_dd_xx_mean": dec(float(hardware["dd_xx"]["g16"].mean()), 4),
            "hardware_dd_xx_twirl_mean": dec(float(hardware["dd_xx_twirl"]["g16"].mean()), 4),
        },
        "wins_by_held_out_unit": wins,
        "twin_loss": {"regions_M2_worse_than_M1": twin_m2_worse, "count": len(twin_m2_worse)},
        "fit_parity": {"regions_M2_within_0.05_r2_of_M1": parity, "count": len(parity)},
        "prediction": {
            "fit_parity_holds": len(parity) >= 5,
            "twin_loss_holds": len(twin_m2_worse) >= 5,
            "holds": len(parity) >= 5 and len(twin_m2_worse) >= 5,
        },
        "tight_bound_0.25_rad": {
            "regions_M2_worse_than_M1_on_twins": twin_m2_worse_tight,
            "regions_M2_within_0.05_r2_of_M1": parity_tight,
            "M2_beats_M0_by_unit": {u: regions_where(tight, "M2", "M0", [u]) for u in HELD},
        },
        "bound_binding_regions": {
            "M1_kHz_at_100": bound_binding(primary, "M1", K_BOUND, "k"),
            "M3_kHz_at_100": bound_binding(primary, "M3", K_BOUND, "k"),
            "M2_rad_at_pi": bound_binding(primary, "M2", C_BOUND, "c"),
            "M3_rad_at_pi": bound_binding(primary, "M3", C_BOUND, "c"),
            "M2_rad_at_0.25_tight": bound_binding(tight, "M2", C_BOUND_TIGHT, "c"),
        },
        "g16_against_hardware": g16,
        "convergence": {
            "M1": convergence_counts(primary, "M1"),
            "M2": convergence_counts(primary, "M2"),
            "M3": convergence_counts(primary, "M3"),
            "M2_tight": convergence_counts(tight, "M2"),
        },
    }


def build_oos_record() -> dict[str, Any]:
    requests: list[Request] = [(r, "hardware", C_BOUND, ("M1", "M2", "M3")) for r in range(8)]
    requests += [(r, "hardware", C_BOUND_TIGHT, ("M1", "M2")) for r in range(8)]
    results = fit_and_evaluate(requests)
    primary, tight = results[:8], results[8:]
    return {
        "schema": SCHEMA,
        "mode": "oos",
        "inputs_sha256": input_digests(),
        "fit_unit": UNIT,
        "held_out_units": HELD,
        "bounds": {"kHz": dec(K_BOUND, 1), "M2_M3_rad": dec(C_BOUND), "M2_rad_tight": dec(C_BOUND_TIGHT)},
        "max_nfev": MAX_NFEV,
        "regions": [region_record(r) for r in primary],
        "regions_tight_bound_M2": [region_record(r) for r in tight],
        "summary": oos_summary(primary, tight, hardware_fingerprint(supported(ideal_sign()))),
    }


# ---------------------------------------------------------------------------------------------- records


def holds_float(value: Any) -> bool:
    if isinstance(value, float):
        return True
    if isinstance(value, dict):
        return any(holds_float(v) for v in value.values())
    if isinstance(value, list):
        return any(holds_float(v) for v in value)
    return False


def render(record: dict[str, Any]) -> str:
    require(not holds_float(record), "a record holds a JSON float")
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


BUILDERS = {"wires.json": build_wires_record, "extend.json": build_extend_record, "oos.json": build_oos_record}


def build_records() -> dict[str, str]:
    out = {}
    for name, builder in BUILDERS.items():
        t0 = time.time()
        out[name] = render(builder())
        print(f"{name}: {len(out[name])} bytes, {time.time() - t0:.1f} s", file=sys.stderr)
    return out


# ---------------------------------------------------------------------------------------------- controls


def theta_k_true(p: int, r: int) -> np.ndarray:
    t = np.zeros(p)
    t[:6] = 25.0 * np.cos(1.3 * np.arange(6) + 0.4 + 0.3 * r)
    t[6:] = 20.0 * np.sin(2.1 * np.arange(p - 6) + 0.3 + 0.2 * r)
    return t


def theta_c_true(p: int, r: int) -> np.ndarray:
    return np.asarray(0.08 * np.sin(1.9 * np.arange(p) + 0.5 + 0.2 * r))


def theta_kc_true(n_e: int, r: int) -> np.ndarray:
    return np.r_[theta_k_true(6 + n_e, r), theta_c_true(n_e, r)]


def control_region(r: int) -> dict[str, Any]:
    """Controls of one region without a fit; each require() raises on failure and the returned maxima are printed by
    --self-test. The fit controls of every region run through fit_and_evaluate."""
    d = region_data(r)
    n_e = d.n_edges
    out: dict[str, Any] = {"region": r}
    zero = {"M1": np.zeros(6 + n_e), "M2": np.zeros(n_e), "M3": np.zeros(6 + 2 * n_e)}
    truth = {"M1": theta_k_true(6 + n_e, r), "M2": theta_c_true(n_e, r), "M3": theta_kc_true(n_e, r)}
    worst_zero = worst_zero_g16 = worst_aer = 0.0
    for name in KINDS:
        progs = d.progs[name]
        for u in UNITS:
            pg = progs[u]
            ip, im = d.ideal[u]
            worst_zero = max(
                worst_zero,
                float(max(abs(pg[True].law(zero[name]) - ip).max(), abs(pg[False].law(zero[name]) - im).max())),
            )
            g = g16_of(contrast(pg, zero[name]), d.sign[u])
            worst_zero_g16 = max(worst_zero_g16, abs(g) if g is not None else 0.0)
            for plus in (True, False):
                law = pg[plus].law(truth[name])
                require(abs(law.sum() - 1) < 1e-12, "fused law is not normalized")
                worst_aer = max(worst_aer, float(abs(law - pg[plus].aer_law(truth[name])).max()))
    require(worst_zero < 1e-12, f"zero-parameter fused law differs from the ideal law by {worst_zero}")
    require(worst_zero_g16 < 1e-12, f"noiseless G16 reads {worst_zero_g16}")
    require(worst_aer < 1e-12, f"fused simulator differs from Aer by {worst_aer}")
    out["zero_param_max_dP"], out["noiseless_g16_max"], out["fused_vs_aer_max_dP"] = (
        worst_zero,
        worst_zero_g16,
        worst_aer,
    )
    # XX padding leaves the noiseless law unchanged
    reg = d.reg[UNIT]
    worst_pad = 0.0
    for plus in (True, False):
        qc = QuantumCircuit(6)
        for _, _, inst, qs in gate_ops(reg, plus, "all"):
            qc.append(inst.operation, qs)
        worst_pad = max(worst_pad, float(abs(run_aer(qc) - d.ideal[UNIT][0 if plus else 1]).max()))
    require(worst_pad < 1e-12, f"XX padding moved the noiseless law by {worst_pad}")
    out["xx_padding_max_dP"] = worst_pad
    return out


# ------------------------------------------------------------------------------------ parity with the retained sweeps

# Tolerance of one mapped value: half a unit of its last printed decimal, which is 5.0e-7 for the six-decimal fields.
PARITY_TOL = 5.0e-7
# Fields of the new records without a retained counterpart; they stay out of the comparison by name.
PARITY_EXCLUDED = {
    "wires.json": ["inputs_sha256 (pinned separately)", "gauss_hermite_nodes", "phys, edges (inputs of the records)"],
    "extend.json": ["inputs_sha256 (pinned separately)", "scan_units"],
    "oos.json": [
        "models.M2 and models.M3 of every region",
        "regions_tight_bound_M2",
        "models.M1.convergence except nfev, and the other new convergence fields",
        "summary, except wins_by_held_out_unit.*.M1_beats_M0",
    ],
}


class Parity:
    """Counts the compared values and keeps every miss, so one raise names them all."""

    def __init__(self) -> None:
        self.count = 0
        self.misses: list[str] = []

    def num(self, where: str, new: Any, old: Any, places: int = 6) -> None:
        self.count += 1
        if new is None or old is None:
            if new is not None or old is not None:
                self.misses.append(f"{where}: {new} against {old}")
            return
        tol = max(PARITY_TOL, 0.5 * 10.0**-places) if places < 6 else PARITY_TOL
        if abs(float(new) - float(old)) > tol + 1e-12:
            self.misses.append(f"{where}: {new} against {old} (tolerance {tol})")

    def same(self, where: str, new: Any, old: Any) -> None:
        self.count += 1
        if new != old:
            self.misses.append(f"{where}: {new!r} against {old!r}")


def describe_json(mech: list[Any]) -> str:
    """describe() of a retained mechanism that json turned from tuples into lists."""
    parts = []
    for x in mech:
        if isinstance(x, list):
            if all(isinstance(i, int) for i in x):
                parts.append("w" + ",".join(str(i) for i in x))
        else:
            parts.append(str(x))
    return "/".join(parts)


def dense(values: list[Any]) -> list[Any]:
    """The supported characters of a retained 32-entry lambda vector (the others read null)."""
    return [x for x in values if x is not None]


def parity_wires(new: dict[str, Any], old: dict[str, Any], p: Parity) -> None:
    p.same("wires supported_characters", new["supported_characters"], old["supported_characters"])
    for arm_key, entry in new["idle"].items():
        for name, values in entry.items():
            if name == "end_us":
                p.num(f"wires idle {arm_key} end_us", values, old["idle"][arm_key][name], 4)
            elif name == "wire_windows":
                p.same(f"wires idle {arm_key} {name}", values, old["idle"][arm_key][name])
            else:
                for key, v in values.items():
                    p.num(f"wires idle {arm_key} {name} {key}", v, old["idle"][arm_key][name][key], 4)
    for arm, entry in new["hardware"].items():
        o = old["hardware"][arm]
        p.num(f"wires hardware {arm} g16_mean", entry["g16_mean"], float(np.mean(o["g16_replicas"])))
        for i, (a, b) in enumerate(zip(entry["g16_replicas"], o["g16_replicas"], strict=True)):
            p.num(f"wires hardware {arm} g16 replica {i}", a, b)
        for key in ("mean", "se"):
            for i, (a, b) in enumerate(zip(entry[key], dense(o[key]), strict=True)):
                p.num(f"wires hardware {arm} {key} {i}", a, b)
        for r, (row_new, row_old) in enumerate(zip(entry["replicas"], o["replicas"], strict=True)):
            for i, (a, b) in enumerate(zip(row_new, dense(row_old), strict=True)):
                p.num(f"wires hardware {arm} replica {r} lambda {i}", a, b)
    for key, v in new["ideal_vs_baseline"].items():
        p.num(f"wires ideal_vs_baseline {key}", v, old["ideal_vs_baseline"][key], 4)
    p.same("wires table rows", len(new["table"]), len(old["table"]))
    for i, (a, b) in enumerate(zip(new["table"], old["table"], strict=True)):
        p.same(f"wires table {i} label", (a["label"], a["dd"]), (b["label"], b["dd"]))
        for key in ("lambda_0", "lambda_16"):
            p.num(f"wires table {i} {a['label']} {a['dd']} {key}", a[key], b[key])
        p.num(f"wires table {i} {a['label']} {a['dd']} g16", a["g16"], b["lambda_16"] - b["lambda_0"])

    def rank_row(where: str, a: dict[str, Any], b: dict[str, Any]) -> None:
        p.same(f"{where} label", a["label"], b["label"])
        p.num(f"{where} g16", a["g16"], b["g16"])
        p.num(f"{where} rms_scaled", a["rms_scaled"], b["rms_scaled"])
        p.num(f"{where} chi2_scaled", a["chi2_scaled"], b["chi2_scaled"], 4)
        p.num(f"{where} v", a["v"], b["v"], 4)
        for i, (x, y) in enumerate(zip(a["lambda"], dense(b["lambda"]), strict=True)):
            p.num(f"{where} lambda {i}", x, y)

    p.same("wires rank rows", len(new["rank_by_rms_scaled"]), len(old["rank_by_rms_scaled_vs_baseline_mean"]))
    for i, (a, b) in enumerate(zip(new["rank_by_rms_scaled"], old["rank_by_rms_scaled_vs_baseline_mean"], strict=True)):
        rank_row(f"wires rank {i}", a, b)
    p.same("wires best_per_family keys", sorted(new["best_per_family"]), sorted(old["rank_by_rms_scaled_per_family"]))
    for key, a in new["best_per_family"].items():
        rank_row(f"wires best_per_family {key}", a, old["rank_by_rms_scaled_per_family"][key])


def parity_extend(new: dict[str, Any], old: dict[str, Any], p: Parity) -> None:
    for a, b in zip(new["calibration"], old["calibration"], strict=True):
        p.same(f"extend calibration {a['local']} phys", a["phys"], b["phys"])
        p.num(f"extend calibration {a['local']} T1_us", a["T1_us"], b["T1_us"], 3)
        p.num(f"extend calibration {a['local']} p10", a["p10"], b["p10"], 5)
        p.num(f"extend calibration {a['local']} p01", a["p01"], b["p01"], 5)
    # the retained labels omit the strength suffix that the new labels carry (d, eps, delta); rows of one retained
    # label, dd and mechanism pair with the new rows in table order
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for r in old["table"]:
        groups.setdefault((r["label"], r["dd"], describe_json(r["mech"])), []).append(r)
    p.same("extend table rows", len(new["table"]), len(old["table"]))
    seen: dict[tuple[str, str, str], int] = {}
    for a in new["table"]:
        key = (re.sub(r"/(eps|d|delta)-?[0-9.]+$", "", a["label"]), a["dd"], a["mech"])
        rows = groups.get(key, [])
        index = seen.get(key, 0)
        seen[key] = index + 1
        if index >= len(rows):
            p.count += 1
            p.misses.append(f"extend table row {a['label']} {key} has no retained counterpart")
            continue
        for name in ("g16", "lambda_0", "lambda_16"):
            p.num(f"extend table {a['label']} {a['dd']} {name}", a[name], rows[index][name])
    p.same("extend table groups", {k: v for k, v in seen.items()}, {k: len(v) for k, v in groups.items()})
    p.same("extend scan families", sorted(new["scan"]), sorted(old["scan"]))
    for fam, points in new["scan"].items():
        p.same(f"extend scan {fam} points", sorted(points, key=float), sorted(old["scan"][fam], key=float))
        for x, row in points.items():
            for dd, v in row.items():
                p.num(f"extend scan {fam} {x} {dd}", v, old["scan"][fam][x][dd])
    p.same("extend roots", len(new["roots"]), len(old["roots"]))
    for a, b in zip(new["roots"], old["roots"], strict=True):
        p.same("extend root key", (a["family"], a["target"]), (b["family"], b["target"]))
        for name in ("strength", "g16_none", "g16_all"):
            p.num(f"extend root {a['family']} {a['target']} {name}", a[name], b[name])
    p.same("extend extremes keys", sorted(new["extremes"]), sorted(old["extremes"]))
    for key, a in new["extremes"].items():
        b = old["extremes"][key]
        p.num(f"extend extremes {key} min_g16", a["min_g16"], b["min_g16"])
        p.num(f"extend extremes {key} max_g16", a["max_g16"], b["max_g16"])
        p.num(f"extend extremes {key} at_min", a["at_min"], b["at"], 12)
        p.num(f"extend extremes {key} at_max", a["at_max"], b["at_max"], 12)


def parity_oos(new: dict[str, Any], old: dict[str, Any], p: Parity) -> None:
    p.same("oos regions", len(new["regions"]), len(old["regions"]))
    for a, b in zip(new["regions"], old["regions"], strict=True):
        r = a["region"]
        p.same(f"oos region {r} index", r, b["region"])
        p.same(f"oos region {r} phys and edges", (a["phys"], a["edges"]), (b["phys"], b["edges"]))
        fit, m1 = b["hardware_fit"], a["models"]["M1"]
        p.num(f"oos region {r} V0", a["V0"], fit["V0"], 4)
        p.num(f"oos region {r} M1 V", m1["v"], fit["V"], 4)
        p.num(f"oos region {r} M1 fit_rss", m1["fit_rss"], fit["fit_rss"])
        p.same(f"oos region {r} M1 near-degenerate fits", m1["n_near_degenerate"], fit["n_near_degenerate"])
        p.same(f"oos region {r} M1 nfev", m1["convergence"]["nfev"], fit["nfev"])
        for name, value in zip(fit["param_names"], fit["theta"], strict=True):
            p.num(f"oos region {r} M1 theta {name}", m1["theta"][name], value, 4)
        for u, rows in fit["units"].items():
            p.num(f"oos region {r} {u} M1 rss", m1["units"][u]["rss"], rows["M1"]["rss"])
            p.num(f"oos region {r} {u} M1 r2", m1["units"][u]["r2"], rows["M1"]["r2"])
            p.num(f"oos region {r} {u} M1 g16", m1["units"][u]["g16"], rows["g16_M1"])
            p.num(f"oos region {r} {u} M0 rss", a["M0"][u]["rss"], rows["M0"]["rss"])
            p.num(f"oos region {r} {u} M0 r2", a["M0"][u]["r2"], rows["M0"]["r2"])
            p.num(f"oos region {r} {u} hardware g16", a["hardware_g16"][u], rows["g16_hw"])
        for u, spread in fit["near_spread"].items():
            p.num(f"oos region {r} {u} near_spread min", m1["near_spread_rss"][u][0], spread["rss_min"])
            p.num(f"oos region {r} {u} near_spread max", m1["near_spread_rss"][u][1], spread["rss_max"])
    for u in HELD:
        beats = [
            b["region"]
            for b in old["regions"]
            if b["hardware_fit"]["units"][u]["M1"]["rss"] < b["hardware_fit"]["units"][u]["M0"]["rss"]
        ]
        p.same(f"oos wins {u} M1 beats M0", new["summary"]["wins_by_held_out_unit"][u]["M1_beats_M0"], beats)


def retained_parity(records: dict[str, str]) -> int:
    """Compare every mapped table value of the three fresh records with the retained sweep records; raise on a miss."""
    p = Parity()
    for name, fn, old_dir in (
        ("wires.json", parity_wires, "out_wires"),
        ("extend.json", parity_extend, "out_extend"),
        ("oos.json", parity_oos, "out_oos"),
    ):
        fn(json.loads(records[name]), reference_rows(old_dir), p)
    require(not p.misses, f"{len(p.misses)} of {p.count} mapped values leave the retained sweeps: {p.misses[:8]}")
    return p.count


def reference_rows(path: str) -> Any:
    return read_json(RETAINED / path / "result.json")


def control_global() -> dict[str, Any]:
    """Controls on region 0 without a fit: the readout map, the CZ-phase decomposition, the fused simulator against
    the independent builders, and the retained values of the scratch sweeps."""
    out: dict[str, Any] = {}
    # confusion map: bit order and agreement with an explicit 64 x 64 matrix (fixed vectors, no random draw)
    dl = np.zeros(64)
    dl[1 << 4] = 1.0
    z = [0.0] * 6
    q = [0.0] * 6
    q[4] = 0.1
    c = confuse(dl, z, q)
    require(abs(c[16] - 0.9) < 1e-15 and abs(c[0] - 0.1) < 1e-15, "confusion map: bit 4 order")
    p10 = [0.0] * 6
    p10[5] = 0.2
    c = confuse(dl, p10, z)
    require(abs(c[16] - 0.8) < 1e-15 and abs(c[16 + 32] - 0.2) < 1e-15, "confusion map: bit 5 order")
    pv = np.arange(1.0, 65.0)
    pv /= pv.sum()
    a10, a01 = 0.01 * np.arange(1, 7), 0.02 * np.arange(1, 7)
    mat = np.ones((1, 1))
    for j in range(6):  # bit 5 (MSB) outermost
        mat = np.kron(mat, np.array([[1 - a10[5 - j], a01[5 - j]], [a10[5 - j], 1 - a01[5 - j]]]))
    out["confuse_vs_kron"] = float(abs(confuse(pv, a10, a01) - mat @ pv).max())
    require(out["confuse_vs_kron"] < 1e-14, "confusion map differs from the Kronecker matrix")
    # cp as one gate and as rz, rz, rzz agree
    out["czp_direct_vs_decomposed"] = {
        dd: abs(family_gap(dd, ("czp", 0.05))["g16"] - family_gap(dd, ("czp_dec", 0.05))["g16"]) for dd in DDS
    }
    require(max(out["czp_direct_vs_decomposed"].values()) < 1e-9, "cp decomposition differs from cp")
    # the fused simulator against the independent Aer builders of mode 1 and mode 2
    d = RegionData(0)
    n_e = d.n_edges
    worst = 0.0
    for w in (0, 4):
        th = np.zeros(6 + n_e)
        th[w] = 30.0
        for plus in (True, False):
            worst = max(
                worst,
                float(abs(d.progs["M1"][UNIT][plus].law(th) - wires_law(plus, "none", ("detw", 30.0e3, (w,)))).max()),
            )
    for ei, e in enumerate(d.reg[UNIT].edges):
        th = np.zeros(6 + n_e)
        th[6 + ei] = 40.0
        for plus in (True, False):
            worst = max(
                worst,
                float(
                    abs(
                        d.progs["M1"][UNIT][plus].law(th) - wires_law(plus, "none", ("zze", 40.0, tuple(e), "both"))
                    ).max()
                ),
            )
    th = np.full(n_e, 0.05)
    for plus in (True, False):
        worst = max(
            worst, float(abs(d.progs["M2"][UNIT][plus].law(th) - family_law(plus, "none", ("czp", 0.05))).max())
        )
    # the same under XX on every qubit (pulses cut the idle windows; a CZ phase does not refocus)
    th = np.zeros(6 + n_e)
    th[1] = 30.0
    th[6 + 1] = 40.0
    e1 = d.reg[UNIT].edges[1]
    for plus in (True, False):
        want = wires_law(plus, "all", ("detw", 30.0e3, (1,)))
        worst = max(worst, float(abs(d.progs_xx["M1"][plus].law(np.r_[th[:6], np.zeros(n_e)]) - want).max()))
        want = wires_law(plus, "all", ("zze", 40.0, tuple(e1), "both"))
        worst = max(worst, float(abs(d.progs_xx["M1"][plus].law(np.r_[np.zeros(6), th[6:]]) - want).max()))
        want = family_law(plus, "all", ("czp", 0.05))
        worst = max(worst, float(abs(d.progs_xx["M2"][plus].law(np.full(n_e, 0.05)) - want).max()))
    out["fused_vs_independent_builders_max_dP"] = worst
    require(worst < 1e-12, f"fused simulator differs from the mode 1 and 2 builders by {worst}")
    # retained values of the scratch sweeps (the sx-free, seed-free retained-compile path)
    first = {
        (r["dd"], r["kind"], r["strength"]): r["g16"]
        for r in reference_rows("out_retained")["grid"]
        if r["replica"] == 0
    }
    ref: dict[str, float] = {}
    for dd in DDS:
        got = family_gap(dd, ("zz", 100.0, "wire4"))["g16"]
        ref[f"wire4_zz100_{dd}"] = abs(got - first[(dd, "zz", 100.0)])
    old_czp = {
        (r["dd"], r["mech"][1]): r["g16"] for r in reference_rows("out_extend")["table"] if r["label"] == "G/cz_phase"
    }
    for dd in DDS:
        for dl_ in (-0.05, 0.05):
            ref[f"czp_{dl_}_{dd}"] = abs(family_gap(dd, ("czp", dl_))["g16"] - old_czp[(dd, dl_)])
    old_wires = {(r["label"], r["dd"]): r["g16"] for r in reference_rows("out_wires")["table"]}
    for w in (1, 3, 4):
        for dd in DDS:
            got = wires_rows([(f"detw/wire{w}/sigma20.0", dd, ("detw", 20.0, (w,)))])[0]
            ref[f"detw_wire{w}_{dd}"] = abs(
                got["lambda_16"] - got["lambda_0"] - old_wires[(f"detw/wire{w}/sigma20.0", dd)]
            )
    out["retained_value_max_abs_difference"] = ref
    require(max(ref.values()) < 1e-9, f"a retained value is not reproduced: {ref}")
    return out


def known_fit_controls(regions: list[dict[str, Any]]) -> dict[str, Any]:
    """Fit the synthetic scenarios of every region (known good, known bad, bound corner) through the pool."""
    requests: list[Request] = []
    for r in range(8):
        requests += [
            (r, "good:M1", C_BOUND, ("M1", "M2")),
            (r, "good:M2", C_BOUND, ("M1", "M2")),
            (r, "bad", C_BOUND, ("M1", "M2")),
            (r, "corner", C_BOUND, ("M1",)),
        ]
    results = fit_and_evaluate(requests)
    by = {(req[0], req[1]): res for req, res in zip(requests, results, strict=True)}
    out: dict[str, Any] = {}
    # known good: a synthetic hardware generated by each model, fitted by both
    for r, region_out in enumerate(regions):
        for gen in ("M1", "M2"):
            res = by[(r, f"good:{gen}")]
            own, other = ("M1", "M2") if gen == "M1" else ("M2", "M1")
            own_fit = res["models"][own]["fit_rss"]
            own_held = max(res["models"][own]["units"][u]["rss"] for u in HELD)
            other_twins = sum(res["models"][other]["units"][u]["rss"] for u in TWINS)
            own_twins = sum(res["models"][own]["units"][u]["rss"] for u in TWINS)
            region_out[f"known_good_{gen}"] = {
                "fit_rss": own_fit,
                "held_out_rss_max": own_held,
                "own_twin_rss": own_twins,
                "other_model_twin_rss": other_twins,
            }
            require(own_fit < 1e-8, f"synthetic {gen} not recovered in region {r}: fit rss {own_fit}")
            require(own_held < 1e-6, f"synthetic {gen} not predicted in region {r}: held-out rss {own_held}")
        # known bad: the ideal contrast plus a perturbation that differs per unit
        res = by[(r, "bad")]
        region_out["known_bad_wins_over_M0"] = {
            name: [u for u in HELD if res["models"][name]["units"][u]["rss"] < res["M0"][u]["rss"]]
            for name in ("M1", "M2")
        }
        # bound corner: the M1 truth lies beyond the +-100 kHz bound, so the production starts must end on the bound.
        # Pass rule: every fitted parameter is feasible; the fit ended on a tolerance (status above 0); at least one
        # coordinate rests on the bound (within 1e-3 kHz); the selected residual does not exceed that of the truth
        # moved onto the bound; and the truth is out of reach (residual above 1e-6), so the control exercises the
        # corner. A first rule asked each coordinate of the truth beyond the bound to rest on its own bound with its
        # own sign; the production starts fail it in every region (the fits reach other corners at a lower residual),
        # so the README records that outcome and the rule above is the one enforced.
        res = by[(r, "corner")]
        m1 = res["models"]["M1"]
        theta, truth = np.asarray(m1["theta"]), np.asarray(res["corner_truth"])
        beyond = [i for i, t in enumerate(truth) if abs(t) > K_BOUND]
        require(len(beyond) == 2, f"the corner truth of region {r} holds {len(beyond)} coordinates beyond the bound")
        require(float(np.max(np.abs(theta))) <= K_BOUND + 1e-9, f"corner fit of region {r} leaves the bound")
        require(m1["convergence"]["status"] > 0, f"corner fit of region {r} ended on {m1['convergence']}")
        on_bound = [i for i, t in enumerate(theta) if abs(abs(t) - K_BOUND) <= 1e-3]
        require(bool(on_bound), f"corner fit of region {r} rests on no bound: {theta.tolist()}")
        require(
            m1["fit_rss"] <= res["corner_clipped_truth_rss"] * (1 + 1e-9) + 1e-12,
            f"corner fit of region {r} is worse than the truth on the bound: {m1['fit_rss']} against "
            f"{res['corner_clipped_truth_rss']}",
        )
        require(m1["fit_rss"] > 1e-6, f"corner truth of region {r} is reachable: fit rss {m1['fit_rss']}")
        region_out["bound_corner_M1"] = {
            "fit_rss": m1["fit_rss"],
            "clipped_truth_rss": res["corner_clipped_truth_rss"],
            "coordinates_on_bound": len(on_bound),
            "truth_coordinates_on_own_bound": sum(
                1 for i in beyond if abs(theta[i] - np.sign(truth[i]) * K_BOUND) <= 1e-3
            ),
            "status": m1["convergence"]["status"],
            "nfev": m1["convergence"]["nfev"],
            "optimality": m1["convergence"]["optimality"],
        }
        out[f"convergence_{r}"] = {
            f"{scenario}/{name}": m["convergence"]
            for scenario in ("good:M1", "good:M2", "bad")
            for name, m in by[(r, scenario)]["models"].items()
        }
    return out


def parity_controls() -> dict[str, Any]:
    """The parity check on the committed records (known good) and on records with one value moved (known bad)."""
    here = Path(__file__).resolve().parent
    records = {name: (here / name).read_text(encoding="utf-8") for name in BUILDERS}
    out: dict[str, Any] = {"committed_records_values_compared": retained_parity(records)}

    def wires_row(rec: dict[str, Any]) -> None:
        rec["table"][40]["g16"] = dec(float(rec["table"][40]["g16"]) + 2e-6)

    def extend_root(rec: dict[str, Any]) -> None:
        rec["roots"][3]["strength"] = dec(float(rec["roots"][3]["strength"]) - 2e-6)

    def oos_fit(rec: dict[str, Any]) -> None:
        m1 = rec["regions"][3]["models"]["M1"]
        m1["fit_rss"] = dec(float(m1["fit_rss"]) + 2e-6)

    def oos_nfev(rec: dict[str, Any]) -> None:
        rec["regions"][5]["models"]["M1"]["convergence"]["nfev"] += 1

    for name, mutate in (
        ("wires.json", wires_row),
        ("extend.json", extend_root),
        ("oos.json", oos_fit),
        ("oos.json", oos_nfev),
    ):
        bad = dict(records)
        rec = json.loads(bad[name])
        mutate(rec)
        bad[name] = json.dumps(rec)
        try:
            retained_parity(bad)
        except RuntimeError:
            out[f"mutant_{mutate.__name__}_rejected"] = True
        else:
            raise RuntimeError(f"the retained-parity check accepts the mutant {mutate.__name__}")
    return out


def self_test() -> int:
    input_digests()
    out: dict[str, Any] = {"global": control_global()}
    regions = ordered_map(control_region, list(range(8)), min_items=1)
    out["regions"] = regions
    out.update(known_fit_controls(regions))
    for gen in ("M1", "M2"):
        other = "M2" if gen == "M1" else "M1"
        out[f"known_good_{gen}_twin_rss_ratio_other_over_own_min"] = min(
            r[f"known_good_{gen}"]["other_model_twin_rss"] / max(r[f"known_good_{gen}"]["own_twin_rss"], 1e-12)
            for r in regions
        )
        require(
            all(
                r[f"known_good_{gen}"]["other_model_twin_rss"] > 1e3 * r[f"known_good_{gen}"]["own_twin_rss"]
                for r in regions
            ),
            f"the {other} model predicts the twins of synthetic {gen} data as well as {gen} does",
        )
    wins = {m: sum(len(r["known_bad_wins_over_M0"][m]) for r in regions) for m in ("M1", "M2")}
    out["known_bad_held_out_wins_over_M0_of_32"] = wins
    require(max(wins.values()) <= 4, f"the known-bad data pass the held-out test: {wins}")
    out["parity"] = parity_controls()
    print(json.dumps(out, indent=1, default=float))
    print("bit4_idle_phase: self-test passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path, help="write wires.json, extend.json and oos.json into DIR")
    group.add_argument("--check", type=Path, help="rebuild the records and compare their bytes with DIR")
    group.add_argument("--self-test", action="store_true", help="run the controls")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    records = build_records()
    print(
        f"bit4_idle_phase: {retained_parity(records)} mapped values agree with the retained sweep records",
        file=sys.stderr,
    )
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        for name, text in records.items():
            (args.out / name).write_text(text, encoding="utf-8")
        return 0
    stale = [name for name, text in records.items() if (args.check / name).read_text(encoding="utf-8") != text]
    if stale:
        print(f"bit4_idle_phase: {', '.join(stale)} differ from a fresh computation", file=sys.stderr)
        return 1
    print("bit4_idle_phase: the records match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
