# Random-element defects of the Cayley-Dickson algebras as exact spectral and census quantities

[scripts/cd_random_defect_spectral.py](../../../scripts/cd_random_defect_spectral.py) writes
[record.json](record.json); [PREDICTIONS.md](PREDICTIONS.md) holds the predictions, committed before each run they
test. The test is [test_cd_random_defect_spectral.py](../../../tests/scripts/test_cd_random_defect_spectral.py).

## Result

The three columns of the scalar-ZPE audit's Run C (topic note
[persona-corpus-verified-results.md](../../notes/topics/persona-corpus-verified-results.md#5-scalar-zpe-audit-of-2026-12-08))
are moments of objects the A_5 program already owns. For a, b, c independent and uniform on the unit sphere of the
algebra of dimension d = 2^n >= 8 under `cd_core.cd_sign`, with M_a = L_a^T L_a (each moment is 0 for d < 8):

| Quantity | Exact value | Mechanism |
|---|---|---|
| E abs((ab)c - a(bc))^2 | 4 N(d) / d^3 = 2 (d-2)(d-4)(d+6) / d^3 | basis associators are 0 or +-2; N(d) is the census of [cd_associator_defect_census](../../notes/topics/cd_associator_defect_census.md) |
| E abs(a(ab) - (aa)b)^2 | (1/d) E tr M_a^2 - 1 = (d-2)(d-4)(d-8) / (d^2 (d+2)) | a^2 = 2 Re(a) a - abs(a)^2 and L_conj(a) = L_a^T give a(ab) - (aa)b = (abs(a)^2 I - M_a) b; the sphere's fourth moment leaves the sum of abs(S+) over pairs, (d-2)(d-4)(d-8)/4 by [singular_sector_dynamics.md](../../notes/singular_sector_dynamics.md) |
| E (abs(ab)^2 - 1)^2 | 2 E abs(alt)^2 / (d + 2) | abs(ab)^2 - 1 = b^T (M_a - I) b, a quadratic form with trace 0 |
| sup abs(ab) over unit pairs | sqrt(d / 8) for d >= 8 | eigenvalues of M_a fill [0, 2^(n-3)]: Biss, Christensen, Dugger, Isaksen, arXiv 0905.2987, Corollary 4.8 and Theorem 8.3 ([note](../../notes/0905.2987.md)) |

The alternativity identity holds on every sample to 9e-16, and tr M_a = d on every probe. The enumerated sums
S(d) and N(d) equal their closed forms at every d from 1 to 256 (336 and 1848 at d = 16). A sign table with one flipped
entry fails the self-test.

## Monte Carlo against the exact values

Seed 43800, the ANU QRNG value at index 24 of `docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json`
([allocation](../qrng_seeds/allocations.json)); every sample chunk, check and probe start draws from its own
`SeedSequence` child, so the record does not depend on the worker count. z is (sample mean - exact) / standard error
for a positive exact value, with abs(z) > 4 as the falsifier; an exact zero is a control whose sample mean must stay
below 1e-11.

| d | samples | E assoc^2 | sample | z | E alt^2 | sample | z | E norm^2 | sample | z |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 | 20000 | 21/16 | 1.3148 | 0.44 | 0 | below 1e-11 | control | 0 | below 1e-11 | control |
| 16 | 20000 | 231/128 | 1.8149 | 1.87 | 7/24 | 0.2921 | 0.45 | 7/216 | 0.03230 | -0.31 |
| 32 | 20000 | 1995/1024 | 1.9425 | -1.26 | 315/544 | 0.5791 | 0.01 | 315/9248 | 0.03399 | -0.20 |
| 64 | 8000 | 16275/8192 | 1.9800 | -1.24 | 1085/1408 | 0.7701 | -0.22 | 1085/46464 | 0.02369 | 0.86 |
| 128 | 4000 | 130851/65536 | 1.9954 | -0.21 | 5859/6656 | 0.8771 | -1.14 | 5859/432640 | 0.01310 | -1.49 |
| 256 | 2000 | 1048131/524288 | 2.0012 | 0.35 | 82677/88064 | 0.9413 | 0.80 | 27559/3786752 | 0.00719 | -0.39 |

Controls: every defect at d <= 4, and the alternativity and norm defects at d = 8, have mean square at most 6e-32. Every
prediction of PREDICTIONS.md held: the largest abs(z) over the positive moments is 1.87. The probe of sup abs(ab)
(alternating top singular vectors, 64, 64 and 256 starts) reached 1.41421356, 2.0 and 2.82842712 at d = 16, 32 and 64,
the last predicted before its first run, and each start checks abs(ab) <= sqrt(d/8); it reproduces the theorem of Biss,
Christensen, Dugger and Isaksen and adds nothing to it. The first record of this script, with a calendar-date seed,
met the same predictions (largest abs(z) 2.11); the QRNG seed replaced it before review.

## Comparison with the audit's table

- Alternativity: the audit's means 0.52, 0.74, 0.87, 0.94, 0.97 (d = 16 to 256) lie within 0.01 of the replay's
  0.523, 0.750, 0.870, 0.932, 0.968. Against the exact RMS values 0.540, 0.761, 0.878, 0.938, 0.969, the first three
  sit below and the last two sit 0.002 and 0.001 above; Jensen bounds the population mean by the RMS, and a sample
  mean that close to its bound can pass it.
- Associator: the means 1.06 to 1.37 (d = 8 to 64) lie within 0.04 of the replay's 1.096, 1.317, 1.376, 1.397. At
  d = 128 the quoted 1.45 lies 0.043 above the replay's 1.407 and 0.037 above the population RMS 1.4130, which bounds
  the population mean (Jensen) but not a sample mean; with the per-sample spread of 0.123, a sample mean that high is
  a two-standard-error excursion of a sample of about 33 elements. The audit states no sample size, and its script
  is not available, so the excess stays unexplained. The 1.42 at d = 256 is 0.006 above the RMS 1.4139.
- Norm: the audit's maxima 0.44, 0.29, 0.26, 0.13, 0.10 are sample maxima of a quantity whose supremum is
  max(1, sqrt(d/8) - 1): 1 at d = 16 and 32, then 1.83, 3 and 4.66; the replay's maxima are 0.450, 0.442, 0.284,
  0.211, 0.147. The supremum grows with d while the sampled maximum shrinks: M_a stays at distance of order one from I
  (E abs(alt)^2, the mean of (1/d) tr (M_a - I)^2, rises toward 1), but abs(ab)^2 = b^T M_a b averages that spectrum
  over a random b, and its variance 2 E abs(alt)^2 / (d + 2) falls like 2/d. The column measures sampling, not the
  algebra.

## Scope and novelty

Exact: N(d), S(d) and the three moment formulas, which follow from quadraticity, the adjoint identity, independence and
the fourth moment of the sphere. Measured: the Monte Carlo columns, on x86-64 Linux (Python 3.14, NumPy 2.5, scipy-openblas) in 14 s and 316 MB with
the process pool; the record replays unchanged on aarch64 Linux. Known: the supremum (BCDI) and the trace and adjoint identities (BCDI Lemma 2.3 and
Proposition 3.17). The moment formulas were not found in BCDI, the census notes or an OpenAlex and zbMATH search of
2026-12-09 ("Cayley-Dickson algebra norm of product inequality"); the claim of novelty is bounded by those sources.
gororoba-math proves the alternativity identity at every level as `Tower.star_mul_mul_sub_eq`
(`lean/GororobaMath/CayleyDickson/AlternativeIdentities.lean`, sha256
`5f5d928d10765e3e23d7dbd0a8a4429878b4a06ee4301a4dd4bf0ca88af8be25` at gororoba-math commit
e3002da86b60); its Gram-matrix form and the trace law tr M_a = d dot(a, a) are gororoba-math pull request 197.
