"""T6d: per-pair kernel identity for two-term elements x = e_i + t e_j.

Checks nullity(L_x) = m(i, j) = d(i, j) / 2 for every pair and sign, checks each two-term annihilator against L_x,
and compares 2 x sum m with zd_count.json. Usage: python3 t6d_perpair.py QUANTUM_ROOT
"""

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402

COUNTS = json.loads((ROOT / "docs/evidence/cd-zero-divisor-count/zd_count.json").read_text())["levels"]


@lru_cache(maxsize=2)
def tables(d: int) -> tuple[np.ndarray, np.ndarray]:
    """The sign table and the left-multiplication matrices L_p, L_p[p ^ q, q] = s(p, q)."""
    s = np.array([[cd_sign(d, p, q) for q in range(d)] for p in range(d)], dtype=np.int64)
    a = np.arange(d)
    left = np.zeros((d, d, d), dtype=np.int64)
    for p in range(d):
        left[p, p ^ a, a] = s[p, a]
    return s, left


def first_index_check(item: tuple[int, int]) -> tuple[int, int, list[str]]:
    """2 x sum m, the mismatch count and the first mismatch lines over the pairs (i, j), j > i, at dimension d."""
    d, i = item
    s, left = tables(d)
    a = np.arange(d)
    k = np.arange(1, d)
    total, bad = 0, 0
    lines: list[str] = []
    for j in range(i + 1, d):
        c = s[i, a ^ i] * s[j, a ^ i] + s[j, a ^ j] * s[i, a ^ j]
        defect = int(np.count_nonzero(c))
        el = k ^ i ^ j
        keep = el > k
        kk, ll = k[keep], el[keep]
        ok = s[i, kk] * s[j, ll] == s[i, ll] * s[j, kk]
        m = int(ok.sum())
        total += 2 * m
        for t in (1, -1):
            lx = left[i] + t * left[j]
            nullity = d - int(np.linalg.matrix_rank(lx.astype(float)))
            for k0, l0 in zip(kk[ok], ll[ok], strict=True):
                y = np.zeros(d, dtype=np.int64)
                y[k0], y[l0] = 1, -t * s[j, k0] * s[i, l0]
                bad += bool(np.any(lx @ y))
            if not (nullity == m and 2 * m == defect):
                bad += 1
                if len(lines) < 5:
                    lines.append(f"MISMATCH dim {d} pair {i},{j} t {t}: nullity {nullity}, m {m}, d {defect}")
    return total, bad, lines


def main() -> int:
    bad = 0
    for n in range(4, 8):
        d = 1 << n
        total, b, shown = 0, 0, 0
        for t_i, b_i, lines in parallel.ordered_map(first_index_check, [(d, i) for i in range(1, d)]):
            total += t_i
            b += b_i
            for line in lines[: max(0, 5 - shown)]:
                print(line)
                shown += 1
        ref = COUNTS[str(n)]["counted"]
        print(f"dim {d}: 2 x sum m = {total}, zd_count.json counted = {ref}, equal {total == ref}, mismatches {b}")
        bad += b + (total != ref)
    print("mismatches", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
