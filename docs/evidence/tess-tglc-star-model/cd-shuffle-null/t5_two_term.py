"""T5: orthogonality of (L_ei + t L_ej) / sqrt 2 against sedenion zero-divisor membership."""

import sys
from itertools import combinations

import numpy as np

sys.path.insert(0, sys.argv[1])
from cd_core import cd_sign, sedenion_zero_divisor_corpus  # noqa: E402


def main() -> None:
    n = 16

    def L(p):
        M = np.zeros((n, n), dtype=np.int64)
        for q in range(n):
            M[p ^ q, q] = cd_sign(n, p, q)
        return M

    Ls = [L(p) for p in range(n)]
    corpus = sedenion_zero_divisor_corpus()
    in_zd = {(i, j) for i, j, *_ in corpus} | {(k, el) for _, _, _, k, el, _ in corpus}
    pairs = list(combinations(range(1, n), 2))
    nonzero = {(i, j) for i, j in pairs if np.any(Ls[i] @ Ls[j].T + Ls[j] @ Ls[i].T)}
    print("corpus rows", len(corpus), "pairs", len(pairs), "C != 0:", len(nonzero), "pairs in corpus:", len(in_zd))
    print("C != 0, not in corpus:", sorted(nonzero - in_zd), "| in corpus, C == 0:", sorted(in_zd - nonzero))
    spectra = {True: set(), False: set()}
    for i, j in pairs:
        for t in (1, -1):
            a = (Ls[i] + t * Ls[j]) / np.sqrt(2)
            ev = tuple(sorted(set(np.round(np.linalg.eigvalsh(a @ a.T), 6).tolist())))
            spectra[(i, j) in nonzero].add(ev)
    print("A A^T eigenvalue sets, zero-divisor pairs (both t):", sorted(spectra[True]))
    print("A A^T eigenvalue sets, other pairs (both t):", sorted(spectra[False]))
    low = sorted(nonzero)
    print("pairs with C != 0 by i XOR j:", sorted({i ^ j for i, j in low}))
    print("pairs with C == 0 by i XOR j:", sorted({i ^ j for i, j in set(pairs) - nonzero}))


if __name__ == "__main__":
    main()
