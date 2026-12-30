"""T6c: two-term annihilator partner counts against Levratti ZD(n)."""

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


def first_index_partners(item):
    """Partner counts m(i, j) > 0 of one first index i at dimension d."""
    d, i = item
    s = sign_table(d)
    k = np.arange(1, d)
    out = []
    for j in range(i + 1, d):
        l_ = k ^ i ^ j
        ok = l_ > k
        kk, ll = k[ok], l_[ok]
        m = int(np.sum(s[i, kk] * s[j, ll] == s[i, ll] * s[j, kk]))
        if m:
            out.append(m)
    return out


def main() -> None:
    for n in range(4, 8):
        d = 1 << n
        total = 0
        per: Counter[int] = Counter()
        for ms in parallel.ordered_map(first_index_partners, [(d, i) for i in range(1, d)]):
            per.update(ms)
            total += 2 * sum(ms)
        print(f"dim {d}: sum {total}; partners per first pair -> pairs {dict(sorted(per.items()))}")


if __name__ == "__main__":
    main()
