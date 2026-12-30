"""Kernel dimensions read by a vote per label, and the alignment sets of basis pairs (exploratory).

The ideal law of an operand's circuit gives each value x of the five data bits one selector value f(x). The kernel
dimension counts those values, so a majority vote of the selector for each x reads it without the ideal signs.
``jobs`` votes over every collected job of the kernel maps, ``echo_frames_job`` over the job of 2026-12-26. ``pairs``
decides, for every pair e_i, e_j of A_4 to A_8, whether the alignment set on the n - 1 bits is an affine image of the
initial segment {x < N}. The sign of the second unit cancels. The record holds integers; the correlations
pass through floats before they are rounded.

Usage: "$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py [--out FILE | --check FILE | --self-test]
"""

from __future__ import annotations

import argparse
import collections
import functools
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import cd_core  # noqa: E402
import parallel  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
LABELS = 32
LEVELS = (4, 5, 6, 7, 8)
# The jobs collected before this script. A later job is fresh evidence and joins none of these counts.
RUNS = (
    "2026-11-06T183538.809814Z",
    "2026-11-28T053047.595383Z",
    "2026-11-29T184307.452373Z",
    "2026-11-29T184443.771480Z",
    "2026-11-29T184621.210235Z",
    "2026-11-30T013833.990255Z",
    "2026-11-30T014017.250890Z",
    "2026-11-30T014308.566921Z",
    "2026-11-30T190654.033086Z",
    "2026-11-30T190902.960695Z",
    "2026-11-30T191025.779596Z",
    "2026-11-30T191214.401663Z",
    "2026-11-30T191420.408613Z",
    "2026-11-30T191603.857846Z",
)
KINGSTON = ROOT / "results/live/2026-12-26T055754.280399Z"


def votes(plus: Array, minus: Array) -> tuple[Array, Array]:
    """Selector 0 beats selector 1, for each label, in the plus and in the minus arm."""
    return plus[:LABELS] > plus[LABELS:], minus[:LABELS] > minus[LABELS:]


def quarters(plus: Array, minus: Array) -> int:
    """Twice the kernel dimension, 32 times the difference of the two shares of selector 0."""
    return int(plus.sum()) - int(minus.sum())


def difference(plus: Array, minus: Array) -> int:
    """Twice the dimension from one vote per label on the share of selector 0 in the plus arm against the minus arm.

    The ideal values of the two arms are opposite, so an offset that both arms share leaves the vote.
    """
    share = [arm[:LABELS] / (arm[:LABELS] + arm[LABELS:]) for arm in (plus, minus)]
    more = int((share[0] > share[1]).sum())
    return 2 * more - LABELS


def operands_of(run: str) -> list[dict[str, Any]]:
    out = []
    path = ROOT / "results/live" / run / "collect.json"
    record = json.loads((path.parent / "record.json").read_text(encoding="utf-8"))
    group = record["groups"][0]
    measured = json.loads(path.read_text(encoding="utf-8"))[1]["measured"]
    ideal = {m["name"]: np.array([float(v) for v in m["ideal"]]) for m in group["members"]}
    for name in sorted(n.removesuffix("_plus") for n in measured if n.endswith("_plus")):
        arms = [f"{name}_plus", f"{name}_minus"]
        if arms[1] not in measured or ideal[arms[0]].size != 2 * LABELS:
            continue
        exact = votes(ideal[arms[0]], ideal[arms[1]])
        found = [np.atleast_2d(np.array(measured[a], dtype=float)) for a in arms]
        pooled = votes(found[0].mean(0), found[1].mean(0))
        each = [quarters(*votes(p, m)) for p, m in zip(*found, strict=True)]
        twice = quarters(*exact)
        if not np.array_equal(exact[0], ~exact[1]):
            raise ValueError(f"{name}: the ideal values of the two arms are not opposite")
        pair = [difference(p, m) for p, m in zip(*found, strict=True)]
        shots = record["submission"]["jobs"][0]["options"]["default_shots"]
        sure = 0
        for table, truth in zip(found, exact, strict=True):
            zero, one = shots * table[:, :LABELS].sum(0), shots * table[:, LABELS:].sum(0)
            margin = np.where(truth, one - zero, zero - one) / np.sqrt(zero + one)
            sure += int((margin > 3).sum())
        out.append(
            {
                "run": path.parent.name,
                "backend": group["backend"],
                "operand": name.split("_", 1)[1],
                "twice_exact": twice,
                "twice_pooled": quarters(*pooled),
                "wrong_labels": [np.flatnonzero(p != e).tolist() for p, e in zip(pooled, exact, strict=True)],
                "wrong_votes_of_64": int(sum((p != e).sum() for p, e in zip(pooled, exact, strict=True))),
                "votes_reversed_beyond_three_sigma": sure,
                "twice_by_arm_difference": difference(found[0].mean(0), found[1].mean(0)),
                "placements_exact_by_arm_difference": sum(e == twice for e in pair),
                "placements_exact": sum(e == twice for e in each),
                "placements": len(each),
            }
        )
    return out


def jobs() -> list[dict[str, Any]]:
    return [row for rows in parallel.ordered_map(operands_of, RUNS, min_items=2) for row in rows]


def label_profiles() -> dict[str, Any]:
    """Which circuits share the pattern of labels that lose contrast, over the twelve jobs of the complex kernel map.

    The profile of a circuit is the contrast of the vote for each label. Every pair of jobs holds the same circuits: two
    operands on the units 1 and 3 and three on 1 and 26, in two arms. Profiles are correlated between the jobs, for the
    same operand, for another operand on the same units and for one on the other units, and for the same operand in the
    opposite arm. The null shifts the labels by 1 to 31 places. Correlations are stored in hundredths.
    """
    profiles: dict[tuple[str, str, str], Array] = {}
    kind: dict[str, tuple[str, bool, bool]] = {}
    for run in RUNS:
        folder = ROOT / "results/live" / run
        record = json.loads((folder / "record.json").read_text(encoding="utf-8"))
        group = record["groups"][0]
        if group["group"] != "pathion_complex_kernel_map":
            continue
        options = record["submission"]["jobs"][0]["options"]
        twirled = bool(options["twirling"]["enable_gates"])
        kind[run] = (group["backend"], options["dynamical_decoupling"]["enable"], twirled)
        measured = json.loads((folder / "collect.json").read_text(encoding="utf-8"))[1]["measured"]
        for member in group["members"]:
            _, operand, *rest = member["name"].split("_")
            if member["name"] not in measured or len(rest) != 1:
                continue
            law = np.array([float(v) for v in member["ideal"]])
            found = np.atleast_2d(np.array(measured[member["name"]], dtype=float)).mean(0)
            zero, one = found[:LABELS], found[LABELS:]
            right = np.where(law[:LABELS] > law[LABELS:], zero, one)
            contrast = 2 * right / (zero + one) - 1
            profiles[run, operand, rest[0]] = (contrast - contrast.mean()) / contrast.std()
    turned = (np.arange(LABELS) - np.arange(1, LABELS)[:, None]) % LABELS
    names = sorted({key[1:] for key in profiles})
    rows: dict[str, dict[str, list[float]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    shifts: dict[str, list[Array]] = collections.defaultdict(list)
    pairs_of_jobs: collections.Counter[str] = collections.Counter()
    for a, b in itertools.combinations(kind, 2):
        (one_backend, one_echo, one_twirl), (other_backend, other_echo, other_twirl) = kind[a], kind[b]
        if one_echo != other_echo:
            label = "one job with an echo"
        elif one_echo:
            label = f"echo, gates twirled in {('neither', 'one', 'both')[one_twirl + other_twirl]}"
        else:
            label = f"no echo, {'same' if one_backend == other_backend else 'other'} processor"
        pairs_of_jobs[label] += 1
        for (left, arm), (right_name, other_arm) in itertools.product(names, repeat=2):
            x, y = profiles[a, left, arm], profiles[b, right_name, other_arm]
            value = float(x @ y) / LABELS
            if arm != other_arm:
                if left == right_name:
                    rows[label]["opposite_arm"].append(value)
            elif left == right_name:
                rows[label]["same_operand"].append(value)
                shifts[label].append(x[turned] @ y / LABELS)
            else:
                units = "same_units" if left.endswith("26") == right_name.endswith("26") else "other_units"
                rows[label][units].append(value)
    return {
        label: {
            "job_pairs": pairs_of_jobs[label],
            **{name: round(100 * float(np.mean(values))) for name, values in sorted(found_rows.items())},
            "largest_shifted": round(100 * float(np.abs(np.mean(shifts[label], axis=0)).max())),
        }
        for label, found_rows in sorted(rows.items())
    }


def forms() -> dict[str, list[str]]:
    """The two sets of circuits of the job: four fixed copies and eight random frames."""
    return {"fixed": [f"c{n}" for n in range(4)], "frames": [f"f{n}" for n in range(8)]}


def read_pub(path: Path) -> tuple[Array, Array, int]:
    """Counts by placement and value, the correlation of the 30 wires within a shot, and the shots of one circuit."""
    registers = json.loads(path.read_text(encoding="utf-8"))["registers"]
    shots = np.array([[int(s, 2) for s in registers[f"g0_r{r}_c"]["bitstrings"]] for r in range(5)])
    wires = np.concatenate([[row >> w & 1 for w in range(6)] for row in shots]).astype(float)
    return np.array([np.bincount(row, minlength=2 * LABELS) for row in shots]), np.corrcoef(wires), wires.shape[1]


def echo_frames_job() -> dict[str, Any]:
    """The vote on the job of 2026-12-26 for every placement, and the correlation of wires on different placements.

    The last character of a shot is the selector. Ratios are rounded to hundredths and stored as integers.
    """
    members = json.loads((KINGSTON / "record.json").read_text(encoding="utf-8"))["groups"][0]["members"]
    ideal = {m["name"]: np.array([float(p) for p in m["ideal"]]) for m in members if m["name"].startswith("e1pie26")}
    counts: dict[str, Array] = {}
    apart = np.array([[a // 6 < b // 6 for b in range(30)] for a in range(30)])
    signed, squared, circuits = np.zeros((30, 30)), 0.0, 0
    files = {members[int(p.stem.removeprefix("pub_"))]["name"]: p for p in sorted(KINGSTON.glob("raw/*/pub_*.json"))}
    names = [n for n in files if n in ideal]
    for name, (table, correlation, shots) in zip(
        names, parallel.ordered_map(read_pub, [files[n] for n in names]), strict=True
    ):
        counts[name] = table
        signed += correlation * np.sqrt(shots)
        squared += float((correlation[apart] ** 2).mean()) * shots
        circuits += 1
    cells = []
    for form, copies in forms().items():
        for echo in ("off", "on"):
            for placement in range(5):
                wrong, zeros, spread = 0, {}, Fraction(0)
                for arm in ("cplx-minus", "cplx-plus", "real-minus", "real-plus"):
                    names = [f"e1pie26-{arm}-{echo}-{c}" for c in copies]
                    found: Any = sum(counts[n][placement] for n in names)
                    zero, one = found[0::2], found[1::2]
                    exact = ideal[names[0]][0::2] > ideal[names[0]][1::2]
                    right, total = np.where(exact, zero, one), zero + one
                    share = Fraction(int(right.sum()), int(total.sum()))
                    spread += sum(
                        ((g - share * t) ** 2 / t for g, t in zip(right.tolist(), total.tolist(), strict=True)),
                        Fraction(0),
                    ) / (share * (1 - share))
                    wrong += int(((zero > one) != exact).sum())
                    zeros[arm] = int((zero > one).sum())
                c, r = zeros["cplx-plus"] - zeros["cplx-minus"], zeros["real-plus"] - zeros["real-minus"]
                cells.append(
                    {
                        "form": form,
                        "echo": echo,
                        "placement": placement,
                        "dimension_by_count": f"{c}/2",
                        "dimension_by_ratio_of_votes_hundredths": round(800 + Fraction(800 * (c - r), c + r)),
                        "wrong_votes_of_128": wrong,
                        "label_chi_square_per_degree_hundredths": round(100 * spread / (4 * (LABELS - 1))),
                    }
                )
    halves = []
    for echo in ("off", "on"):
        for placement in range(5):
            worst = 0
            for four in itertools.combinations(forms()["frames"], 4):
                wrong = 0
                for arm in ("cplx-minus", "cplx-plus", "real-minus", "real-plus"):
                    names = [f"e1pie26-{arm}-{echo}-{c}" for c in four]
                    found: Any = sum(counts[n][placement] for n in names)
                    exact = ideal[names[0]][0::2] > ideal[names[0]][1::2]
                    wrong += int(((found[0::2] > found[1::2]) != exact).sum())
                worst = max(worst, wrong)
            halves.append({"echo": echo, "placement": placement, "most_wrong_votes_of_128": worst})
    return {
        "run": KINGSTON.name,
        "exact_dimension": 12,
        "cells": cells,
        "four_of_eight_frames": halves,
        "wire_pairs_on_different_placements": int(apart.sum()),
        "circuits": circuits,
        "wire_correlation_within_circuits_chi_square_per_degree_hundredths": round(100 * squared / circuits),
        "wire_correlation_mean_over_circuits_chi_square_per_degree_hundredths": round(
            100 * float((signed[apart] ** 2).mean()) / circuits
        ),
    }


@functools.cache
def half_spaces(bits: int) -> Array:
    """Row u holds the parity of u AND x for every x of F_2^bits."""
    return np.array([[(u & x).bit_count() & 1 for x in range(1 << bits)] for u in range(1 << bits)])


@functools.cache
def segment_image(key: bytes, bits: int) -> bool:
    """Whether the set with this indicator is an affine image of the initial segment of its size.

    A segment T of at most half the space lies in a half-space H0 and is a segment there. If an affine g sends T to
    a set inside a half-space H, then H0 and the preimage of H both hold T, and an affine map that fixes every point of
    T swaps them. That map followed by g sends H0 to H, so the set is an image of a segment inside H, whichever H is
    chosen. A larger set is decided through its complement, an image of a segment as well: H then lies inside the set.
    """
    values = np.frombuffer(key, np.uint8).astype(np.int64)
    size, half = int(values.sum()), len(values) // 2
    if size in (0, 1, len(values) - 1, len(values)):
        return True
    planes = half_spaces(bits)
    odd = planes @ values
    for u in range(1, len(values)):
        for side, inside in ((1, int(odd[u])), (0, size - int(odd[u]))):
            if inside not in (size, half):
                continue
            points = np.flatnonzero(planes[u] == (side if inside == size else 1 - side))
            pivot = u.bit_length() - 1
            rest = np.zeros(half, np.uint8)
            rest[(points & ((1 << pivot) - 1)) | (points >> (pivot + 1) << pivot)] = values[points]
            return segment_image(rest.tobytes(), bits - 1)
    return False


def degree(indicator: Array) -> int:
    """Algebraic degree over F_2, -1 for the zero function."""
    form = indicator.astype(np.int64).copy()
    for bit in range(len(form).bit_length() - 1):
        upper = (np.arange(len(form)) >> bit & 1).astype(bool)
        form[upper] ^= form[~upper]
    return max((x.bit_count() for x in np.flatnonzero(form).tolist()), default=-1)


@functools.cache
def sign_table(level: int) -> Array:
    size = 1 << level
    return np.array([[cd_core.cd_sign(size, p, q) for q in range(size)] for p in range(size)])


def pairs_of(unit: tuple[int, int]) -> tuple[list[tuple[int, int]], int]:
    """Dimension and degree of every pair of basis units (i, j > i) at one level, and how many sets are no image."""
    level, i = unit
    size = 1 << level
    table, k = sign_table(level), np.arange(size)
    found, other = [], 0
    for j in range(i + 1, size):
        m = i ^ j
        signs = table[j, k] * table[i, k ^ m]
        low = k[(k >> (m.bit_length() - 1) & 1) == 0]
        aligned = signs[low] == signs[low ^ m]
        found.append((int(aligned.sum()), degree(aligned)))
        other += not segment_image(aligned.astype(np.uint8).tobytes(), level - 1)
    return found, other


def pairs() -> list[dict[str, Any]]:
    units = [(level, i) for level in LEVELS for i in range(1, 1 << level)]
    done = list(zip(units, parallel.ordered_map(pairs_of, units), strict=True))
    rows = []
    for level in LEVELS:
        mine = [result for (n, _), result in done if n == level]
        count = collections.Counter(pair for found, _ in mine for pair in found)
        rows.append(
            {
                "algebra": f"A_{level}",
                "pairs": sum(count.values()),
                "not_an_affine_image_of_the_segment": sum(other for _, other in mine),
                "degree_plus_two_adic_valuation_is_not_bits": sum(
                    c for (n, d), c in count.items() if n and d + (n & -n).bit_length() - 1 != level - 1
                ),
                "count_by_dimension_and_degree": [[n, d, c] for (n, d), c in sorted(count.items())],
            }
        )
    return rows


def self_test() -> None:
    """Calibrate segment_image: affine images of segments pass, and sets of known other type fail.

    On 3 bits every affine bijection is tried. On 4 to 6 bits a fixed walk of shears and shifts generates the images.
    """

    def refuse(image: Array, bits: int, size: int) -> None:
        if not segment_image(image.astype(np.uint8).tobytes(), bits):
            raise AssertionError(f"an affine image of the segment of size {size} on {bits} bits was refused")

    points = np.arange(8)
    for columns in itertools.product(range(1, 8), repeat=3):
        linear = np.bitwise_xor.reduce([np.where(points >> i & 1, c, 0) for i, c in enumerate(columns)])
        if len(set(linear.tolist())) == 8:
            for shift, size in itertools.product(range(8), range(9)):
                image = np.zeros(8, np.uint8)
                image[linear[:size] ^ shift] = 1
                refuse(image, 3, size)
    for bits in (4, 5, 6):
        place = np.arange(1 << bits)
        for step in range(200):
            source, target = step % bits, (step * step + 1) % bits
            if source != target:
                place = place ^ ((place >> source & 1) << target)
            place = place ^ (step % (1 << bits))
            size = 7 * step % ((1 << bits) + 1)
            image = np.zeros(1 << bits, np.uint8)
            image[place[:size]] = 1
            refuse(image, bits, size)
    for bits, chosen in ((3, (0, 1, 2, 4)), (4, (0, 1, 2, 4)), (4, (0, 1, 2, 4, 8)), (4, (3, 7, 11, 12, 13, 14))):
        other = np.zeros(1 << bits, np.uint8)
        other[list(chosen)] = 1
        for values in (other, 1 - other):
            if segment_image(values.astype(np.uint8).tobytes(), bits):
                raise AssertionError(f"{chosen} or its complement on {bits} bits passed as a segment")
    print("segment_image: images of segments pass, four other sets and their complements fail")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    record = {
        "schema": "kernel-sign-decode-v1",
        "jobs": jobs(),
        "label_profiles": label_profiles(),
        "echo_frames_job": echo_frames_job(),
        "pairs": pairs(),
    }
    text = json.dumps(record, indent=1) + "\n"
    if args.check:
        same = args.check.read_text(encoding="utf-8") == text
        print(f"{args.check.name}: {'recomputed' if same else 'differs'}")
        return 0 if same else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
