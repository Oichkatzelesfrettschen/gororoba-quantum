"""Compare the pixel maps and the approximations behind the tracks of nbody_injections.py on CCD 4. Exploratory.

    track_checks.py ROOT BINNED --kernel DE440S --out FILE

For 16 evenly spaced members of each family and the 16 that fall inward fastest, in pixels: the map of project()
against the map of the search; the shift of the moving Sun over the sector and its part that bends the track; light
time, less its mean in sector 19; and the Sun of the n-body model against the Sun of the ephemeris.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import nbody_injections as nb
import numpy as np

import parallel

LIGHT_AU_PER_DAY = 173.1446326846693


def largest(d: np.ndarray) -> float:
    return float(np.linalg.norm(d, axis=-1).max())


def resting(item: tuple[Any, Any, float, np.ndarray, np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pixels of an orbit about the resting Sun, their change by light time, and the mean change in sector 19."""
    import blind_s19_cross_data as cd

    sky, first, t0, r0, v0 = item
    pixels, change = [], []
    for s in (sky, first):
        path = cd.kepler(r0[None], v0[None], s.times - t0)[0]
        delay = np.linalg.norm(path - s.tess, axis=1) / LIGHT_AU_PER_DAY
        late = cd.kepler(r0[None], v0[None], s.times - t0 - delay)[0]
        pixels.append(nb.project(s, path))
        change.append(nb.project(s, late) - pixels[-1])
    return pixels[0], change[0], change[1].mean(axis=0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path)
    parser.add_argument("binned", type=Path)
    parser.add_argument("--kernel", required=True)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    import blind_s19_cross_data as cd

    frame, skies, _ = cd.setup(a.root, a.binned, cd.CANDIDATES["ccd4-0,7"])
    bodies = nb.pm.Bodies(a.kernel)
    record = {}
    for key in ("59-1-4", "73-1-4", "73-1-3"):
        with np.load(a.root / key / "family.npz") as family:
            every = family["params"]
        even = np.linspace(0, len(every) - 1, 16).round().astype(int)
        params = every[np.concatenate([even, np.argsort(every[:, 3])[:16]])]
        sky, first = skies[key], skies["19-1-4"]
        r0, v0 = frame.states(params)
        states = list(zip(r0, v0, strict=True))

        items = [(sky, first, frame.t0, r, v) for r, v in states]
        still, light, light19 = (
            np.stack(x) for x in zip(*parallel.ordered_map(resting, items, min_items=2), strict=True)
        )
        orbits = [(a.kernel, frame.t0, sky.times, r, v) for r, v in states]
        paths = parallel.ordered_map(nb.path_about_sun, orbits, min_items=2)
        moved = np.stack([nb.project(sky, p) for p in paths])
        suns = nb.pm.n_body(bodies, r0[0], v0[0], sky.times)[1] - bodies.at("sun", sky.times)[0]
        other = np.stack([nb.project(sky, p + suns) for p in paths])
        shift = moved - still
        record[key] = {
            "bodies": len(params),
            "map_difference": largest(sky.track(frame, params) - still),
            "shift": largest(shift),
            "bend": largest(shift - shift.mean(axis=1, keepdims=True)),
            "light_time_less_sector_19": largest(light - light19[:, None]),
            "sun_of_the_model": largest(other - moved),
        }
    a.out.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
