"""Richer noise models on the two runs one CZ factor and one readout factor leave unexplained, with held-out shots.

scripts/ghost_error_scale.py fits a CZ factor c and a readout factor r per run. This script splits every replica's
counts into a fit half and a held-out half, fits the model ladder of
docs/evidence/ghost-error-residual/PREDICTIONS.md on the fit half by multinomial likelihood, and reports the mean
total-variation distance on the held-out half beside a shuffled control. Every choice (the passing rungs, the
composition of the combination, the shift of a shuffled control) reads the fit half alone. Every model law is exact
(dynamic_density.probabilities after scheduled_idle_replay.relaxed), so the model carries no shot noise.

Usage:
    "$PYTHON" scripts/ghost_residual.py --out docs/evidence/ghost-error-residual/result.json
    "$PYTHON" scripts/ghost_residual.py --check docs/evidence/ghost-error-residual/result.json
    "$PYTHON" scripts/ghost_residual.py --report docs/evidence/ghost-error-residual/result.json
    "$PYTHON" scripts/ghost_residual.py --self-test
"""

from __future__ import annotations

import argparse
import copy
import functools
import hashlib
import io
import json
import math
import platform
import sys
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import ghost_error_scale  # noqa: E402
import ghost_event_scale  # noqa: E402
import ghost_run  # noqa: E402
import local_idle_controls  # noqa: E402
import numpy as np  # noqa: E402
import qiskit  # noqa: E402
from qiskit import QuantumCircuit, qpy  # noqa: E402
from qiskit.circuit import Delay  # noqa: E402
from scheduled_idle_replay import relaxed  # noqa: E402

import calibration_snapshot  # noqa: E402
import idle_padding  # noqa: E402
import parallel  # noqa: E402
import snapshot_laws  # noqa: E402

SCHEMA = "ghost-residual-v1"
# docs/evidence/anu_qrng/draw-2026-12-31T021035Z.json, indices 900 and 901.
SPLIT_SEED = 11409
NULL_SEED = 62825
NULL_DRAWS = 2000
RUNS = (
    "results/live/2026-10-11T152922.787095Z",
    "results/live/2026-10-12T055624.091217Z",
    "results/live/2026-10-13T020454.599853Z",
)
SOURCE_RUN, CONTROL_RUN = RUNS[1], RUNS[2]
PROBABILITY_FLOOR = 1e-12
KRAUS_SLACK = 1e-6
# Entries a worker keeps; a run of 16 replicas uses under 1,000 at once, and workers live as long as the run.
CHANNEL_LIMIT = 4096
CHANNELS: dict[bytes, np.ndarray] = {}
STEPS = (1.0, 0.5, 0.25, 0.125, 0.0625, 0.03125)
# Bounds and the linear step unit of each parameter kind; factor kinds (unit None) step in natural log.
KINDS: dict[str, tuple[float, float, float | None]] = {
    "c": (0.25, 20.0, None),
    "r": (0.1, 10.0, None),
    "cz": (0.25, 20.0, None),
    "e01": (0.1, 10.0, None),
    "e10": (0.1, 10.0, None),
    "kappa": (0.0, 8.0, 1.0),
    "m": (0.0, 0.3, 0.08),
}
RUNGS = ("0", "1", "1b", "2", "3", "4")
require = ghost_run.require

# A parameter name: ("c",), ("r",), ("kappa",), ("m",), ("cz", a, b), ("e01", q), ("e10", q).
Name = tuple[Any, ...]
Params = dict[Name, float]
Item = tuple[bytes, bytes, list[int], dict[str, Any], dict[str, Any]]


def serialized(circuit: QuantumCircuit) -> bytes:
    buffer = io.BytesIO()
    qpy.dump(circuit, buffer)
    return buffer.getvalue()


@functools.lru_cache(maxsize=256)
def loaded(payload: bytes) -> QuantumCircuit:
    return qpy.load(io.BytesIO(payload))[0]


def inserted_delays(original: QuantumCircuit, padded: QuantumCircuit) -> list[int]:
    """Positions in padded of the delays padding added; every other instruction is original's, in order."""
    positions: list[int] = []
    cursor = 0
    for k, instruction in enumerate(padded.data):
        own = original.data[cursor] if cursor < len(original.data) else None
        if instruction.operation.name == "delay" and (
            own is None
            or own.operation.name != "delay"
            or [padded.find_bit(q).index for q in instruction.qubits]
            != [original.find_bit(q).index for q in own.qubits]
        ):
            positions.append(k)
            continue
        require(own is not None and own.operation.name == instruction.operation.name, "padding reordered a circuit")
        cursor += 1
    require(cursor == len(original.data), "padding dropped an instruction")
    return positions


def kappa_circuit(padded: QuantumCircuit, positions: list[int], kappa: float) -> QuantumCircuit:
    chosen = set(positions)
    out = padded.copy_empty_like()
    for k, instruction in enumerate(padded.data):
        if k not in chosen:
            out.append(instruction)
            continue
        length = round(int(instruction.operation.duration) * kappa)
        if length > 0:
            out.append(Delay(length, unit="dt"), instruction.qubits)
    return out


def placebo_circuit(padded: QuantumCircuit, positions: list[int], kappa: float) -> QuantumCircuit:
    """Each qubit's inserted total, times kappa, moved to the next played qubit after its first instruction."""
    chosen = set(positions)
    totals: dict[int, int] = {}
    played: set[int] = set()
    for k, instruction in enumerate(padded.data):
        if instruction.operation.name in idle_padding.VIRTUAL:
            continue
        for bit in instruction.qubits:
            q = padded.find_bit(bit).index
            if k in chosen:
                totals[q] = totals.get(q, 0) + int(instruction.operation.duration)
            else:
                played.add(q)
    order = sorted(played)
    moved_total = {q: totals.get(order[(k + 1) % len(order)], 0) for k, q in enumerate(order)}
    out = padded.copy_empty_like()
    started: set[int] = set()
    for k, instruction in enumerate(padded.data):
        if k in chosen:
            continue
        out.append(instruction)
        if instruction.operation.name in idle_padding.VIRTUAL:
            continue
        for bit in instruction.qubits:
            q = padded.find_bit(bit).index
            if q in started:
                continue
            started.add(q)
            length = round(moved_total[q] * kappa)
            if length > 0:
                out.append(Delay(length, unit="dt"), [bit])
    return out


def shifted_events(circuit: QuantumCircuit, probability: float) -> QuantumCircuit:
    """local_idle_controls.with_events with every flip on the next qubit of the circuit."""
    from qiskit_aer.noise import pauli_error

    positions = dict(ghost_event_scale.event_positions(circuit))
    error = pauli_error([("X", probability), ("I", 1.0 - probability)])
    out = circuit.copy_empty_like()
    for position, instruction in enumerate(circuit.data):
        event = positions.get(position)
        target = None if event is None else circuit.qubits[(event + 1) % circuit.num_qubits]
        if target is not None and instruction.operation.name == "measure":
            out.append(error, [target])
        out.append(instruction)
        if target is not None and instruction.operation.name == "reset":
            out.append(error, [target])
    return out


def law(item: Item) -> list[float]:
    """The exact law of one replica under a local model (factors already mapped to the restricted qubits)."""
    import dynamic_density

    plain, padded, positions, snapshot, model = item
    cap = ghost_error_scale.CZ_CAP
    instructions = dict(snapshot["instructions"])
    instructions["cz"] = [
        dict(row, error=None if row["error"] is None else min(model["cz"][frozenset(row["qargs"])] * row["error"], cap))
        for row in instructions["cz"]
    ]
    qubits = [
        dict(
            q,
            e01=ghost_error_scale.flip(q["e01"], model["e01"][k]),
            e10=ghost_error_scale.flip(q["e10"], model["e10"][k]),
        )
        for k, q in enumerate(snapshot["qubits"])
    ]
    noise = noise_of(dict(snapshot, instructions=instructions), qubits)
    kappa, m = model["kappa"], model["m"]
    if kappa is None:
        circuit = loaded(plain)
    elif model["placebo"]:
        circuit = placebo_circuit(loaded(padded), positions, kappa)
    else:
        circuit = kappa_circuit(loaded(padded), positions, kappa)
    circuit = relaxed(circuit, noise)
    if m > 0:
        flips = shifted_events if model["placebo"] else local_idle_controls.with_events
        circuit = flips(circuit, m)
    accept_kraus_truncation(dynamic_density)
    cached_channels(dynamic_density)
    return [float(v) for v in dynamic_density.probabilities(circuit, noise)]


def complete_name(operation: Any) -> str:
    """The operation's name, refused where name and parameters leave its action open (a custom gate's definition)."""
    from qiskit.circuit import Gate, Instruction

    custom = type(operation) in (Gate, Instruction) and not any(isinstance(p, np.ndarray) for p in operation.params)
    require(not custom, f"gate {operation.name} is custom, and a cache key would not hold its definition")
    return str(operation.name)


def channel_key(error: Any) -> bytes:
    """A digest of a quantum error's content: each term's probability, gates, qubits and parameters, bit for bit."""
    content = tuple(
        (
            float(probability),
            circuit.num_qubits,
            tuple(
                (
                    complete_name(instruction.operation),
                    tuple(circuit.find_bit(q).index for q in instruction.qubits),
                    getattr(instruction.operation, "unit", None),
                    tuple(
                        (p.shape, p.dtype.str, p.tobytes()) if isinstance(p, np.ndarray) else p
                        for p in instruction.operation.params
                    ),
                )
                for instruction in circuit.data
            ),
        )
        for circuit, probability in zip(error.circuits, error.probabilities, strict=True)
    )
    # repr writes a float with every bit, and a digest keeps an entry small: the content itself takes about 10 kB.
    return hashlib.sha256(repr(content).encode()).digest()


def cached_channels(dynamic_density: Any) -> None:
    """Keep the Kraus form of each distinct error for the life of the process.

    dynamic_density keeps them for one law. A step of the search moves one factor, so almost every error of a law
    equals one that this process has converted, and the conversion took 57 to 60 percent of a law.
    """
    evolution = dynamic_density._Evolution
    if getattr(evolution, "cached", False):
        return
    convert = evolution._kraus

    def kraus(self: Any, error: Any) -> np.ndarray:
        # The errors of a law live as long as its evolution, so their ids are unique within it.
        if id(error) not in self.kraus_cache:
            key = channel_key(error)
            if key not in CHANNELS:
                if len(CHANNELS) >= CHANNEL_LIMIT:
                    CHANNELS.clear()
                CHANNELS[key] = convert(self, error)
            self.kraus_cache[id(error)] = CHANNELS[key]
        return self.kraus_cache[id(error)]

    evolution._kraus = kraus
    evolution.cached = True


@functools.lru_cache(maxsize=16)
def gate_noise(snapshot: str) -> Any:
    """The noise model of a snapshot given as JSON; readout errors are replaced for each law. One takes 3.8 MB."""
    return calibration_snapshot.noise_model(json.loads(snapshot))[1]


def noise_of(snapshot: dict[str, Any], qubits: list[dict[str, Any]]) -> Any:
    """calibration_snapshot.noise_model with the readout of qubits, on gate errors built once per snapshot."""
    from qiskit_aer.noise import ReadoutError

    noise = copy.copy(gate_noise(json.dumps(snapshot)))
    noise._local_readout_errors = {}
    for q, qubit in enumerate(qubits):
        e10, e01 = qubit["e10"], qubit["e01"]
        noise._local_readout_errors[(q,)] = ReadoutError([[1.0 - e10, e10], [e01, 1.0 - e01]])
    return noise


def accept_kraus_truncation(dynamic_density: Any) -> None:
    """Rescale a branch sum within KRAUS_SLACK of 1 before dynamic_density's 1e-9 test.

    A scaled CZ error can leave the Kraus form of a channel short of trace preserving by a few 1e-8, since the
    eigenvalue cut of the Choi matrix drops small terms; one evaluation stopped the run at 1 - 2.9e-8.
    """
    evolution = dynamic_density._Evolution
    if getattr(evolution, "rescaled", False):
        return
    distribution = evolution.distribution

    def within_slack(self: Any) -> np.ndarray:
        out: np.ndarray = distribution(self)
        total = math.fsum(out)
        require(abs(total - 1.0) < KRAUS_SLACK, f"branch traces sum to {total}")
        return out / total

    evolution.distribution = within_slack
    evolution.rescaled = True


def require_reset_channels(circuit: QuantumCircuit, snapshot: dict[str, Any], member: str) -> None:
    """Every reset carries its own channel in the noise model.

    dynamic_density skips the first channel after a reset as the reset error, so a reset without one would lose the
    flip that rung 4 places behind it.
    """
    from qiskit_aer.utils import insert_noise

    noise = calibration_snapshot.noise_model(snapshot)[1]
    data = insert_noise(circuit, noise, transpile=False).data
    for position, instruction in enumerate(data):
        if instruction.operation.name != "reset":
            continue
        following = data[position + 1] if position + 1 < len(data) else None
        require(
            following is not None
            and following.operation.name == "quantum_channel"
            and list(following.qubits) == list(instruction.qubits),
            f"{member}: a reset qubit has no local reset channel",
        )


def build(run_name: str, index: dict[str, Any]) -> list[dict[str, Any]]:
    """Each replica of the run: restricted circuits, restricted snapshot, integer counts and its physical support."""
    prepared = ghost_event_scale.prepare(run_name, index)
    replicas = []
    for member in prepared["members"]:
        snapshot = json.loads((ROOT / prepared["execution"][member]).read_text(encoding="utf-8"))
        for k, circuit in enumerate(prepared["replicas"][member]):
            reduced, qubits = snapshot_laws.restrict_circuit(circuit)
            # snapshot_laws.restrict_circuit reorders through the DAG, so the padded replica keeps its own order
            # on the restricted bits, and the positions of the inserted delays hold.
            padded = prepared["padded"][member][k]
            reduced_padded = reduced.copy_empty_like()
            for instruction in padded.data:
                reduced_padded.append(instruction)
            shots = prepared["shots"][member]
            exact = np.asarray(prepared["measured"][member][k]) * shots
            counts = np.rint(exact).astype(np.int64)
            require(int(counts.sum()) == shots, f"{member}: rounded counts do not sum to the shots")
            require(float(np.abs(exact - counts).max()) < 0.01, f"{member}: a hardware frequency is no count ratio")
            measured: set[int] = set()
            bits: set[int] = set()
            for instruction in reduced.data:
                if instruction.operation.name == "measure":
                    measured.add(qubits[reduced.find_bit(instruction.qubits[0]).index])
                    bits.add(reduced.find_bit(instruction.clbits[0]).index)
            couplers = sorted(tuple(sorted(c)) for c in ghost_error_scale.footprint([circuit])[1])
            restricted = snapshot_laws.restrict(snapshot, qubits)
            require_reset_channels(reduced, restricted, member)
            payload, payload_padded = serialized(reduced), serialized(reduced_padded)
            replicas.append(
                {
                    "member": member,
                    "replica": k,
                    "qubits": qubits,
                    "measured_qubits": sorted(measured),
                    "couplers": couplers,
                    "outcomes": 2 ** len(bits) - 1,
                    "plain": payload,
                    "padded": payload_padded,
                    "positions": inserted_delays(circuit, padded),
                    "snapshot": restricted,
                    "counts": counts,
                }
            )
    return replicas


def split(replicas: list[dict[str, Any]], generator: np.random.Generator) -> None:
    for replica in replicas:
        counts = replica["counts"]
        replica["fit"] = generator.multivariate_hypergeometric(counts, int(counts.sum()) // 2)
        replica["held"] = counts - replica["fit"]


def groups_of(replicas: list[dict[str, Any]]) -> list[list[int]]:
    """Replica indices of each connected component of shared physical qubits, in first-replica order."""
    found: list[tuple[set[int], list[int]]] = []
    for k, replica in enumerate(replicas):
        qubits, members = set(replica["qubits"]), [k]
        for entry_ in [e for e in found if e[0] & qubits]:
            qubits |= entry_[0]
            members += entry_[1]
            found.remove(entry_)
        found.append((qubits, members))
    return sorted((sorted(members) for _, members in found), key=min)


def one_by_one(function: Any, items: Sequence[Any]) -> list[Any]:
    """[function(item) for item in items], on one pool of the full worker budget and one item per task.

    parallel.ordered_map takes one worker for each item up to the budget and starts a new pool when that count changes.
    The steps of a search ask for 1 to 32 laws in turn, so its workers lived a few seconds each and mostly imported
    Qiskit. It also hands out blocks of items, and a block of long refits keeps one worker busy after the others end.
    """
    budget = parallel.workers()
    if budget == 1 or len(items) < 2:
        return [function(item) for item in items]
    with parallel._worker_environment():
        pool = parallel._executor(budget)
        futures = [pool.submit(function, item) for item in items]
    try:
        return [future.result() for future in futures]
    except BaseException:
        for future in futures:
            future.cancel()
        raise


def pooled_laws(items: list[Item]) -> list[list[float]]:
    return one_by_one(law, items)


class Model:
    """Laws of one run's replicas under named parameters, cached by the parameters each replica carries."""

    def __init__(self, replicas: list[dict[str, Any]]) -> None:
        self.replicas = replicas
        self.cache: dict[tuple[Any, ...], np.ndarray] = {}
        self.evaluations = 0

    def item(self, k: int, params: Params, placebo: bool) -> tuple[tuple[Any, ...], Item]:
        replica = self.replicas[k]
        qubits = replica["qubits"]
        c, r = params.get(("c",), 1.0), params.get(("r",), 1.0)
        local = {q: i for i, q in enumerate(qubits)}
        cz = {frozenset((local[a], local[b])): params.get(("cz", a, b), c) for a, b in replica["couplers"]}
        for row in replica["snapshot"]["instructions"]["cz"]:
            cz.setdefault(frozenset(row["qargs"]), c)
        measured = set(replica["measured_qubits"])
        e01 = [params.get(("e01", q), r) if q in measured else r for q in qubits]
        e10 = [params.get(("e10", q), r) if q in measured else r for q in qubits]
        kappa, m = params.get(("kappa",)), params.get(("m",), 0.0)
        placebo = placebo and (kappa is not None or m > 0)
        model = {"cz": cz, "e01": e01, "e10": e10, "kappa": kappa, "m": m, "placebo": placebo}
        couplers = tuple(cz[frozenset((local[a], local[b]))] for a, b in replica["couplers"])
        key = (k, c, couplers, tuple(e01), tuple(e10), kappa, m, placebo)
        return key, (replica["plain"], replica["padded"], replica["positions"], replica["snapshot"], model)

    def laws(self, requests: list[tuple[int, Params, bool]]) -> list[np.ndarray]:
        keyed = [self.item(*request) for request in requests]
        missing = {key: item for key, item in keyed if key not in self.cache}
        self.evaluations += len(missing)
        values = pooled_laws(list(missing.values()))
        for key, value in zip(missing, values, strict=True):
            self.cache[key] = np.asarray(value)
        return [self.cache[key] for key, _ in keyed]


def log_likelihood(counts: np.ndarray, probability: np.ndarray) -> float:
    return float(counts @ np.log(np.maximum(probability, PROBABILITY_FLOOR)))


def moved(value: float, kind: str, step: float) -> float:
    low, high, unit = KINDS[kind]
    proposal = value * math.exp(step) if unit is None else value + step * unit
    return min(max(proposal, low), high)


def search(model: Model, blocks: list[dict[str, Any]], steps: tuple[float, ...] = STEPS) -> list[Params]:
    """Lockstep coordinate search of independent blocks on the fit half.

    A block holds free (names), params (start values of every name it uses) and replicas (indices).
    """
    fits: list[Params] = [dict(b["params"]) for b in blocks]

    def score(requests: list[tuple[int, Params]]) -> list[float]:
        flat = [(k, params, False) for b, params in requests for k in blocks[b]["replicas"]]
        values = iter(model.laws(flat))
        return [
            sum(log_likelihood(model.replicas[k]["fit"], next(values)) for k in blocks[b]["replicas"])
            for b, _ in requests
        ]

    best = score(list(enumerate(fits)))
    width = max((len(b["free"]) for b in blocks), default=0)
    for step in steps:
        improved = True
        while improved:
            improved = False
            for slot in range(width):
                requests = []
                for b, block in enumerate(blocks):
                    if slot >= len(block["free"]):
                        continue
                    name = block["free"][slot]
                    for sign in (1.0, -1.0):
                        value = moved(fits[b][name], name[0], sign * step)
                        if value != fits[b][name]:
                            requests.append((b, {**fits[b], name: value}))
                for (b, params), value_ in zip(requests, score(requests), strict=True):
                    if value_ > best[b] + 1e-7:
                        best[b], fits[b], improved = value_, params, True
    return fits


def held_distance(model: Model, k: int, probability: np.ndarray) -> float:
    held = model.replicas[k]["held"]
    return ghost_run.tv(held / held.sum(), probability)


def held_distances(model: Model, params: list[Params], placebo: bool = False) -> list[float]:
    """Held-out TV distance of each replica under its parameters."""
    laws = model.laws([(k, params[k], placebo) for k in range(len(model.replicas))])
    return [held_distance(model, k, probability) for k, probability in enumerate(laws)]


def fit_distances(model: Model, params: list[Params], placebo: bool = False) -> list[float]:
    """Fit-half TV distance of each replica under its parameters; every selection reads these."""
    laws = model.laws([(k, params[k], placebo) for k in range(len(model.replicas))])
    fits = (replica["fit"] for replica in model.replicas)
    return [ghost_run.tv(fit / fit.sum(), probability) for fit, probability in zip(fits, laws, strict=True)]


def null_distances(model: Model, params: list[Params]) -> dict[str, float]:
    """Mean and 95th percentile of the run's mean TV when the held counts are drawn from the model's own laws."""
    laws = model.laws([(k, params[k], False) for k in range(len(model.replicas))])
    generator = np.random.Generator(np.random.PCG64(NULL_SEED))
    total = np.zeros(NULL_DRAWS)
    for replica, values in zip(model.replicas, laws, strict=True):
        shots = int(replica["held"].sum())
        probability = np.clip(values, 0.0, None)
        probability = probability / probability.sum()
        drawn = generator.multinomial(shots, probability, size=NULL_DRAWS)
        total += 0.5 * np.abs(drawn / shots - probability).sum(axis=1)
    total /= len(laws)
    return {"floor": float(total.mean()), "p95": float(np.percentile(total, 95))}


def element_names(replicas: list[dict[str, Any]], chosen: list[int], rung: str) -> list[list[Name]]:
    """The group's per-element names by element: a qubit's (e01, e10) pair, or one coupler factor."""
    if rung == "2":
        qubits = sorted({q for k in chosen for q in replicas[k]["measured_qubits"]})
        return [[("e01", q), ("e10", q)] for q in qubits]
    couplers = sorted({c for k in chosen for c in replicas[k]["couplers"]})
    return [[("cz", a, b)] for a, b in couplers]


def identified(replicas: list[dict[str, Any]], chosen: list[int], rungs: Sequence[str]) -> bool:
    """Whether the group's parameter count stays below the outcomes of the replicas that carry the parameters."""
    count = 0
    carrying: set[int] = set()
    for rung in rungs:
        count += sum(len(e) for e in element_names(replicas, chosen, rung))
        carrying |= {k for k in chosen if replicas[k]["measured_qubits" if rung == "2" else "couplers"]}
    return count < sum(replicas[k]["outcomes"] for k in carrying)


def fit_ladder(
    model: Model,
    rungs: list[str],
    drop: int | None = None,
    start: list[Params] | None = None,
    held_shared: Params | None = None,
) -> list[Params]:
    """Parameters per replica for the named rungs fitted on the fit halves, leaving out replica drop.

    Global names (c, r, and kappa or m when a rung asks) come first, unless held_shared gives them; each group's
    per-element names follow with the global ones held. An unidentified group keeps the global values. A start (warm
    start) skips the coarse steps, and with drop set only the group holding that replica refits.
    """
    replicas = model.replicas
    keep = [k for k in range(len(replicas)) if k != drop]
    initial: Params = {("c",): 3.0, ("r",): 1.0}
    if "1" in rungs or "1b" in rungs:
        initial[("kappa",)] = 1.0
    if "4" in rungs:
        initial[("m",)] = 0.02
    if start is not None:
        initial = {name: start[0][name] for name in initial}
    steps = STEPS if start is None else STEPS[3:]
    free: list[Name] = [("c",), ("r",)]
    free += [("kappa",)] if "1b" in rungs else []
    free += [("m",)] if "4" in rungs else []
    if held_shared is None:
        shared = search(model, [{"free": free, "params": initial, "replicas": keep}], steps)[0]
    else:
        shared = held_shared
    result = [dict(shared) for _ in replicas]
    local = [r for r in ("2", "3") if r in rungs]
    if not local:
        return result
    blocks, owners = [], []
    for group in groups_of(replicas):
        if not identified(replicas, group, local) or (drop is not None and drop not in group):
            continue
        params = dict(shared)
        names = [name for rung in local for element in element_names(replicas, group, rung) for name in element]
        for name in names:
            default = shared[("c",)] if name[0] == "cz" else shared[("r",)]
            params[name] = default if start is None else start[group[0]].get(name, default)
        blocks.append({"free": names, "params": params, "replicas": [k for k in group if k != drop]})
        owners.append(group)
    for group, fitted in zip(owners, search(model, blocks, steps), strict=True):
        for k in group:
            result[k] = fitted
    return result


def calibrated_rate(replica: dict[str, Any], name: Name) -> float | None:
    """The calibrated error a local factor multiplies, or None where the replica lacks the element."""
    local = {q: i for i, q in enumerate(replica["qubits"])}
    snapshot = replica["snapshot"]
    if name[0] == "cz":
        if (name[1], name[2]) not in {tuple(c) for c in replica["couplers"]}:
            return None
        pair = {local[name[1]], local[name[2]]}
        errors = [row["error"] for row in snapshot["instructions"]["cz"] if set(row["qargs"]) == pair]
        return float(errors[0] or 0.0) if errors else 0.0
    if name[1] not in replica["measured_qubits"]:
        return None
    return float(snapshot["qubits"][local[name[1]]][name[0]])


def effective_rate(kind: str, base: float, factor: float) -> float:
    if kind == "cz":
        return min(factor * base, ghost_error_scale.CZ_CAP)
    return ghost_error_scale.flip(base, factor)


def shuffled(model: Model, params: list[Params], rungs: list[str], shift: int) -> list[Params]:
    """params with the fitted effective rates (factor times calibrated error) moved among a group's elements.

    A rate never moves by zero places and the group's rate sum holds. An element with a calibrated rate of 0 can
    hold no rate under a factor, so it stays out of the cycle; a cycle of one element moves nothing.
    """
    out = [dict(p) for p in params]
    local = [r for r in ("2", "3") if r in rungs]
    for group in groups_of(model.replicas):
        if not local or not identified(model.replicas, group, local):
            continue
        for rung in local:
            elements = element_names(model.replicas, group, rung)
            for column in zip(*elements, strict=True):
                for k in group:
                    base: dict[Name, float] = {}
                    for name in column:
                        for i in (k, *group):
                            rate = calibrated_rate(model.replicas[i], name)
                            if rate is not None:
                                base[name] = rate
                                break
                    live = [name for name in column if base.get(name, 0.0) > 0.0]
                    n = len(live)
                    if n < 2:
                        continue
                    offset = (shift - 1) % (n - 1) + 1
                    for i, name in enumerate(live):
                        source = live[(i + offset) % n]
                        out[k][name] = effective_rate(name[0], base[source], params[k][source]) / base[name]
    return out


def control_limit(rungs: list[str]) -> str | None:
    """What the moved-idle and moved-flip placebos leave confounded."""
    notes = []
    if "1" in rungs or "1b" in rungs:
        notes.append(
            "The moved idle changes the qubit that idles and the time it idles at once, since it lands in one delay "
            "after the first instruction; no unshifted front placebo separates timing from qubit identity."
        )
    if "4" in rungs:
        notes.append(
            "The moved flip changes the channel as well as its place: a flip moved onto a qubit with no later "
            "instruction does nothing, and the flips around a measurement and its reset become two flips on an "
            "unreset neighbor."
        )
    return " ".join(notes) or None


def control_distance(model: Model, params: list[Params], rungs: list[str]) -> dict[str, Any] | None:
    """The shuffled control with the lowest fit-half mean TV, scored on the held-out half, or None."""
    local = [r for r in ("2", "3") if r in rungs]
    placebo = any(r in rungs for r in ("1", "1b", "4"))
    sizes = [
        len(element_names(model.replicas, group, rung))
        for group in groups_of(model.replicas)
        for rung in local
        if identified(model.replicas, group, local)
    ]
    largest = max(sizes, default=0)
    if not placebo and largest < 2:
        return None
    rows = []
    for shift in range(1, max(largest, 2)):
        values = fit_distances(model, shuffled(model, params, rungs, shift), placebo)
        rows.append((float(np.mean(values)), shift))
    best = min(rows)
    held = held_distances(model, shuffled(model, params, rungs, best[1]), placebo)
    unshuffled = sorted(
        {
            name
            for k, replica in enumerate(model.replicas)
            for name in params[k]
            if name[0] in ("cz", "e01", "e10") and calibrated_rate(replica, name) == 0.0
        }
    )
    return {
        "fit": best[0],
        "held": float(np.mean(held)),
        "shift": best[1],
        "shifts": len(rows),
        "all_fit": [round(row[0], 9) for row in rows],
        "zero_rate_left_out": [list(name) for name in unshuffled],
        "limit": control_limit(rungs),
    }


def encode(params: Params) -> list[list[Any]]:
    return [[*name, value] for name, value in sorted(params.items(), key=lambda item: str(item[0]))]


def decode(rows: list[list[Any]]) -> Params:
    return {tuple(row[:-1]): row[-1] for row in rows}


def entering(model: Model, params: list[Params], rungs: list[str]) -> dict[Name, set[float]]:
    """Every fitted parameter that enters a law, with the values the replicas read.

    A factor on a calibrated rate of 0 enters no law; c and r enter where a replica has an element of nonzero rate
    without a local factor. kappa is fitted in rung 1b and fixed at 1 in rung 1.
    """
    found: dict[Name, set[float]] = {}
    for replica, p in zip(model.replicas, params, strict=True):
        elements: list[tuple[Name, Name]] = [(("cz", a, b), ("c",)) for a, b in replica["couplers"]]
        elements += [((kind, q), ("r",)) for q in replica["measured_qubits"] for kind in ("e01", "e10")]
        for name, shared in elements:
            if calibrated_rate(replica, name):
                used = name if name in p else shared
                found.setdefault(used, set()).add(p[used])
        if "1b" in rungs and replica["positions"]:
            found.setdefault(("kappa",), set()).add(p[("kappa",)])
        if "4" in rungs:
            found.setdefault(("m",), set()).add(p[("m",)])
    return found


def at_bounds(found: dict[Name, set[float]]) -> list[list[Any]]:
    return [
        [*name, value]
        for name, values in sorted(found.items(), key=lambda item: str(item[0]))
        for value in sorted(values)
        # A step in log factor back onto a bound lands within rounding of it, not on it.
        if any(math.isclose(value, bound, rel_tol=1e-9, abs_tol=1e-12) for bound in KINDS[name[0]][:2])
    ]


@functools.lru_cache(maxsize=4096)
def cz_channel(pair: str, factor: float, qargs: tuple[int, int]) -> np.ndarray:
    """The noise model's channel on one CZ of a two-qubit snapshot (as JSON) with its calibrated error times factor."""
    from qiskit.quantum_info import SuperOp

    snapshot = json.loads(pair)
    for row in snapshot["instructions"]["cz"]:
        if row["error"] is not None:
            row["error"] = min(factor * row["error"], ghost_error_scale.CZ_CAP)
    noise: Any = calibration_snapshot.noise_model(snapshot)[1]
    return np.asarray(SuperOp(noise._local_quantum_errors["cz"][qargs].to_quantumchannel()).data)


def cz_on_relaxation_floor(model: Model, found: dict[Name, set[float]]) -> list[list[Any]]:
    """Coupler factors with the channel of factor 0: the counts cannot tell any factor from 0 up to this value apart."""
    out = []
    for name, values in sorted(found.items(), key=lambda item: str(item[0])):
        if name[0] != "cz":
            continue
        for value in sorted(values):
            flat = True
            for replica in model.replicas:
                if not calibrated_rate(replica, name):
                    continue
                local = {q: i for i, q in enumerate(replica["qubits"])}
                pair = ghost_event_scale.restricted(replica["snapshot"], [local[name[1]], local[name[2]]])
                key = json.dumps(pair, sort_keys=True)
                for row in pair["instructions"]["cz"]:
                    qargs = (row["qargs"][0], row["qargs"][1])
                    flat = flat and np.allclose(cz_channel(key, value, qargs), cz_channel(key, 0.0, qargs), 0.0, 1e-12)
            if flat:
                out.append([*name, value])
    return out


def entry(model: Model, params: list[Params], rungs: list[str]) -> dict[str, Any]:
    held = held_distances(model, params)
    groups = groups_of(model.replicas)
    local = [r for r in ("2", "3") if r in rungs]
    found = entering(model, params, rungs)
    return {
        "rungs": rungs,
        "parameters": len(found),
        "at_bounds": at_bounds(found),
        "cz_on_relaxation_floor": cz_on_relaxation_floor(model, found),
        "fit": float(np.mean(fit_distances(model, params))),
        "held": float(np.mean(held)),
        "held_per_replica": [round(v, 12) for v in held],
        "held_per_group": [float(np.mean([held[k] for k in g])) for g in groups],
        "unidentified_groups": [i for i, g in enumerate(groups) if local and not identified(model.replicas, g, local)],
        **null_distances(model, params),
        "control": control_distance(model, params, rungs),
        "params": [encode(p) for p in params],
    }


def passes(candidate: dict[str, Any], baseline: dict[str, Any], half: str = "fit") -> bool:
    """Below rung 0 and below the shuffled control on the given half; "fit" selects and "held" reports."""
    control = candidate["control"]
    return control is not None and candidate[half] < baseline[half] and candidate[half] < control[half]


def combination(record: dict[str, Any]) -> list[str]:
    """The passing rungs; rungs 1 and 1b share the padding, so the lower fit-half one of the two stays."""
    passing: list[str] = record["passing"]
    if "1" in passing and "1b" in passing:
        worse = max(("1", "1b"), key=lambda r: record["rungs"][r]["fit"])
        return [r for r in passing if r != worse]
    return passing


def eligible(model: Model) -> list[int]:
    """The replicas of every group in which at least three replicas apply a CZ."""
    return [
        k
        for group in groups_of(model.replicas)
        if sum(bool(model.replicas[i]["couplers"]) for i in group) >= 3
        for k in group
    ]


@functools.cache
def worker_models() -> dict[str, Model]:
    return load_models()


def refit_without(item: tuple[str, list[str], int, list[Any], list[Any] | None]) -> list[Any]:
    """The parameters of replica k after a refit of the run without it. A worker refits one replica at a time, since
    the searches inside one refit hold too few laws at once to fill a pool."""
    name, rungs, k, start, held_shared = item
    model = worker_models()[name]
    shared = None if held_shared is None else dict(decode(held_shared))
    fitted = fit_ladder(model, rungs, drop=k, start=[decode(p) for p in start], held_shared=shared)
    model.cache.clear()
    return encode(fitted[k])


def scored_rows(model: Model, chosen: list[int], pairs: list[list[Any]]) -> dict[str, Any]:
    """Held-out TV of each left-out replica under its rung 0 parameters and under the rung's, both refitted."""
    requests = [(k, decode(p), False) for k, pair in zip(chosen, pairs, strict=True) for p in pair]
    laws = model.laws(requests)
    values = [held_distance(model, request[0], law_) for request, law_ in zip(requests, laws, strict=True)]
    rows = [values[i : i + 2] for i in range(0, len(values), 2)]
    return {
        "replicas": chosen,
        "baseline": float(np.mean([row[0] for row in rows])),
        "held": float(np.mean([row[1] for row in rows])),
        "rows": rows,
        "params": pairs,
    }


def leave_one_out(name: str, model: Model, record: dict[str, Any], order: list[str]) -> None:
    """Adds to each rung the held-out TV of every eligible replica, refitted from the full fit without it.

    A rung with per-element factors alone keeps the full fit's c and r, on both sides. A rung with a global
    parameter refits c and r without the replica, on both sides.
    """
    chosen = eligible(model)
    if not chosen or not order:
        return
    rows = record["rungs"]
    base = rows["0"]["params"]
    local = {rung for rung in order if all(r in ("2", "3") for r in rows[rung]["rungs"])}
    columns = [*(["0"] if local != set(order) else []), *order]
    # The refits of the combination take many times as long as the others, so they start first.
    items = {
        (rung, k): (name, rows[rung]["rungs"], k, rows[rung]["params"], base[0] if rung in local else None)
        for rung in sorted(columns, key=lambda rung: -len(rows[rung]["rungs"]))
        for k in chosen
    }
    fitted = dict(zip(items, one_by_one(refit_without, list(items.values())), strict=True))
    refits = {rung: [fitted[rung, k] for k in chosen] for rung in columns}
    for rung in order:
        before = [base[k] for k in chosen] if rung in local else refits["0"]
        pairs = [list(pair) for pair in zip(before, refits[rung], strict=True)]
        rows[rung]["leave_one_out"] = scored_rows(model, chosen, pairs)


def select(record: dict[str, Any]) -> None:
    baseline = record["rungs"]["0"]
    record["passing"] = [r for r in RUNGS[1:] if passes(record["rungs"][r], baseline)]
    record["held_passing"] = [r for r in RUNGS[1:] if passes(record["rungs"][r], baseline, "held")]


def rescored(model: Model, row: dict[str, Any]) -> dict[str, Any]:
    """A retained fit scored again; its parameters and any leave-one-out entry stay."""
    out = entry(model, [decode(p) for p in row["params"]], row["rungs"])
    if "leave_one_out" in row:
        out["leave_one_out"] = row["leave_one_out"]
    return out


def run_ladder(name: str, model: Model, record: dict[str, Any], save: Any) -> None:
    for rung in RUNGS:
        start = time.time()
        kept = record["rungs"].get(rung)
        row = record["rungs"][rung] = rescored(model, kept) if kept else entry(model, fit_ladder(model, [rung]), [rung])
        control = row["control"]["fit"] if row["control"] else None
        print(
            f"{name} rung {rung}: fit {row['fit']:.5f} control {control} held {row['held']:.5f} "
            f"({time.time() - start:.0f} s, {model.evaluations} laws)",
            flush=True,
        )
        save()
    select(record)
    combined = combination(record)
    kept = record["rungs"].pop("5", None)
    if len(combined) > 1:
        if kept and kept["rungs"] == combined:
            record["rungs"]["5"] = rescored(model, kept)
        else:
            record["rungs"]["5"] = entry(model, fit_ladder(model, combined), combined)
        print(f"{name} rung 5 {combined}: held {record['rungs']['5']['held']:.5f}", flush=True)
    save()


def run_leave_one_out(name: str, model: Model, record: dict[str, Any], save: Any) -> None:
    wanted = [*record["passing"], *(["5"] if "5" in record["rungs"] else [])]
    order = [rung for rung in wanted if "leave_one_out" not in record["rungs"][rung]]
    start = time.time()
    leave_one_out(name, model, record, order)
    for rung in order:
        row = record["rungs"][rung].get("leave_one_out")
        if row:
            print(f"{name} rung {rung} leave-one-out {row['baseline']:.5f} -> {row['held']:.5f}", flush=True)
    print(f"{name} leave-one-out ({time.time() - start:.0f} s)", flush=True)
    save()


def transfer(source: dict[str, Any], model: Model, base: list[Params]) -> dict[str, Any]:
    """The source run's fitted factors on this run.

    couplers, readout, kappa and flip replace the named factors of this run's rung 0 fit without a refit, so c and r
    stay at values fitted without that term. The _tuple rows take the source's c, r and term together without a
    refit. The _refit rows hold the source's term and refit c and r on this run's fit half.
    """

    def first(rung: str) -> Params:
        return decode(source["rungs"][rung]["params"][0])

    changes: dict[str, Params] = {
        "couplers": {n: v for n, v in first("3").items() if n[0] == "cz"},
        "kappa": {("kappa",): first("1b")[("kappa",)]},
        "flip": {("m",): first("4")[("m",)]},
        "readout": {n: v for n, v in first("2").items() if n[0] in ("e01", "e10")},
    }
    applied = {label: ([{**p, **change} for p in base], change) for label, change in changes.items()}
    every = list(range(len(model.replicas)))
    for label, term, rung in (("kappa", ("kappa",), "1b"), ("flip", ("m",), "4")):
        whole = {name: first(rung)[name] for name in (("c",), ("r",), term)}
        applied[f"{label}_tuple"] = ([whole for _ in every], whole)
        block = {"free": [("c",), ("r",)], "params": {("c",): 3.0, ("r",): 1.0, term: whole[term]}, "replicas": every}
        fitted = search(model, [block])[0]
        applied[f"{label}_refit"] = ([fitted for _ in every], fitted)
    return {
        label: {"held": float(np.mean(held_distances(model, params))), "params": encode(change)}
        for label, (params, change) in applied.items()
    }


def anchor(model: Model) -> float:
    """Mean full-shot TV at c = 5, r = 1, the point local_idle_padding/controls.json holds."""
    laws = model.laws([(k, {("c",): 5.0, ("r",): 1.0}, False) for k in range(len(model.replicas))])
    values = [ghost_run.tv(r["counts"] / r["counts"].sum(), v) for r, v in zip(model.replicas, laws, strict=True)]
    return float(np.mean(values))


def load_models() -> dict[str, Model]:
    index = json.loads(ghost_run.INDEX.read_text(encoding="utf-8"))
    generator = np.random.Generator(np.random.PCG64(SPLIT_SEED))
    models = {}
    for name in RUNS:
        replicas = build(name, index)
        split(replicas, generator)
        models[name] = Model(replicas)
    return models


def describe(model: Model) -> dict[str, Any]:
    replicas = model.replicas
    return {
        "replicas": [
            {
                "member": r["member"],
                "replica": r["replica"],
                "qubits": r["qubits"],
                "measured_qubits": r["measured_qubits"],
                "couplers": [list(c) for c in r["couplers"]],
                "outcomes": r["outcomes"],
                "counts": {str(k): int(v) for k, v in enumerate(r["counts"]) if v},
                "fit": {str(k): int(v) for k, v in enumerate(r["fit"]) if v},
            }
            for r in replicas
        ],
        "groups": groups_of(replicas),
        "independent_outcomes": sum(r["outcomes"] for r in replicas),
    }


def code_digest(source: Path) -> str:
    """One digest of an input file and of every module of this repository that the process has loaded."""
    import dynamic_density  # noqa: F401  (a law loads it, and its bytes belong to the digest)

    files = {Path(f).resolve() for m in list(sys.modules.values()) if (f := getattr(m, "__file__", None))}
    read = [source, *sorted(f for f in files if f.is_relative_to(ROOT))]
    return hashlib.sha256(b"".join(hashlib.sha256(f.read_bytes()).digest() for f in read)).hexdigest()


def resumable(path: Path, digest: str) -> dict[str, Any]:
    """The unfinished record at path, when the digest beside it says that this code began it; else an empty one."""
    mark = path.with_suffix(".code")
    if path.is_file() and mark.is_file() and mark.read_text(encoding="utf-8") == digest:
        return dict(json.loads(path.read_text(encoding="utf-8")))
    path.write_text('{"runs": {}}\n', encoding="utf-8")
    mark.write_text(digest, encoding="utf-8")
    return {"runs": {}}


def run(path: Path) -> None:
    start = time.time()
    models = load_models()
    # An interrupted run resumes: a rung already in the file keeps its fit.
    retained = resumable(path, code_digest(ghost_run.INDEX))
    out: dict[str, Any] = {
        "schema": SCHEMA,
        "seeds": {"split": SPLIT_SEED, "null": NULL_SEED, "null_draws": NULL_DRAWS},
        "platform": {"machine": platform.machine(), "numpy": np.__version__, "qiskit": qiskit.__version__},
        "runs": {
            name: {**describe(model), "rungs": retained["runs"].get(name, {}).get("rungs", {})}
            for name, model in models.items()
        },
    }

    def save() -> None:
        path.write_text(json.dumps(out, sort_keys=True) + "\n", encoding="utf-8")

    for name, model in models.items():
        out["runs"][name]["anchor_c5_full_shots"] = anchor(model)
    print(f"built in {time.time() - start:.0f} s", flush=True)
    for name, model in models.items():
        run_ladder(name, model, out["runs"][name], save)
    target = out["runs"][CONTROL_RUN]
    base = [decode(p) for p in target["rungs"]["0"]["params"]]
    target["transfer"] = transfer(out["runs"][SOURCE_RUN], models[CONTROL_RUN], base)
    save()
    print(f"ladders and transfer done in {time.time() - start:.0f} s", flush=True)
    for name, model in models.items():
        run_leave_one_out(name, model, out["runs"][name], save)
    path.with_suffix(".code").unlink(missing_ok=True)
    print(f"done in {time.time() - start:.0f} s", flush=True)


def same(computed: Any, retained: Any, what: str) -> None:
    """Recursive equality, with floats within 1e-9."""
    if isinstance(computed, dict):
        require(isinstance(retained, dict) and computed.keys() == retained.keys(), f"{what}: keys differ")
        for key, value in computed.items():
            same(value, retained[key], f"{what} {key}")
    elif isinstance(computed, list):
        require(isinstance(retained, list) and len(computed) == len(retained), f"{what}: length differs")
        for k, (value, kept) in enumerate(zip(computed, retained, strict=True)):
            same(value, kept, f"{what}[{k}]")
    elif isinstance(computed, float):
        require(
            isinstance(retained, float | int) and abs(computed - retained) < 1e-9,
            f"{what}: {computed} differs from the retained {retained}",
        )
    else:
        require(type(computed) is type(retained) and computed == retained, f"{what}: {computed!r} differs")


def require_parameters(model: Model, params: list[Params], rungs: list[str], what: str) -> None:
    """The names the rungs free, each inside its box, shared across the run or the group."""
    require(len(params) == len(model.replicas), f"{what}: one parameter set per replica")
    shared = {("c",), ("r",)}
    shared |= {("kappa",)} if "1" in rungs or "1b" in rungs else set()
    shared |= {("m",)} if "4" in rungs else set()
    local = [r for r in ("2", "3") if r in rungs]
    for group in groups_of(model.replicas):
        names = set(shared)
        if local and identified(model.replicas, group, local):
            names |= {n for r in local for element in element_names(model.replicas, group, r) for n in element}
        for k in group:
            require(set(params[k]) == names, f"{what}: parameter names of replica {k} differ")
            require(params[k] == params[group[0]], f"{what}: replica {k} differs from its group")
    for p in params:
        for name, value in p.items():
            low, high, _ = KINDS[name[0]]
            require(low <= value <= high, f"{what}: {name} = {value} is outside its box")
        require(all(p[n] == params[0][n] for n in shared), f"{what}: global parameters differ between replicas")
        require("1b" in rungs or p.get(("kappa",), 1.0) == 1.0, f"{what}: rung 1 holds kappa at 1")


def check_leave_one_out(model: Model, record: dict[str, Any], what: str) -> None:
    """Every rung holds its rows or none does; the rows follow from the retained parameters of each refit."""
    wanted = [*record["passing"], *(["5"] if "5" in record["rungs"] else [])]
    held = [rung for rung in record["rungs"] if "leave_one_out" in record["rungs"][rung]]
    if not held:
        return
    chosen = eligible(model)
    require(set(held) == (set(wanted) if chosen else set()), f"{what}: rungs with leave-one-out rows")
    base = record["rungs"]["0"]["params"]
    for rung in held:
        row = record["rungs"][rung]
        kept = row["leave_one_out"]
        require(kept.get("replicas") == chosen, f"{what} rung {rung}: left-out replicas")
        pairs = kept.get("params", [])
        require(len(pairs) == len(chosen) and all(len(p) == 2 for p in pairs), f"{what} rung {rung}: refits")
        for k, (before, after) in zip(chosen, pairs, strict=True):
            if all(r in ("2", "3") for r in row["rungs"]):
                require(before == base[k], f"{what} rung {rung}: the baseline of replica {k} is refitted")
            for p, like in ((before, base[k]), (after, row["params"][k])):
                names = ([n[:-1] for n in p], [n[:-1] for n in like])
                require(names[0] == names[1], f"{what} rung {rung}: parameters of replica {k}")
                for name, *_, value in p:
                    low, high, _ = KINDS[name]
                    require(low <= value <= high, f"{what} rung {rung}: {name} = {value} of replica {k} leaves its box")
        same(json.loads(json.dumps(scored_rows(model, chosen, pairs))), kept, f"{what} rung {rung} leave-one-out")


def check_record(retained: dict[str, Any], models: dict[str, Model]) -> None:
    """Recompute every retained field but the platform from the rebuilt inputs and the retained parameters."""
    require(set(retained) == {"schema", "seeds", "platform", "runs"}, "top-level keys differ")
    require(retained["schema"] == SCHEMA, "unknown schema")
    require(retained["seeds"] == {"split": SPLIT_SEED, "null": NULL_SEED, "null_draws": NULL_DRAWS}, "seeds differ")
    require(set(retained["runs"]) == set(models), "runs differ")
    for name, model in models.items():
        record = retained["runs"][name]
        inputs = json.loads(json.dumps(describe(model)))
        keys = {*inputs, "anchor_c5_full_shots", "rungs", "passing", "held_passing"}
        keys |= {"transfer"} if name == CONTROL_RUN else set()
        require(set(record) == keys, f"{name}: record keys differ")
        for key, value in inputs.items():
            same(value, record[key], f"{name}: {key}")
        same(anchor(model), record["anchor_c5_full_shots"], f"{name} anchor")
        require(set(RUNGS) <= set(record["rungs"]) <= {*RUNGS, "5"}, f"{name}: rungs differ")
        for rung, row in record["rungs"].items():
            what = f"{name} rung {rung}"
            require(rung == "5" or row["rungs"] == [rung], f"{what}: composition differs")
            params = [decode(p) for p in row["params"]]
            require_parameters(model, params, row["rungs"], what)
            computed = json.loads(json.dumps(entry(model, params, row["rungs"])))
            same(computed, {k: v for k, v in row.items() if k != "leave_one_out"}, what)
        chosen = {"rungs": record["rungs"]}
        select(chosen)
        for key in ("passing", "held_passing"):
            require(record[key] == chosen[key], f"{name}: {key} differs")
        combined = combination(chosen)
        require(("5" in record["rungs"]) == (len(combined) > 1), f"{name}: rung 5 presence differs")
        require("5" not in record["rungs"] or record["rungs"]["5"]["rungs"] == combined, f"{name}: rung 5 differs")
        check_leave_one_out(model, record, name)
        if name == CONTROL_RUN:
            base = [decode(p) for p in record["rungs"]["0"]["params"]]
            computed = transfer(retained["runs"][SOURCE_RUN], model, base)
            same(json.loads(json.dumps(computed)), record["transfer"], f"{name} transfer")
        print(f"{name}: retained record reproduces", flush=True)


def check(path: Path) -> None:
    check_record(json.loads(path.read_text(encoding="utf-8")), load_models())


def report(path: Path) -> None:
    retained = json.loads(path.read_text(encoding="utf-8"))
    for name, record in retained["runs"].items():
        print(
            f"{name} outcomes {record['independent_outcomes']} anchor {record['anchor_c5_full_shots']:.5f} "
            f"passing on fit {record.get('passing')} on held {record.get('held_passing')}"
        )
        for rung, row in record["rungs"].items():
            control = f"{row['control']['held']:.5f}" if row["control"] else "-"
            loo = row.get("leave_one_out")
            left_out = f" leave-one-out {loo['baseline']:.5f} to {loo['held']:.5f}" if loo else ""
            print(
                f"  {rung:>2} {'+'.join(row['rungs']):8} k={row['parameters']:3} held {row['held']:.5f} "
                f"floor {row['floor']:.5f} p95 {row['p95']:.5f} ratio {row['held'] / row['floor']:.2f} "
                f"control {control} unidentified {row['unidentified_groups']} at bounds {len(row['at_bounds'])} "
                f"cz on relaxation floor {len(row['cz_on_relaxation_floor'])}{left_out}"
            )
        for label, row in record.get("transfer", {}).items():
            print(f"  transfer {label}: {row['held']:.5f}")


def self_test() -> None:
    """A synthetic two-qubit run: split sums, planted CZ and readout factors, shuffles and the identification rule."""
    index = json.loads(ghost_run.INDEX.read_text(encoding="utf-8"))
    source = build(CONTROL_RUN, index)[0]
    snapshot = ghost_event_scale.restricted(source["snapshot"], source["snapshot"]["instructions"]["cz"][0]["qargs"])
    a, b = snapshot["instructions"]["cz"][0]["qargs"]
    circuit = QuantumCircuit(2, 2, name="synthetic")
    circuit.sx(a)
    for _ in range(9):
        circuit.cz(a, b)
        circuit.sx(b)
    circuit.measure(a, 0)
    circuit.reset(a)
    circuit.sx(a)
    circuit.measure(b, 1)
    padded = circuit.copy_empty_like()
    for instruction in circuit.data:
        if instruction.operation.name == "measure":
            padded.append(Delay(1000, unit="dt"), instruction.qubits)
        padded.append(instruction)
    positions = inserted_delays(circuit, padded)
    require(len(positions) == 2, "self-test: inserted delays")
    require(kappa_circuit(padded, positions, 0.0) == circuit, "self-test: kappa 0 is not the unpadded circuit")
    replica: dict[str, Any] = {
        "member": "synthetic",
        "replica": 0,
        "qubits": [10, 11],
        "measured_qubits": [10, 11],
        "couplers": [(10, 11)],
        "outcomes": 3,
        "plain": serialized(circuit),
        "padded": serialized(padded),
        "positions": positions,
        "snapshot": snapshot,
        "counts": np.asarray([1, 0, 0, 0]),
    }
    model = Model([replica])
    planted: Params = {("c",): 4.0, ("r",): 2.0}
    probability = model.laws([(0, planted, False)])[0]
    replica["counts"] = np.rint(probability * 2_000_000).astype(np.int64)
    split([replica], np.random.Generator(np.random.PCG64(SPLIT_SEED)))
    require(int(np.abs(replica["fit"] + replica["held"] - replica["counts"]).sum()) == 0, "self-test: split")
    fitted = fit_ladder(model, ["0"])
    recovered = model.laws([(0, fitted[0], False)])[0]
    require(ghost_run.tv(recovered, probability) < 2e-3, f"self-test: planted law not recovered, {fitted[0]}")
    wrong = held_distances(model, [{("c",): 1.0, ("r",): 1.0}])[0]
    require(held_distances(model, fitted)[0] < wrong, "self-test: the fit does not beat the unfitted model")
    null = null_distances(model, fitted)
    require(0 < null["floor"] <= null["p95"] < wrong, "self-test: the null cannot separate a wrong model")
    require(not identified([replica], [0], ["2"]), "self-test: 4 readout factors on 3 outcomes")
    require(identified([replica], [0], ["3"]), "self-test: 1 coupler factor on 3 outcomes")
    many = dict(replica, outcomes=9)
    names: Params = {("e01", 10): 2.0, ("e10", 10): 3.0, ("e01", 11): 5.0, ("e10", 11): 7.0}
    mixed = shuffled(Model([many]), [names], ["2"], 1)[0]

    def rates(p: Params, kind: str) -> list[float]:
        return [effective_rate(kind, calibrated_rate(many, (kind, q)) or 0.0, p[(kind, q)]) for q in (10, 11)]

    for kind in ("e01", "e10"):
        before, after = rates(names, kind), rates(mixed, kind)
        require(np.allclose(after, before[::-1], 0.0, 1e-12), f"self-test: {kind} rates are not swapped")
        require(math.isclose(sum(after), sum(before)), f"self-test: {kind} rate sum changes")
    changed = model.laws([(0, {**planted, ("kappa",): 5.0}, False), (0, {**planted, ("m",): 0.2}, False)])
    require(all(ghost_run.tv(v, probability) > 1e-4 for v in changed), "self-test: kappa or m changes nothing")
    swapped = model.laws([(0, {**planted, ("m",): 0.2}, True)])[0]
    require(ghost_run.tv(swapped, changed[1]) > 1e-4, "self-test: the shifted flip equals the flip")
    print("ghost residual self-test: planted factors recovered, controls and identification rule hold")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--report", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
    elif args.check:
        check(args.check)
    elif args.report:
        report(args.report)
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        run(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
