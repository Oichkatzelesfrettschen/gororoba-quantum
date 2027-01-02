"""The published timing of the EPTA pulsars against gororoba_quantum/spectra/epta.py, scored by PREDICTIONS.md.

reproduce.py RELEASE --out FILE [--version DR2new]      RELEASE is the unpacked folder that holds both
reproduce.py --score FILE
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402
from spectra import epta, timing  # noqa: E402


def scatter(x: np.ndarray, sigma: np.ndarray) -> float:
    weight = sigma**-2
    return float(np.sqrt(np.average((x - np.average(x, weights=weight)) ** 2, weights=weight)))


def fit(data: timing.Arrivals, model: Any, weight: np.ndarray) -> dict[str, Any]:
    """What stays after the timing parameters and the noise of DATA are fitted, and how far the parameters move."""
    from scipy.linalg import cho_solve

    marginal = timing.Marginal(data)
    _, held = marginal.residue(data.residual)
    left = data.residual - marginal.columns @ cho_solve(marginal.factor, held) * data.sigma
    shift, _ = marginal.parameters()
    moved = {}
    for key, value in zip(data.names, shift, strict=True):
        error = getattr(model, key).uncertainty_value if key != "Offset" else None
        if error:
            moved[key] = float(value / error)
    return {
        "scatter_us": 1e6 * scatter(left, weight),
        "chi_square": float(marginal.inner(data.residual[:, None], data.residual[:, None])[0, 0]),
        "shift_in_published_errors": moved,
    }


def pulsar(item: tuple[str, str, str]) -> dict[str, Any]:
    release, name, version = Path(item[0]), item[1], item[2]
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    model, toas = epta.load(release / version / name)
    plain = epta.timed(model, toas)
    data = epta.from_release(model, toas, release / "noisefiles" / version / f"{name}_noise.json")
    return {
        "pulsar": name,
        "published": {"arrivals": int(model.NTOA.value), "scatter_us": float(model.TRES.value)},
        "arrivals": len(toas),
        "span_years": float(np.ptp(data.days)) / timing.YEAR,
        "degrees": len(toas) - data.design.shape[1],
        "published_parameters_scatter_us": 1e6 * scatter(plain.residual, plain.sigma),
        "timing_alone": fit(plain, model, plain.sigma),
        "with_noise": fit(data, model, plain.sigma),
    }


def score(rows: list[dict[str, Any]]) -> list[str]:
    lines = [f"{'pulsar':11}arrivals published years  scatter: published, fit alone, with noise  chi-square a degree"]
    for r in rows:
        alone, full = r["timing_alone"], r["with_noise"]
        lines.append(
            f"{r['pulsar']:11}{r['arrivals']:8}{r['published']['arrivals']:10}{r['span_years']:6.1f}"
            f"{r['published']['scatter_us']:20.3f}{alone['scatter_us']:11.3f}{full['scatter_us']:12.3f}"
            f"{full['chi_square'] / r['degrees']:21.2f}"
        )
    counts = max(abs(r["arrivals"] / r["published"]["arrivals"] - 1) for r in rows)
    good = sum(0.8 <= r["with_noise"]["chi_square"] / r["degrees"] <= 1.2 for r in rows)
    lines.append(f"{len(rows)} pulsars, arrivals within {100 * counts:.2f} percent, chi-square near 1 in {good}")
    for kind in ("timing_alone", "with_noise"):
        ratio = {r["pulsar"]: r[kind]["scatter_us"] / r["published"]["scatter_us"] for r in rows}
        near = sum(abs(x - 1) <= 0.1 for x in ratio.values())
        moved = np.median([abs(v) for r in rows for v in r[kind]["shift_in_published_errors"].values()])
        lines.append(
            f"{kind:13} scatter within 10 percent in {near}, J1022+1001 {ratio['J1022+1001']:.3f}, "
            f"parameters move {moved:.2f} errors in the median"
        )
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path, nargs="?")
    parser.add_argument("--version", choices=("DR2full", "DR2new"), default="DR2full")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--score", type=Path)
    a = parser.parse_args()
    if a.score:
        print("\n".join(score(json.loads(a.score.read_text())["pulsars"])))
        return
    if a.release is None or a.out is None:
        parser.error("RELEASE and --out, or --score")
    names = sorted(p.name for p in (a.release / a.version).iterdir() if p.is_dir())
    rows = []
    for row in parallel.ordered_map(pulsar, [(str(a.release), n, a.version) for n in names], min_items=2):
        rows.append(row)
        print(row["pulsar"], flush=True)
    a.out.write_text(json.dumps({"release": f"Zenodo 8300645, {a.version}", "pulsars": rows}, indent=1) + "\n")


if __name__ == "__main__":
    main()
