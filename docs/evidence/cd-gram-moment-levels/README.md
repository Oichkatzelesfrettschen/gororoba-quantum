# Gram-moment levels: lambda / m across levels, gap ratios, truncation degree, sampler second moment

`result.json` is the output of [`scripts/cd_gram_moment_levels.py`](../../../scripts/cd_gram_moment_levels.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors.
[predictions.md](predictions.md) states L1 to L4 and entered git in a commit of its own (e915a43b7) before the producer
and before the seventeen ANU draws of the supports (stamps 2026-12-23T183803Z to T183835Z). The record succeeds
[the Gram-moment record](../cd-gram-chebyshev-moments/README.md), keeps its conventions, and imports its producer
unchanged.

## Why the record exists

The Gram-moment record measured at n = 8 alone that the truncation degree J of tr T_k(A / m^2) / 2^n follows
k lambda / m^2, so a classical word contraction of cost m^(2J) n stays expensive only when k lambda log m / m^2 is of
order n. That condition moves with lambda / m, which the record saw only at one level. Exploratory runs after it
suggested that lambda / m grows with n, that the level-spacing ratio is flat near 0.584, that the normalization of a
path sampler is (M_1 / lambda)^J, and that its second moment sits near a floor of order 4^(-n). This record tests each
of those on fresh supports, with predictions fixed first.

**Evidence class.** Exact: every characteristic polynomial, factorization, rank, null space, power sum, partial sum,
truncation degree, normalization N_J and second moment, the bisection brackets of lambda at n <= 9, and the Rayleigh
lower ends at n >= 10. Float, with its grid or tolerance: the Lanczos upper ends of lambda at n >= 10 (grid 1/1024,
each end moved outward by 1e-4 grid units before rounding; a Ritz value plus that offset is an estimate, not a
certified upper bound; L1a and L1c use it through the level means, and L1b uses exact ends alone), the gap ratios
(midpoints of arb enclosures, written in units of 1e-9), logarithms and rho* (units of 1e-6), and the fits of L1c.
Each "Consequence" paragraph is inference.

## Supports

The cursor reads the draws in stamp order: at n <= 8 one byte per index, high byte first; at 9 <= n <= 16 one value;
above 16 two values. It read 16,153 values (all of draws 1 to 15 and indices 0 to 792 of draw 16), skipped 1,860
repeated indices and dropped one pending byte; draw 17 stays unused. The draws pass a chi-square test of byte
uniformity (exploratory, p = 0.50 and 0.74 for the high and low bytes).

## Changes after the first output

Review changed how three verdict conditions are evaluated after the first run had been read, each toward the text of
the predictions: L3c drops a band at k = 224 that the predictions do not name, L3d uses the exact upper end of lambda
in place of the midpoint, and the upper bounds of L4b and L4c read a ceiling in place of a floor. The calibration
keeps its rule: a float value inside the exact bracket [F, F + 1] / 1024 rounds, after the outward offset, to a lower
end F or F - 1 and an upper end F + 1 or F + 2, and F + 2 is reached when lambda lies on the grid. The rounded ends
cannot separate a lower end inside the bracket from one up to a step below it, so the rule is necessary for the
prediction and not sufficient; on the 60 supports the float route gives the exact bracket itself. The recomputed
record keeps every earlier value and all four verdicts, and adds derived fields.

## Statements

1. **lambda / m across levels (L1, holds).** At m = 2n, twelve supports per level, the level means of lambda / m at the
   bracket midpoints are:

   | n | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
   | mean | 2.43 | 2.79 | 3.29 | 3.52 | 3.78 | 3.82 | 4.23 | 4.42 | 4.73 | 4.94 | 4.77 | 5.24 | 5.22 | 5.64 | 5.64 | 5.78 |
   | s.e. | 0.07 | 0.07 | 0.10 | 0.09 | 0.07 | 0.13 | 0.13 | 0.18 | 0.09 | 0.14 | 0.12 | 0.14 | 0.14 | 0.14 | 0.09 | 0.12 |

   Every bracket is one grid step wide. On the 60 supports at n = 5 to 9 the float route gives the exact bracket.
   g(14) - g(8) = 1.42 and g(20) - g(14) = 0.84; the mean of the exact lower ends at n = 18 to 20, 5.69, exceeds the
   mean of the exact upper ends at n = 8 and 9, 3.65, by 2.03. The rule of L1c: fitted on n = 5 to 14, g = 6.005 -
   18.905 / n predicts 4.82 to 5.06 at n = 16 to 20 and lies below g(n) at all five levels, and g = -1.413 + 2.366 ln
   n predicts 5.15 to 5.68; the squared residuals in units of the standard errors sum to 122.2 and 4.6. **On the
   tested levels lambda / m shows no bound:** the means at n = 18 to 20 lie above every mean at n <= 17, and the
   saturating form fitted on n <= 14 is rejected. The series is not monotone (the mean at n = 15 lies 0.17 below the
   mean at n = 14, about one combined standard error). The levels cannot exclude a bound reached above n = 20, nor
   separate ln n growth from a slow power. [The moment-scaling record](../cd-gram-moment-scaling/README.md) checks the
   brackets at n = 16 to 20 with a second solver. The elementary bounds leave the question open: A e_0 = m e_0 (statement 2)
   gives lambda >= m, and each L_(e_p) is a signed permutation matrix, so ||L_x|| <= m and lambda = ||L_x||^2 <= m^2,
   hence 1 <= lambda / m <= m, and A / m^2 has its spectrum in [0, 1] (proved).
2. **Adjacent-gap ratio (L2, holds).** 300 supports of size 2n per level, levels exact:

   | n | <r> | standard error | <r> without integer levels | supports skipped there | non-squarefree fourth roots |
   |---|---|---|---|---|---|
   | 5 | 0.5073 | 0.0068 | 0.5912 | 2 (fewer than three levels) | 61 |
   | 6 | 0.5550 | 0.0039 | 0.5916 | 0 | 11 |
   | 7 | 0.5656 | 0.0034 | 0.5816 | 0 | 9 |
   | 8 | 0.5727 | 0.0023 | 0.5801 | 0 | 31 |

   Every characteristic polynomial is a fourth power (1200 of 1200). The law holds for every nonzero real operand at
   n >= 2 (proved). Write x = c_0 + w with w pure, w = w' + w_t e_t off and on the top unit t = 2^(n-1), and
   J = L_(e_t). Each L_(e_p) with p > 0 is skew, so A = c_0^2 I - L_w^2, and -L_w^2 = w_t^2 I - L_(w')^2 because J
   anticommutes with every L_(e_p), p outside {0, t} (statement 4), and J^2 = -I. -L_(w')^2 = L_(w')^T L_(w') commutes
   with J and L_(w'); on its eigenspace of eigenvalue alpha^2 > 0, J and L_(w') / alpha are anticommuting complex
   structures, which generate a quaternion algebra, so the dimension is divisible by 4, and the kernel has dimension
   2^n minus a multiple of 4. The same argument for compressions is statement 9 of [the kernel-branching
   record](../a5-kernel-branching/README.md), and Proposition 3.20 of the eigentheory paper ([note](../../notes/0905.2987.md))
   is the published statement. The second complex structure depends on the operand. <r>(8) lies 0.042 above the large-N GOE value
   0.5307 and 0.027 below the GUE value 0.5996 of Atas, Bogomolny, Giraud and Roux (Phys. Rev. Lett. 110, 084101
   (2013), Table I); the GSE value is 0.6744. The rise from n = 5 to 7 is 0.058, and the step from 7 to 8 is 0.007. m
   is a level of every support, since A e_0 = m e_0 at every level: L_x e_0 = x, the diagonal terms of sum_(p,q) L_p^T
   e_q give m e_0, and the others cancel in pairs, because L_p^T = -L_p for p > 0 and distinct imaginary units
   anticommute (proved; `validate` requires it on all 1200 supports). Removing the integer levels (m on all 1200
   supports, 0 on 161, another integer on 28 supports with 35 occurrences) leaves means between 0.580 and 0.592. The
   levels are the distinct roots, so the fourfold degeneracy does not enter r. A support whose level set leaves fewer
   than three levels defines no ratio and is skipped with its count, which takes the denominator of L2e at n = 5 from
   300 to 298; the predictions did not name that case. **Surprise.** At n = 7 and 8 the means lie 0.011 and 0.007
   below the exploratory means of 1000 literal-seeded supports (2.9 and 2.8 combined standard errors); at n = 6 they
   lie 0.008 above. The exploratory code reproduces this record's r on 60 supports per level to 5e-10, and a
   two-sample Kolmogorov-Smirnov test of the per-support values gives p = 0.75, 0.020, 0.012 and 0.022 at n = 5 to 8
   (both checks exploratory, outside the record); with a Bonferroni factor of 4 for the four levels the smallest is
   0.048. The difference is unexplained; a fresh sample of 1000 supports at n = 7 and 8 decides whether it is a
   fluctuation.
3. **Truncation degree and normalization (L3, holds).** 24 supports at n = 7 to 9, m = 14, 56, 112 and 2^(n-2), k up
   to 3584; J reaches 2622. At k = 3584 the ratio J m^2 / (k lambda) lies between 2.434 and 2.715 and below e on every
   support, 0.001 to 0.037 below the saddle-point constant rho*(s0) / s0 (2.436 to 2.718), which tends to e as s0 =
   lambda / m^2 falls. The normalization ratio J ln(M_1 / lambda) / ln N_J lies in 0.983 to 1.129 at k = 112, 0.993 to
   1.045 at k = 448 and 0.996 to 1.006 at k = 3584 (intervals rounded outward; lambda at its bracket midpoint, which
   moves the ratio by less than 1e-5): N_J = (M_1 / lambda)^J F with |ln F| at most 10.7 on every cell and at either
   bracket end, so |ln F| / J falls from 0.45 at k = 112 (n = 7, m = 112, J = 6) to 0.02 at k = 3584; the truncation
   stops where
   |t_J| s0^J reaches the tolerance. ln N_J / (k lambda / m^2) is at
   least 2.80 (L3d compares ln N_J with the exact upper end of lambda), and M_1 / lambda lies between 0.22 m and 0.45 m.
4. **Second moment of the path sampler (L4, fails in two parts).** At n = 8, two supports each of m = 14 and 28, the
   exact block route gives:

   | m | letters M_1 | difference rank | mu | E[X^2] / (mu N_J^2 4^(-8)) at k = 112 | at k = 224 | at k = 896 |
   |---|---|---|---|---|---|---|
   | 14 | 186 | 7 | 4 | 1.183 (J = 72) | 1.0215 (J = 144) | 1 + 1.3e-7 (J = 580) |
   | 14 | 182 | 8 | 2 | 1.154 (J = 74) | 1.0133 (J = 150) | 1 + 1.6e-8 (J = 606) |
   | 28 | 732 | 8 | 2 | 1.372 (J = 34) | 1.1243 (J = 66) | 1 + 1.9e-4 (J = 270) |
   | 28 | 652 | 8 | 2 | 1.057 (J = 32) | 1.0014 (J = 62) | below 1 + 1e-9 (J = 254) |

   L4b holds: the second moment lies at or above the floor mu N_J^2 4^(-n) and within 13 percent of it at k = 224. L4a
   fails: the fixed-space dimension mu is 4 on the support whose differences p xor p_0 span a space of rank 7 over
   GF(2). L4c fails on the third support, at 1 + 1.9e-4 against the bound 1 + 1e-6. Exploratory follow-up (literal
   seed, outside this record): on nine supports at n = 6 drawn inside subspaces of rank 6, 5 and 4, mu is 2, 4 and 8,
   so mu = 2^(1 + n - rho), rho the rank of the differences, on fourteen supports: these nine, the four of this record
   and the n = 5 support of the self-test (rank 4, mu = 4).

   **Mechanism of mu (lower bound).** On the four supports of L4 the fixed space splits evenly between the block d = 0
   and the block d = 2^(n-1) of the top unit t = e_(2^(n-1)) (`fixed_by_block`). Each letter L_p^T L_q maps e_u to
   plus or minus e_(u xor p xor q), so a diagonal matrix D that is constant on the cosets of the span H of the
   differences commutes with every letter; these D fill 2^(n - rho) dimensions of the block d = 0 (proved). The left
   multiplication L_t commutes with L_0 and L_t and anticommutes with every other L_p: with (a, b)(c, d) = (ac -
   conj(d) b, da + b conj(c)) and t = (0, 1), L_t (c, d) = (-conj(d), conj(c)), and the two orders of L_t L_p differ
   by a sign for p in the lower half and for p = t + e alike (proved from the doubling rule, which gives the `cd_sign`
   table at n = 1 to 7 in the self-test; exhaustive at n = 3 to 7 in the tests, computed). So L_t commutes with each
   letter whose two indices lie on the same side of {0, 2^(n-1)}. A pair across the sides has zero defect, since L_p^T
   = -L_p for p > 0 gives L_0^T L_q + L_q^T L_0 = 0 and L_t^T L_q + L_q^T L_t = -(L_t L_q + L_q L_t) = 0, so no letter
   mixes the sides (`letters_mixing_identity_and_top` is 0 on all four supports). Every L_t D is then fixed and lies
   in the block d = 2^(n-1), and mu >= 2^(1 + n - rho) on every support (proved). Equality holds on the fourteen
   supports (computed) and fails in general: at n = 2 the support {1} gives mu = 16 against 8, and at n = 4 the
   support {1, 10} gives 64 against 16, with fixed vectors in other blocks (computed). The rank does not decide it. [The fixed-space record](../cd-gram-fixed-space/README.md) proves the exact value
   of mu and the condition for equality.
   Exploratory, outside the record: on 2,073 supports at n = 4 to 6, enumerated at fixed strides, mu never falls below
   the bound; at n = 5 it exceeds the bound on 11 of 106 supports of size 8, nine of them of full rank, and on one of
   108 of size 10.

## Consequence

Statements 1 and 3 move the frontier of the word-contraction route. With m = 2n and lambda / m = g(n), the argument
x = k lambda / m^2 is k g(n) / (2n), and J is about 2.7 x. The route costs m^(2J) n, which is subexponential when
J log m = o(n), that is when k = o(n^2 / (g(n) log n)). If g keeps the form a + b ln n above n = 20 and J
stays near 2.7 x above n = 9, both untested, k of order n^2 / log^2 n or more is the regime where that route fails, and
a polynomial k of lower degree leaves it subexponential.
Statement 4 sets the cost of the path sampler: its second moment is mu N_J^2 4^(-n) up to the factor of the table, so
it needs about mu N_J^2 4^(-n) / eps^2 samples for additive error eps, exponential in n only when ln N_J exceeds
n ln 2, and ln N_J is at least 2.8 x on the measured supports. Neither route is a lower bound on any classical
algorithm. **Evidence class:** inference from statements 1, 3 and 4.

## What the record does not decide

- Whether lambda / m is bounded: the levels n = 5 to 20 do not decide it. They reject the saturating form c - d / n
  fitted on n <= 14, and the law of g(n) between ln n and a slow power stays open.
- The cause of the gap-ratio offset against the exploratory sample; which supports give mu = 2^(1 + n - rho) is settled in the fixed-space record.
  The [level-spacing record](../cd-gram-level-spacing/README.md) derives the symmetry class and a fold of the spectrum,
  and models the plateau near 0.584 with a random matrix that is not a proof.
- The second moment above n = 8 and for x much below n, where the identity-reducing words carry the mass.
- Any hardness statement for the one-clean-qubit model: the conjecture below states one with its conditions and
  stays unproved. The [gadget-search record](../cd-gram-gadget-search/README.md) closes one route to a reduction: no
  induced path or cycle of Walsh-size-2 defect operators generates more than g2 at n = 4 to 10, so none reaches so(8)
  on three logical qubits.

## One-clean-qubit conjecture

**Status: hypothesis, retained as a conjecture by the repository owner's decision of 2026-12-24; no proof and no
reduction exist.**

**Conjecture.** For supports S of m basis units at level n, estimating tr T_k(A / m^2) / 2^n to additive error
1 / poly(n) is hard for the one-clean-qubit class DQC1 when three conditions hold together: (i) k is polynomial in n;
(ii) x log m is of order n, x = k lambda / m^2; (iii) the defect rank rho' of S, the GF(2) rank of p xor q over the pairs
of S with a nonzero defect operator ([the fixed-space record](../cd-gram-fixed-space/README.md)), is of order n.

**For.** The two classical routes these records measure turn exponential exactly under (i) and (ii): word contraction
costs m^(2J) n with J about 2.7 x (statement 3), and the path sampler needs about mu N_J^2 4^(-n) / eps^2 samples with
ln N_J at least 2.8 x (statements 3 and 4). The one-clean-qubit model runs physics simulations with no known
efficient classical algorithm (Knill and Laflamme, Phys. Rev. Lett. 81, 5672 (1998)), and related trace problems are
complete or hard for it: estimating Jones polynomials (Shor and Jordan, Quantum Inf. Comput. 8 (2008),
doi:10.26421/qic8.8-9-1), approximating Tr(|A|^p) for a log-local A and p = poly(n), in DQC1 at one accuracy and
DQC1-hard at a somewhat higher one (Cade and Montanaro, TQC 2018, LIPIcs 111, 4), a natural generalization of the
problem that the Lloyd-Garnerone-Zanardi algorithm for topological data analysis solves (Gyurik, Cade and Dunjko, Quantum 6, 855 (2022)) and
estimating normalized Betti numbers (Cade and Crichigno, Quantum 8, 1325 (2024)).

**Against.** Path-integral Monte Carlo estimates normalized Betti numbers in time n^(O(log(1/eps) / sqrt(gamma))), gamma the
spectral gap (Apers, Gribling, Sen and Szabó, Quantum 7, 1202 (2023)); the singular value transformation of a sparse
matrix by a low-degree polynomial dequantizes at constant precision (Gharibian and Le Gall, STOC 2022); and a
dequantization of the Betti-number algorithm shows exponentially large dimension and Betti number necessary and not
sufficient for a superpolynomial advantage (Berry and coauthors, PRX Quantum 5, 010319 (2024)). The hardness results above concern
families that encode arbitrary local Hamiltonians or circuits; these Gram matrices are fixed by n and S, are
sums of letters L_p^T L_q that generate a finite group of signed translations (the fixed-space record), and have operand-dependent quaternionic eigenspaces
(statement 2), and structure of either kind can make a family classically easy.

**Gap and falsifiers.** No source maps one-clean-qubit circuits into Cayley-Dickson Gram instances; that reduction is
the open step. A classical algorithm polynomial in n under (i) to (iii), or an obstruction to circuit gadgets met by
every support, refutes the conjecture. Reading scope: the abstracts and bibliographic records of the eight works
through OpenAlex, with the arXiv abstract of Apers and coauthors for its exponent; their full texts were not read
for this section, so each attribution states what an abstract states.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_moment_levels.py --check docs/evidence/cd-gram-moment-levels/result.json
"$PYTHON" -B -W error scripts/cd_gram_moment_levels.py --self-test
```

`--out` took 567 to 1,096 s with six workers over four runs (3,360 to 3,880 CPU seconds, 1 GB peak memory per
process), and `--check` reproduced the bytes in 741 to 1,083 s with four workers and one BLAS thread per worker.
