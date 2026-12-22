"""T6c: two-term annihilator partner counts against Levratti ZD(n)."""

import sys
from collections import Counter

import numpy as np

sys.path.insert(0, sys.argv[1])
from cd_core import cd_sign  # noqa: E402

for n in range(4, 8):
    d = 1 << n
    s = np.array([[cd_sign(d, p, q) for q in range(d)] for p in range(d)], dtype=np.int64)
    total, per = 0, Counter()
    k = np.arange(1, d)
    for i in range(1, d):
        for j in range(i + 1, d):
            l_ = k ^ i ^ j
            ok = l_ > k
            kk, ll = k[ok], l_[ok]
            m = int(np.sum(s[i, kk] * s[j, ll] == s[i, ll] * s[j, kk]))
            if m:
                per[m] += 1
                total += 2 * m
    print(f"dim {d}: sum {total}; partners per first pair -> pairs {dict(sorted(per.items()))}")
