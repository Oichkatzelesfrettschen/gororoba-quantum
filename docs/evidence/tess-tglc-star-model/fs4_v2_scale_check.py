"""FS-4 v2 against a constant rescale of v1: does the per-core injection response add to the absolute scale?

    "$PYTHON" docs/evidence/tess-tglc-star-model/fs4_v2_scale_check.py [--out PATH | --check PATH | --self-test]

v2 predicts a forced score as response(core) x 10^(-0.4 (V - 21.271)), where response is the mean of
peak_score / factor over a core's flux injections at factor 1 or more with a finite peak, at least two per
core, in units of 0.91 e/s (CCD 4 factors are in units of the 1.43 e/s WD81 flux). The constant rescale is
c x predicted_score, with c the CCD 4 population slope of forced_exact on 10^(-0.4 (V - 21.271)) divided by
the v1 coefficient 13.72.

The P-core rule of the FS-4 v2 prediction reads each CCD as "holds" (the core term adds little) when the rms
error of v2 exceeds 0.8 times the rms error of the constant rescale on the scored set and the Pearson r
between forced_exact / 10^(-0.4 (V - 21.271)) and the core response on the fit set is below 0.5, "against"
when both reverse, and "mixed" otherwise.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORCED = HERE / "in-grid-forced-scores" / "fixed-exclusion" / "forced-scores.tsv"
FLUX = {
    "4": HERE / "blind-s19-ccd-stage3" / "injections-flux.tsv",
    "3": HERE / "blind-s19-ccd3" / "V4" / "injections-grid7.tsv",
}
FACTOR = {"4": "factor_of_WD81_flux", "3": "factor_of_0.91_e_s"}
UNIT = {"4": 0.91 / 1.43, "3": 1.0}
ANCHOR = {"4": "(2010 WD81)", "3": "470443"}
V1_COEFFICIENT = 13.72
V_ZERO = 21.271
V1_RANGE = (0.25, 0.85)
RMS_FRACTION = 0.8
R_LIMIT = 0.5
DEEP = ("143991", "2018 RW137", "757460")


def magnitude_factor(v: float) -> float:
    return 10 ** (-0.4 * (v - V_ZERO))


def core_of(row: dict[str, str]) -> tuple[int, int]:
    return ((int(float(row["column"])) - 45) // 256, (int(float(row["row"])) - 1) // 256)


def responses(
    rows: list[dict[str, str]], factor: str, unit: float
) -> tuple[dict[tuple[int, int], float], dict[str, int]]:
    """Per-core response, with the count of copies at factor 1 or more whose peak is blank or not finite and of cores
    left with fewer than two finite copies; a blank peak is an unrecovered copy, which the response rule leaves out."""
    per_core: dict[tuple[int, int], list[float]] = {}
    blank = 0
    for row in rows:
        f = float(row[factor])
        if f < 1:
            continue
        per_core.setdefault(core_of(row), [])
        peak = row["peak_score"]
        if peak in ("", "-", "nan") or not math.isfinite(float(peak)):
            blank += 1
            continue
        per_core[core_of(row)].append(float(peak) / f)
    kept = {c: unit * sum(v) / len(v) for c, v in per_core.items() if len(v) >= 2}
    return kept, {"blank_peaks": blank, "cores_under_two_copies": len(per_core) - len(kept)}


def body_core(row: dict[str, str]) -> tuple[int, int]:
    a, b = row["core"].split(",")
    return (int(a), int(b))


def require(values: list[float], what: str) -> None:
    if not values:
        raise ValueError(f"{what} is empty")


def slope(x: list[float], y: list[float]) -> float:
    require(x, "a slope's sample")
    return sum(a * b for a, b in zip(x, y, strict=True)) / sum(a * a for a in x)


def rms(errors: list[float]) -> float:
    require(errors, "an rms sample")
    return math.sqrt(sum(e * e for e in errors) / len(errors))


def pearson(x: list[float], y: list[float]) -> float:
    if len(x) < 3:
        raise ValueError(f"a Pearson r over {len(x)} bodies")
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def median(values: list[float]) -> float:
    s = sorted(values)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def reading(scale_only: bool, weak: bool) -> str:
    if scale_only and weak:
        return "holds"
    if not scale_only and not weak:
        return "against"
    return "mixed"


def fit_set(forced: list[dict[str, str]], ccd: str) -> list[dict[str, str]]:
    return [r for r in forced if r["ccd"] == ccd and ANCHOR[ccd] not in r["name"] and float(r["predicted_score"]) <= 15]


def evaluate(forced: list[dict[str, str]], flux: dict[str, list[dict[str, str]]]) -> dict[str, object]:
    """Every body a filter drops for a missing core response, and every copy or core the response rule leaves out, is
    counted in the result; an empty sample raises ValueError."""
    fit4 = fit_set(forced, "4")
    population = slope([magnitude_factor(float(r["V"])) for r in fit4], [float(r["forced_exact"]) for r in fit4])
    c = population / V1_COEFFICIENT
    out: dict[str, object] = {
        "population_bodies_ccd4": len(fit4),
        "population_slope_ccd4": round(population, 6),
        "constant_rescale": round(c, 6),
    }
    readings: list[str] = []
    # Serial by the 100 ms exemption: reading the retained tables and evaluating both CCDs measured 1.2 ms
    # (slowest of 20 runs, x86_64 build host, 2026-12-23), and the retained tables are the only caller's size.
    for ccd in ("4", "3"):
        resp, skipped = responses(flux[ccd], FACTOR[ccd], UNIT[ccd])
        candidates = [
            r
            for r in forced
            if r["ccd"] == ccd
            and "FS-1" not in r["verdict"]
            and 3.5 <= float(r["predicted_score"]) <= 15
            and float(r["horizons_offset_px"]) <= 10
        ]
        scored = [r for r in candidates if body_core(r) in resp]
        p = [resp[body_core(r)] * magnitude_factor(float(r["V"])) for r in scored]
        y = [float(r["forced_exact"]) for r in scored]
        v1 = [float(r["predicted_score"]) for r in scored]
        rms_v2 = rms([a - b for a, b in zip(y, p, strict=True)])
        rms_c = rms([a - c * b for a, b in zip(y, v1, strict=True)])
        fit_all = fit_set(forced, ccd)
        fit = [r for r in fit_all if body_core(r) in resp]
        r_core = pearson(
            [float(r["forced_exact"]) / magnitude_factor(float(r["V"])) for r in fit], [resp[body_core(r)] for r in fit]
        )
        verdict = reading(rms_v2 > RMS_FRACTION * rms_c, r_core < R_LIMIT)
        readings.append(verdict)
        out["ccd" + ccd] = {
            "scored": len(p),
            "scored_without_core_response": len(candidates) - len(scored),
            "v2_slope": round(slope(p, y), 6),
            "v2_slope_se": round(1 / math.sqrt(sum(a * a for a in p)), 6),
            "v2_median_ratio": round(median([a / b for a, b in zip(y, p, strict=True)]), 6),
            "rms_v2": round(rms_v2, 6),
            "rms_constant": round(rms_c, 6),
            "fit": len(fit),
            "fit_without_core_response": len(fit_all) - len(fit),
            "pearson_r_core": round(r_core, 6),
            "p_core": verdict,
            **skipped,
        }
    deep = [r for r in forced if r["ccd"] == "4" and any(d in r["name"] for d in DEEP)]
    ratios = sorted(float(r["exact_over_predicted"]) for r in deep)
    out["v1_deep_ratios_ccd4"] = ratios
    out["v1_deep_inside_registered_range"] = len(ratios) == len(DEEP) and all(
        V1_RANGE[0] <= x <= V1_RANGE[1] for x in ratios
    )
    out["p_core"] = readings[0] if len(set(readings)) == 1 else "mixed"
    return out


def read(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def synthetic(core_matters: bool) -> tuple[list[dict[str, str]], dict[str, list[dict[str, str]]]]:
    flux: dict[str, list[dict[str, str]]] = {"4": [], "3": []}
    forced: list[dict[str, str]] = []
    for ccd in ("4", "3"):
        for k in range(6):
            response = 4.0 + 2.0 * k
            for f in (1.0, 2.0):
                flux[ccd].append(
                    {
                        "column": str(45 + 256 * k),
                        "row": "1",
                        FACTOR[ccd]: str(f),
                        "peak_score": str(response * f / UNIT[ccd]),
                    }
                )
            v = 22.0 + 0.1 * k
            exact = (response if core_matters else 9.0 - (k % 3)) * magnitude_factor(v)
            forced.append(
                {
                    "ccd": ccd,
                    "name": f"body {k}",
                    "verdict": "",
                    "predicted_score": f"{V1_COEFFICIENT * magnitude_factor(v):.1f}",
                    "horizons_offset_px": "1",
                    "core": f"{k},0",
                    "V": str(v),
                    "forced_exact": str(exact),
                    "exact_over_predicted": "0.5",
                }
            )
    return forced, flux


def self_test() -> int:
    flat = evaluate(*synthetic(core_matters=False))
    driven = evaluate(*synthetic(core_matters=True))
    if flat["p_core"] != "holds":
        print("self-test: a core-free sample must read as adding little", file=sys.stderr)
        return 1
    if driven["p_core"] != "against":
        print("self-test: a sample whose score follows the core response must fail P-core", file=sys.stderr)
        return 1
    print("self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    result = evaluate(read(FORCED), {ccd: read(path) for ccd, path in FLUX.items()})
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.check:
        if args.check.read_text() != text:
            print(f"{args.check}: differs from the recomputed result", file=sys.stderr)
            return 1
        print(f"{args.check}: matches")
        return 0
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
