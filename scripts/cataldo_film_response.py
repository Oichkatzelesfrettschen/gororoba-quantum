"""Compare gold and silicon across four backed or free-standing film geometries."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from film_optics import Stack, scan  # noqa: E402

if __name__ == "__main__":
    cases = [
        (Stack("gold_drude", t, h, 19300, 2330), Stack("silicon", t, h, 2330, 2330), n)
        for t, h in [(10.0, 0.0), (10.0, 100.0), (100.0, 100.0), (100.0, 10000.0)]
        for n in (8, 12, 16)
    ]
    rows = scan(cases, list(map(float, np.geomspace(5.0, 300.0, 65))))
    print("film_nm backing_nm nodes binding per_mass bracket_roots_nm")
    for index, row in enumerate(rows):
        stack, _, n = cases[index // 4]
        print(stack.film_nm, stack.backing_nm, n, *row)
