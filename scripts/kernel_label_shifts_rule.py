"""How the error of the sign contrast on ibm_kingston divides between label, Pauli frame and time.

The selector of the complex e1pie26 circuit has a noiseless sign for each of 32 labels and both signs of the source.
Noise that acts alike on every label shrinks all contrasts by one factor and leaves the signs. This script splits what
is left. For one placement, echo setting and sign, let c be the contrast by form, copy and label, positive where the
sign is right, over its mean, and y the deviation of c from the mean of its circuit. Then

  y = label + frame x label + time,   with variances V_label, V_frame and V_time beyond the shots.

V_time comes from the copies of a form, V_frame from the forms, V_label from the mean over the forms. More shots of one
circuit remove none of V_frame, k random frames leave V_frame / k, and nothing removes V_label. Each
share is the ratio of variances summed over the cells of placement and echo setting, so a cell counts by its shift.

The job of 2026-12-26 (kernel_echo_frames) copied the identity frame alone and ran each random frame once, so it gives a
share of time for the identity and shares of label and frame for the others. It was read before this script was written
and tests nothing.

Usage: "$PYTHON" scripts/kernel_label_shifts_rule.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_label_shifts_rule.py --plan DRY_RUN RUN [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames_rule as first_rule  # noqa: E402

import kernel_echo_frames as earlier  # noqa: E402
import kernel_label_shifts as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
LABELS = 32
REDRAWN, LEAST = 0.6, 0.4  # bounds on the share of the frame
STEADY = 0.15  # bound on the share of time
LEAST_TOTAL = 0.005  # mean variance beyond the shots, below which there is nothing to divide
PLACEMENTS = 4
PLAN_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#901"
PLAN_ID = "kingston-kernel-label-shifts-plan"
TRIALS = 1000


def contrasts(right: Array, wrong: Array) -> tuple[Array, Array]:
    """Contrast by form, copy and label over its mean, and the variance of the shots."""
    total = right + wrong
    c = (right - wrong) / total
    mean = c.mean()
    return c / mean, (1 - c**2) / (total - 1) / mean**2


def components(right: Array, wrong: Array) -> Array:
    """(V_label, V_frame, V_time) of counts by form, copy and label. With one copy V_time stays in V_frame."""
    c, noise = contrasts(right, wrong)
    forms, copies, labels = c.shape
    y = c - c.mean(2, keepdims=True)
    free = labels / (labels - 1)  # the mean over the labels takes one degree of freedom
    shots = float(noise.mean())
    of_form = y.mean(1)
    within = float(y.var(1, ddof=1).mean()) * free if copies > 1 else shots
    between = float(of_form.var(0, ddof=1).mean()) * free if forms > 1 else 0.0
    common = float((of_form.mean(0) ** 2).mean()) * free
    frame = between - within / copies if forms > 1 else 0.0
    label = common - (between / forms if forms > 1 else within / copies)
    return np.array([label, frame, within - shots])


def judge(cells: Array) -> dict[str, Any]:
    """The reading of the components by cell (first axis)."""
    total = float(cells.sum())
    if total / len(cells) < LEAST_TOTAL:
        return {"reading": "too little to divide"}
    label, frame, time = (float(v) / total for v in cells.sum(0))
    if frame >= REDRAWN and time <= STEADY:
        reading = "each frame redraws the shift"
    elif frame <= LEAST:
        reading = "frames leave the shift" if label >= time else "the shift moves in time"
    else:
        reading = "open"
    return {"reading": reading, "share_label": label, "share_frame": frame, "share_time": time}


def signed(counts: Array, ideal: Array) -> tuple[Array, Array]:
    """Counts of the right and the wrong selector by label. The selector is the lowest bit, the label the other five."""
    up = ideal[0::2] > ideal[1::2]
    return np.where(up, counts[..., 0::2], counts[..., 1::2]), np.where(up, counts[..., 1::2], counts[..., 0::2])


def read(run: Path) -> tuple[str, str, dict[str, tuple[Array, Array]], list[int]]:
    """The family of the run, the digest of its counts, the counts of right and wrong signs by placement and label of
    each circuit, and the placements left out. A run without full custody, in two calibrations, with other circuits or
    shots, or with fewer than four placements whose wires all read a prepared bit right in 0.90 of the shots is void."""
    data = (run / "collect.json").read_bytes()
    head, *groups = json.loads(data)
    kinds = {earlier.FAMILY: earlier, family.FAMILY: family}
    if len(groups) != 1 or groups[0]["group"] not in kinds:
        raise ValueError(f"groups {[g['group'] for g in groups]}")
    entry, kind = groups[0], kinds[groups[0]["group"]]
    if void := first_rule.custody(head, entry["executed"]):
        raise ValueError(f"void: {'; '.join(void)}")
    rows = {c.name: c for c in kind.circuits()}
    counts = first_rule.collected(entry, set(rows))
    right = [first_rule.assignment(one, kind.COPIES) for one in counts]
    kept = [n for n, row in enumerate(right) if min(row) >= first_rule.ASSIGNED]
    if len(kept) < first_rule.FEWEST:
        raise ValueError(f"void: {len(kept)} placements read their wires, fewer than {first_rule.FEWEST}")
    ideal = {s: earlier.law(earlier.source_of(family.KIND, s).circuit) for s in family.SIGNS}
    out = {}
    for name in rows:
        if name.startswith(family.READ) or "-real-" in name:
            continue
        sign = next(s for s in family.SIGNS if f"-{s}-" in name)
        out[name] = signed(np.array([counts[n][name] for n in kept]), ideal[sign])
    return entry["group"], hashlib.sha256(data).hexdigest(), out, [n for n in range(len(counts)) if n not in kept]


def stacked(counts: dict[str, tuple[Array, Array]], names: list[list[str]], place: int) -> tuple[Array, Array]:
    """Counts by form, copy and label of the circuits named by form and copy."""
    sides = [np.array([[counts[n][k][place] for n in row] for row in names]) for k in (0, 1)]
    return sides[0], sides[1]


def names_of(kind: str, sign: str, echo: str, forms: range) -> list[list[str]]:
    """Circuits by form and copy; the one form 0 is the identity frame."""
    if kind == family.FAMILY:
        return [[family.name_of(sign, echo, f, c) for c in range(family.COPIES)] for f in forms]
    head = f"{family.OPERAND}-{family.KIND}-{sign}-{echo}"
    if len(forms) == 1:
        return [[f"{head}-c{n}" for n in range(earlier.COPIES)]]
    return [[f"{head}-f{n}"] for n in forms]


def analyze(run: Path) -> dict[str, Any]:
    kind, digest, counts, left_out = read(run)
    head = {"run": run.name, "family": kind, "collect_sha256": digest, "excluded_placements": left_out}
    return {"schema": "kernel-label-shifts-v1", **head, **split(kind, counts)}


def modeled(run: Path) -> dict[str, Any]:
    """The split of the noise model of a dry run, which holds loss, relaxation and readout and no coherent error."""
    group = json.loads((run / "record.json").read_text(encoding="utf-8"))["groups"][0]
    counts = {}
    for member in group["members"]:
        if not member["name"].startswith(family.READ):
            laws = np.array([[float(p) for p in one["noisy"]] for one in member["replicas"]])
            counts[member["name"]] = signed(np.rint(laws * family.SHOTS), np.array(member["ideal"], dtype=float))
    return split(family.FAMILY, counts)


def split(kind: str, counts: dict[str, tuple[Array, Array]]) -> dict[str, Any]:
    out = {}
    places = len(next(iter(counts.values()))[0])
    new = kind == family.FAMILY
    random = range(1, family.FORMS) if new else range(earlier.FRAMES)
    for title, forms in {"random frames": random, "identity frame": range(1)}.items():
        cells, wrong_signs, means, places_of = [], [], [], []
        for echo in family.ECHOES if new else earlier.ECHOES:
            for place in range(places):
                parts, wrong, level = [], 0, 0.0
                for sign in family.SIGNS:
                    right, bad = stacked(counts, names_of(kind, sign, echo, forms), place)
                    parts.append(components(right, bad))
                    wrong += int((right.sum((0, 1)) <= bad.sum((0, 1))).sum())
                    level += float((right - bad).sum() / (right + bad).sum()) / len(family.SIGNS)
                cells.append(np.mean(parts, axis=0))
                wrong_signs.append(wrong)
                means.append(round(level, 4))
                places_of.append(f"echo {echo}, placement {place}")
        row: dict[str, Any] = {
            "cells": places_of,
            "contrast": means,
            "variances_label_frame_time": [[round(float(v), 4) for v in c] for c in cells],
            "wrong_signs_of_64": wrong_signs,
        }
        if len(forms) > 1:
            row |= {k: round(v, 3) if isinstance(v, float) else v for k, v in judge(np.array(cells)).items()}
        out[title] = row
    return out


class Trial(NamedTuple):
    size: tuple[float, ...]  # total variance and contrast by cell of the first job with an echo
    level: tuple[float, ...]
    shares: tuple[float, float, float]
    heavy: bool
    fixed: tuple[float, ...]  # variance fixed to the label by placement, beside the shares
    seed: tuple[int, ...]


def simulated(trial: Trial) -> tuple[str, float]:
    """The reading of one job on placements drawn from those of the first job, and its share of the frame."""
    draws = np.random.default_rng(trial.seed)

    def shift(shape: tuple[int, ...]) -> Array:
        return np.asarray(draws.standard_t(3, size=shape) / math.sqrt(3) if trial.heavy else draws.normal(size=shape))

    cells = []
    for fixed, n in zip(trial.fixed, draws.integers(len(trial.size), size=PLACEMENTS), strict=True):
        parts = []
        for _ in family.SIGNS:
            label, frame, time = (math.sqrt(s * trial.size[n]) for s in trial.shares)
            c = (
                1
                + (label * shift((1, 1, LABELS)) + math.sqrt(fixed) * shift((1, 1, LABELS)))
                + frame * shift((family.FORMS - 1, 1, LABELS))
            )
            c = c + time * shift((family.FORMS - 1, family.COPIES, LABELS))
            shots = family.SHOTS // LABELS
            right = draws.binomial(shots, np.clip((1 + trial.level[n] * c) / 2, 0, 1))
            parts.append(components(right, shots - right))
        cells.append(np.mean(parts, axis=0))
    found = judge(np.array(cells))
    return str(found["reading"]), float(found.get("share_frame", math.nan))


SHARES = (
    (0.0, 1.0, 0.0),
    (0.15, 0.85, 0.0),
    (0.3, 0.7, 0.0),
    (0.45, 0.55, 0.0),
    (0.7, 0.3, 0.0),
    (1.0, 0.0, 0.0),
    (0.0, 0.7, 0.3),
    (0.0, 0.0, 1.0),
)


def plan(run: Path, dry: Path) -> dict[str, Any]:
    """Rates of the readings for a job on four placements, without and with the label variance of the noise model."""
    model = modeled(dry)["random frames"]
    floor = tuple(max(float(v[0]), 0.0) for v in model["variances_label_frame_time"])
    first = analyze(run)["random frames"]
    use = [n for n, cell in enumerate(first["cells"]) if cell.startswith("echo on")]
    size = tuple(max(sum(first["variances_label_frame_time"][n]), 1e-3) for n in use)
    level = tuple(first["contrast"][n] for n in use)
    seed = qrng_seeds.resolve(PLAN_SEED)[0]
    rows = [(heavy, f, shares) for heavy in (False, True) for f in (False, True) for shares in SHARES]
    trials = [
        Trial(size, level, s, heavy, floor if f else (0.0,) * PLACEMENTS, (seed, n, t))
        for n, (heavy, f, s) in enumerate(rows)
        for t in range(TRIALS)
    ]
    found = parallel.ordered_map(simulated, trials)
    out = {}
    for n, (heavy, f, shares) in enumerate(rows):
        mine = found[n * TRIALS : (n + 1) * TRIALS]
        readings = [r for r, _ in mine]
        name = f"{'heavy tails' if heavy else 'normal'}, {'with' if f else 'without'} the floor: "
        name += f"label {shares[0]}, frame {shares[1]}, time {shares[2]}"
        out[name] = {
            "rates": {r: round(readings.count(r) / TRIALS, 3) for r in sorted(set(readings))},
            "share_frame_5_50_95_percent": [
                round(float(q), 2) for q in np.nanquantile([v for _, v in mine], (0.05, 0.5, 0.95))
            ],
        }
    return {
        "schema": "kernel-label-shifts-plan-v1",
        "first_job": run.name,
        "noise_model": {"dry_run": dry.name, **model},
        "placements": PLACEMENTS,
        "seed_source": qrng_seeds.seed_record("scripts/kernel_label_shifts_rule.py", "PLAN_SEED", PLAN_ID, PLAN_SEED),
        "trials": TRIALS,
        "rows": out,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", type=Path)
    parser.add_argument("--plan", type=Path, metavar="DRY_RUN")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--out", type=Path)
    target.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(plan(args.run, args.plan) if args.plan else analyze(args.run), indent=1) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            raise SystemExit(f"{args.check} differs from its replay")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
