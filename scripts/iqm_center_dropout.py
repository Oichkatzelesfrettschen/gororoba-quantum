"""Where the shots of the first Garnet star go wrong, from its coupler circuits, tested on its kernel circuits.

Reads the two retained jobs of the coupler check (scripts/iqm_link_check.py). Each model is fitted to the outcome
distributions of the 64 coupler and star circuits alone and then scored on the framed and the compiled kernel circuits.
Every model holds a loss and a dephasing per CZ and T1 and T2 of the three leaves, and adds to them:

- pulse: a loss of the center QB8 per quarter turn;
- beside: a loss of the center per CZ, one value per coupler;
- dropout: a share of the shots in which the center has left its two qubit levels before the first CZ; it then
  ignores its pulses, dephases a neighbor at each CZ, and reads 1 with the share one;
- scrambled: a share of the shots whose four qubits end at random;
- scrambled per CZ: the same as a share per CZ gate;
- leaking: at each CZ a share of the center in 1 leaves its qubit levels, and a share of the shots outside returns to
  either level.

The start is a stand-in for an early event; these circuits do not place it in time. The models of PREDICTION.md keep
the parameters of their weighted least-squares fit; the revised ones maximize the multinomial likelihood.

Usage: "$PYTHON" scripts/iqm_center_dropout.py (--fit | --check) [--out FILE]
--fit fits the revised models from four starts, keeps the registered parameters of the record and writes it; --check
recomputes every figure of the record but the deviances by start from its parameters.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_link_check as link  # noqa: E402

import coupler_probe_analysis as probe  # noqa: E402
import parallel  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Circuit = dict[str, Any]
RUNS = [
    ROOT / "results/iqm/runs/2026-12-25T183454Z-garnet-a5-kernel-link-check-garnet-check-a",
    ROOT / "results/iqm/runs/2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b",
]
RECORD = ROOT / "docs/evidence/iqm-garnet-center-dropout/result.json"
SCHEMA = "iqm-center-dropout-v2"
CENTER, LEAVES = 2, (0, 1, 3)
SLOT = {0: 0, 1: 1, 3: 2}  # bit of each leaf in the block of the absent center
BITS = np.array([[i >> q & 1 for i in range(16)] for q in range(4)])
LEAF_BITS = np.array([[i >> n & 1 for i in range(8)] for n in range(3)])
TO_LEAVES = np.array([sum((i >> q & 1) << SLOT[q] for q in LEAVES) for i in range(16)])
READS_ONE = np.array([sum((i >> SLOT[q] & 1) << q for q in LEAVES) + (1 << CENTER) for i in range(8)])

BOUNDS = {  # start, least, greatest; times in microseconds, dephasing as 1 - kept coherence
    "cz": (0.02, 0.0, 0.3),
    "t1": (15.0, 0.5, 200.0),
    "t2": (8.0, 0.3, 200.0),
    "leaf": (0.005, 0.0, 0.3),
    "center": (0.005, 0.0, 0.3),
    "pair": (0.005, 0.0, 0.3),
    "pulse": (0.002, 0.0, 0.2),
    "beside": (0.02, 0.0, 0.3),
    "dropout": (0.05, 0.0, 0.9),
    "one": (0.8, 0.0, 1.0),
    "scrambled": (0.02, 0.0, 0.5),
    "scrambled per CZ": (0.002, 0.0, 0.1),
    "leaves": (0.004, 0.0, 0.3),
    "returns": (0.01, 0.0, 0.5),
}
COUPLERS = [f"{kind}:{q}" for kind in ("cz", "t1", "t2", "leaf", "pair") for q in LEAVES]
BESIDE = [f"beside:{q}" for q in LEAVES]
REVISED = "beside, dropout, scrambled"
REGISTERED = ("couplers", "center pulses", "center dropout")
MODELS = {
    "pulse": [*COUPLERS, "pulse"],
    "beside": [*COUPLERS, *BESIDE],
    "beside, dropout": [*COUPLERS, *BESIDE, "dropout", "one"],
    "beside, scrambled": [*COUPLERS, *BESIDE, "scrambled"],
    "beside, dropout, scrambled": [*COUPLERS, *BESIDE, "dropout", "one", "scrambled"],
    "beside, dropout, scrambled per CZ": [*COUPLERS, *BESIDE, "dropout", "one", "scrambled per CZ"],
    "pulse, dropout, scrambled": [*COUPLERS, "pulse", "dropout", "one", "scrambled"],
    "pulse, beside, dropout, scrambled": [*COUPLERS, "pulse", *BESIDE, "dropout", "one", "scrambled"],
    "beside, dropout, scrambled, leaking": [*COUPLERS, *BESIDE, "dropout", "one", "scrambled", "leaves", "returns"],
}
# Factors on the start of BOUNDS, by kind; every fit runs from each and keeps the lowest deviance.
STARTS: tuple[dict[str, float], ...] = (
    {},
    {"beside": 0.2, "pulse": 0.2, "dropout": 0.2, "scrambled": 0.2},
    {"beside": 2.0, "pulse": 4.0, "dropout": 4.0, "scrambled": 3.0, "one": 0.5},
    {"t1": 0.3, "t2": 0.3, "cz": 0.3, "leaf": 4.0, "center": 4.0, "pair": 4.0},
)


@dataclass
class Errors:
    """Errors of one star; the lists run over QB13, QB3, QB8 (center), QB9."""

    t1: list[float]
    t2: list[float]
    prx: list[float]
    cz: dict[int, float]
    readout: list[tuple[float, float]]
    quarter: float
    cz_time: float
    dropout: float = 0.0
    one: float = 1.0
    scrambled: float = 0.0
    scrambled_per_cz: float = 0.0
    leaves: float = 0.0
    returns: float = 0.0
    per_pulse: bool = False  # whether prx of the center is a loss per pulse; the published figures are per PRX
    beside: dict[int, float] = field(default_factory=lambda: dict.fromkeys(LEAVES, 0.0))
    kept: dict[int, list[float]] = field(default_factory=lambda: {q: [1.0, 1.0, 1.0] for q in LEAVES})

    def with_values(self, values: dict[str, float]) -> Errors:
        out = copy.deepcopy(self)
        for name, value in values.items():
            kind, _, where = name.partition(":")
            q = int(where) if where else CENTER
            if kind in ("t1", "t2"):
                getattr(out, kind)[q] = value * 1e-6
            elif kind in ("leaf", "center", "pair"):
                out.kept[q][("leaf", "center", "pair").index(kind)] = 1 - value
            elif kind == "pulse":
                out.prx[CENTER], out.per_pulse = value, True
            elif kind in ("cz", "beside"):
                getattr(out, kind)[q] = value
            else:
                setattr(out, kind.lower().replace(" ", "_"), value)
        return out


def turned(rho: Array, gate: Array, bit: int) -> Array:
    """A gate per circuit on one bit; the first axis runs over circuits."""
    batch, size, low = rho.shape[0], rho.shape[1], 2**bit
    high = size // (2 * low)
    rho = np.einsum("bij,bajck->baick", gate, rho.reshape(batch, high, 2, low, size)).reshape(batch, size, size)
    rho = np.einsum("bij,bkajc->bkaic", gate.conj(), rho.reshape(batch, size, high, 2, low))
    return np.asarray(rho.reshape(batch, size, size))


def mixed(rho: Array, bit: int, share: float) -> Array:
    index = np.arange(rho.shape[1])
    flip, value = index ^ (1 << bit), index >> bit & 1
    same = value[:, None] == value[None, :]
    return np.asarray((1 - share) * rho + share * np.where(same, (rho + rho[:, flip][:, :, flip]) / 2, 0))


def waited(rho: Array, bit: int, time: float, t1: float, t2: float) -> Array:
    value = np.arange(rho.shape[1]) >> bit & 1
    low = np.flatnonzero(value == 0)
    high = low + 2**bit
    fall = 1 - math.exp(-time / t1)
    out = rho * np.where(value[:, None] != value[None, :], math.exp(-time / min(t2, 2 * t1)), 1.0)
    out[:, low[:, None], low] += fall * rho[:, high[:, None], high]
    out[:, high[:, None], high] *= 1 - fall
    return np.asarray(out)


def differ(bits: Array, kept: float) -> Array:
    return np.where(bits[:, None] != bits[None, :], kept, 1.0)


@dataclass
class Family:
    """Circuits with one sequence of steps."""

    steps: tuple[tuple[str, tuple[int, ...], int], ...]  # name, qubits, pulses played
    gates: list[Array | None]
    names: list[str]
    measured: list[tuple[int, ...]]


# Indices of the 16 states by the center's bit, in the order of the leaf states.
SPLIT = [
    np.array([sum(int(LEAF_BITS[SLOT[q]][n]) << q for q in LEAVES) + (c << CENTER) for n in range(8)]) for c in (0, 1)
]


def leaked(rho: Array, away: Array, leaves: float, returns: float) -> tuple[Array, Array]:
    """The two blocks after a share of the center in 1 left its qubit levels and a share outside came back."""
    zero, one = (np.ix_(range(len(rho)), at, at) for at in SPLIT)
    out, back = leaves * rho[one], returns * away
    rho = rho * np.outer(*[np.where(BITS[CENTER] == 1, math.sqrt(1 - leaves), 1.0)] * 2)
    rho[zero] += back / 2
    rho[one] += back / 2
    return rho, away - back + out


def distributions(family: Family, errors: Errors) -> Array:
    """Outcome shares over the 16 states, by circuit, of circuits with one sequence of steps.

    rho holds the shots with the center in its qubit levels, away (over the leaves alone) the others."""
    batch = len(family.names)
    rho, away = np.zeros((batch, 16, 16), dtype=complex), np.zeros((batch, 8, 8), dtype=complex)
    rho[:, 0, 0], away[:, 0, 0] = 1 - errors.dropout, errors.dropout
    clock = [0.0] * 4

    def until(q: int, time: float) -> None:
        nonlocal rho, away
        if time - clock[q] > 1e-12:
            rho = waited(rho, q, time - clock[q], errors.t1[q], errors.t2[q])
            if q != CENTER:
                away = waited(away, SLOT[q], time - clock[q], errors.t1[q], errors.t2[q])
        clock[q] = time

    for (name, qubits, pulses), gate in zip(family.steps, family.gates, strict=True):
        start = max(clock[q] for q in qubits)
        for q in qubits:
            until(q, start)
        if gate is not None:
            q = qubits[0]
            loss = 1 - (1 - errors.prx[q]) ** (pulses if errors.per_pulse and q == CENTER else 1)
            rho = mixed(turned(rho, gate, q), q, loss)
            if q != CENTER:
                away = mixed(turned(away, gate, SLOT[q]), SLOT[q], loss)
            clock[q] = start + pulses * errors.quarter
            continue
        if name != "cz":
            raise ValueError(f"no rule for {name}")
        q = qubits[0] if qubits[1] == CENTER else qubits[1]
        x, c, alone = BITS[q], BITS[CENTER], LEAF_BITS[SLOT[q]]
        sign = 1.0 - 2.0 * (x * c)
        rho = rho * np.outer(sign, sign)
        away = away * differ(alone, 0.0)
        rho = (1 - errors.cz[q]) * rho + errors.cz[q] * mixed(mixed(rho, q, 1.0), CENTER, 1.0)
        rho = mixed(rho, CENTER, errors.beside[q])
        away = mixed(away, SLOT[q], errors.cz[q])
        for bits, kept in zip((x, c, x ^ c), errors.kept[q], strict=True):
            rho = rho * differ(bits, kept)
        if errors.leaves or errors.returns:
            rho, away = leaked(rho, away, errors.leaves, errors.returns)
        for z in qubits:
            clock[z] = start + errors.cz_time
    end = max(clock)
    for q in range(4):
        until(q, end)
    law = np.real(np.einsum("bii->bi", rho)).copy()
    gone = np.real(np.einsum("bii->bi", away))
    law[:, READS_ONE] += errors.one * gone
    law[:, READS_ONE - (1 << CENTER)] += (1 - errors.one) * gone
    count = sum(name == "cz" for name, _, _ in family.steps)
    lost = 1 - (1 - errors.scrambled) * (1 - errors.scrambled_per_cz) ** count
    law = (1 - lost) * law + lost / 16
    for q in range(4):
        up, down = errors.readout[q]
        other = law[:, np.arange(16) ^ (1 << q)]
        law = np.where(BITS[q] == 0, (1 - up) * law + down * other, (1 - down) * law + up * other)
    return np.asarray(law)


def pulses_of(step: Circuit) -> int:
    """Pulses of a PRX under the vendor's compiler: a quarter turn is one, any other angle two."""
    if step["name"] != "prx":
        return 0
    return 1 if math.isclose(abs(step["args"]["angle"]), math.pi / 2, abs_tol=1e-6) else 2


def families(circuits: list[Circuit], patch: Sequence[str]) -> list[Family]:
    grouped: dict[Any, list[Circuit]] = {}
    for circuit in circuits:
        steps = tuple(
            (s["name"], tuple(patch.index(q) for q in s["locus"]), pulses_of(s))
            for s in circuit["instructions"]
            if s["name"] != "measure"
        )
        grouped.setdefault(steps, []).append(circuit)
    out = []
    for steps, rows in grouped.items():
        plays = [[s for s in c["instructions"] if s["name"] != "measure"] for c in rows]
        gates: list[Array | None] = []
        for n, (name, _, _) in enumerate(steps):
            if name != "prx":
                gates.append(None)
                continue
            angle = np.array([p[n]["args"]["angle"] for p in plays])
            phase = np.array([p[n]["args"]["phase"] for p in plays])
            off = -1j * np.exp(-1j * phase) * np.sin(angle / 2)
            gates.append(np.array([[np.cos(angle / 2), off], [-off.conj(), np.cos(angle / 2)]]).transpose(2, 0, 1))
        read = [
            tuple(patch.index(q) for s in c["instructions"] if s["name"] == "measure" for q in s["locus"]) for c in rows
        ]
        out.append(Family(steps, gates, [c["name"] for c in rows], read))
    return out


def shares(rows: list[Family], errors: Errors) -> dict[str, Array]:
    out = {}
    for one in rows:
        for name, law, read in zip(one.names, distributions(one, errors), one.measured, strict=True):
            out[name] = np.bincount(
                sum(BITS[q] << n for n, q in enumerate(read)), weights=law, minlength=2 ** len(read)
            )
    return out


@dataclass
class Data:
    counts: dict[str, Array]
    order: list[list[str]]
    probes: list[Circuit]
    kernel: list[Circuit]
    compiled: list[Circuit]
    patch: tuple[str, ...]
    errors: Errors  # published loss, measured readout


def load(runs: list[Path] | None = None) -> Data:
    runs = runs or RUNS
    found = link.read_runs(runs, link.CASE_DIR)
    device = link.device_of(runs[0])
    counts: dict[str, Array] = {}
    probes: list[Circuit] = []
    kernel: list[Circuit] = []
    compiled: list[Circuit] = []
    order: list[list[str]] = []
    for n, job in enumerate(link.JOBS):
        table, circuits = found[job][:2]
        counts |= {f"{name}@{n}": value for name, value in table.items()}
        named = [{**c, "name": f"{c['name']}@{n}"} for c in circuits]
        order.append([c["name"] for c in named])
        probes += [c for c in named if c["name"].startswith(("link", "star"))]
        kernel += [c for c in named if probe.is_kernel(c["name"]) and "-f" in c["name"]]
        compiled += [c for c in named if probe.is_kernel(c["name"]) and "-f" not in c["name"]]
    readout = [(float(up), float(down)) for up, down in probe.readout_of(counts, 4)]
    times = (list(device.t1), list(device.t2), list(device.prx))
    errors = Errors(*times, dict(device.cz), readout, device.quarter, device.cz_time)
    return Data(counts, order, probes, kernel, compiled, tuple(device.patch), errors)


def deviance(counts: Array, law: Array) -> Array:
    """Signed root of each outcome's part of twice the log likelihood ratio against the observed shares."""
    expected = counts.sum() * np.maximum(law, 1e-9)
    part = np.where(counts > 0, counts * np.log(np.maximum(counts, 1e-9) / expected), 0.0) - counts + expected
    return np.asarray(np.sign(counts - expected) * np.sqrt(2 * np.maximum(part, 0)))


def fit(item: tuple[Data, str, dict[str, float]]) -> tuple[float, dict[str, float]]:
    """Deviance and parameters of one model from one start."""
    from scipy.optimize import least_squares

    data, model, factors = item
    names = MODELS[model]
    start, least, greatest = np.array([BOUNDS[n.partition(":")[0]] for n in names]).T
    rows = families(data.probes, data.patch)

    def residual(x: Array) -> Array:
        errors = data.errors.with_values(dict(zip(names, x * start, strict=True)))
        return np.concatenate([deviance(data.counts[n], law) for n, law in shares(rows, errors).items()])

    bounds = (least / start, greatest / start)
    first = np.array([factors.get(n.partition(":")[0], 1.0) for n in names])
    first = np.clip(first, bounds[0] + 1e-6, bounds[1] - 1e-6)
    found = least_squares(residual, first, bounds=bounds, diff_step=1e-3, max_nfev=150, ftol=1e-6)
    if found.status <= 0:
        raise RuntimeError(f"{model}: no convergence after {found.nfev} evaluations")
    return 2 * float(found.cost), {n: round(float(v), 5) for n, v in zip(names, found.x * start, strict=True)}


def fitted(data: Data) -> tuple[dict[str, dict[str, float]], dict[str, list[int]]]:
    """Per model, the parameters of the lowest deviance and the deviances of all starts."""
    rows = [(data, model, factors) for model in MODELS for factors in STARTS]
    found = parallel.ordered_map(fit, rows, min_items=1)
    best, reached = {}, {}
    for n, model in enumerate(MODELS):
        mine = found[n * len(STARTS) : (n + 1) * len(STARTS)]
        best[model] = min(mine, key=lambda row: row[0])[1]
        reached[model] = [round(deviance_) for deviance_, _ in mine]
    return best, reached


def pearson(counts: Array, law: Array) -> float:
    return float(((counts - counts.sum() * law) ** 2 / (counts.sum() * np.maximum(law, 1e-9))).sum())


def center_excess(data: Data, laws: dict[str, Array]) -> list[Array]:
    """Per job, in the order played, the seen less the modeled share of wrong readings of the center."""
    out = []
    ideal = {c["name"]: probe.ideal_bits(c, data.patch)[CENTER] for c in data.probes}
    for names in data.order:
        rows = []
        for name in names:
            if name in ideal:
                wrong = BITS[CENTER] != ideal[name]
                rows.append(float((data.counts[name] / data.counts[name].sum() - laws[name])[wrong].sum()))
        out.append(np.array(rows))
    return out


def leaves_wrong_together(data: Data, laws: dict[str, Array] | None = None) -> int:
    """Shots of the circuits on basis states with all three leaves wrong and the center right, seen or modeled."""
    total = 0.0
    for circuit in data.probes:
        name = circuit["name"]
        if "-zz-" in name:
            ideal = probe.ideal_bits(circuit, data.patch)
            hit = np.all([(BITS[q] != ideal[q]) == (q != CENTER) for q in range(4)], axis=0)
            law = data.counts[name] if laws is None else laws[name] * data.counts[name].sum()
            total += float(law[hit].sum())
    return round(total)


def cells(sums: dict[str, dict[str, float]], against: list[tuple[str, str]]) -> dict[str, Any]:
    """Sums per operand and job, and falls between models with the spread between circuits as their error."""
    out = {}
    for operand in ("s124", "s808"):
        for n, job in enumerate(link.JOBS):
            names = [k for k in next(iter(sums.values())) if k.startswith(operand) and k.endswith(f"@{n}")]
            table = {m: np.array([v[k] for k in names]) for m, v in sums.items()}
            falls = {}
            for before, after in against:
                step = table[before] - table[after]
                falls[f"{before} to {after}"] = [round(step.sum()), round(step.std() * math.sqrt(len(step)))]
            totals = {m: round(v.sum()) for m, v in table.items()}
            out[f"{operand} {job}"] = {"circuits": len(names), "sums": totals, "falls": falls}
    return out


class Scores(NamedTuple):
    row: dict[str, Any]
    framed_pearson: dict[str, float]
    framed: dict[str, float]
    compiled: dict[str, float]


def score(item: tuple[Data, dict[str, float]]) -> Scores:
    """The figures of one model, and its sums by kernel circuit."""
    data, values = item
    errors = data.errors.with_values(values)
    near, far, other = (
        shares(families(circuits, data.patch), errors) for circuits in (data.probes, data.kernel, data.compiled)
    )
    left = []
    for n in range(len(link.JOBS)):
        mine = {k: v for k, v in far.items() if k.endswith(f"@{n}")}
        law = probe.kernel_contrast(mine, "f")
        seen = probe.kernel_contrast({k: data.counts[k] / data.counts[k].sum() for k in mine}, "f")
        left.append({o: round(math.log(law[o] / seen[o]), 3) for o in sorted(law)})
    excess = center_excess(data, near)

    def total(laws: dict[str, Array]) -> dict[str, float]:
        return {n: float((deviance(data.counts[n], law) ** 2).sum()) for n, law in laws.items()}

    row = {
        "parameters": values,
        "probe_deviance": round(sum(total(near).values())),
        "probe_pearson": round(sum(pearson(data.counts[n], law) for n, law in near.items())),
        "probe_freedom": 15 * len(near) - len(values),
        "kernel_log_loss_left": left,
        "center_scatter": [round(float(e.std()), 3) for e in excess],
        "center_neighbor_correlation": [round(float(np.corrcoef(e[:-1], e[1:])[0, 1]), 2) for e in excess],
        "leaves_wrong_together": leaves_wrong_together(data, near),
    }
    return Scores(row, {n: pearson(data.counts[n], law) for n, law in far.items()}, total(far), total(other))


def scored(data: Data, parameters: dict[str, dict[str, float]]) -> dict[str, Any]:
    rows = parallel.ordered_map(score, [(data, values) for values in parameters.values()], min_items=1)
    found = dict(zip(parameters, rows, strict=True))
    models = {m: s.row for m, s in found.items()}
    chi = {m: s.framed_pearson for m, s in found.items()}
    near_framed = {m: s.framed for m, s in found.items()}
    near_compiled = {m: s.compiled for m, s in found.items()}
    zeros = [v for k, v in data.counts.items() if k.startswith("read-") and k.split("-")[1][CENTER] == "0"]
    ones = [float(v[BITS[CENTER] == 1].sum() / v.sum()) for v in zeros]
    first = {m: chi[m] for m in REGISTERED if m in chi}
    pairs = [(m, REVISED) for m in parameters if m != REVISED] if REVISED in parameters else []
    return {
        "models": models,
        "leaves_wrong_together_seen": leaves_wrong_together(data),
        "center_reads_one_without_pulse": [round(float(np.mean(ones)), 4), round(max(ones), 4)],
        "registered_framed_pearson": cells(
            first, [("couplers", "center pulses"), ("center pulses", "center dropout"), ("couplers", "center dropout")]
        ),
        "framed_deviance": cells(near_framed, pairs),
        "compiled_deviance": cells(near_compiled, pairs) if data.compiled else {},
    }


def record(parameters: dict[str, dict[str, float]], reached: dict[str, list[int]], data: Data) -> str:
    runs = [str(r.relative_to(ROOT)) for r in RUNS]
    body = {"schema": SCHEMA, "runs": runs, "deviance_by_start": reached, **scored(data, parameters)}
    return json.dumps(body, indent=1) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--fit", action="store_true")
    action.add_argument("--check", action="store_true")
    parser.add_argument("--out", type=Path, default=RECORD)
    args = parser.parse_args()
    data = load()
    if args.fit:
        held = json.loads(args.out.read_text(encoding="utf-8"))["models"]
        first = {m: held[m]["parameters"] for m in REGISTERED}
        best, reached = fitted(data)
        args.out.write_text(record(first | best, reached, data), encoding="utf-8")
        return 0
    held = args.out.read_text(encoding="utf-8")
    body = json.loads(held)
    if record({m: row["parameters"] for m, row in body["models"].items()}, body["deviance_by_start"], data) != held:
        print(f"{args.out}: differs from the recomputation", file=sys.stderr)
        return 1
    print(f"{args.out.name}: every figure recomputed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
