"""IQM Garnet case: the couplers of the first star and the A_5 kernel circuits in the same two jobs.

On 2026-12-25 the kernel circuits kept 0.35 (s124) and 0.59 (s808) of their contrast where the published calibration
predicts 0.63 and 0.85. A loss in the couplers and a loss that does not grow with the number of CZ gates both fit those
two numbers. Each job therefore holds, in one shuffled order:

kernel   two copies of the eight compiled circuits and the first five frames that job first-a of the earlier case sent;
         both jobs send the same frames, so a frame effect has to repeat in another order
links    per coupler, 6 or 14 CZ gates in three random Pauli frames, from inputs on the equator and in the Z basis, and
         the same inputs without a CZ gate (depth 0)
readout  all qubits in 0 and all in 1

analyze fits one loss per coupler to the link circuits and takes the readout errors from the readout circuits. The noise
model with those numbers and no other change predicts the contrast of the kernel frames, which no fit has seen.

Usage: "$PYTHON" scripts/iqm_link_check.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_link_check.py check DIR
       "$PYTHON" scripts/iqm_link_check.py simulate [--out FILE]
       "$PYTHON" scripts/iqm_link_check.py analyze RUN_DIR RUN_DIR [--case-dir DIR] [--out FILE [--replay]]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import brentq
from scipy.stats import f as fisher

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_kernel_contrast as contrast  # noqa: E402
import iqm_kernel_frames as earlier  # noqa: E402
import iqm_sim  # noqa: E402
import pauli_frame_plan as plan  # noqa: E402
import pauli_frames as frames  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import a5_complex_kernel_decision as decision  # noqa: E402
import iqm_records  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

CASE = "a5-kernel-link-check-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
SEED_FILE = "docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
JOBS = {"check-a": 0, "check-b": 1}  # job -> index of its seed in SEED_FILE
SIMULATION_SEED = 39632  # index 2 of SEED_FILE
KEYS = contrast.KEYS
COPIES, FRAMES = 2, 5
DEPTHS, INPUTS, RANDOM = (6, 14), ("eq", "zz"), 3
SHOTS = 4800
MAX_CREDITS = 6.5
OVERRUN = 1.5
RECOVERED, EXPLAINED = 0.15, 0.15  # log contrast; the runs of November lie 0.00 to 0.08 from the published figures
REPEAT_LEVEL = 0.005
LARGEST_LOSS = 0.2  # depolarizing share of a CZ gate at the end of the fit's range
ANOMALY_SET = "7e0a2ceb-14e5-4a6f-aa82-072e9751a054"  # the calibration set of the runs that lost contrast
QUESTION = (
    "Do the losses of the three couplers and of the readout, measured in the same job, account for the contrast that "
    "the A_5 kernel circuits lose on the first Garnet star, and do the differences between Pauli frames repeat?"
)
Circuit = dict[str, Any]
Table = dict[str, np.ndarray[Any, Any]]


def seed_refs() -> list[str]:
    return [f"qrng:{SEED_FILE}#{index}" for index in JOBS.values()]


def kernel_circuits() -> list[Circuit]:
    """The compiled circuits in copies, and frames f00 to f04 of job first-a byte for byte."""
    listed = json.loads((earlier.CASE_DIR / "cases.json").read_text(encoding="utf-8"))["jobs"][0]
    digests = {row["file"]: row["sha256"] for row in listed["circuits"]}
    out = []
    for key in KEYS:
        for old, new in [("c0", f"c{n}") for n in range(COPIES)] + [(f"f{n:02d}", f"f{n:02d}") for n in range(FRAMES)]:
            file = f"circuits/first-a/{'-'.join((*key, old))}.json"
            data = (earlier.CASE_DIR / file).read_bytes()
            if sha256(data) != digests[file]:
                raise ValueError(f"{file} differs from the digest of the earlier case")
            out.append({**json.loads(data), "name": "-".join((*key, new))})
    return out


def link_circuit(
    patch: tuple[str, ...], leaf: int | None, kind: str, depth: int, draws: np.random.Generator
) -> Circuit:
    """All four qubits in a product state, an even train of CZ gates on one coupler, and the inverse preparation up to
    a random flip of each qubit. A flip of every input and output balances the two readout errors."""
    steps: frames.Instructions = []
    ends = []
    for qubit in patch:
        if kind == "eq":
            phase, flip = math.pi / 2 * int(draws.integers(4)), int(draws.integers(2))
            steps.append(star.prx(qubit, 0.5, phase))
            ends.append(star.prx(qubit, 0.5, phase + math.pi * (1 - flip)))
        elif draws.integers(2):
            steps.append(star.prx(qubit, 1.0, 0.0))
    if leaf is not None:
        gate = {"name": "cz", "locus": [patch[model.CENTER], patch[leaf]], "args": {}}
        steps += [dict(gate) for _ in range(depth)]
    return {"instructions": earlier.rounded(frames.frame([*steps, *ends, star.measure(patch)], patch, draws))}


def probe_circuits(patch: tuple[str, ...], draws: np.random.Generator) -> list[Circuit]:
    out = []
    for kind in INPUTS:
        for n in range(2):
            out.append({"name": f"link-{kind}-0-{n}", **link_circuit(patch, None, kind, 0, draws)})
        for leaf in model.LEAVES:
            for depth in DEPTHS:
                for n in range(RANDOM):
                    name = f"link{leaf}-{kind}-{depth}-{n}"
                    out.append({"name": name, **link_circuit(patch, leaf, kind, depth, draws)})
    for bit in (0, 1):
        steps = [star.prx(q, 1.0, 0.0) for q in patch] if bit else []
        out += [{"name": f"read-{bit}-{n}", "instructions": [*steps, star.measure(patch)]} for n in range(2)]
    return out


def ideal_bits(circuit: Circuit, patch: tuple[str, ...]) -> list[int]:
    """The outcome of a link or readout circuit without noise; it is one string."""
    law = star.noiseless_law(star.on_patch(circuit, patch))
    index = int(np.argmax(law))
    if law[index] < 1 - 1e-8:
        raise ValueError(f"{circuit['name']}: the noiseless outcome is not one string")
    return [index >> n & 1 for n in range(len(patch))]


def job_circuits(patch: tuple[str, ...], seed: int) -> list[Circuit]:
    draws = np.random.default_rng(seed)
    rows = kernel_circuits() + probe_circuits(patch, draws)
    if len(rows) != base.MAX_CIRCUITS:
        raise ValueError(f"{len(rows)} circuits, not {base.MAX_CIRCUITS}")
    return [rows[n] for n in draws.permutation(len(rows))]


def device_of(calibration_parent: Path) -> model.Device:
    """The noise model with the published figures of the calibration/ folder under the given directory."""
    return contrast.calibrated_device(str(calibration_parent.resolve()))


def laws_of(item: tuple[model.Device, list[Circuit], model.Array]) -> dict[str, model.Array]:
    device, circuits, x = item
    out = {}
    for circuit in circuits:
        device.circuits[("job", circuit["name"], "")] = circuit["instructions"]
        out[circuit["name"]] = device.law(("job", circuit["name"], ""), x, "compiler")
    return out


def is_kernel(name: str) -> bool:
    return name.startswith(tuple(plan.EXACT))


def signed(law: model.Array, bits: list[int]) -> model.Array:
    """Per qubit the expected Z after the noiseless outcome is mapped to +1, then the product with the center."""
    index = np.arange(len(law))
    z = np.array([1 - 2.0 * ((index >> n & 1) ^ b) for n, b in enumerate(bits)])
    pairs = [z[leaf] * z[model.CENTER] for leaf in model.LEAVES]
    share = law / law.sum()
    return np.array([float(share @ v) for v in (*z, *pairs)])


def pair_level(shares: Table, bits: dict[str, list[int]], leaf: int, depth: int) -> tuple[float, float]:
    """Mean of the pair's three signed correlators over inputs and frames at one depth, with its error from the scatter
    over the frames of one input."""
    groups = []
    for kind in INPUTS:
        prefix = f"link{leaf}-{kind}-{depth}-" if depth else f"link-{kind}-0-"
        rows = [signed(law, bits[name]) for name, law in shares.items() if name.startswith(prefix)]
        pair = [leaf, model.CENTER, 4 + model.LEAVES.index(leaf)]
        groups.append([float(np.mean(r[pair])) for r in rows])
    error = math.sqrt(sum(float(np.var(g, ddof=1)) / len(g) for g in groups)) / len(groups)
    return float(np.mean([np.mean(g) for g in groups])), error


Levels = dict[int, dict[int, tuple[float, float]]]


def link_levels(shares: Table, bits: dict[str, list[int]]) -> Levels:
    return {leaf: {d: pair_level(shares, bits, leaf, d) for d in (0, *DEPTHS)} for leaf in model.LEAVES}


def slope(levels: dict[int, tuple[float, float]]) -> tuple[float, float]:
    """Loss per CZ gate between the two depths, free of preparation and readout errors, and its standard error."""
    (near, near_se), (far, far_se) = (levels[d] for d in DEPTHS)
    if near <= 0 or far <= 0:
        raise iqm_records.RecordError("a link correlator is not positive, so its loss is not read")
    return math.log(near / far) / (DEPTHS[1] - DEPTHS[0]), math.hypot(near_se / near, far_se / far) / (
        DEPTHS[1] - DEPTHS[0]
    )


def readout_of(shares: Table, width: int) -> list[tuple[float, float]]:
    out = []
    for n in range(width):
        one = [
            float(
                np.mean([law[np.arange(len(law)) >> n & 1 == 1].sum() for k, law in shares.items() if k.startswith(p)])
            )
            for p in ("read-0-", "read-1-")
        ]
        out.append((one[0], 1 - one[1]))
    return out


def fitted(
    device: model.Device, circuits: list[Circuit], bits: dict[str, list[int]], measured: dict[int, float]
) -> dict[int, float]:
    """The CZ loss per coupler at which the model repeats the measured loss per gate; the other errors stay."""
    probes = [c for c in circuits if c["name"].startswith("link")]
    published, still = dict(device.cz), np.zeros(model.PARAMETERS)
    out = {}
    for leaf in model.LEAVES:
        mine = [c for c in probes if c["name"].startswith(f"link{leaf}-")]

        def gap(loss: float, at: int = leaf, rows: list[Circuit] = mine) -> float:
            device.cz[at] = loss
            shares = laws_of((device, rows, still))
            return slope({d: pair_level(shares, bits, at, d) for d in DEPTHS})[0] - measured[at]

        if gap(0.0) >= 0:
            out[leaf] = 0.0
        elif gap(LARGEST_LOSS) <= 0:
            raise iqm_records.RecordError(f"{device.patch[leaf]}: the loss per gate lies beyond {LARGEST_LOSS}")
        else:
            out[leaf] = float(brentq(gap, 0.0, LARGEST_LOSS, xtol=1e-7))
        device.cz[leaf] = published[leaf]
    return out


def selector_zero(law: model.Array) -> float:
    return float(law[: len(law) // 2].sum() / law.sum())


def kernel_contrast(shares: Table, letter: str) -> dict[str, float]:
    out = {}
    for operand in plan.EXACT:
        p = [
            np.mean([selector_zero(v) for k, v in shares.items() if k.startswith("-".join(key) + "-" + letter)])
            for key in KEYS
            if key[0] == operand
        ]
        out[operand] = float(plan.contrast(np.array(p)))
    return out


def repeat_test(tables: list[Table]) -> dict[str, dict[str, float]]:
    """Whether the frames of a circuit differ in the same way in both jobs: mean square between frames over the mean
    square of what does not repeat, after the mean of each job is removed. No assumed noise level enters."""
    out: dict[str, dict[str, float]] = {}
    total = {"between": 0.0, "within": 0.0, "freedom": 0}
    for operand in plan.EXACT:
        between, within, freedom = 0.0, 0.0, 0
        for key in KEYS:
            if key[0] != operand:
                continue
            p = np.array([[selector_zero(t["-".join((*key, f"f{n:02d}"))]) for n in range(FRAMES)] for t in tables])
            p -= p.mean(1, keepdims=True)
            steady = p.mean(0)
            between += len(p) * float((steady**2).sum())
            within += float(((p - steady) ** 2).sum())
            freedom += FRAMES - 1
        out[operand] = _ratio(between, within, freedom, freedom * (len(tables) - 1))
        total = {
            "between": total["between"] + between,
            "within": total["within"] + within,
            "freedom": total["freedom"] + freedom,
        }
    n = int(total["freedom"])
    out["both"] = _ratio(total["between"], total["within"], n, n * (len(tables) - 1))
    return out


def _ratio(between: float, within: float, high: int, low: int) -> dict[str, float]:
    value = between / high / (within / low) if within > 0 else math.inf
    excess = math.sqrt(max(0.0, (between / high - within / low) / 2))
    return {"ratio": round(value, 2), "level": float(f"{fisher.sf(value, high, low):.3g}"), "spread": round(excess, 4)}


def outcome(published: dict[str, float], linked: dict[str, float]) -> str:
    """The registered reading of the two log losses per operand: against the published figures and against the model
    that holds the measured couplers and readout."""
    if min(linked.values()) < -EXPLAINED:
        return "links overpredict"
    if max(published.values()) < RECOVERED:
        return "recovered"
    return "links explain" if max(linked.values()) < EXPLAINED else "links do not explain"


def assess(tables: list[Table], jobs: list[list[Circuit]], device: model.Device) -> dict[str, Any]:
    """tables: outcome counts per circuit name and job; jobs: the circuits of those jobs."""
    still = np.zeros(model.PARAMETERS)
    bits = [{c["name"]: ideal_bits(c, device.patch) for c in rows if not is_kernel(c["name"])} for rows in jobs]
    shares = {f"{k}@{n}": v / v.sum() for n, t in enumerate(tables) for k, v in t.items()}
    circuits = [{**c, "name": f"{c['name']}@{n}"} for n, rows in enumerate(jobs) for c in rows]
    pooled_bits = {f"{k}@{n}": v for n, rows in enumerate(bits) for k, v in rows.items()}
    levels = link_levels(shares, pooled_bits)
    slopes = {leaf: slope(v) for leaf, v in levels.items()}
    kernel = [c for c in circuits if is_kernel(c["name"]) and c["name"].endswith("@0")]
    probes = [c for c in circuits if not is_kernel(c["name"])]
    expected = laws_of((device, kernel + probes, still))
    listed = link_levels(expected, pooled_bits)
    seen = {letter: kernel_contrast(shares, letter) for letter in "cf"}
    published = {letter: kernel_contrast(expected, letter) for letter in "cf"}
    original, readout = dict(device.cz), list(device.readout)
    device.cz = {**device.cz, **fitted(device, probes, pooled_bits, {k: v[0] for k, v in slopes.items()})}
    links = dict(device.cz)
    device.readout = readout_of(shares, len(device.patch))
    measured_readout = list(device.readout)
    after = laws_of((device, kernel, still))
    linked = {letter: kernel_contrast(after, letter) for letter in "cf"}
    device.cz, device.readout = original, readout

    def loss(predicted: dict[str, float], letter: str) -> dict[str, float]:
        return {o: round(math.log(predicted[o] / seen[letter][o]), 3) for o in plan.EXACT}

    losses = {letter: (loss(published[letter], letter), loss(linked[letter], letter)) for letter in "cf"}
    kept = float(np.mean([v.sum() for k, t in enumerate(tables) for v in t.values()]))
    reading = {}
    for operand, exact in plan.EXACT.items():
        p = np.array(
            [
                np.mean([selector_zero(v) for k, v in shares.items() if k.startswith("-".join(key) + "-c")])
                for key in KEYS
                if key[0] == operand
            ]
        )
        error = 8 * math.sqrt(float(plan.ratio_variance(p, COPIES * len(tables) * kept)))
        reading[operand] = {"offset": round(float(8 + 8 * plan.ratio(p)) - exact, 3), "error": round(error, 3)}
    return {
        "outcome": outcome(*losses["f"]),
        "contrast": {
            name: {o: round(v, 3) for o, v in table.items()}
            for name, table in {
                "frames": seen["f"],
                "frames_published": published["f"],
                "frames_linked": linked["f"],
                "compiled": seen["c"],
                "compiled_published": published["c"],
                "compiled_linked": linked["c"],
            }.items()
        },
        "log_loss": {
            "frames_published": losses["f"][0],
            "frames_linked": losses["f"][1],
            "compiled_published": losses["c"][0],
            "compiled_linked": losses["c"][1],
        },
        "links": {
            device.patch[leaf]: {
                "loss_per_gate": round(value, 5),
                "error": round(error, 5),
                "published": round(slope(listed[leaf])[0], 5),
                "cz_loss": round(links[leaf], 5),
                "cz_loss_published": round(original[leaf], 5),
                "fixed_loss": round(math.log(listed[leaf][0][0] / levels[leaf][0][0]), 4),
            }
            for leaf, (value, error) in slopes.items()
        },
        "readout": {q: [round(v, 4) for v in pair] for q, pair in zip(device.patch, measured_readout, strict=True)},
        "readout_published": {q: [round(v, 4) for v in pair] for q, pair in zip(device.patch, readout, strict=True)},
        "frames_repeat": repeat_test(tables),
        "compiled_offset": reading,
    }


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    linearity, _ = base.parallel_train_linearity()
    patch = star.source_patch()
    if frozenset(patch) not in {frozenset(row["patch"]) for row in base.rank_stars(calibration, linearity)}:
        raise ValueError("the first star is not among the usable stars of this calibration set")
    price = float(base.sizing.load_inputs()["price_garnet"])
    files, jobs, orders = dict[str, str](), [], {}
    for name, index in JOBS.items():
        seed = qrng_seeds.resolve(f"qrng:{SEED_FILE}#{index}")[0]
        circuits = job_circuits(patch, seed)
        sized = base.size_job(circuits, SHOTS)["adopted"]
        runtime, expected = sized["expected_runtime_seconds"], round(sized["expected_execution_seconds"], 3)
        if ceiling_credits(expected, price) > MAX_CREDITS:
            raise ValueError(f"{name}: the expected runtime prices above {MAX_CREDITS} credits")
        if OVERRUN * runtime > ceiling_seconds(MAX_CREDITS, price) - base.CANCEL_MARGIN:
            raise ValueError(f"{name}: an overrun of {OVERRUN} times {runtime:.2f} s reaches the cancel threshold")
        listed = []
        for circuit in circuits:
            file = f"circuits/{name}/{circuit['name']}.json"
            files[file] = dump(circuit)
            listed.append({"file": file, "sha256": sha256(files[file].encode())})
        orders[name] = {"seed": seed, "expected_runtime": round(runtime, 3)}
        jobs.append(
            {
                "job": name,
                "circuits": listed,
                "shots": SHOTS,
                "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                "expected_seconds": expected,
                "max_credits": {"garnet": MAX_CREDITS, "garnet:mock": 0.0},
            }
        )
    prediction = {
        "calibration_set": calibration.set_id,
        "same_set_as_the_lost_contrast": calibration.set_id == ANOMALY_SET,
        "patch": list(patch),
        "frames_from": {
            "case": earlier.CASE_DIR.relative_to(ROOT).as_posix(),
            "cases_sha256": sha256((earlier.CASE_DIR / "cases.json").read_bytes()),
            "job": "first-a",
        },
        "jobs": orders,
        "seed_source": qrng_seeds.seed_record("scripts/iqm_link_check.py", "JOBS", CASE, seed_refs()),
        "decision": {
            "log_loss_recovered_below": RECOVERED,
            "log_loss_explained_within": EXPLAINED,
            "frames_repeat_level": REPEAT_LEVEL,
            "phi": decision.PHI,
        },
        "cost": {"adopted": {"max_credits_per_job": MAX_CREDITS, "max_credits": MAX_CREDITS * len(JOBS)}},
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": QUESTION,
            "qcs": base.QCS,
            "jobs": jobs,
        }
    )
    return files, prediction


# Planted devices: factor on the published CZ losses, or the losses of the day before; a share of the shots of a kernel
# circuit that reads at random; the size of the coherent phases of a coupler, in radians.
PLANTED: dict[str, dict[str, Any]] = {
    "published figures": {},
    "couplers of the day before": {"cz": "day before"},
    "all couplers at 3 times the loss": {"cz": 3.0},
    "fixed loss of 0.35": {"fixed": 0.35},
    "fixed loss of 0.27, couplers at 2 times": {"fixed": 0.27, "cz": 2.0},
    "coherent coupler phases of 0.1": {"phase": 0.1},
}
KEPT = 0.78


def trial(item: tuple[str, int]) -> dict[str, Any]:
    """One planted device, two sampled jobs, and the analysis with the published figures of the last calibration."""
    name, number = item
    cause = PLANTED[name]
    draws = np.random.default_rng([SIMULATION_SEED, list(PLANTED).index(name), number])
    source = contrast.RUNS / contrast.NAMES["2026-12-25 first-a"]
    planted, analyst = device_of(source), device_of(source)
    if cause.get("cz") == "day before":
        planted.cz = device_of(contrast.RUNS / contrast.DAY_BEFORE).cz
    else:
        planted.cz = {k: v * cause.get("cz", 1.0) for k, v in planted.cz.items()}
    x = np.zeros(model.PARAMETERS)
    x[4:13] = cause.get("phase", 0.0) * draws.normal(size=9)
    jobs = [job_circuits(planted.patch, int(draws.integers(2**31))) for _ in JOBS]
    tables = []
    for rows in jobs:
        table = {}
        for circuit, law in laws_of((planted, rows, x)).items():
            if is_kernel(circuit):
                keep = math.exp(-cause.get("fixed", 0.0))
                law = keep * law + (1 - keep) / len(law)
            table[circuit] = draws.multinomial(round(KEPT * SHOTS), law / law.sum()).astype(float)
        tables.append(table)
    return assess(tables, jobs, analyst)


def simulate(trials: int = 16) -> dict[str, Any]:
    out = {}
    for name in PLANTED:
        rows = parallel.ordered_map(trial, [(name, n) for n in range(trials)], min_items=1)
        found = [r["outcome"] for r in rows]
        out[name] = {
            "outcomes": {k: found.count(k) for k in sorted(set(found))},
            "frames_repeat": sum(r["frames_repeat"]["both"]["level"] < REPEAT_LEVEL for r in rows),
            "log_loss_linked": {
                o: [round(float(f([r["log_loss"]["frames_linked"][o] for r in rows])), 3) for f in (np.mean, np.std)]
                for o in plan.EXACT
            },
            "slope_error": round(float(np.mean([v["error"] for r in rows for v in r["links"].values()])), 5),
            "slopes": {
                q: round(float(np.mean([r["links"][q]["loss_per_gate"] for r in rows])), 4) for q in rows[0]["links"]
            },
        }
    return {"schema": "iqm-link-check-simulation-v1", "trials": trials, "devices": out}


def counts_of(run: iqm_records.Run) -> Table:
    out: Table = {}
    for row, circuit in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        name, shots = Path(row["file"]).stem, np.asarray(circuit["m"])
        if shots.ndim != 2 or not len(shots) or not np.isin(shots, (0, 1)).all():
            raise iqm_records.RecordError(f"{row['file']}: the shots are not bits")
        width = shots.shape[1]
        out[name] = np.bincount(shots @ (1 << np.arange(width)), minlength=2**width).astype(float)
    return out


def analyze_runs(run_dirs: list[Path], case_dir: Path) -> dict[str, Any]:
    prediction = json.loads((case_dir / "prediction.json").read_text(encoding="utf-8"))
    found: dict[str, tuple[Table, list[Circuit], dict[str, Any]]] = {}
    for directory in run_dirs:
        run = iqm_records.read_run(directory)
        name = run.submission["job"]
        if run.submission["qc"] != "garnet" or name in found or run.results["status"] != "completed":
            raise iqm_records.RecordError(f"{directory.name}: not one completed Garnet run of an unread job")
        for file in ("cases.json", "prediction.json"):
            if (directory / file).read_bytes() != (case_dir / file).read_bytes():
                raise iqm_records.RecordError(f"{directory.name}/{file} differs from the case")
        if run.job["compilation"]["calibration_set_id"] != prediction["calibration_set"]:
            raise iqm_records.RecordError(f"{directory.name}: compiled against another calibration set")
        circuits = [json.loads((case_dir / r["file"]).read_text(encoding="utf-8")) for r in run.row["circuits"]]
        facts = {"run": directory.name, "job_id": run.submission["job_id"], "billed_seconds": run.billed_seconds}
        found[name] = counts_of(run), circuits, facts
    if set(found) != set(JOBS):
        raise iqm_records.RecordError(f"the jobs read are {sorted(found)}, not {sorted(JOBS)}")
    rows = [found[name] for name in JOBS]
    result = assess([r[0] for r in rows], [r[1] for r in rows], device_of(case_dir))
    kept = {name: round(float(np.mean([v.sum() for v in found[name][0].values()])) / SHOTS, 4) for name in JOBS}
    runs = {name: found[name][2] for name in JOBS}
    return {"schema": "iqm-link-check-analysis-v1", "runs": runs, "kept": kept, **result}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("directory", type=Path)
    group = build.add_mutually_exclusive_group(required=True)
    group.add_argument("--calibration", type=Path)
    group.add_argument("--live", action="store_true")
    sub.add_parser("check").add_argument("directory", type=Path)
    planned = sub.add_parser("simulate")
    planned.add_argument("--out", type=Path)
    analyze = sub.add_parser("analyze")
    analyze.add_argument("run_dirs", type=Path, nargs=2)
    analyze.add_argument("--case-dir", type=Path, default=CASE_DIR)
    analyze.add_argument("--out", type=Path)
    analyze.add_argument("--replay", action="store_true", help="compare with --out instead of writing it")
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
        return 0
    if args.command == "check":
        base.check(args.directory, build_from)
        return 0
    result = simulate() if args.command == "simulate" else analyze_runs(args.run_dirs, args.case_dir)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    if getattr(args, "replay", False):
        if args.out is None or args.out.read_text(encoding="utf-8") != text:
            raise SystemExit("the analysis differs from the record named by --out")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
