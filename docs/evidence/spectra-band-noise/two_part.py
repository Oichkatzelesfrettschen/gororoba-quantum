"""One power law of red noise against a law with a flat part beside it, on the same draws, by PREDICTIONS-two-part.md.

two_part.py EPTA --version V --out FILE [--fine] [--card] [--lock FILE]
two_part.py EPTA --version V --nanograv NANOGRAV --out FILE     the two open peaks of NANOGrav under both models
two_part.py --score FILE...
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_scan as bs  # noqa: E402
import controls  # noqa: E402
import joint_scan as js  # noqa: E402

import parallel  # noqa: E402
from spectra import band_noise, epta, timing  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json, index 20.
TWO_PART_SEED = 22565
# The same draw, index 22: the fine grid.
FINE_SEED = 22385
DRAWS, TRIALS = 400, 200
MODELS = ("one", "two")
SHAPES = ("flat", "bent", "cut", "turn", "hump")
HUMP = (100.0, 300.0)  # days
Array = np.ndarray
Laws = js.Laws


def families(band: band_noise.BandNoise) -> dict[str, Laws]:
    one = band.laws()
    return {"one": one, "two": [*one, *band.laws_with_a_flat_part()]}


def fine_families(band: band_noise.BandNoise) -> dict[str, Laws]:
    """The fine grid of two parts: slopes by a quarter, 27 places and amplitudes by 0.075."""
    slopes = tuple(float(s) for s in np.arange(1.0, 7.01, 0.25))
    one = band.laws()
    return {"one": one, "two": [*one, *band.laws_with_a_flat_part(slopes, 27, 0.075)]}


def finer(band: band_noise.BandNoise) -> dict[str, Laws]:
    """Each grid with half the steps, which holds its laws too."""
    one = band.laws(slopes=57, step=0.0375)
    steeps = tuple(float(s) for s in np.arange(1.0, 7.01, 0.5))
    return {"one": one, "two": [*one, *band.laws_with_a_flat_part(steeps, 13, 0.075)]}


def shaped(band: band_noise.BandNoise, rng: np.random.Generator, shape: str) -> Array:
    """The shapes of controls.py, a bend to a slope that is not flat, and a hump between two periods."""
    if shape in ("flat", "bent", "cut"):
        return controls.shaped(band, rng, shape)
    f = band.frequencies
    if shape == "turn":
        size = np.hypot(*(band_noise.deviations(f, band.span, -13.5, s) for s in (5.0, 1.5)))
    else:
        inside = (f >= 1 / HUMP[1]) & (f <= 1 / HUMP[0])
        size = band_noise.deviations(f, band.span, -13.0, 0.0) * np.repeat(inside, 2)
    waves = np.hstack([timing.quadratures(band.marginal.data.days, x) for x in f])
    return np.asarray(
        band.marginal.noise(rng, DRAWS) + waves @ (size[:, None] * rng.standard_normal((len(size), DRAWS)))
    )


def pulsar(item: tuple[int, str, str, str, bool, bool]) -> dict[str, Any]:
    index, release, version, name, card, fine_grid = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    data = epta.arrivals(Path(release), name, version, leave_out=("red",))
    band, xp = band_noise.BandNoise(data, single=True), js.arrays(card)
    laws = fine_families(band) if fine_grid else families(band)
    residual = data.residual[:, None]
    out: dict[str, Any] = {"pulsar": name, "trials": TRIALS, "draws": DRAWS}
    for model in MODELS:
        # Both models read the same draws: each starts the generator anew and takes as many numbers.
        seed = FINE_SEED if fine_grid else TWO_PART_SEED
        rng = np.random.default_rng([seed, ("DR2new", "DR2full").index(version), index])
        law = laws[model][int(band.joint(band.read(residual), laws[model], xp)[1][0])]
        # The signals are those of the one law, so that a strength means the same for both models.
        scale = laws["one"][int(band.joint(band.read(residual), laws["one"], xp)[1][0])]
        drop, least = js.drop_and_least(band, laws[model], law, rng, xp)
        null = js.judge(band, laws[model], band.noise(rng, scale, DRAWS), drop, least, xp)
        rows = []
        vectors = []
        for strength in bs.STRENGTHS:
            for kind in ("random", "long"):
                if kind == "random":
                    f = rng.uniform(band.grid[0], band.grid[-1], TRIALS)
                else:
                    f = 1 / np.exp(rng.uniform(np.log(bs.LONG), np.log(1 / band.grid[0]), TRIALS))
                waves = bs.planted(band, scale, f, rng.uniform(0, 2 * np.pi, TRIALS), strength)
                vectors.append(residual + waves)
                got = js.judge(band, laws[model], residual + waves, drop, least, xp)
                near = np.abs(got["peak"] - f) <= 1 / band.span
                rows.append(
                    {
                        "strength": strength,
                        "kind": kind,
                        "named": int(got["named"].sum()),
                        "right": int((got["named"] & near).sum()),
                    }
                )
        others, own_leasts = [], []
        for shape in SHAPES:
            noise = shaped(band, rng, shape)
            got_all, best = band.joint(band.read(noise), laws[model], xp)
            # On the fine grid hardly two draws share a best law, so the law that fits all of them best sets the bar.
            common = band.together(band.read(noise), laws[model], xp) if fine_grid else int(np.bincount(best).argmax())
            usual = laws[model][common]
            own_drop, own_least = js.drop_and_least(band, laws[model], usual, rng, xp)
            own_leasts.append(own_least)
            named = timing.named(got_all, own_drop, least=own_least)
            others.append(
                {
                    "shape": shape,
                    "best_law": list(usual),
                    "least": own_least,
                    "over_own": int((np.nanmax(got_all, axis=0) > own_least).sum()),
                    "named_own": int(np.sum(named)),
                }
            )
        # Which of the weak random signals and of 200 draws of bent noise pass the same bar on a grid of half the steps.
        changed = {}
        if not fine_grid:
            weak, grids = vectors[bs.STRENGTHS.index(25.0) * 2], (laws[model], finer(band)[model])
            bent_least = own_leasts[SHAPES.index("bent")]
            for what, columns, bar in (("weak", weak, least), ("bent", noise_again(band, rng), bent_least)):
                a, b = (js.judge(band, grid, columns, drop, bar, xp)["top"] > bar for grid in grids)
                changed[what] = [int((a & ~b).sum()), int((b & ~a).sum()), len(a)]
        out[model] = {
            "law": list(law),
            "drop": drop,
            "least": least,
            "published": float(js.judge(band, laws[model], residual, drop, least, xp)["top"][0]),
            "null_named": int(null["named"].sum()),
            "rows": rows,
            "other_noise": others,
            "finer_grid": changed,
        }
    return out


def noise_again(band: band_noise.BandNoise, rng: np.random.Generator) -> Array:
    return controls.shaped(band, rng, "bent")[:, :TRIALS]


def peak(item: tuple[int, str, str, bool]) -> dict[str, Any]:
    """The open peaks: the statistic and its rank among draws of the fitted law, for each model."""
    index, release, name, card = item
    band, xp = bs.nanograv_band(Path(release), name), js.arrays(card)
    out: dict[str, Any] = {"pulsar": name}
    for model, laws in fine_families(band).items():
        got, _ = js.published(band, laws, np.random.default_rng([FINE_SEED, 2, index]), xp)
        out[model] = got
    return out


def score(records: dict[str, list[dict[str, Any]]], fine: bool) -> list[str]:
    lines, right, over, null = [], {}, {}, {}
    for version, rows in records.items():
        draws = sum(p["draws"] for p in rows)
        null[version] = {m: 100 * sum(p[m]["null_named"] for p in rows) / draws for m in MODELS}
        lines.append(f"{version}: percent of noise draws named { {m: round(v, 2) for m, v in null[version].items()} }")
        for strength in bs.STRENGTHS:
            for kind in ("random", "long"):
                cells = []
                for model in MODELS:
                    one = [{"trials": p["trials"], "rows": p[model]["rows"]} for p in rows]
                    value, error = bs.rate(one, strength, kind, "right", "trials")
                    wrong, _ = bs.rate(one, strength, kind, "wrong", "named")
                    right[version, strength, kind, model] = value
                    cells.append(f"{model} {value:5.1f} +- {error:.1f} (wrong among names {wrong:.1f})")
                lines.append(f"  {strength:3.0f} {kind:6s} " + ", ".join(cells))
        for shape in SHAPES:
            cells = []
            for model in MODELS:
                each = [
                    (100 * o["over_own"] / p["draws"], p["pulsar"])
                    for p in rows
                    for o in p[model]["other_noise"]
                    if o["shape"] == shape
                ]
                over[version, shape, model] = float(np.mean([x for x, _ in each]))
                top = max(each)
                cells.append(f"{model} {over[version, shape, model]:.2f} (most {top[0]:.1f}, {top[1]})")
            lines.append(f"  {shape}: percent over its own bar: " + ", ".join(cells))
        for model in MODELS:
            if not rows[0][model]["finer_grid"]:
                continue
            sums = {k: np.sum([p[model]["finer_grid"][k] for p in rows], axis=0).tolist() for k in ("weak", "bent")}
            lines.append(f"  {model}: over the bar lost and won on a finer grid, of all: {sums}")
        passed = {m: [p["pulsar"] for p in rows if p[m]["published"] > p[m]["least"]] for m in MODELS}
        lines.append(f"  published residuals over the bar: {passed}")
    if set(records) == {"DR2new", "DR2full"}:
        pairs = list(records)
        loss = {k: max(right[v, 60.0, k, "one"] - right[v, 60.0, k, "two"] for v in pairs) for k in ("random", "long")}
        bent, flat, outside = (
            max(over[v, s, "two"] for v in pairs for s in names) for names in (("bent",), ("flat",), ("cut", "turn"))
        )
        hump = max(over[v, "hump", "two"] for v in pairs)
        turn, cut = (max(over[v, s, "two"] for v in pairs) for s in ("turn", "cut"))
        worst = max(
            100 * o["over_own"] / p["draws"]
            for rows in records.values()
            for p in rows
            for o in p["two"]["other_noise"]
            if o["shape"] == "bent"
        )
        drawn = max(v["two"] for v in null.values())
        if fine:
            verdicts = (
                ("F1", bent <= 2, bent),
                ("F2", worst <= 5, worst),
                ("F3", flat <= 2, flat),
                ("F4", turn <= 2, turn),
                ("F5", cut > 2 and hump > 3, min(cut, hump)),
                ("F6", loss["random"] <= 2, loss["random"]),
                ("F7", loss["long"] <= 15, loss["long"]),
                ("F8", drawn <= 2, drawn),
            )
            return [*lines, *(f"{name} {'holds' if holds else 'FAILS'} {seen:.2f}" for name, holds, seen in verdicts)]
        for name, holds, seen in (
            ("T1", bent <= 2, bent),
            ("T2", flat <= 2, flat),
            ("T3", outside <= 3, outside),
            ("T4", hump > 3, hump),
            ("T5", loss["random"] <= 2, loss["random"]),
            ("T6", loss["long"] <= 15, loss["long"]),
            ("T7", drawn <= 2, drawn),
        ):
            lines.append(f"{name} {'holds' if holds else 'FAILS'} {seen:.2f}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("epta", type=Path, nargs="?")
    parser.add_argument("--version", choices=("DR2full", "DR2new"))
    parser.add_argument("--nanograv", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--fine", action="store_true", help="the fine grid of two parts, with its own seed")
    parser.add_argument("--card", action="store_true", help="the matrix products on the one card, pulsar by pulsar")
    parser.add_argument("--lock", type=Path, help="lock file of a shared card, held for one pulsar at a time")
    parser.add_argument("--pilot", action="store_true", help="the one pulsar outside the test, printed alone")
    parser.add_argument("--score", type=Path, nargs="+")
    a = parser.parse_args()
    if a.score:
        read = [json.loads(path.read_text()) for path in a.score]
        if len({r.get("grid") for r in read}) != 1:
            parser.error("the records hold different grids")
        print("\n".join(score({r["version"]: r["pulsars"] for r in read}, read[0].get("grid") == "fine")))
        return
    if a.epta is None or a.version is None or (a.out is None and not a.pilot):
        parser.error("EPTA, --version and --out, or --score")
    if a.pilot:
        print(json.dumps(js.locked(a.lock, pulsar, (999, str(a.epta), a.version, bs.READ, a.card, a.fine))))
        return
    if a.nanograv:
        peaks = [js.locked(a.lock, peak, (i, str(a.nanograv), n, a.card)) for i, n in enumerate(bs.OPEN)]
        a.out.write_text("[\n" + ",\n".join(json.dumps(p, allow_nan=False) for p in peaks) + "\n]\n")
        return
    names = sorted(p.name for p in (a.epta / a.version).iterdir() if p.is_dir() and p.name != bs.READ)
    items = [(i, str(a.epta), a.version, name, a.card, a.fine) for i, name in enumerate(names)]
    rows = []
    for got in (
        (js.locked(a.lock, pulsar, item) for item in items)
        if a.card
        else parallel.ordered_map(pulsar, items, min_items=2)
    ):
        rows.append(got)
        print(got["pulsar"], flush=True)
    body = ",\n".join(json.dumps(r, allow_nan=False) for r in rows)
    grid = '"grid": "fine", ' if a.fine else ""
    a.out.write_text(f'{{"version": "{a.version}", {grid}"pulsars": [\n{body}\n]}}\n')


if __name__ == "__main__":
    main()
