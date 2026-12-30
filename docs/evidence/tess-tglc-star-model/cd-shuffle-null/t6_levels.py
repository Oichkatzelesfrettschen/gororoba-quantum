"""T6: two-term realizations (L_i + t L_j)/sqrt 2 against two-term zero divisors, Cayley-Dickson dims 8 to 256.

Usage: python3 t6_levels.py QUANTUM_PACKAGE_DIR [N]  (N alone runs dimension 2^N, for example 9 for 512)
"""

import sys
from collections import Counter
from functools import lru_cache

import numpy as np

sys.path.insert(0, sys.argv[1])
import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402


@lru_cache(maxsize=2)
def sign_table(d):
    return np.array([[cd_sign(d, p, q) for q in range(d)] for p in range(d)], dtype=np.int64)


def defect_rows(s, i, j):
    """C[a, a ^ i ^ j] for every row a: s(i, a^i) s(j, a^i) + s(j, a^j) s(i, a^j)."""
    a = np.arange(s.shape[0])
    return s[i, a ^ i] * s[j, a ^ i] + s[j, a ^ j] * s[i, a ^ j]


def has_annihilator(s, i, j):
    """(e_i + t e_j)(e_k + s e_l) = 0 for some t, s and k, l >= 1: l = k ^ i ^ j and s(i,k) s(j,l) = s(i,l) s(j,k)."""
    k = np.arange(1, s.shape[0])
    l_ = k ^ i ^ j
    ok = l_ >= 1
    k, l_ = k[ok], l_[ok]
    return bool(np.any(s[i, k] * s[j, l_] == s[i, l_] * s[j, k]))


def first_index_stats(item):
    """Every pair (i, j), j > i, of one first index i at dimension d: nonzero and annihilator pairs, defects, blocks."""
    d, i = item
    s = sign_table(d)
    half = d >> 1
    nonzero, annih, defects, cats, bad = [], [], Counter(), Counter(), 0
    for j in range(i + 1, d):
        c = defect_rows(s, i, j)
        if np.any(c):
            nonzero.append((i, j))
            defects[int(np.count_nonzero(c))] += 1
            cats["both low" if j < half else ("both high" if i >= half else "straddle")] += 1
        if not set(np.unique(c).tolist()) <= {-2, 0, 2}:
            bad += 1
        if has_annihilator(s, i, j):
            annih.append((i, j))
    return nonzero, annih, defects, cats, bad


def main() -> None:
    levels = [int(sys.argv[2])] if len(sys.argv) > 2 else range(3, 9)
    for n in levels:
        d = 1 << n
        s = sign_table(d)
        nonzero, annih, spectrum_bad = set(), set(), 0
        defects: Counter[int] = Counter()
        cats: Counter[str] = Counter()
        for nz, an, de, ca, bad in parallel.ordered_map(first_index_stats, [(d, i) for i in range(1, d)]):
            nonzero.update(nz)
            annih.update(an)
            defects.update(de)
            cats.update(ca)
            spectrum_bad += bad
        line = f"dim {d}: pairs {d * (d - 1) // 2 - (d - 1)}, C != 0 {len(nonzero)}, two-term annihilator {len(annih)}"
        line += f", sets equal {nonzero == annih}, entries outside -2/0/2 {spectrum_bad}"
        print(line)
        print(f"  by level: {dict(cats)}; defect d (rows with C != 0) -> pairs: {dict(sorted(defects.items()))}")
        if d <= 32:
            worst = 0.0
            for i, j in sorted(nonzero)[:40] + [(1, 2)]:
                lp = np.zeros((d, d))
                lq = np.zeros((d, d))
                for q in range(d):
                    lp[i ^ q, q] = s[i, q]
                    lq[j ^ q, q] = s[j, q]
                for t in (1, -1):
                    a = (lp + t * lq) / np.sqrt(2)
                    ev = np.linalg.eigvalsh(a @ a.T)
                    dist = np.min(np.abs(ev[:, None] - np.array([0.0, 1.0, 2.0])[None, :]), axis=1)
                    worst = max(worst, float(dist.max()))
                    c = defect_rows(s, i, j)
                    dd = int(np.count_nonzero(c))
                    if dd and (np.sum(np.abs(ev) < 1e-9) != dd // 2 or np.sum(np.abs(ev - 2) < 1e-9) != dd // 2):
                        print("  multiplicity mismatch", (i, j, t))
            print(f"  direct eigenvalue check on up to 41 pairs: largest distance from {{0, 1, 2}} {worst:.1e}")


if __name__ == "__main__":
    main()
