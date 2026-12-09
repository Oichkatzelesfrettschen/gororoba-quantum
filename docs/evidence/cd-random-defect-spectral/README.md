# Random-element defects of the Cayley-Dickson algebras as exact spectral and census quantities

[scripts/cd_random_defect_spectral.py](../../../scripts/cd_random_defect_spectral.py) writes
[record.json](record.json); [PREDICTIONS.md](PREDICTIONS.md) holds the predictions, committed before each run they
test. The test is [test_cd_random_defect_spectral.py](../../../tests/scripts/test_cd_random_defect_spectral.py).

## Result

The three columns of the scalar-ZPE audit's Run C (topic note
[persona-corpus-verified-results.md](../../notes/topics/persona-corpus-verified-results.md#5-scalar-zpe-audit-of-2026-12-08))
are moments of objects the A_5 program already owns. For a, b, c independent and uniform on the unit sphere of the
algebra of dimension d = 2^n under `cd_core.cd_sign`, with M_a = L_a^T L_a:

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

Seed 20261209; z is (sample mean - exact) / standard error, and the falsifier was abs(z) > 4.

| d | samples | E assoc^2 | sample | z | E alt^2 | sample | z | E norm^2 | sample | z |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 | 20000 | 21/16 | 1.3071 | -1.04 | 0 | 0.0000 | 0.00 | 0 | 0.00000 | 0.00 |
| 16 | 20000 | 231/128 | 1.8025 | -0.41 | 7/24 | 0.2934 | 1.64 | 7/216 | 0.03317 | 2.11 |
| 32 | 20000 | 1995/1024 | 1.9498 | 0.35 | 315/544 | 0.5777 | -0.89 | 315/9248 | 0.03368 | -1.10 |
| 64 | 8000 | 16275/8192 | 1.9800 | -1.22 | 1085/1408 | 0.7724 | 0.76 | 1085/46464 | 0.02369 | 0.87 |
| 128 | 4000 | 130851/65536 | 2.0005 | 0.68 | 5859/6656 | 0.8807 | 0.15 | 5859/432640 | 0.01356 | 0.05 |
| 256 | 2000 | 1048131/524288 | 1.9951 | -0.70 | 82677/88064 | 0.9379 | -0.32 | 27559/3786752 | 0.00703 | -1.08 |

Controls: every defect at d <= 4, and the alternativity and norm defects at d = 8, have mean square at most 6e-32. Every prediction of PREDICTIONS.md held: the largest abs(z) is 2.11. The probe of sup abs(ab)
(alternating top singular vectors) reached 1.41421356, 2.0 and 2.82842712 at d = 16, 32 and 64, the last predicted
before its run; it reproduces the theorem of Biss, Christensen, Dugger and Isaksen and adds nothing to it.

## Comparison with the audit's table

- Alternativity: the audit's means 0.52, 0.74, 0.87, 0.94, 0.97 (d = 16 to 256) match the replay's 0.524, 0.749, 0.871,
  0.934, 0.966 and sit at the exact RMS values 0.540, 0.761, 0.878, 0.938, 0.969 rounded to two decimals.
- Associator: the means 1.06 to 1.37 (d = 8 to 64) match the replay. At d = 128 the quoted 1.45 lies 0.037 above the
  population RMS 1.4130, which bounds every population mean (Jensen); with the replay's per-sample spread of about
  0.125, a sample mean that high needs a sample of a few dozen elements. The audit states no sample size, and its script
  is not available, so the excess stays unexplained. The 1.42 at d = 256 is 0.006 above the RMS 1.4139.
- Norm: the audit's maxima 0.44, 0.29, 0.26, 0.13, 0.10 are sample maxima of a quantity whose supremum is
  max(1, sqrt(d/8) - 1): 1 at d = 16 and 32, then 1.83, 3 and 4.66. The supremum grows with d while the sampled
  maximum shrinks, because random unit elements concentrate near M_a = I as d grows (E (abs(ab)^2 - 1)^2 falls like 2/d).
  The column measures sampling, not the algebra.

## Scope and novelty

Exact: N(d), S(d) and the three moment formulas, which follow from quadraticity, the adjoint identity, independence and
the fourth moment of the sphere. Measured: the Monte Carlo columns, on lab-a1 (aarch64, Python 3.14.7, NumPy from the
`ci-py3.14.7` venv) in 85 s and 342 MB; ALIENWARE (x86-64) gave the same nine-digit means for d <= 256 before the
d = 64 probe was added. Known: the supremum (BCDI) and the trace and adjoint identities (BCDI Lemma 2.3 and
Proposition 3.17). The moment formulas were not found in BCDI, the census notes or an OpenAlex and zbMATH search of
2026-12-09 ("Cayley-Dickson algebra norm of product inequality"); the claim of novelty is bounded by those sources.
gororoba-math proves the alternativity identity at every level as `Tower.star_mul_mul_sub_eq`
(`lean/GororobaMath/CayleyDickson/AlternativeIdentities.lean`).
