"""One-number model of the Belenos mesh error, fitted on one family of retained runs and tested on another.

Exploratory: written on 2026-12-22, after both families were read. Every coupler angle, or every heater phase, of a
served mesh carries an independent error of one standard deviation. The derivative of a block share with respect to
each angle, at the served mesh, gives the spread of that share over meshes without a random number; the exact noise
channel of qd_belenos_mesh gives its mean.

  fit: the spread over compilation seeds within one circuit (a prepared state under one preparation template) of the 16
    superposition meshes of the first BDSC diagnostic job: eight circuits, two seeds each, 8 degrees of freedom.
  test: the per-seed spread 0.0515 of the half blocks of the mode-swap case (claim
    qd-belenos-mode-swap-per-seed-mesh-variance, 68 degrees of freedom), and the mean distance of its extreme blocks
    from their ideal share, computed here from the retained counts.
  routing: what an error of the size of the half blocks does to mesh 29dc6ef8 from mode 20: the mean leak out of its two
    bright modes and the spread of the share between them, beside wrong openings at a distance above 0.6.

Usage: python3 docs/evidence/quandela/noise-model/noise_model.py (--out PATH | --check)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import belenos_mode_swap_interleaved as swap  # noqa: E402
import qd_belenos_mesh as mesh  # noqa: E402

from parallel import ordered_map  # noqa: E402

RECORD = Path(__file__).with_name("result.json")
FIT_RUN = "2026-10-22T160023Z-qpu_belenos-bdsc_diagnostic-b1-j1"
RUNS = ROOT / "results/quandela/runs"
ROUTING_RUN = ROOT / "results/quandela/cases/belenos_job16_replay/job-00/results.json"
STEP = 1e-4
SWAP_SPREAD, SWAP_FREEDOM = 0.0515, 68
ROUTING_SOURCE = 20
KINDS = ("coupler", "heater")
Window = tuple[tuple[int, ...], tuple[int, ...]]
Job = tuple[str, tuple[int, ...], tuple[Window, ...]]


def sources(entry_fields: dict[str, Any]) -> tuple[int, ...]:
    found = re.search(r"\|([\d,]+)>", entry_fields["computed_input"])
    if found is None:
        raise SystemExit("noise_model: computed_input holds no occupation")
    return tuple(i for i, n in enumerate(found.group(1).split(",")) if n == "1")


def slopes(text: str, inputs: Iterable[int]) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Detection probabilities summed over the photons, and their derivative for each coupler and each heater."""
    elements = mesh.decode(text)
    phases = [v for kind, _, v in elements if kind == "ps"]
    counts = {"coupler": len(elements) - len(phases), "heater": len(phases)}
    names = {"coupler": "dtheta", "heater": "dphi"}
    total = np.zeros(mesh.MODES)
    out = {kind: np.zeros((counts[kind], mesh.MODES)) for kind in KINDS}
    for source in inputs:
        total += mesh.propagate(elements, phases, source)[0]
        for kind in KINDS:
            step = STEP * np.eye(counts[kind])
            up = mesh.propagate(elements, phases, source, **{names[kind]: step})
            down = mesh.propagate(elements, phases, source, **{names[kind]: -step})
            out[kind] += (up - down) / (2 * STEP)
    return total, out


def share_gains(job: Job) -> list[dict[str, float]]:
    """Per window: the ideal share and its standard deviation for an error of 1 rad on every coupler or heater."""
    text, inputs, windows = job
    total, gradient = slopes(text, inputs)
    rows = []
    for hit, window in windows:
        a, b = total[list(hit)].sum(), total[list(window)].sum()
        row = {"share": float(a / b)}
        for kind in KINDS:
            g = gradient[kind]
            row[kind] = float(np.linalg.norm((g[:, list(hit)].sum(1) * b - a * g[:, list(window)].sum(1)) / b**2))
        rows.append(row)
    return rows


def mean_distance(item: tuple[Job, str, float]) -> list[float]:
    """Per window: the distance of the mean share from the ideal share under the exact noise channel."""
    (text, inputs, windows), kind, sigma = item
    elements = mesh.decode(text)
    phases = [v for k, _, v in elements if k == "ps"]
    noise = {"sigma_theta" if kind == "coupler" else "sigma": sigma}
    clean: Any = sum(mesh.channel(elements, phases, s) for s in inputs)
    noisy: Any = sum(mesh.channel(elements, phases, s, **noise) for s in inputs)
    return [
        float(abs(noisy[list(h)].sum() / noisy[list(w)].sum() - clean[list(h)].sum() / clean[list(w)].sum()))
        for h, w in windows
    ]


def diagnostic() -> tuple[list[Job], float, int]:
    """The superposition meshes of the fit run, the spread of their share within a circuit, and its freedom."""
    run = RUNS / FIT_RUN
    settings = json.loads((run / "cases.json").read_text(encoding="utf-8"))["settings"]
    entries = json.loads((run / "results.json").read_text(encoding="utf-8"))["iterations"]
    jobs: list[Job] = []
    groups: dict[str, list[float]] = defaultdict(list)
    for setting, entry in zip(settings, entries, strict=True):
        if "counts" not in entry or setting["ideal_selected_E0"] != 0.5:
            continue
        fields = entry["result_fields"]
        jobs.append((fields["computed_circuit"], sources(fields), (((0,), (0, 12)),)))
        hits = [0, 0]
        for outcome, count in entry["counts"].items():
            clicks = [int(v) for v in outcome.split(",")]
            for k, mode in enumerate((0, 12)):
                hits[k] += count if sum(clicks) == 1 and clicks[mode] == 1 else 0
        circuit = json.dumps(setting["circuit_params"], sort_keys=True)
        groups[circuit].append(hits[0] / sum(hits))
    freedom = sum(len(v) - 1 for v in groups.values())
    square = math.fsum((x - math.fsum(v) / len(v)) ** 2 for v in groups.values() for x in v)
    return jobs, math.sqrt(square / freedom), freedom


def swap_jobs(loaded: list[dict[str, Any]]) -> tuple[list[Job], list[Job]]:
    """The distinct served meshes of the mode-swap runs, with their half blocks and with their extreme blocks."""
    found: dict[str, tuple[Job, Job]] = {}
    for item in loaded:
        bound, _ = swap.bind_iterations(item["manifest"]["settings"], item["results"])
        for index, entry in bound.items():
            fields = entry["result_fields"]
            windows: dict[bool, list[Window]] = {True: [], False: []}
            for block in item["manifest"]["settings"][index]["blocks"]:
                low, roles = block["offset"], block["roles"]
                hit = tuple(low + k for k, role in enumerate(roles) if role != "dilation")
                windows[block["p_algebra"] == "1/2"].append((hit, tuple(range(low, low + len(roles)))))
            text, inputs = fields["computed_circuit"], sources(fields)
            found[text] = ((text, inputs, tuple(windows[True])), (text, inputs, tuple(windows[False])))
    pairs = [found[k] for k in sorted(found)]
    return [h for h, _ in pairs if h[2]], [e for _, e in pairs if e[2]]


def rms(values: Sequence[float]) -> float:
    return math.sqrt(math.fsum(v * v for v in values) / len(values))


def routing_error(sigma: float) -> dict[str, str]:
    """Mesh 29dc6ef8 from mode 20: the mean light outside its two bright modes, exact, and the first-order spread of the
    share between them. Their first derivatives vanish on the dark modes, so the leak needs the exact channel."""
    entry = next(
        e
        for e in json.loads(ROUTING_RUN.read_text(encoding="utf-8"))["iterations"]
        if e["iteration"]["compilation_seed"] == 20
    )
    text = entry["result_fields"]["computed_circuit"]
    elements = mesh.decode(text)
    phases = [v for kind, _, v in elements if kind == "ps"]
    total, gradient = slopes(text, (ROUTING_SOURCE,))
    bright = np.flatnonzero(total > 0.01)
    noisy = mesh.channel(elements, phases, ROUTING_SOURCE, sigma_theta=sigma)
    return {
        "sigma_rad": f"{sigma:.4f}",
        "bright_modes": ",".join(str(k) for k in bright),
        "mean_leak": f"{1 - noisy[bright].sum():.3f}",
        "spread_of_one_bright_mode": f"{sigma * np.linalg.norm(gradient['coupler'][:, bright[0]]):.3f}",
    }


def record() -> dict[str, Any]:
    fit_jobs, fit_spread, freedom = diagnostic()
    loaded = swap.load_runs(sorted(RUNS.glob("*-qpu_belenos-belenos_mode_swap_interleaved-job-*")))
    halves, extremes = swap_jobs(loaded)
    fit_rows = [r for rows in ordered_map(share_gains, fit_jobs) for r in rows]
    test_rows = [r for rows in ordered_map(share_gains, halves) for r in rows]
    cells = swap.collect_cells(loaded)
    pooled: dict[tuple[Any, ...], list[int]] = defaultdict(lambda: [0, 0])
    for (key, layout, *_), c in cells["cells"].items():
        if cells["info"][key]["p"] != 0.5:
            pooled[(key, layout, c["mesh"])][0] += c["hit"]
            pooled[(key, layout, c["mesh"])][1] += c["n"]
    measured = [abs(hit / n - cells["info"][key]["p"]) for (key, *_), (hit, n) in pooled.items()]
    out: dict[str, Any] = {
        "schema": "belenos-noise-model-v1",
        "fit": {
            "meshes": len(fit_rows),
            "degrees_of_freedom": freedom,
            "spread": f"{fit_spread:.4f}",
            "relative_error": f"{1 / math.sqrt(2 * freedom):.2f}",
        },
        "test": {
            "half_blocks": len(test_rows),
            "measured_spread": f"{SWAP_SPREAD:.4f}",
            "measured_relative_error": f"{1 / math.sqrt(2 * SWAP_FREEDOM):.2f}",
            "extreme_blocks": len(measured),
            "measured_mean_distance": f"{math.fsum(measured) / len(measured):.4f}",
        },
        "models": {},
    }
    for kind in KINDS:
        sigma = fit_spread / rms([r[kind] for r in fit_rows])
        matched = SWAP_SPREAD / rms([r[kind] for r in test_rows])
        distance = {
            s: math.fsum(v) / len(v)
            for s in (sigma, matched)
            for v in [[x for row in ordered_map(mean_distance, [(j, kind, s) for j in extremes]) for x in row]]
        }
        out["models"][kind] = {
            "sigma_from_the_fit": f"{sigma:.4f}",
            "predicted_half_block_spread": f"{sigma * rms([r[kind] for r in test_rows]):.4f}",
            "predicted_extreme_distance": f"{distance[sigma]:.4f}",
            "sigma_from_the_half_blocks": f"{matched:.4f}",
            "extreme_distance_at_that_sigma": f"{distance[matched]:.4f}",
        }
    out["routing_of_mesh_29dc6ef8"] = routing_error(float(out["models"]["coupler"]["sigma_from_the_half_blocks"]))
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    elif text != RECORD.read_text(encoding="utf-8"):
        raise SystemExit("noise_model: the record differs from the recomputation")


if __name__ == "__main__":
    main()
