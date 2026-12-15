"""Print deterministic one-loop, scalar and ultrastatic controls as JSON."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import radial_dynamics as dynamics  # noqa: E402
import radial_response as response  # noqa: E402
from parallel import ordered_map  # noqa: E402


def pair(value: complex) -> list[float]:
    return [float(value.real), float(value.imag)]


def probe(job: tuple[int, int, float]) -> dict[str, Any]:
    sites, maximum, bias = job
    z = 0.4 + 0.1j
    mesh = response.Channel(sites, 4.0, 1.0, 1, 1, 1, bias)
    kernel = response.tower(mesh, maximum, z)
    return {
        "sites": sites,
        "max_level": maximum,
        "bias": bias,
        "mixed": pair(kernel[0, 1]),
        "separated": pair(kernel[2, 3]),
        "strain": pair(kernel[0, 0]),
        "projected_change": pair(response.screened(kernel, response.gauss(mesh), 0.3) - kernel[0, 0]),
    }


def field(job: tuple[int, float, float]) -> dict[str, Any]:
    n, end, lam = job
    return {"half": n, "end": end, "quartic": lam, **asdict(dynamics.scalar(n, end, 1.5, lam, 80.0))}


def geometry(job: tuple[float, float]) -> dict[str, Any]:
    radius, width = job
    geo = dynamics.ultrastatic(radius, width, 10.0, 2.0)
    return {
        **asdict(geo),
        "passes_tide": geo.transverse <= 0.1,
        "formal_strain": dynamics.payload(geo, 10.0, 2.0, 293.0, 2700.0, 0.0)[1],
    }


def scan() -> dict[str, Any]:
    shapes = ordered_map(
        geometry, [(a, a * f) for a in (50.0, 100.0, 500.0, 1000.0) for f in (0.5, 1.0, 2.0, 4.0)], min_items=1
    )
    feasible = [g for g in shapes if g["passes_tide"]]
    frontier = [
        g
        for g in feasible
        if not any(
            h["radius"] <= g["radius"]
            and h["width"] <= g["width"]
            and h["null_integral"] <= g["null_integral"]
            and h["transverse"] <= g["transverse"]
            and h != g
            for h in feasible
        )
    ]
    z = 0.4 + 0.1j
    form = response.polarization(1, 1.0, 1.0, z)
    return {
        "version": 1,
        "retarded_form": pair(form),
        "photon": pair(1 / ((1 - z * z) * (1 + form))),
        "channels": ordered_map(
            probe, [(n, level, b) for n in (15, 25) for level in (1, 2, 4) for b in (0.0, 0.25)], min_items=1
        ),
        "branches": ordered_map(
            field,
            [(100, 20.0, 1.0), (200, 20.0, 1.0), (300, 30.0, 1.0), (200, 20.0, 0.5), (300, 30.0, 2.0)],
            min_items=1,
        ),
        "geometries": shapes,
        "pareto": frontier,
        "start_distance_m": dynamics.brake(100.0, 10.0, 2.0, 100.0),
        "local_burn": dynamics.transfer(50.0, 50.0, 10.0, 2.0, 0.002, 293.0, 2700.0, 100000.0, 3000.0, 2.0),
    }


if __name__ == "__main__":
    print(json.dumps(scan(), allow_nan=False, sort_keys=True, indent=2))
