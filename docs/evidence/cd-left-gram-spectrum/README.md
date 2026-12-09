# Gram spectrum of Cayley-Dickson left multiplication: two-blade nullities and the free limit

[scripts/cd_left_gram_spectrum.py](../../../scripts/cd_left_gram_spectrum.py) writes [record.json](record.json).
[PREDICTIONS.md](PREDICTIONS.md) holds each prediction, committed before the run that tests it, in four stages. The
test is [test_cd_left_gram_spectrum.py](../../../tests/scripts/test_cd_left_gram_spectrum.py). Notation follows
[cd-random-defect-spectral](../cd-random-defect-spectral/README.md): A_n of dimension d = 2^n under `cd_core.cd_sign`,
L_i left multiplication by e_i, M_a = L_a^T L_a, S+(i, j) the +1 coordinates of the diagonal sign (L_i L_j)^2, and
m_k(d) = (1/d) E tr M_a^k for a uniform on the unit sphere.

## Exact results

**Two-blade spectra.** P = L_i^T L_j is a signed permutation that pairs k with k ^ i ^ j. On a pair it acts as a
rotation (eigenvalue 1 twice in M_a) or a reflection (eigenvalues 0 and 2). So for a = (e_i +- e_j)/sqrt 2, M_a has
spectrum {0^r, 1^(d-2r), 2^r} with r = abs(S+(i, j))/2. The record checks the form by eigenvalues for every pair and
both signs through d = 32, and checks r = abs(S+)/2 for every pair through d = 256. Summed over pairs:

sum over 0 < i < j < d of null(e_i + e_j) = S(d)/2 = (d-2)(d-4)(d-8)/8,

so E abs(a(ab) - (aa)b)^2 = 8 sum_{i<j} null(e_i + e_j) / (d^2 (d+2)): the mean-square alternativity defect of a
random element is a weighted count of two-blade zero divisors. At d = 16 the 42 pairs of nullity 4 are the 84
assessor diagonals of the box-kite census, and 2 x 42 x 4 = 336 = S(16). At d = 32, null(e_1 + e_10) = 8.

| d | sum of nullities | pairs by nullity |
|---|---|---|
| 8 | 0 | 0: 21 |
| 16 | 168 | 0: 63, 4: 42 |
| 32 | 2520 | 0: 171, 4: 84, 8: 84, 12: 126 |
| 64 | 26040 | 0: 435, 4: 252, 8: 168, 12: 168, 16: 168, 20: 168, 24: 252, 28: 342 |
| 128 | 234360 | 0: 1059, 4: 684, 8: 504, 12: 504, 16: 336, 20: 336, 24: 336, 28: 336, 32: 336, 36: 336, 40: 336, 44: 336, 48: 504, 52: 504, 56: 684, 60: 870 |
| 256 | 1984248 | 0: 2499, 4: 1740, 8: 1368, 12: 1368, 16: 1008, 20: 1008, 24: 1008, 28: 1008, 32: 672, 36: 672, 40: 672, 44: 672, 48: 672, 52: 672, 56: 672, 60: 672, 64: 672, 68: 672, 72: 672, 76: 672, 80: 672, 84: 672, 88: 672, 92: 672, 96: 1008, 100: 1008, 104: 1008, 108: 1008, 112: 1368, 116: 1368, 120: 1740, 124: 2118 |

The largest two-blade nullity is d/2 - 4 from d = 32 on.

**Normality.** L_0 = I and L_i^T = -L_i for i > 0, so L_a = a_0 I + A with A antisymmetric. L_a is normal,
M_a = a_0^2 I - A^2, and every eigenvalue of M_a has even multiplicity (sampled pairs agree to 4e-14 at every d). The
untwisted control has symmetric L_i and no pairing.

**Third moment.** E tr M_a^3 over the unit sphere is the Gaussian sixth moment G(d) divided by d (d+2)(d+4). The
script sums G(d) exactly over the 15 pairings of six positions; the same code on the untwisted group algebra returns
15 d^2/((d+2)(d+4)) at every d through 64. For d >= 2 through 256:

G(d) = 5 d^4 - 54 d^3 + 288 d^2 - 480 d + 256, m_3 = G(d)/(d^2 (d+2)(d+4)).

The polynomial was fitted on d = 2 to 64, reproduced d = 1 and 128, and predicted m_3(256) = 5361359/1144832 before
that value was enumerated. In free cumulants:

- r_2 = m_2 - 1 = (d-2)(d-4)(d-8)/(d^2 (d+2)),
- r_3 = m_3 - 3 m_2 + 2 = (d-2)(d-4)(d-8)(d-16)/(d^2 (d+2)(d+4)).

Both tend to 1, the free cumulants of Marchenko-Pastur of ratio 1, and r_3 = 0 at d = 16, where every sampled
spectrum is symmetric about 1.

| d | G(d) | m_3 | value |
|---|---|---|---|
| 8 | 7680 | 1 | 1.000000 |
| 16 | 172800 | 15/8 | 1.875000 |
| 32 | 3753216 | 1629/544 | 2.994485 |
| 64 | 70879488 | 92291/23936 | 3.855740 |
| 128 | 1233588480 | 321247/73216 | 4.387661 |
| 256 | 20587618560 | 5361359/1144832 | 4.683097 |

**Fourth moment.** The exact m_4 over the 105 pairings of eight positions is 1 through d = 8, 647/220 at 16,
32727/5168 at 32 and 567107/59840 at 64. These refute the pattern guess H4 of stage three (841/288 at 16). A
degree-5 polynomial through d = 2 to 64 misses d = 1, so the closed form of m_4 is open.

## The free limit

Mechanism: the L_i are complex structures. For d <= 8 they anticommute (a Clifford system), so M_a = I. As d grows, a
pair of units commutes on a fraction (d-4)(d-8)/(2d(d-1)) of the basis, which tends to 1/2, so the mean commutation
sign tends to 0. A sum of complex structures whose commutation signs average to 0 behaves like a free sum, iA tends to
the semicircle, and M_a tends to its square, Marchenko-Pastur of ratio 1 (moments 1, 2, 5, 14). The untwisted group
algebra, with commuting units, gives a chi-square law with one degree of freedom instead.

| d | samples | m_2 | m_3 | m_4 | mean lambda_max | KS to MP | control m_2 | control m_4 | control KS to MP | control KS to its law |
|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 256 | 1.279 | 1.838 | 2.85 | 1.73 | 0.359 | 2.648 | 50.43 | 0.072 | 0.0096 |
| 32 | 256 | 1.567 | 2.935 | 6.12 | 2.41 | 0.159 | 2.881 | 79.19 | 0.079 | 0.0089 |
| 64 | 256 | 1.770 | 3.845 | 9.40 | 2.98 | 0.082 | 2.947 | 88.80 | 0.082 | 0.0063 |
| 128 | 256 | 1.877 | 4.383 | 11.65 | 3.46 | 0.052 | 2.952 | 102.51 | 0.077 | 0.0062 |
| 256 | 256 | 1.942 | 4.695 | 12.92 | 3.79 | 0.038 | 2.997 | 103.77 | 0.081 | 0.0024 |
| 512 | 128 | 1.971 | 4.857 | 13.68 | 4.13 | 0.030 | 2.984 | 97.28 | 0.082 | 0.0021 |
| 1024 | 64 | 1.980 | 4.889 | 13.80 | 4.36 | 0.030 | 3.012 | 107.40 | 0.082 | 0.0022 |

Measured, against the predictions:

- The moments approach the Catalan numbers. m_2 is exact; m_3 meets its exact value at every enumerated d (largest
  abs(z) 2.03); at d = 1024, m_3 = 4.889 and m_4 = 13.80 +- 0.22, inside
  the predicted intervals.
- The control meets its exact m_2, m_3 and m_4 at every d, and its law to a Kolmogorov distance of 0.002 at d = 1024.
  Its distance to Marchenko-Pastur is 0.082 at every d: the distance between the two limit laws. The predicted
  threshold of 0.1 was set without computing that distance, so F3 failed as written.
- The Kolmogorov distance of the Cayley-Dickson spectrum to Marchenko-Pastur falls from 0.42 at d = 16 to 0.030 at
  d = 1024, missing the predicted 0.02. The smallest eigenvalue sits near 2/d, and the Marchenko-Pastur mass below it,
  about (2/pi) sqrt(lambda_min), is 0.03 at d = 1024.
- The top of the spectrum escapes the Marchenko-Pastur edge 4. Mean lambda_max: 3.46, 3.79, 4.13, 4.36 at d = 128
  to 1024 (F2 failed), then 4.46 +- 0.08 at d = 2048 and 4.85 +- 0.15 at d = 4096 (stage four, E1 held).
  Eigenvalues above 4 number 12 of 2048 and 25 of 4096 per sample: a fraction near 0.6% at both.

Post-hoc comparison (exploratory): the q-Gaussian law of iA, with q fixed by the exact m_2 (q = m_2 - 2), has
m_6 = 5 + 6q + 3q^2 + q^3 by the crossing count of pairings. That value tracks the exact m_3 within 2.3% at
d = 16 to 1024, and the gap shrinks with d (1.3% at 16, 0.2% at 1024). Its edge, 4/(1 - q), stays below 4 (3.94 at
d = 1024). So the bulk follows a mixed-commutation interpolation from the Clifford law to the free law, while the
largest eigenvalues leave even that model.

Open: whether the fraction above 4 tends to 0 (weak convergence to Marchenko-Pastur with outliers) or to a positive
limit (a limit law that matches the first three moments of Marchenko-Pastur but not its support). The discriminating
checks are the fraction above 4 at d = 8192, and the localization of the top eigenvectors, which would tie the outliers
to the near-zero-divisor directions whose eigenvalues reach d/8 (Biss, Christensen, Dugger and Isaksen, Theorem 8.3).

## Scope and novelty

- **Exact.** Each of the following is an exact certificate at the enumerated d; the two-blade form is also derived
  for every d:
  - the two-blade spectra and the nullity sum, d <= 256;
  - m_3, d <= 256;
  - m_4, d <= 64;
  - the control moments.
- **Fitted, then predicted.** The polynomial G(d) is fitted on six points. Three points outside the fit confirm it,
  one of them predicted before its run. No proof covers every d.
- **Measured.** The sampled spectra, on x86-64 Linux, about 13 minutes on a loaded 32-thread host. Gate core-780
  recomputes every part at or below d = 128 (64 for the two-blade checks) in seconds and compares it with the record;
  `--replay-full` recomputes everything.
- **Novelty.** A search of 2026-12-09 found no earlier statement of the two-blade nullity sum, the closed form of m_3,
  or the free limit of the Gram law. The search covered OpenAlex ("Cayley-Dickson algebra random element spectrum left
  multiplication": no hits; a semantic query for free probability with Cayley-Dickson, octonions or sedenions) and
  arXiv (abstracts naming Cayley-Dickson with random, spectrum or free probability). It returned Burda and Swiech,
  arXiv 1505.03089, which uses Cayley-Dickson pairs for quaternionic R-transforms, and Chapman and Levin,
  arXiv 2603.20495, on commutator statistics of Cayley-Dickson loops. The novelty claim is bounded by those sources.
