# Cayley-Dickson combiners as nulling interferometers: exact limits

This record tests, in exact arithmetic, whether left multiplication by a Cayley-Dickson operand makes a useful
kernel-nulling beam combiner. A kernel nuller (Martinache and Ireland 2018, A&A 619, A87,
doi 10.1051/0004-6361/201832847) forms dark outputs that cancel an on-axis star and combines their intensities into
observables that cancel the leading phase-error terms. The record counts dark outputs, kernels and live kernels of
sedenion and A_5 combiners, searches the four-term A_5 operands exhaustively on the XOR-closed index sets, and compares
the best operands with the textbook four-input design and with the closure-phase ceiling. All values are exact
integers or rationals; the one algebraic exception (336 irrational throughputs) is enclosed by certified intervals.

## Mechanism and invariant

A combiner is the matrix M = L_a of left multiplication by an operand a of A_n (n = 4 or 5, dimension 16 or 32),
with one input per column and one output per row; a Gaussian-integer operand gives M = Re + i Im, built as
Re L(a_re) + i Re L(a_im) from `cd_core.left_mult_matrix_exact`. Counts and throughput are invariant under a
scalar multiple of the operand, so operands with denominators (the real four-term operand with coefficient 1/2) run at
the integer scale. The on-axis star is the all-ones input.

- A dark row r has sum_k M_rk = 0 and a nonzero row.
- Near the star a dark intensity is a quadratic form in the input phases with matrix Re(conj(m_r) m_r^T). A kernel is a
  combination w of dark intensities that cancels every quadratic term: w lies in the nullspace of the stacked
  flattened matrices Re(conj(m_r) m_r^T).
- The response of a kernel is sum_r w_r conj(m_rk) m_rl. Its real part vanishes by construction, so every kernel is odd
  in the phases (checked again for each named combiner by exact evaluation at 40 Gaussian-integer phase vectors and their conjugates). A live
  kernel has a nonzero response; the live count is the rank of the kernels' responses (real and imaginary parts).
- Throughput is (sum over dark rows of ||m_r||^2) / (N sigma_max(M)^2): the planet-light share that reaches the dark
  rows for phase-incoherent inputs after the passive scaling 1 / sigma_max(M). sigma_max^2 is the largest eigenvalue of
  M^H M, the largest root of the characteristic polynomial of its real symmetric embedding. A linear factor gives the
  root exactly; an irreducible factor of higher degree gives an interval of width 10^-12 by sympy's real-root
  isolation.

Four invariants carry the conclusions.

1. Sedenion zero divisors. For a = (p, q) of A_4 with octonion halves, L_a has nullity 4 exactly when
   Re p = Re q = 0, |p|^2 = |q|^2 and <p, q> = 0, and nullity 0 on every tested element that fails one condition.
   Evidence class: exact finite check, not a proof.
2. Octonion identity. L_a^T L_a = (a . a) I over Z[a0..a7] (residual identically zero after sympy expansion; the
   symbolic matrix equals `cd_core` at 12 integer points). A per-pixel octonion product therefore rescales the chi-squared
   detection image by |a|^2 and changes no detection. Evidence class: exact symbolic identity.
3. Live kernels of a combiner lie in the antisymmetric forms on the span of its dark rows, which lies in the
   (N - 1)-dimensional complement of the star. The live count is therefore at most (N - 1)(N - 2)/2, the closure-phase
   count. The fixed integer combiner of this record (rows b_a + i b_b and b_a - i b_b, a < b, b_a = e_a - e_(N-1))
   attains it. Evidence class: the bound is a dimension count; the attainment is exact for N = 4, 5, 6, 8, 12, 32.
4. Four-term operands. For operands e_p + t1 e_q + t2 e_r + t3 e_s of A_5, t in {1, -1, i, -i}, the live count never
   exceeds 6 and throughput never exceeds 1/4 on the searched sets.

### Computation

The search runs on sparse rows (each row of M has one entry per operand term). With A the even and B the odd response
coefficients of the dark rows, the kernels are the left nullspace of A and the live count is rank [A | B] - rank A,
because the odd part of a row combination w^T B ranges over that many dimensions once w^T A = 0. M^H M splits over the
column classes that the rows join, and its largest eigenvalue is the largest over the classes. Complex conjugation of the
operand negates B and conjugates M^H M, so conjugate phase patterns share one evaluation. The dense nullspace route of the
first version, kept in the producer as `analyze` and checked against the sparse route in the tests and the self-test,
gave the same histograms bin for bin (the sections of the earlier record differ only in the added QRNG fields).

### Results

| Quantity | Value |
|---|---|
| Two-term sedenions e_i + s e_j (105 pairs, 2 signs = 210 elements) | nullity 4: 84, nullity 0: 126, criterion disagreements 0 |
| 200 integer points meeting all four conditions | nullity 4 for every point |
| Each single-condition violation (Re p shifted, Re q shifted, q scaled, q = p, q + p), 200 points each | nullity 0 for every point |
| 300 strictly positive integer vectors | nullity 0 for every vector |
| Gram polynomial of L(e1 + e10) | x^4 (x - 2)^8 (x - 4)^4 |
| A_5 two-term nullity histogram over 465 pairs | 0: 171, 4: 84, 8: 84, 12: 126 |
| Octonion identity residual | 0 nonzero entries of 64 |
| Textbook two-stage four-input nuller (dark / kernels / live) | 6 / 3 / 3, throughput 3/4 |
| Pairwise Bracewell bank, 8 inputs | 4 / 0 / 0 |
| Real L(e1 + e10), A_4 | 8 / 2 / 0 |
| Complex L(e1 + i e3), A_5 | 0 / 0 / 0 |
| Real L((e1 - e10 + e18 + e25)/2), A_5 | 3 / 0 / 0 |
| Complex L((e1 + i e10 + e18 + i e25)/2), A_5 | 14 / 7 / 4, throughput 7/48 |
| Fixed generic combiner, live count at N = 4, 5, 6, 8, 12, 32 | 3, 6, 10, 21, 55, 465 (each equals (N - 1)(N - 2)/2) |
| XOR-closed search: 1,240 index sets, 79,360 operands | live 0: 70120, 1: 2184, 2: 3780, 3: 672, 4: 1512, 5: 336, 6: 756; maximum 6 |
| General sample, Mersenne Twister seed 20261209: 770 retained index sets, 49,280 operands | live 0: 49072, 1: 188, 2: 20; maximum 2 |
| General sample, QRNG seed: 768 retained index sets, 49,152 operands | live 0: 48936, 1: 196, 2: 20; maximum 2; 216 operands (0.44 percent) with a live kernel |
| Operands with a live kernel (XOR-closed) | 9,240: 8,904 with rational throughput, 336 with irrational throughput |
| Maximum throughput among them | 1/4, attained by 588 operands, 6 live kernels at best (for example [1,2,17,18] with phases i, i, 1, or [2,10,18,26] with i, i, 1) |
| Largest irrational throughput | below 0.119364379 |
| Throughput range at 6 live kernels | 7/32 to 1/4 |

**QRNG sample against its prediction.** The prediction recorded and committed before the run ([predictions.md](predictions.md), last section) is: maximum live count at most 2 and under 1 percent of operands with a live kernel; falsified by any operand with 3 or more live kernels or a live fraction of 1 percent or more. The exact run gives maximum 2 and 216 of 49152 operands (0.44 percent) with a live kernel, so the prediction holds and its falsifier does not fire. The Mersenne Twister sample gives 208 of 49280 (0.42 percent) and the same maximum.

The live kernels per input are 6/32 = 3/16 = 0.1875 for the best four-term operand, against 3/4 for the textbook
four-input design (0.75 per input) and the closure-phase ceiling of 465 at N = 32 (14.5 per input at the combiner
level). The best throughput among live operands is 1/4, against 3/4 for the textbook design.

The throughput of this record and the external review's differ by a common factor. The review measured 22 % for the
textbook design and 4.3 % for the complex four-term operand, a ratio of 5.1; this record gives 3/4 and 7/48, a ratio of
36/7 = 5.14, within the rounding of the reported percentages.

**Conclusion.** The Cayley-Dickson combiners give real kernel outputs, but at most 6 live kernels from 32 outputs
(0.19 per input) and at most 1/4 throughput among live operands on the searched sets, against 0.75 per input and 3/4
for the textbook four-input design, and a 465-kernel closure-phase ceiling at N = 32. No searched operand beats the
textbook design on either measure.

## Validation

Every command runs from the repository root on a machine with python-flint, numpy and sympy; arithmetic is integer and
rational, so the result carries no platform dependence. A check on the compute host with four `parallel.py` workers
and one BLAS thread each measured these times.

| Command | Result |
|---|---|
| `"$PYTHON" -B -W error scripts/cd_astro_nulling.py --check docs/evidence/cd-astro-nulling/result.json` | exit 0, 9 s with four workers |
| `"$PYTHON" -B -W error scripts/cd_astro_nulling.py --self-test` | exit 0, 1.4 s; calibration on the textbook and Bracewell combiners, six mutation controls |
| `"$PYTHON" -B -W error -m pytest -q tests/test_cd_astro_nulling.py` | 35 passed |
| `"$PYTHON" -B -W error -m pytest -q tests/test_cli_record_checks.py -k cd_astro` (a row of gate `core-record-check-09`, one worker) | exit 0, 21 s |
| `"$PYTHON" -B -W error -m pytest -q tests/test_cli_self_tests.py -k cd_astro` (a row of gate `core-self-test-09`) | exit 0, 1 s |
| `"$PYTHON" ci/pinned_tool.py ruff format --target-version py313 --check`, `ruff check` and `mypy` on the producer and the test | pass |
| `"$PYTHON" scripts/check_markdown_links.py` | pass |

The mutation controls are a flipped product sign (octonion identity must fail), a flipped basis-action sign (nullity 4
must fail), the criterion without orthogonality (must disagree), a perturbed dark row (the dark count must change),
a rescaled bright row (throughput must change) and a changed record (the byte comparison must fail). The producer reads
the product only through `cd_core.left_mult_matrix_exact`, and `--check` recomputes the whole record and compares
bytes. The earlier float64 exploratory runs gave the same histograms bin for bin; the float run's threshold bug is
recorded below.

The element count of the two-term sedenion check is 210 (105 unordered index pairs, two signs); the 84 and 126 counts
of the prediction add to 210.

## Evidence

| File | sha256 |
|---|---|
| `result.json` | bc766da2af6713cd902c6963cf3b232c50a2963ded91a5b96c91821ac9816967 |
| `general_sample.json` | 5e4fe4fdb652faff576fc4884926b6c1b91b543acc400be7d8a07510d31e6d01 |
| `general_sample_qrng.json` | a5187fcbd6250a406ea55ba90ae3307d7a009882cc0c67f3fb51ee7a7bf6f5e9 |
| `docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json` (seed of the QRNG sample) | ffd901aba8f3fa2d132762a2a219b1c22b66cd7286f494580b7d448f656cc2dd |
| `scripts/cd_astro_nulling.py` | 7c66d633120902729e28de2e1d2787ae9c7a23c77a530e10dd1806eed2dfb883 |
| `tests/test_cd_astro_nulling.py` | f554ec4da518c7e733225bb8ee644ddbef96c6df5a6ceaa4bed572fc68b38e58 |

[predictions.md](predictions.md) carries the five prediction files, the deviation and the QRNG-sample prediction with their recorded times:

| Original file | sha256 |
|---|---|
| PREDICTIONS.md | 69a4be36c616c50afa92b291344fc55917bb6c14d63145224ca7f2cd8b2eb90e |
| PREDICTIONS-kernel.md | 03a1cde93676419434fec5c57b60c58097f36112f667ba675b618380276115b6 |
| PREDICTIONS-search.md | b5c9b51137bb6c16e0ff6375989a58c750e84d83460cf73b9203bbce47585904 |
| PREDICTIONS-exact-full.md | adf4f30490d0289baf7ba7d991e0ae71aa98556907219a7bc8d695efc01ddc5b |
| PREDICTIONS-ceiling-throughput.md | cbd6f01bef9ac47f7f395067ffe6b0f4fc9fa95aa91403070deed44ea336b045 |
| DEVIATION-search.md | fe88af89ead9ee53e71461b97f4232fb20c4a29156f7405d12ac8d26b5ec2edd |

The exploratory scratch producers that this record ports, none of them tracked: `exact_replay.py`
975ff3cba7bf31af7052a3136231edc7421ea2402d5e7261cc4f462967fa6a6a, `kernel_search_exact.py`
8aa010296e87ff688c6a3be3d2772a3addca6f1847f0465bd010a1c24da3e417, `ceiling_throughput.py`
dfd620b9237f13251601c5ec7d48d69c148c56fad1bfa9195950392482d3a758; their outputs `exact_full.json`
f5b92b932dc427b8527022e500346399707429aa438604ee87ec2c90385a30c3, `ceiling_throughput.json`
ab059b20c2cf0ac38d3f7c907f0ef2aed17df56761936c5dff1639888c5f3a55 and `result.json`
9b1bbb714285146556f81012c5b7e9925da38acb46591e6bca45d4dd971761ee.

**Deviation.** The first float search read live 8 for the XOR-closed operand [0, 1, 16, 17] where the exact replay reads 0.
The float run ranked the response with a threshold relative to its largest singular value, so a response of pure
rounding noise counted at full rank. The absolute threshold of the second float run and this exact record agree, and the
first histogram is withdrawn ([predictions.md](predictions.md), last section).

**Where this record departs from the exploratory runs.**

- The 200 integer points and 300 positive vectors of the exploratory run came from a seeded generator. This record
  enumerates them deterministically (entries -2..2 in lexicographic order, evenly spaced; a fixed integer formula for the
  positive vectors), so the only seed in the producer is the QRNG-allocated one below.
- The exploratory single-condition violation "q plus p" also changes the norm; this record adds the cleaner "q = p",
  which breaks orthogonality alone. Both give nullity 0.
- The general sample of 770 index sets is retained as data in `general_sample.json`. The exploratory run drew 800
  four-subsets of {0..31} with Python's Mersenne Twister, seed 20261209, and kept the 770 with a nonzero XOR; the file holds
  those 770 sets in draw order. The seed is an identifier of that retained draw and is not a QRNG value; the record
  keeps the file unchanged.
- A second general sample, `general_sample_qrng.json`, follows the repository's seed route: one Mersenne Twister
  generator seeded with value 55329, index 0 of the retained ANU draw docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json
  (allocation row of docs/evidence/qrng_seeds/allocations.json for `scripts/cd_astro_nulling.py`), draws 800 four-subsets,
  keeps the 768 with a nonzero XOR and runs all 64 phase patterns each (49152 operands, below the 50,000 cap).
  `"$PYTHON" scripts/cd_astro_nulling.py --draw-sample PATH` regenerates the file, and `--check` requires the retained file to equal
  that draw.
- The fixed generic combiner replaces the exploratory random complex rows. Its live count equals the closure-phase count
  at every tested N, so the construction attains the dimension bound.
- The throughput of 336 operands is irrational (for example [1,2,24,27] with phases i, 1, i has sigma_max^2 = 6 + 2 sqrt 5);
  the record encloses it and shows that its upper bound, 0.119364379, lies below the rational maximum 1/4.

**Citations.** The kernel-nulling definition is Martinache and Ireland 2018, A&A 619, A87,
doi 10.1051/0004-6361/201832847. Two corrections from the cross-session review of 2026-12-10 apply (corrections taken
from the review, not re-opened in this record): doi 10.1051/0004-6361/202346118, "High-contrast detection of
exoplanets with a kernel-nuller at the VLTI", is a study of the astrophysical potential of a VLTI kernel nuller
(38 targets), not an on-sky detection; and arXiv 2602.23946 (Hypercomplex Phase Retrieval) overlaps arXiv 2310.17660,
so the earlier paper is the one to cite. The closure-phase count (N - 1)(N - 2)/2 comes from the arbitrary-aperture
kernel-nuller construction named in that review; this record derives the bound from the dimension count above.

## Residual risk

- The search covers four-term operands with leading coefficient 1 and phases in {1, -1, i, -i}: the exhaustive
  XOR-closed family and one retained general sample. A live count above 6 or a throughput above 1/4 outside these
  families stays open; the claim "no operand beats the textbook design" holds on the searched sets.
- The first general sample (seed 20261209) is a retained draw from a Mersenne Twister seed that is not a quantum-random
  value; the QRNG sample answers that by drawing again through the seed route. Both samples cover about 770 of the 35,960
  four-subsets.
- Throughput assumes phase-incoherent planet light and the passive scaling 1 / sigma_max(M); another definition of
  throughput changes the values by a common factor on the compared designs (as the review's percentages show), and
  could change the ordering only if it weights outputs unequally.
- The kernel definition is the quadratic-phase cancellation at the on-axis star with the all-ones field. Combiners
  that put the star on a nonuniform field, or that use amplitude as well as phase kernels, fall outside it.
- The sedenion criterion is checked on finite sets (210 two-term elements, 200 points, six violation families) and is
  not proved here.
- The upper bound on live kernels (N - 1)(N - 2)/2 is a dimension count over the real quadratic and odd response
  forms; the retained exhaustive search is evidence on the A_5 family and does not extend the bound.
