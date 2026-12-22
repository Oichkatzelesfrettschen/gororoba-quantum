"""T7: associating basis units of a pair against the aligned-pair defect, at one level dimension M.

For nonzero distinct a, b < M, count x < M with (e_a e_x) e_b = e_a (e_x e_b) and compare with 4 + d_M(a, b).
Usage: python3 t7_associator.py QUANTUM_ROOT M [--transpose | --flip35 | --twist | --random]
At most one table option applies; a second, different option exits 2, since the options would compose in an unstated order and
--random redraws every entry that --flip35 or --twist sets.
--twist applies the basis sign change e_i -> -e_i for i in {3, 5, 6, 9, 12}:
s(a, b) -> eps_a eps_b eps_(a xor b) s(a, b).
--random keeps row 0 and column 0 and replaces every other entry by +-1 from numpy's default_rng seeded with
43195, index 519 of docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json.
The checks for each a are independent and run through parallel.ordered_map; the table is built, and for
--random drawn, once before the map.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(sys.argv[1]) / "gororoba_quantum"))
import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402

TABLE_OPTIONS = ("--transpose", "--flip35", "--twist", "--random")


def sign_table(m: int, argv: list[str]) -> np.ndarray:
    chosen = [option for option in TABLE_OPTIONS if option in argv]
    if len(chosen) > 1:
        listed = ", ".join(TABLE_OPTIONS)
        print(f"t7_associator: choose at most one of {listed}; got {' '.join(chosen)}", file=sys.stderr)
        raise SystemExit(2)
    s = np.array([[cd_sign(m, p, q) for q in range(m)] for p in range(m)], dtype=np.int8)
    if "--transpose" in argv:
        s = np.ascontiguousarray(s.T)
    if "--flip35" in argv:
        s[3, 5] = -s[3, 5]
    if "--twist" in argv:
        eps = np.ones(m, dtype=np.int8)
        eps[[i for i in (3, 5, 6, 9, 12) if i < m]] = -1
        idx = np.arange(m)
        s = eps[:, None] * eps[None, :] * eps[np.bitwise_xor.outer(idx, idx)] * s
    if "--random" in argv:
        seed = 43195
        rng = np.random.default_rng(seed)
        s[1:, 1:] = rng.choice(np.array([-1, 1], dtype=np.int8), size=(m - 1, m - 1))
    return s


def first_unit_check(item: tuple[np.ndarray, int]) -> tuple[int, int, tuple[int, int, int, int] | None]:
    """Mismatches and pairs for one a over every b; the first mismatch as (a, b, associating, 4 + d)."""
    s, a = item
    m = s.shape[0]
    x = np.arange(m)
    b = np.arange(1, m)
    b = b[b != a]
    ax = a ^ x
    left = s[a, x][None, :] * s[ax[None, :], b[:, None]]
    xb = x[None, :] ^ b[:, None]
    right = s[x[None, :], b[:, None]] * s[a, xb]
    assoc = (left == right).sum(axis=1)
    ra, rb = x[None, :] ^ a, x[None, :] ^ b[:, None]
    c = s[a, ra] * s[b[:, None], ra] + s[b[:, None], rb] * s[a, rb]
    defect = np.count_nonzero(c, axis=1)
    miss = assoc != 4 + defect
    first = None
    if miss.any():
        k = int(np.argmax(miss))
        first = (a, int(b[k]), int(assoc[k]), 4 + int(defect[k]))
    return int(miss.sum()), len(b), first


def main() -> int:
    m = int(sys.argv[2])
    s = sign_table(m, sys.argv[3:])
    bad = checked = 0
    for miss, pairs, first in parallel.ordered_map(first_unit_check, [(s, a) for a in range(1, m)]):
        bad += miss
        checked += pairs
        if first is not None and bad <= 3:
            a, b, assoc, expected = first
            print(f"MISMATCH M {m} a {a} b {b}: associating {assoc}, 4 + d = {expected}")
    print(f"M {m}: pairs {checked}, mismatches {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
