"""Matched azimuth curvature on Kingston. All shots in register zero define the primary outcome."""

from __future__ import annotations

import cmath
import io
import math
from typing import Any

import numpy as np

from kingston_windows import require

SHOTS = 12288
WIDTH = 44
PATHS = ((67, 66, 68, 57, 65, 69), (109, 108, 110, 118, 107, 111), (53, 39, 54, 52, 33, 55))
REGS = tuple(f"g0_r{i}_c" for i in range(3))
BASE = ((4, 0), (4, 1), (16, 0), (16, 1), (0, 0))
DIGEST = "127f9adfd5081dfa105a10e607173e6196c69217229876d6505f3f18f4a2ff72"
ALPHA = 0.025
MINIMUM = math.ceil(0.90 * SHOTS)
SPLIT = math.sqrt(2 * math.log(2 * 120 / 0.001) / SHOTS)
Bits = np.ndarray[Any, np.dtype[np.uint8]]


def names(copy: int) -> list[str]:
    order = BASE if copy == 0 else BASE[::-1]
    settings = [(d, i, a) for a in ("yx" if copy else "xy") for d, i in order]
    scans = [f"scan-{d}-0-{i}-0-{a}-{p}" for d, i, a in settings for p in (copy, 1 - copy)]
    return [f"scan-0-0-0-{copy}-read-0", *scans, f"scan-0-0-0-{1 - copy}-read-0"]


ORDER = [f"copy{c}-{k}" for c in (0, 1) for k in names(c)]


def construct(name: str) -> Any:
    from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

    require(name in ORDER, "unknown program")
    _, _, depth, _, idle, bit, axis, polarity = name.split("-")
    q = QuantumCircuit(QuantumRegister(156, "q"), *(ClassicalRegister(6, k) for k in REGS), name=name)

    def turn(a: int) -> None:
        q.rz(math.pi / 2, a)
        q.sx(a)
        q.rz(math.pi / 2, a)

    for wires, reg in zip(PATHS, q.cregs, strict=True):
        a, b, *_ = wires
        path = list(wires)
        if axis == "read":
            if bit == "1":
                q.x(path)
        else:
            turn(a)
            q.barrier(path)
            for _index in range(int(depth)):
                if idle == "1":
                    q.delay(17, [a, b], unit="dt")
                else:
                    q.cz(a, b)
            q.barrier(path)
            control = math.pi / 2 if depth == "0" and name.startswith("copy1-") else 0.0
            q.rz(control + int(polarity) * math.pi - (math.pi / 2 if axis == "y" else 0), a)
            turn(a)
        q.barrier(path)
        q.measure(path, reg)
    return q


def archive() -> bytes:
    import hashlib

    from qiskit import qpy

    import parallel

    handle = io.BytesIO()
    qpy.dump(parallel.ordered_map(construct, ORDER), handle)
    payload = handle.getvalue()
    require(hashlib.sha256(payload).hexdigest() == DIGEST, "changed QPY")
    return payload


def disk(epsilon: float) -> float:
    return math.sqrt(2 * math.log(32 / epsilon) / SHOTS)


def bound(minimum: float, epsilon: float = ALPHA) -> float:
    """A linear projection of four independent complex errors plus the complex log remainder."""
    if minimum <= disk(epsilon):
        return math.inf
    ratio = disk(epsilon) / minimum
    return math.sqrt(34 * math.log(4 / epsilon) / SHOTS) / minimum + 10 * (-math.log1p(-ratio) - ratio)


def read_copy(rows: dict[str, Bits], copy: int) -> dict[str, Any]:
    require(rows.keys() == set(names(0)), "copy membership")
    require(all(b.shape == (SHOTS,) and b.dtype == np.uint8 and b.max() < 64 for b in rows.values()), "bitstrings")
    correct: list[int] = []
    for b in (0, 1):
        bits = rows[f"scan-0-0-0-{b}-read-0"]
        correct.extend(int(np.sum(((bits >> i) & 1) == b)) for i in range(6))
    vectors = []
    shifts: list[float] = []
    for d, i in BASE:
        xy = []
        for a in "xy":
            u, v = [rows[f"scan-{d}-0-{i}-0-{a}-{p}"] & 1 for p in (0, 1)]
            xy.append(float(v.mean() - u.mean()))
            shifts.extend(float(r[: SHOTS // 2].mean() - r[SHOTS // 2 :].mean()) for r in (u, v))
        vectors.append(complex(*xy))
    lower = min(map(abs, vectors[:4])) - disk(ALPHA)
    limit = bound(lower)
    theta = list(map(cmath.phase, vectors))
    theta[4] -= copy * math.pi / 2
    raw = theta[2] - 4 * theta[0]
    idle = theta[3] - 4 * theta[1]
    test = math.remainder(raw - idle, math.tau)
    stable = max(map(abs, shifts)) <= SPLIT
    return dict(
        rad=test,
        reference=(vectors[4].real, vectors[4].imag)[copy],
        active=math.remainder(raw + 3 * theta[4], math.tau),
        idle=math.remainder(idle + 3 * theta[4], math.tau),
        vectors=[[z.real, z.imag] for z in vectors],
        bound=limit if math.isfinite(limit) else None,
        assignment=correct,
        max_half_shift=max(map(abs, shifts)),
        min_visibility_lower=lower,
        quality=stable and min(correct) >= MINIMUM,
        support=limit < abs(test) < math.pi - limit,
    )


def analyze(data: dict[str, dict[str, Bits]]) -> dict[str, Any]:
    require(list(data) == ORDER and all(r.keys() == set(REGS) for r in data.values()), "program or register identity")
    paths = {reg: [read_copy({k: data[f"copy{c}-{k}"][reg] for k in names(c)}, c) for c in (0, 1)] for reg in REGS}
    a, b = paths[REGS[0]]
    status = "unresolved"
    if min(a["reference"], b["reference"]) <= 0.5 or not all(r["quality"] for pair in paths.values() for r in pair):
        status = "withheld"
    elif (
        a["support"]
        and b["support"]
        and a["rad"] * b["rad"] > 0
        and abs(a["rad"] - b["rad"]) <= a["bound"] + b["bound"]
    ):
        status = "negative" if a["rad"] < 0 else "positive"
    return dict(status=status, primary=REGS[0], copies=paths)
