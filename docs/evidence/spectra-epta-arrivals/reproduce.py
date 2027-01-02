"""The published timing of the EPTA pulsars against gororoba_quantum/spectra/epta.py, scored by PREDICTIONS.md.

reproduce.py RELEASE --out FILE      RELEASE is the unpacked folder that holds DR2full and noisefiles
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


def pulsar(item: tuple[str, str]) -> dict[str, Any]:
    release, name = Path(item[0]), item[1]
    warnings.simplefilter("ignore")
    import pint.logging
    from scipy.linalg import cho_solve

    pint.logging.setup("ERROR")
    model, toas = epta.load(release / "DR2full" / name)
    plain = timing.from_pint(model, toas)
    groups = np.array([row["group"] for row in toas.table["flags"]])
    radio = np.asarray(toas.table["freq"], dtype=float)
    data = epta.with_noise(plain, groups, radio, release / "noisefiles" / "DR2full" / f"{name}_noise.json")
    marginal = timing.Marginal(data)
    _, held = marginal.residue(data.residual)
    left = data.residual - marginal.columns @ cho_solve(marginal.factor, held) * data.sigma
    chi = float(marginal.inner(data.residual[:, None], data.residual[:, None])[0, 0])
    shift, _ = marginal.parameters()
    moved = {}
    for key, value in zip(data.names, shift, strict=True):
        error = getattr(model, key).uncertainty_value if key != "Offset" else None
        if error:
            moved[key] = float(value / error)
    return {
        "pulsar": name,
        "published": {"arrivals": int(model.NTOA.value), "scatter_us": float(model.TRES.value)},
        "arrivals": len(toas),
        "span_years": float(np.ptp(data.days)) / timing.YEAR,
        "scatter_us": {
            "published parameters": 1e6 * scatter(plain.residual, plain.sigma),
            "noise fitted": 1e6 * scatter(left, plain.sigma),
            "noise fitted, scaled errors": 1e6 * scatter(left, data.sigma),
        },
        "chi_square": chi,
        "degrees": len(toas) - data.design.shape[1],
        "shift_in_published_errors": moved,
    }


def score(rows: list[dict[str, Any]]) -> list[str]:
    counts = [abs(r["arrivals"] / r["published"]["arrivals"] - 1) for r in rows]
    ratio = {r["pulsar"]: r["scatter_us"]["noise fitted"] / r["published"]["scatter_us"] for r in rows}
    near = [n for n, x in ratio.items() if abs(x - 1) <= 0.1]
    chi = [r["chi_square"] / r["degrees"] for r in rows]
    good = sum(0.8 <= x <= 1.2 for x in chi)
    moved = float(np.median([abs(v) for r in rows for v in r["shift_in_published_errors"].values()]))
    lines = [
        f"{r['pulsar']:11}{r['arrivals']:6}{r['published']['arrivals']:6}{r['span_years']:6.1f}"
        f"{r['published']['scatter_us']:8.3f}" + "".join(f"{v:8.3f}" for v in r["scatter_us"].values()) + f"{x:7.2f}"
        for r, x in zip(rows, chi, strict=True)
    ]
    for name, holds, seen in (
        ("E1", len(rows) == 25 and max(counts) <= 0.01, f"{len(rows)} pulsars, {100 * max(counts):.2f} percent"),
        ("E2", len(near) >= 22 and "J1022+1001" in near, f"{len(near)}, J1022+1001 {ratio['J1022+1001']:.3f}"),
        ("E3", good >= 22, str(good)),
        ("E4", moved <= 1, f"{moved:.2f}"),
    ):
        lines.append(f"{name} {'holds' if holds else 'FAILS'} {seen}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path, nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--score", type=Path)
    a = parser.parse_args()
    if a.score:
        print("\n".join(score(json.loads(a.score.read_text())["pulsars"])))
        return
    names = sorted(p.name for p in (a.release / "DR2full").iterdir() if p.is_dir())
    rows = []
    for row in parallel.ordered_map(pulsar, [(str(a.release), n) for n in names], min_items=2):
        rows.append(row)
        print(row["pulsar"], flush=True)
    a.out.write_text(json.dumps({"release": "Zenodo 8300645, DR2full", "pulsars": rows}, indent=1) + "\n")


if __name__ == "__main__":
    main()
