"""How the error of the sign contrast on ibm_kingston divides between label, Pauli frame and time.

The selector of the complex e1pie26 circuit has a noiseless sign for each of 32 labels and both signs of the source.
Noise that acts alike on every label shrinks all contrasts by one factor and leaves the signs. This script splits what
is left. For one placement, echo setting and sign, let c be the contrast by form, copy and label, positive where the
sign is right, over its mean, and y the deviation of c from the mean of its circuit. Then

  y = label + frame x label + block x label + rest,

a crossed analysis of variance per label. V_label, V_frame and V_time are the variances beyond the shots, and V_time
joins what moves from block to block of the job with what differs between single circuits. More shots of one circuit
remove none of V_frame, k random frames leave V_frame / k, and nothing removes V_label. Each share is the ratio of
variances summed over the cells of placement and echo setting, a negative sum counted as 0, so a cell counts by its
shift. Loss and readout alone leave a small V_label, so a label part below LABEL_FLOOR names no frame-proof error.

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
LABEL_FLOOR = 0.008  # mean V_label, twice that of the calibrated noise model, below which no frame-proof error is named
LEAST_CONTRAST = 0.15  # a placement below it adds shots alone
PLACEMENTS, FEWEST = 4, 3  # placements planned, and least number that the analysis reads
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
    """(V_label, V_frame, V_time) of counts by form, copy and label, the copy being the block of the job. With one copy
    V_time stays in V_frame."""
    c, noise = contrasts(right, wrong)
    forms, copies, labels = c.shape
    y = c - c.mean(2, keepdims=True)
    shots = float(noise.mean())

    def mean_square(values: Array, free: int) -> float:
        """Over the labels, whose mean took one degree of freedom."""
        return float((values**2).sum()) / free / (labels - 1)

    common, of_form, of_block = y.mean((0, 1)), y.mean(1), y.mean(0)
    label = mean_square(common, 1)
    if copies == 1:
        between = mean_square(of_form - common, forms - 1)
        return np.array([label - between / forms, between - shots, 0.0])
    if forms == 1:
        within = mean_square(of_block - common, copies - 1)
        return np.array([label - within / copies, 0.0, within - shots])
    rest = mean_square(y - of_form[:, None] - of_block + common, (forms - 1) * (copies - 1))
    frame = mean_square(of_form - common, forms - 1) - rest / copies
    block = mean_square(of_block - common, copies - 1) - rest / forms
    return np.array([label - frame / forms - block / copies - rest / forms / copies, frame, block + rest - shots])


def judge(cells: Array) -> dict[str, Any]:
    """The reading of the components by cell (first axis)."""
    if not np.isfinite(cells).all():
        raise ValueError("void: a label without shots or a circuit without contrast")
    parts = np.maximum(cells.mean(0), 0.0)
    total = float(parts.sum())
    if total < LEAST_TOTAL:
        return {"reading": "too little to divide"}
    label, frame, time = (float(v) / total for v in parts)
    reading = "open"
    if frame >= REDRAWN and time <= STEADY:
        reading = "each frame redraws the shift"
    elif frame <= LEAST and time > label:
        reading = "the shift moves in time"
    elif frame <= LEAST and time <= STEADY and parts[0] >= LABEL_FLOOR:
        reading = "frames leave the shift"
    return {"reading": reading, "share_label": label, "share_frame": frame, "share_time": time}


def signed(counts: Array, ideal: Array) -> tuple[Array, Array]:
    """Counts of the right and the wrong selector by label. The selector is the lowest bit, the label the other five."""
    up = ideal[0::2] > ideal[1::2]
    return np.where(up, counts[..., 0::2], counts[..., 1::2]), np.where(up, counts[..., 1::2], counts[..., 0::2])


def read(run: Path) -> tuple[str, str, dict[str, tuple[Array, Array]], list[int]]:
    """The family of the run, the digest of its counts, the counts of right and wrong signs by placement and label of
    each circuit, and the placements left out. A run without full custody, in two calibrations, with other circuits or
    shots, or with fewer than three placements left is void. A placement is left out if a wire reads a prepared bit
    right in less than 0.90 of the shots, or if the mean contrast of its circuits is below LEAST_CONTRAST."""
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
    ideal = {s: earlier.law(earlier.source_of(family.KIND, s).circuit) for s in family.SIGNS}
    out = {}
    for name in rows:
        if name.startswith(family.READ) or "-real-" in name:
            continue
        sign = next(s for s in family.SIGNS if f"-{s}-" in name)
        out[name] = signed(np.array([one[name] for one in counts]), ideal[sign])
    level = np.mean([(r - w).sum(1) / (r + w).sum(1) for r, w in out.values()], axis=0)
    kept = [n for n in kept if level[n] >= LEAST_CONTRAST]
    if len(kept) < FEWEST:
        raise ValueError(f"void: {len(kept)} placements left, fewer than {FEWEST}")
    out = {name: (r[kept], w[kept]) for name, (r, w) in out.items()}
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
    size: tuple[float, ...]  # total variance of the shift, one drawn for each placement
    level: tuple[float, ...]  # contrast by placement
    shares: tuple[float, float, float, float]  # label, frame, block, rest
    kind: str
    fixed: tuple[float, ...]  # variance fixed to the label by placement, beside the shares
    seed: tuple[int, ...]


def simulated(trial: Trial) -> tuple[str, float]:
    """The reading of one job, and its share of the frame."""
    draws = np.random.default_rng(trial.seed)
    # Four labels against the rest, as an error of the readout of the selector would set them.
    pattern = np.where(np.arange(LABELS) < 4, math.sqrt(7), -1 / math.sqrt(7))

    def shift(*shape: int) -> Array:
        if trial.kind == "one pattern":
            return np.asarray(draws.normal(size=(*shape, 1)) * pattern)
        if trial.kind == "heavy tails":
            return np.asarray(draws.standard_t(3, size=(*shape, LABELS)) / math.sqrt(3))
        return np.asarray(draws.normal(size=(*shape, LABELS)))

    cells, forms, shots = [], family.FORMS - 1, family.SHOTS // LABELS
    for level, fixed in zip(trial.level, trial.fixed, strict=True):
        size = float(draws.choice(trial.size))
        label, frame, block, rest = (math.sqrt(s * size) for s in trial.shares)
        parts = []
        for _ in family.SIGNS:
            moving = shift(1, 1) * AFTER_FIRST if trial.kind == "a step" else shift(1, family.COPIES)
            c = 1 + label * shift(1, 1) + frame * shift(forms, 1) + block * moving
            c = c + rest * shift(forms, family.COPIES) + math.sqrt(fixed) * draws.normal(size=LABELS)
            right = draws.binomial(shots, np.clip((1 + level * c) / 2, 0, 1))
            parts.append(components(right, shots - right))
        cells.append(np.mean(parts, axis=0))
    found = judge(np.array(cells))
    return str(found["reading"]), float(found.get("share_frame", math.nan))


SHARES = (
    (0.0, 1.0, 0.0, 0.0),
    (0.15, 0.85, 0.0, 0.0),
    (0.3, 0.7, 0.0, 0.0),
    (0.45, 0.55, 0.0, 0.0),
    (0.7, 0.3, 0.0, 0.0),
    (1.0, 0.0, 0.0, 0.0),
    (0.0, 0.7, 0.0, 0.3),
    (0.0, 0.0, 0.0, 1.0),
    (0.0, 0.0, 1.0, 0.0),
)
AFTER_FIRST = math.sqrt(1.5) * np.array([0.0, 1.0, 1.0])[None, :, None]  # a step after the first block
MODERATE, WEAK = 0.007, 0.18  # a shift as small as on two placements of the first job; contrast of a weak placement


def plan(run: Path, dry: Path) -> dict[str, Any]:
    """Rates of the readings for a job on the placements of the dry run, with shifts of the size of the first job."""
    model = modeled(dry)["random frames"]
    level = tuple(model["contrast"])
    floor = tuple(max(float(v[0]), 0.0) for v in model["variances_label_frame_time"])
    first = analyze(run)["random frames"]
    use = [n for n, cell in enumerate(first["cells"]) if cell.startswith("echo on")]
    size = tuple(max(sum(first["variances_label_frame_time"][n]), 1e-3) for n in use)
    worst = level.index(min(level))
    weak = tuple(WEAK if n == worst else v for n, v in enumerate(level))
    weaker = tuple(v * (level[n] / weak[n]) ** 2 for n, v in enumerate(floor))
    settings = {
        "no floor": (size, level, "normal", (0.0,) * len(level)),
        "with the floor": (size, level, "normal", floor),
        "heavy tails": (size, level, "heavy tails", floor),
        "one pattern": (size, level, "one pattern", floor),
        "a step": (size, level, "a step", floor),
        "small shifts": ((MODERATE,), level, "normal", floor),
        "a weak placement": (size, weak, "normal", weaker),
        "three placements": (size, level[:FEWEST], "normal", floor[:FEWEST]),
    }
    seed = qrng_seeds.resolve(PLAN_SEED)[0]
    rows = [(name, shares) for name in settings for shares in SHARES]
    trials = [
        Trial(settings[name][0], settings[name][1], shares, settings[name][2], settings[name][3], (seed, n, t))
        for n, (name, shares) in enumerate(rows)
        for t in range(TRIALS)
    ]
    found = parallel.ordered_map(simulated, trials)
    out: dict[str, Any] = {name: {} for name in settings}
    for n, (name, shares) in enumerate(rows):
        mine = found[n * TRIALS : (n + 1) * TRIALS]
        readings = [r for r, _ in mine]
        known = [v for _, v in mine if math.isfinite(v)]
        out[name]["label {}, frame {}, block {}, rest {}".format(*shares)] = {
            "rates": {r: round(readings.count(r) / TRIALS, 3) for r in sorted(set(readings))},
            "share_frame_5_50_95_percent": [round(float(q), 2) for q in np.quantile(known, (0.05, 0.5, 0.95))]
            if known
            else [],
        }
    return {
        "schema": "kernel-label-shifts-plan-v2",
        "first_job": run.name,
        "sizes": size,
        "noise_model": {"dry_run": dry.name, **model},
        "seed_source": qrng_seeds.seed_record("scripts/kernel_label_shifts_rule.py", "PLAN_SEED", PLAN_ID, PLAN_SEED),
        "trials": TRIALS,
        "rates": out,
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
