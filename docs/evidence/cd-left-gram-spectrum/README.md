# Gram spectrum of Cayley-Dickson left multiplication: exact moments and the approach to the free law

[scripts/cd_left_gram_spectrum.py](../../../scripts/cd_left_gram_spectrum.py) writes [record.json](record.json).
[PREDICTIONS.md](PREDICTIONS.md) holds each prediction, committed before the run that tests it, in five stages. The
test is [test_cd_left_gram_spectrum.py](../../../tests/scripts/test_cd_left_gram_spectrum.py). Notation follows
[cd-random-defect-spectral](../cd-random-defect-spectral/README.md):

- A_n is the algebra of dimension d = 2^n under `cd_core.cd_sign`, and L_i is left multiplication by e_i.
- M_a = L_a^T L_a, and S+(i, j) is the set of +1 coordinates of the diagonal sign (L_i L_j)^2.
- m_k(d) = (1/d) E tr M_a^k for a uniform on the unit sphere.

The record checks the sign table against `cd_core.cd_sign` at every entry through d = 256, and at 65536 seeded
entries at each d = 512 to 4096.

## Known results the record reproduces

- **Two-blade spectra.** For a = (e_i +- e_j)/sqrt 2, M_a has spectrum {0^r, 1^(d-2r), 2^r} with r = abs(S+(i, j))/2.
  The two-blade nullities sum to S(d)/2 = (d-2)(d-4)(d-8)/8, and the largest is d/2 - 4 for d >= 8.
  - These results are proved in [singular_sector_dynamics.md](../../notes/singular_sector_dynamics.md) (claim
    `singular-sector-split`).
  - The record reproduces them by eigenvalues for every pair and both signs through d = 32, and by r for every pair
    through d = 256.
  - With [cd-random-defect-spectral](../cd-random-defect-spectral/README.md), the sum gives
    E abs(a(ab) - (aa)b)^2 = 8 sum_{i<j} null(e_i + e_j) / (d^2 (d+2)): the mean-square alternativity defect is a
    weighted count of two-blade zero divisors.
- **Multiplicity.** L_0 = I and L_i^T = -L_i for i > 0, so L_a = a_0 I + A with A antisymmetric, and M_a = a_0^2 I - A^2.
  Every eigenspace of M_a has dimension a multiple of 4 for d >= 4 ([BCDI](../../notes/0905.2987.md), Proposition
  3.20). The sampled spectra come in blocks of four equal eigenvalues, to 5e-14 at every sampled d.
- **The sedenions.** At d = 16, BCDI Corollary 7.3 gives the spectrum {1^8, (1 + 2|u x v|)^4, (1 - 2|u x v|)^4} for
  a = (a_0 + u, b_0 + v). The spectrum is symmetric about 1, which the record confirms to 1e-9. The Gaussian moments
  of |u x v|^2 give m_3(16) = 1 + 6 E|u x v|^2 = 15/8 and m_4(16) = 647/220 by hand, which the enumeration matches.

| d | sum of nullities | pairs by nullity |
|---|---|---|
| 8 | 0 | 0: 21 |
| 16 | 168 | 0: 63, 4: 42 |
| 32 | 2520 | 0: 171, 4: 84, 8: 84, 12: 126 |
| 64 | 26040 | 0: 435, 4: 252, 8: 168, 12: 168, 16: 168, 20: 168, 24: 252, 28: 342 |
| 128 | 234360 | 0: 1059, 4: 684, 8: 504, 12: 504, 16: 336, 20: 336, 24: 336, 28: 336, 32: 336, 36: 336, 40: 336, 44: 336, 48: 504, 52: 504, 56: 684, 60: 870 |
| 256 | 1984248 | 0: 2499, 4: 1740, 8: 1368, 12: 1368, 16: 1008, 20: 1008, 24: 1008, 28: 1008, 32: 672, 36: 672, 40: 672, 44: 672, 48: 672, 52: 672, 56: 672, 60: 672, 64: 672, 68: 672, 72: 672, 76: 672, 80: 672, 84: 672, 88: 672, 92: 672, 96: 1008, 100: 1008, 104: 1008, 108: 1008, 112: 1368, 116: 1368, 120: 1740, 124: 2118 |

## Exact moments

**Third moment.** E tr M_a^3 over the unit sphere is the Gaussian sixth moment G(d) divided by d (d+2)(d+4). The
script sums G(d) exactly over the 15 pairings of six positions. The untwisted group algebra returns
15 d^2/((d+2)(d+4)) at every d through 64. A dense-matrix oracle in the test reproduces G(16) = 172800 and rejects a
version with the transposes dropped (E tr L_a^6), which the untwisted control cannot detect; moving the transposes to
the odd positions would leave the trace unchanged. At every enumerated d from 2 through
256:

G(d) = 5 d^4 - 54 d^3 + 288 d^2 - 480 d + 256, m_3 = G(d)/(d^2 (d+2)(d+4)).

The polynomial was fitted on d = 2 to 64. It reproduced d = 1 and 128, and predicted m_3(256) = 5361359/1144832 before
that value was enumerated. No proof covers other d. On the enumerated d the free cumulants are:

- r_2 = m_2 - 1 = (d-2)(d-4)(d-8)/(d^2 (d+2)), exact for every d by cd-random-defect-spectral;
- r_3 = m_3 - 3 m_2 + 2 = (d-2)(d-4)(d-8)(d-16)/(d^2 (d+2)(d+4)).

The fitted expression for r_3 has formal limit 1, the third free cumulant of Marchenko-Pastur of ratio 1. That the
true r_3 tends to 1 follows from the [signed kernel transfer](../cd-gram-wick-transfer/README.md), which gives m_3 tending to 5 independently of the finite polynomial fit.

| d | G(d) | m_3 | value |
|---|---|---|---|
| 8 | 7680 | 1 | 1.000000 |
| 16 | 172800 | 15/8 | 1.875000 |
| 32 | 3753216 | 1629/544 | 2.994485 |
| 64 | 70879488 | 92291/23936 | 3.855740 |
| 128 | 1233588480 | 321247/73216 | 4.387661 |
| 256 | 20587618560 | 5361359/1144832 | 4.683097 |

**Fourth moment.** The exact m_4, enumerated over the 105 pairings of eight positions, refutes the stage-three pattern
guess H4 (841/288 at d = 16). A degree-5 polynomial through d = 2 to 64 misses d = 1, so the closed form of m_4 is open.
Stage five splits m_4 into its 14 noncrossing and 91 crossing pairings. The free law keeps only the noncrossing ones,
which tend to the Catalan number 14.

| d | m_4 | noncrossing part | crossing part |
|---|---|---|---|
| 16 | 647/220 = 2.9409 | 3584/495 = 7.2404 | -8513/1980 = -4.2995 |
| 32 | 32727/5168 = 6.3326 | 28672/2907 = 9.8631 | -164209/46512 = -3.5305 |
| 64 | 567107/59840 = 9.4771 | 32768/2805 = 11.6820 | -395831/179520 = -2.2049 |

The crossing part falls in absolute value from d = 16 to 64 (stage-five prediction E3 held). Through d = 64 the
noncrossing numerators are 7 x 2^9, 7 x 2^12 and 2^15: a pattern seen, not a derived one.

## Toward the free law

Mechanism (a hypothesis): the L_i are complex structures. For d <= 8 they anticommute (a Clifford system), so M_a = I.
As d grows, a pair of units commutes on a fraction (d-4)(d-8)/(2d(d-1)) of the basis, which tends to 1/2, so the mean
commutation sign tends to 0. A sum of complex structures with vanishing mean commutation behaves like a free sum, so
iA would tend to the semicircle and M_a to its square, Marchenko-Pastur of ratio 1 (moments 1, 2, 5, 14). The
untwisted group algebra, with commuting units, gives a chi-square law with one degree of freedom instead.

| d | samples | m_2 | m_3 | m_4 | mean lambda_max | KS to MP, at x | control m_2 | control m_4 | control KS to MP | control KS to its law |
|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 256 | 1.279 | 1.838 | 2.85 | 1.73 | 0.359 at 1.00 | 2.648 | 50.43 | 0.072 | 0.0096 |
| 32 | 256 | 1.567 | 2.935 | 6.12 | 2.41 | 0.159 at 0.83 | 2.881 | 79.19 | 0.079 | 0.0089 |
| 64 | 256 | 1.770 | 3.845 | 9.40 | 2.98 | 0.082 at 0.96 | 2.947 | 88.80 | 0.082 | 0.0063 |
| 128 | 256 | 1.877 | 4.383 | 11.65 | 3.46 | 0.052 at 0.94 | 2.952 | 102.51 | 0.077 | 0.0062 |
| 256 | 256 | 1.942 | 4.695 | 12.92 | 3.79 | 0.038 at 0.97 | 2.997 | 103.77 | 0.081 | 0.0024 |
| 512 | 128 | 1.971 | 4.857 | 13.68 | 4.13 | 0.030 at 0.90 | 2.984 | 97.28 | 0.082 | 0.0021 |
| 1024 | 64 | 1.980 | 4.889 | 13.80 | 4.36 | 0.030 at 0.04 | 3.012 | 107.40 | 0.082 | 0.0022 |

Measured, against the predictions:

- The sampled moments move toward 2, 5 and 14. m_3 matches its exact value at every enumerated d (largest abs(z)
  2.03), and m_4 matches its exact value at d = 16, 32 and 64 (abs(z) at most 2.1). At d = 1024, m_3 = 4.889 and
  m_4 = 13.80 +- 0.22.
- From the edge spectra, m_4 = 14.01 +- 0.29 at d = 2048 and 14.28 +- 0.23 at d = 4096 (E2 held). Neither departs from 14 by more than
  1.2 standard errors.
- The control matches its exact m_2, m_3 and m_4 at every d. Its law matches to a Kolmogorov distance of 0.002 at
  d = 1024. Its distance to Marchenko-Pastur rises from 0.072 at d = 16 toward about 0.082, the distance between the
  two limit laws, below the 0.1 that F3 predicted without computing it.
- The Kolmogorov distance of the Cayley-Dickson spectrum to Marchenko-Pastur falls from 0.359 at d = 16 to 0.030 at
  d = 512 and 0.0296 at d = 1024, missing the predicted 0.02. Through d = 512 the supremum sits in the bulk, at
  x = 0.83 to 1.0. At d = 1024 it sits at x = 0.045, near the hard edge, where the smallest eigenvalue is at least
  a_0^2 + a_{d/2}^2 (BCDI Proposition 3.10), of mean 2/d.
- The top of the spectrum passes the Marchenko-Pastur edge 4. Mean lambda_max: 3.46, 3.79, 4.13 and 4.36 at d = 128
  to 1024 (F2 failed), then 4.46 +- 0.08 at d = 2048 and 4.85 +- 0.15 at d = 4096 (E1 held, though the step from 1024 to
  2048 is under one standard error).
  - On average 12 +- 1.7 of 2048 and 25 +- 3.6 of 4096 eigenvalues lie above 4 per sample, about 0.6% at both; the
    count varies between samples.
  - The top eigenspace is four-dimensional and isolated on average (E4 held): the block of four has mean spread 3e-14,
    so at most 5e-13 in each of the 16 and 8 draws since the spread is nonnegative, and the next eigenvalue lies a mean
    0.26 +- 0.05 below it at d = 2048 and 0.29 +- 0.06 at d = 4096.

Post-hoc comparison (exploratory): the q-Gaussian law of iA, with q fixed by the exact m_2 (q = m_2 - 2), has
m_6 = 5 + 6q + 3q^2 + q^3 by the crossing count of pairings.

- Against the exact m_3 (d <= 256) and the closed-form prediction (d = 512 and 1024), that value differs by 1.3% at
  d = 16, 2.1% at 32 and 2.2% at 64, then shrinks to 0.8% at 256 and 0.2% at 1024.
- Its edge, 4/(1 - q), stays below 4 (3.94 at d = 1024), so the escaping top eigenvalues leave this model too.

Open: whether the fraction above 4 tends to 0, which would mean weak convergence to Marchenko-Pastur with isolated
outlier blocks, or to a positive limit, which would mean a limit law with support past 4. Three checks would decide:

- the fraction above 4 at d = 8192;
- the crossing part of m_4 at d = 128;
- the localization of the top four-dimensional eigenspace, which may tie the outliers to near-zero-divisor
  directions, whose eigenvalues reach d/8 (BCDI Theorem 8.3).

Correction: the [Wick transfer record](../cd-gram-wick-transfer/README.md) gives the limit 2216/155 of m_4,
not the Marchenko-Pastur value 14, and bounds the fifth moment uniformly, so the mean spectral measures do not
converge weakly to Marchenko-Pastur of ratio one. A vanishing fraction above 4 would not imply that convergence
either: the masses (1/3 + t, 1/2 - 4t, 6t, 1/6 - 4t, t) at 0, 1, 2, 3, 4 with t = 23/1860 lie on [0, 4] and have
moments 1, 2, 5 and 2216/155. The [limiting law](../cd-gram-limit/README.md) is unique and has positive mass above 4; the value of that mass is open.

## Scope and novelty

- **Exact certificates.** Each holds at the enumerated d:
  - m_3 for d <= 256;
  - m_4 and its noncrossing and crossing parts for d <= 64;
  - the control moments;
  - the two-blade reproduction.- **Fitted, then predicted.** The polynomial G(d) is fitted on six points. Three points outside the fit confirm it,
  one of them predicted before its run.
- **Measured.** The sampled spectra, on x86-64 Linux, in about 19 minutes on a loaded 32-thread host.
  - Gate core-780 recomputes, from the seed, the parts at or below these limits: two-blades and controls of m_3 to
    d = 64 and 32; exact m_3 to 128; exact m_4 and its control to 16; samples and the sign map to 128.
  - The gate compares those parts with the record and checks the stored verdicts against the stored values. It is a
    regression gate.
  - Gate core-cd-left-gram-full runs `--replay-full`, which recomputes the whole record and replays both claims.
- **Novelty.** A search of 2026-12-09 found no earlier statement of the closed form of m_3, of the crossing split of
  m_4, or of the approach of the Gram law to Marchenko-Pastur. The search covered:
  - OpenAlex: "Cayley-Dickson algebra random element spectrum left multiplication", with no hits, and a semantic query
    for free probability with Cayley-Dickson, octonions or sedenions;
  - arXiv: abstracts naming Cayley-Dickson with random, spectrum or free probability.

  It returned two works:
  - Burda and Swiech, arXiv 1505.03089 (Phys. Rev. E 92, 052111). They use Cayley-Dickson pairs of complex numbers for
    a quaternionic R-transform of non-Hermitian random matrices. Only the abstract was read, on 2026-12-10.
  - Chapman and Levin, [arXiv 2603.20495](../../notes/papers/2603.20495.md), on commutator statistics of Cayley-Dickson
    loops.

  The two-blade results are prior repository results and are not claimed as new. The novelty claim is bounded by
  these sources.
