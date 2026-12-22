"""T6d: per-pair kernel identity for two-term elements x = e_i + t e_j.

Checks nullity(L_x) = m(i, j) = d(i, j) / 2 for every pair and sign, checks each two-term annihilator against L_x,
and compares 2 x sum m with zd_count.json. Usage: python3 t6d_perpair.py QUANTUM_ROOT
"""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402

COUNTS = json.loads((ROOT / "docs/evidence/cd-zero-divisor-count/zd_count.json").read_text())["levels"]


def check_level(n: int) -> tuple[int, int]:
    d = 1 << n
    s = np.array([[cd_sign(d, p, q) for q in range(d)] for p in range(d)], dtype=np.int64)
    a = np.arange(d)
    left = np.zeros((d, d, d), dtype=np.int64)
    for p in range(d):
        left[p, p ^ a, a] = s[p, a]
    total, bad = 0, 0
    k = np.arange(1, d)
    for i in range(1, d):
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
                    if bad <= 5:
                        print(f"MISMATCH dim {d} pair {i},{j} t {t}: nullity {nullity}, m {m}, d {defect}")
    return total, bad


def main() -> int:
    bad = 0
    for n in range(4, 8):
        total, b = check_level(n)
        ref = COUNTS[str(n)]["counted"]
        print(f"dim {1 << n}: 2 x sum m = {total}, zd_count.json counted = {ref}, equal {total == ref}, mismatches {b}")
        bad += b + (total != ref)
    print("mismatches", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
