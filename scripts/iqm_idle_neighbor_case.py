"""Case and analysis: why the center of an IQM Garnet star and a leaf that no gate touches read wrong together.

In retained shots both go wrong after one CZ of the center with another leaf, when the center should end in 0 and
hardly when it should end in 1. The chip plays every pulse as early as it can, so in those circuits the untouched leaf
was turned back to 0 while the gate ran. Three timings part what the pulse and the wait do:

  early     as in the retained circuits: the leaf turns back during the gate, the center is read at once
  overlap   the leaf turns back during the gate, the center is read after all leaves have turned
  held      the leaf stays in 1 through the gate, and the center is read after all leaves have turned
  wait      as held, with a pause in place of the gate; its values are taken off the others

Readings of a center in level 1, and in which of them a shot is wrong whose leaf fell:

  reading   pulses on the center   center in 2   center in 0   its first turn 01 fails
  stay      none                   right         wrong         right
  flip      a half turn 01         wrong         wrong         wrong
  twice     two half turns 01      right         wrong         wrong
  second    half turn 12, then 01  wrong         right         right

Two stars play at the same time. Every circuit runs in COPIES blocks, each second one reversed.

Usage: "$PYTHON" scripts/iqm_idle_neighbor_case.py build DIR (--calibration DIR | --live) | check DIR |
       analyze RUN [--case-dir DIR] [--out FILE]
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_loss_setting_case as loss  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import iqm_idle_neighbor as idle  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402
from iqm_idle_neighbor import CENTER, GATE_LEAF, LEAST, LEAST_SWAP, SIGMAS, SUSPECT, Array, Cell, ideal  # noqa: E402

Step = dict[str, Any]
CASE = "idle-neighbor-level2-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOBS = ("neighbor-a", "neighbor-b")  # the same circuits in two orders, always read together
SECOND = ("QB11", "QB17", "QB16", "QB20")  # the second star of the job of 2026-12-28
SHOTS, COPIES, KEPT = 5000, 4, 0.55  # KEPT: share of the shots that the zeros herald kept on 2026-12-28
# timing -> circuits a block by reading; lift is the turn 12 alone
GRID: dict[str, dict[str, int]] = {
    "early": {"stay": 1, "flip": 2},
    "overlap": {"stay": 2, "flip": 4, "twice": 2, "second": 4},
    "held": {"stay": 1, "flip": 3},
    "wait": {"stay": 1, "flip": 1, "twice": 1, "second": 1, "lift": 1},
}
MOST_CREDITS = 5.0  # for each job; the balance is 10
OVERRUN = 1.25  # the paid jobs of 2026-12-25 to 2026-12-28 took 0.65 to 0.84 of the expected runtime
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
SEED, PLAN_SEED = f"{DRAW}#921", f"{DRAW}#922"
TRIALS = 400
QUESTION = (
    "When the center of a Garnet star and a leaf that no gate touches go wrong together, is the center in level 2, and "
    "does it need the pulse that turns the leaf back during the gate?"
)


def reading(kind: str, qubit: str, copy: int) -> list[Step]:
    # Over four copies no coherence between two of the levels 0, 1 and 2 survives the mean.
    half = star.prx(qubit, 1.0, (copy % 2) * math.pi)
    second = {**star.prx(qubit, 1.0, copy * math.pi / 2), "name": "prx_12"}
    return {"stay": [], "flip": [half], "twice": [half, half], "second": [second, half], "lift": [second]}[kind]


def steps_of(patch: tuple[str, ...], timing: str, kind: str, copy: int) -> list[Step]:
    align = {"name": "barrier", "locus": list(patch), "args": {}}
    center, leaf = patch[CENTER], patch[GATE_LEAF]
    raised = [star.prx(q, 1.0, 0.0) for q in patch]
    gate = {"name": "cz", "locus": [center, leaf], "args": {}}
    if timing == "wait":
        gate = {"name": "delay", "locus": list(patch), "args": {"duration": loss.CZ_SECONDS}}
    back = [star.prx(q, 1.0, 0.0) for q in patch if q != center]
    before, after = {"early": ([], []), "overlap": ([], [align])}.get(timing, ([align], [align]))
    return [*raised, align, gate, *before, *back, *after, *reading(kind, center, copy)]


def cells() -> list[Cell]:
    return [(timing, kind) for timing, kinds in GRID.items() for kind in kinds]


def circuits(stars: tuple[tuple[str, ...], ...], draws: np.random.Generator) -> list[Step]:
    """The circuits of one job in their order, named TIMING-READING-rREPEAT-cCOPY."""
    names = [f"{timing}-{kind}-r{r}" for timing, kind in cells() for r in range(GRID[timing][kind])]
    if len(names) * COPIES > base.MAX_CIRCUITS:
        raise ValueError(f"{len(names) * COPIES} circuits, more than {base.MAX_CIRCUITS}")
    order = [names[n] for n in draws.permutation(len(names))]
    qubits = tuple(q for patch in stars for q in patch)
    out = []
    for copy in range(COPIES):
        for name in order[:: -1 if copy % 2 else 1]:
            timing, kind, _ = name.split("-")
            steps = [s for patch in stars for s in steps_of(patch, timing, kind, copy)]
            out.append({"name": f"{name}-c{copy}", "instructions": [*steps, star.measure(qubits)]})
    return out


READS = (0.03, 0.87)  # shares of ones of levels 0 and 1 of QB8
CAUSES = ("center in 2", "center in 0", "first turn fails", "both turns fail", "detuned")


def turned(cause: str, kind: str, moved: float, shift: float) -> Array:
    """Shares of the levels 0, 1 and 2 at the readout, for a shot of a cause (or a sound one)."""
    fails = {"first turn fails": 1, "both turns fail": 2}.get(cause, 0)
    p = np.eye(3)[{"center in 2": 2, "center in 0": 0}.get(cause, 1)]
    names = {"stay": "", "flip": "a", "twice": "aa", "second": "ba", "lift": "b"}[kind]
    if cause == "detuned":  # square pulses on a center shifted by shift MHz in both transitions
        mean = np.zeros(3)
        for copy in range(COPIES):
            state = np.array([0, 1, 0], dtype=complex)
            for name in names:
                low, seconds = (0, 16e-9) if name == "a" else (1, 40e-9)
                angle = math.pi if name == "a" else 2 * math.asin(math.sqrt(moved))
                phase = (copy % 2) * math.pi if name == "a" else copy * math.pi / 2
                h = np.diag(2 * math.pi * shift * 1e6 * seconds * np.arange(3)).astype(complex)
                h[low, low + 1] = angle / 2 * np.exp(-1j * phase)
                h[low + 1, low] = np.conj(h[low, low + 1])
                values, vectors = np.linalg.eigh(h)
                state = vectors @ (np.exp(-1j * values) * (vectors.conj().T @ state))
            mean += np.abs(state) ** 2 / COPIES
        return mean
    for name in names:
        if name == "b":
            p = np.array([p[0], (1 - moved) * p[1] + moved * p[2], (1 - moved) * p[2] + moved * p[1]])
        elif fails:
            fails -= 1
        else:
            p = p[[1, 0, 2]]
    return p


# planted: share of the shots with the suspect fallen, by timing and cause, and the verdict it should give
Plant = tuple[dict[str, dict[str, float]], str]
FULL = 0.0045
PLANTED: dict[str, Plant] = {
    "nothing": ({}, "the pattern does not recur; not asked"),
    "level 2 by the pulse": (
        {t: {"center in 2": FULL} for t in ("early", "overlap")},
        "the pulse on the leaf during the gate; level 2",
    ),
    "level 2 by the wait": (
        {t: {"center in 2": FULL} for t in ("early", "overlap", "held")},
        "a waiting leaf; level 2",
    ),
    "level 2 by the pulse, half of it by the wait": (
        {"early": {"center in 2": FULL}, "overlap": {"center in 2": FULL}, "held": {"center in 2": FULL / 2}},
        "a waiting leaf, and more with the pulse; level 2",
    ),
    "level 2 by the pulse, beside a center in 0": (
        {t: {"center in 2": FULL, "center in 0": 0.003} for t in ("early", "overlap")},
        "the pulse on the leaf during the gate; level 2",
    ),
    "the first turn fails by the pulse": (
        {t: {"first turn fails": FULL} for t in ("early", "overlap")},
        "the pulse on the leaf during the gate; not level 2",
    ),
    "both turns fail by the pulse": (
        {t: {"both turns fail": FULL} for t in ("early", "overlap")},
        "the pulse on the leaf during the gate; not level 2",
    ),
    "the first turn fails right after the gate": (
        {"early": {"first turn fails": FULL}},
        "the reading right after the gate; not asked",
    ),
    **{
        f"a center detuned by {shift} MHz by the pulse": (
            {t: {f"detuned {shift}": FULL} for t in ("early", "overlap")},
            "the pulse on the leaf during the gate; level 2 or a detuned center",
        )
        for shift in (10, 20, 30)
    },
}


def share_of(cause: str, share: float) -> float:
    """A detuned center flips in part; its share is raised to the pattern of a full failure, up to all fallen leaves."""
    if not cause.startswith("detuned"):
        return share
    left = turned("detuned", "flip", 0.8, float(cause.split()[1]))[1]
    return min(share / max(float(left), 0.1), 0.03)


Causes = dict[str, dict[str, float]]  # timing -> cause -> share of the shots


def planned(item: tuple[Causes, float, float, float, int, tuple[int, ...]]) -> str:
    """The verdict on one simulated star with the planted causes. moved is the share of the turn 12, reads_two the share
    of ones of level 2. The shares vary by a fifth between circuits, and errors that center and suspect share scatter
    each covariance."""
    planted, moved, reads_two, scatter, jobs, seed = item
    draws, kept = np.random.default_rng(seed), int(SHOTS * KEPT)
    reads = np.array([*READS, reads_two])
    rows: dict[Cell, list[Array]] = collections.defaultdict(list)
    for timing, kind in cells():
        bit = ideal(kind)[CENTER]

        def wrong_share(cause: str, bit: int = bit, kind: str = kind) -> float:
            base_name, _, shift = cause.partition(" ") if cause.startswith("detuned") else (cause, "", "0")
            ones = float(turned(base_name, kind, moved, float(shift)) @ reads)
            return 1 - ones if bit else ones

        causes = planted.get(timing, {})
        for _ in range(GRID[timing][kind] * COPIES * jobs):
            center = draws.random(kept) < wrong_share("sound") + draws.normal(0, 0.01)
            suspect = draws.random(kept) < 0.013
            for cause, share in causes.items():
                struck = draws.random(kept) < max(share_of(cause, share) * draws.normal(1, 0.2), 0)
                center = np.where(struck, draws.random(kept) < wrong_share(cause), center)
                suspect |= struck
            shared = draws.random(kept) < abs(draws.normal(0, scatter))
            wrong = np.zeros((kept, 4))
            wrong[:, CENTER], wrong[:, SUSPECT] = center | shared, suspect | shared
            rows[timing, kind].append(idle.together(wrong))
    return str(idle.assess(rows)["verdict"])


def misleads(made: str, planted: str) -> bool:
    """Whether a verdict names a cause or a mechanism other than the planted one; undecided and void do not. That a
    detuned center is not in level 2 is true."""
    if made.startswith("void"):
        return False
    open_ends = ("undecided", "not asked")
    (cause, mechanism), (true_cause, true_mechanism) = made.split("; "), planted.split("; ")
    wrong_cause = cause not in open_ends and not cause.startswith(true_cause) and not true_cause.startswith(cause)
    allowed = {"level 2": ("level 2 or a detuned center",), "level 2 or a detuned center": ("not level 2",)}.get(
        true_mechanism, ()
    )
    return wrong_cause or mechanism not in (*open_ends, true_mechanism, *allowed)


def plan() -> dict[str, Any]:
    entropy = qrng_seeds.resolve(PLAN_SEED)[0]
    settings = [
        (name, moved, reads_two, scatter, jobs)
        for name in PLANTED
        for moved, reads_two in ((0.78, 0.93), (0.9, 0.75))
        for scatter in (0.0006, 0.0015)
        for jobs in (1, 2)
    ]
    items = [(PLANTED[row[0]][0], *row[1:], (entropy, n, t)) for n, row in enumerate(settings) for t in range(TRIALS)]
    made = parallel.ordered_map(planned, items)
    out = {}
    for n, (name, moved, reads_two, scatter, jobs) in enumerate(settings):
        seen = collections.Counter(made[n * TRIALS : (n + 1) * TRIALS])
        truth = PLANTED[name][1]
        out[f"{name}; turn 12 moves {moved}, level 2 reads 1 in {reads_two}, shared errors {scatter}, jobs {jobs}"] = {
            "as planted": round(seen[truth] / TRIALS, 4),
            "misleading": round(sum(v for k, v in seen.items() if misleads(k, truth)) / TRIALS, 4),
            "verdicts": {k: round(v / TRIALS, 4) for k, v in seen.most_common()},
        }
    return {"trials": TRIALS, "planted": {k: [*v] for k, v in PLANTED.items()}, "rows": out}


def as_priced(circuit: Step) -> Step:
    steps: list[Step] = []
    for s in circuit["instructions"]:
        if s["name"] == "prx_12":  # as long as a gate
            steps += [{**s, "name": "prx"}] * 3
        elif s["name"] != "barrier":
            steps.append(s)
    return loss.as_priced({**circuit, "instructions": steps})


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    first = star.source_patch()
    stars = (first, SECOND)
    for patch in stars:
        base.check_patch(calibration, patch)
    if poor := [fault for patch in stars for fault in loss.faults(calibration_dir, patch)]:
        raise ValueError("; ".join(poor))
    architecture = json.loads((calibration_dir / "dynamic-quantum-architecture.json").read_text(encoding="utf-8"))
    loci = [q for i in architecture["gates"]["prx_12"]["implementations"].values() for q in i["loci"]]
    if missing := [patch[CENTER] for patch in stars if [patch[CENTER]] not in loci]:
        raise ValueError(f"no prx_12 on {missing} in this calibration set")
    price = float(base.sizing.load_inputs()["price_garnet"])
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    orders = {job: circuits(stars, draws) for job in JOBS}
    rows = orders[JOBS[0]]
    sized = base.size_job([as_priced(c) for c in rows], SHOTS)["adopted"]
    runtime, expected = sized["expected_runtime_seconds"], round(sized["expected_execution_seconds"], 3)
    credits = MOST_CREDITS
    if ceiling_credits(expected, price) > credits:
        raise ValueError(f"a job may bill {ceiling_credits(expected, price)} credits, more than {credits}")
    if OVERRUN * runtime > ceiling_seconds(credits, price) - base.CANCEL_MARGIN:
        raise ValueError(f"an overrun of {OVERRUN} times {runtime:.2f} s reaches the cancel threshold")
    files = {f"circuits/{circuit['name']}.json": dump(circuit) for circuit in rows}
    listed = {
        job: [
            {"file": file, "sha256": sha256(files[file].encode())}
            for file in (f"circuits/{circuit['name']}.json" for circuit in order)
        ]
        for job, order in orders.items()
    }
    prediction = {
        "calibration_set": calibration.set_id,
        "stars": [list(patch) for patch in stars],
        "expected_runtime": round(runtime, 3),
        "expected": {"QB8": PLANTED["level 2 by the pulse"][1]},
        "seed_source": qrng_seeds.seed_record("scripts/iqm_idle_neighbor_case.py", "SEED", CASE, SEED),
        "decision": {"sigmas": SIGMAS, "least_share_moved_by_the_turn_12": LEAST_SWAP, "absent_below": LEAST},
        "plan": plan(),
        "cost": {"adopted": {"max_credits": credits, "expected_credits": ceiling_credits(expected, price)}},  # a job
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": QUESTION,
            "qcs": ["garnet"],  # the mock calibrates no prx_12
            "jobs": [
                {
                    "job": job,
                    "circuits": listed[job],
                    "shots": SHOTS,
                    "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                    "expected_seconds": expected,
                    "max_credits": {"garnet": credits},
                }
                for job in JOBS
            ],
        }
    )
    return files, prediction


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("directory", type=Path)
    group = build.add_mutually_exclusive_group(required=True)
    group.add_argument("--calibration", type=Path)
    group.add_argument("--live", action="store_true")
    sub.add_parser("check").add_argument("directory", type=Path)
    reader = sub.add_parser("analyze")
    reader.add_argument("run_dirs", type=Path, nargs="+")
    reader.add_argument("--case-dir", type=Path, default=CASE_DIR)
    reader.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
    elif args.command == "check":
        base.check(args.directory, build_from)
    else:
        text = json.dumps(idle.analyze(args.run_dirs, args.case_dir, JOBS, cells()), indent=1) + "\n"
        if args.out:
            args.out.write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
