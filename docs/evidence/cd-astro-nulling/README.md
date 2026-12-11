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

1. Sedenion zero divisors. For a nonzero a = (p, q) of A_4 with octonion halves, L_a has nullity 4 exactly when
   Re p = Re q = 0, |p|^2 = |q|^2 and <p, q> = 0, and nullity 0 on every tested element that fails one condition.
   The zero vector has nullity 16 and falls outside the criterion. Evidence class: published theorem (Biss, Dugger and
   Isaksen, arXiv math/0511691, Proposition 12.1 for the zero-divisor condition and Corollary 11.2 with Theorem 9.8
   for the annihilator dimension 4, on real coordinates in the index convention of `cd_core`; see
   [the source note](../../notes/math-0511691.md)), checked here on finite sets (exact nullities, zero disagreements).
   The record proves nothing beyond the finite sets.
2. Octonion identity. L_a^T L_a = (a . a) I over Z[a0..a7] (residual identically zero after sympy expansion; the
   symbolic matrix equals `cd_core` at 12 integer points). A per-pixel octonion product therefore rescales the
   unweighted (or whitened) squared norm of the detection image by |a|^2, and with a spatially constant |a| and a
   threshold scaled by |a|^2 it changes no detection. The conclusion stops there: a weighted chi-squared changes
   (a = e1 sends e0 to e1, so with weights 1 and 4 the statistic goes from 1 to 4), and a spatially varying a, a matched
   filter, per-band thresholds or color cuts fall outside it. Evidence class: exact symbolic identity for L^T L; the
   detection statement carries the scope above.
3. Live kernels of a combiner lie in the antisymmetric forms on the span of its dark rows, which lies in the
   (N - 1)-dimensional complement of the star. The live count is therefore at most (N - 1)(N - 2)/2, the closure-phase
   count. The fixed integer combiner of this record (rows b_a + i b_b and b_a - i b_b, a < b, b_a = e_a - e_(N-1))
   attains it. Its passive throughput is 2(N - 1)/N^2 (sigma_max^2 = 2N(N - 2)), 31/512 at N = 32, so it attains the kernel
   ceiling at low throughput; the producer computes the throughput exactly for N = 4, 5, 6, 8, 12, 32 and equals that
   formula in each. Evidence class: the bound is a dimension count; the attainment is exact for N = 4, 5, 6, 8, 12, 32.
4. Four-term operands. For operands e_p + t1 e_q + t2 e_r + t3 e_s of A_5, t in {1, -1, i, -i}, the live count never
   exceeds 6 on the XOR-closed family and on the two general samples (maximum 2 there). The throughput maximum 1/4
   belongs to the exhaustive XOR-closed family alone, the one search that computes throughput. Throughput of non-XOR
   sets and complex coefficients outside {1, -1, i, -i} stay open.

### Predicate on 12000 integer samples

[scripts/cd_sedenion_nullity_predicate.py](../../../scripts/cd_sedenion_nullity_predicate.py) writes
[predicate_result.json](predicate_result.json) from the prediction [predictions-predicate.md](predictions-predicate.md),
and extends invariant 1 without changing the bytes of the records above. It draws 2000 integer vectors of A_4 in each of
six classes from a fixed seed and computes the exact rank over Q of the integer matrices of L_a and of R_a under
`cd_core`.

| class | samples | left nullity | right nullity | predicate true |
|---|---|---|---|---|
| predicate true (entries in -2..2, rejection sampling, not deduplicated) | 2000 | 4 at 2000 | 4 at 2000 | 2000 |
| Re p nonzero, the other three conditions hold | 2000 | 0 at 2000 | 0 at 2000 | 0 |
| Re q nonzero, the other three conditions hold | 2000 | 0 at 2000 | 0 at 2000 | 0 |
| \|p\| differs from \|q\|, the other three hold | 2000 | 0 at 2000 | 0 at 2000 | 0 |
| <p, q> nonzero, the other three hold | 2000 | 0 at 2000 | 0 at 2000 | 0 |
| uniform entries in -3..3 | 2000 | 0 at 2000 | 0 at 2000 | 0 |

- The controls e_1 + e_10 (nullity 4) and e_1 (nullity 0) hold on both sides, and the predicate has no mismatch and no
  nullity outside {0, 4}.
- The right nullity equals the left nullity on every sample. Evidence class: exact rank on finite sets; no derivation
  of the symmetry enters, and the record proves nothing beyond the 12000 samples.
- Each sample set is bound by the sha256 of its int64 bytes, so a replay detects a changed draw, and the record counts
  per class the samples that hold each of the four conditions (all four in the predicate class, all but the violated one
  in each violation class), which the verdicts check. The five structured classes draw each entry as zero with
  probability 0.55 and otherwise uniformly in -2..2 and reject the zero vector. The seed is its own QRNG value (draw
  2026-11-28T081947Z, index 301).
- Replay: `"$PYTHON" -B -W error scripts/cd_sedenion_nullity_predicate.py --check docs/evidence/cd-astro-nulling/predicate_result.json`
  (gate `core-cd-sedenion-nullity-predicate`, about 2 seconds).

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
| 300 distinct strictly positive integer vectors | nullity 0 for every vector |
| Gram polynomial of L(e1 + e10) | x^4 (x - 2)^8 (x - 4)^4 |
| A_5 two-term nullity histogram over 465 pairs | 0: 171, 4: 84, 8: 84, 12: 126 |
| Octonion identity residual | 0 nonzero entries of 64 |
| Textbook two-stage four-input nuller (dark / kernels / live) | 6 / 3 / 3, throughput 3/4 |
| Pairwise Bracewell bank, 8 inputs | 4 / 0 / 0 |
| Real L(e1 + e10), A_4 | 8 / 2 / 0 |
| Complex L(e1 + i e3), A_5 | 0 / 0 / 0 |
| Real L((e1 - e10 + e18 + e25)/2), A_5 | 3 / 0 / 0 |
| Complex L((e1 + i e10 + e18 + i e25)/2), A_5 | 14 / 7 / 4, throughput 7/48 |
| Fixed generic combiner, live count at N = 4, 5, 6, 8, 12, 32 | 3, 6, 10, 21, 55, 465 (each equals (N - 1)(N - 2)/2); throughput 2(N - 1)/N^2 each (31/512 at N = 32) |
| XOR-closed search: 1,240 index sets, 79,360 operands | live 0: 70120, 1: 2184, 2: 3780, 3: 672, 4: 1512, 5: 336, 6: 756; maximum 6 |
| General sample, Mersenne Twister seed 20261209: 770 retained index sets, 49,280 operands | live 0: 49072, 1: 188, 2: 20; maximum 2 |
| General sample, QRNG seed: 768 retained index sets, 49,152 operands | live 0: 48936, 1: 196, 2: 20; maximum 2; 216 operands (0.44 percent) with a live kernel |
| Operands with a live kernel (XOR-closed) | 9,240: 8,904 with rational throughput, 336 with irrational throughput |
| Maximum throughput among them | 1/4, attained by 588 operands, 6 live kernels at best (for example [1,2,17,18] with phases i, i, 1, or [2,10,18,26] with i, i, 1) |
| Largest irrational throughput | below 0.119364379 |
| Throughput range at 6 live kernels | 7/32 to 1/4 |

**QRNG sample against its prediction.** The prediction recorded and committed before the run ([predictions.md](predictions.md), section "QRNG general sample") is: maximum live count at most 2 and under 1 percent of operands with a live kernel; falsified by any operand with 3 or more live kernels or a live fraction of 1 percent or more. The exact run gives maximum 2 and 216 of 49152 operands (0.44 percent) with a live kernel, so the prediction holds and its falsifier does not fire. The Mersenne Twister sample gives 208 of 49280 (0.42 percent) and the same maximum.

The live kernels per input are 6/32 = 3/16 = 0.1875 for the best four-term operand, against 3/4 for the textbook
four-input design (0.75 per input) and the closure-phase ceiling of 465 at N = 32 (14.5 per input at the combiner
level). The best throughput among live operands is 1/4, against 3/4 for the textbook design.

**Comparison of the throughput figures.** Throughput is the mean dark-port share for independent unit phases
(E[E E^H] = I). The textbook unit uses 7 outputs for 4 inputs and its bright row costs nothing (M^H M = 16 I). The
32-output operand [2,10,18,26] with phases i, i, 1 has 16 dark rows, of which 4 lie in column blocks with no live
kernel (8 blocks of 2 rows; 6 live kernels in total). Its dark power is 64 and sigma_max^2 = 8, throughput 1/4 (the
largest eigenvalue of M^H M is 8 with the bright rows included and with the dark rows alone, measured exactly). The
textbook design leads per dark output (3/6 against 6/16 live kernels) and per output (3/7 against 6/32). The external
review's percentages (22 % and 4.3 %) are not reproduced by this record's definition and are not used.

**Conclusion.** The Cayley-Dickson combiners give real kernel outputs, but at most 6 live kernels from 32 outputs
(0.19 per input) and at most 1/4 throughput among live operands of the exhaustive XOR-closed family (the one search that computes
throughput), against 0.75 per input and 3/4
for the textbook four-input design, and a 465-kernel closure-phase ceiling at N = 32. No searched operand beats the
textbook design on live kernels per input, and none of the XOR-closed family beats it on throughput.

### Six- and eight-term extension

[predictions-extension.md](predictions-extension.md) fixed four predictions before the exhaustive runs of
`scripts/cd_astro_nulling_extension.py`, which reuses this record's exact counts and throughput enclosure unchanged
and writes [extension_result.json](extension_result.json). Each family is exhaustive. Each conjugation class is
evaluated once and weighted by its size: 1 for a real phase pattern, 2 for a complex one.

| Family | Index sets | Operands | Operands with a live kernel | Maximum live | Best throughput among live operands |
|---|---|---|---|---|---|
| Six terms, index XOR 0 | 27,776 | 28,442,624 | 0 | 0 | none |
| Eight terms, cosets of a 3-dimensional subspace of F_2^5 | 620 | 10,158,080 | 148,890 | 8 (252 operands) | 3/8 (exact; live count 6) |
| Eight textbook four-input nullers, 56 outputs | - | - | - | 24 | 3/4 |
| 32-output Hadamard unitary (module docstring) | - | - | - | 15 | 31/32 |

- E1 holds: no six-term operand has a live kernel, so its share is 0, under the 1% bound.
- E2 holds: the eight-term maximum is 8, at most 12.
- E3 holds: no operand reaches 24 live kernels or exceeds throughput 3/4. Per input the best family gives 8/32 = 1/4
  live kernels, a third of the textbook 3/4.
- E4 misses: the best eight-term throughput is 3/8, at index set {1, 2, 9, 10, 17, 18, 25, 26} with phases
  (1, -i, i, -1, -1, i, -i, 1), above the four-term maximum 1/4 that E4 named. That operand has 24 dark rows, 12
  kernels and 6 live kernels, the same counts on the sparse and the dense path. The miss refutes E4 alone; the operand
  still has half the textbook throughput and a quarter of its live kernels.

The record keeps the largest lower and the largest upper throughput endpoint apart, since enclosures of different
operands can overlap, and reads a threshold prediction as `inconclusive` when the two straddle it. Here both
endpoints equal 3/8. None of the 84 operands at 3/8 exceeds 6 live kernels, so no operand reaches the throughput
maximum and the live maximum at once.

**Why six terms carry no kernel.** The diagonal of the even response is the F_2^5 convolution of the dark-row
weights with the support indicator, since every occupied entry has modulus 1. Each Walsh eigenvalue of that
convolution is 6 - 2m, with m the count of support points on which the character is -1. Index XOR 0 makes m even, so
each eigenvalue is one of 6, 2, -2, -6, the convolution is invertible and only zero weights solve the kernel
equation. The proof covers every equal-modulus support of size 2 mod 4 with XOR 0; the exhaustive run is its check.
A six-term set with nonzero XOR, or unequal moduli, escapes the argument and is outside this search.

**Block structure of the eight-term optimum.** XOR with 1 maps {1, 2, 9, 10, 17, 18, 25, 26} onto the subspace
spanned by 3, 8 and 16. A support s + H sends each input coset q + H to the output coset q + s + H, so a row
permutation splits the 32 x 32 matrix into four 8 x 8 blocks: live counts add across blocks, and the largest Gram
eigenvalue is the largest block's.

Scope: four, six and eight terms with coefficients in {1, -1, i, -i}, the four-term families above, six-term sets
with index XOR 0 and eight-term cosets. Six-term sets with nonzero XOR, non-coset eight-term sets, other term counts
and other coefficient sets are untested. The textbook bank is the per-unit benchmark; the Hadamard unitary shows
that a lossless 32-output combiner exceeds every searched Cayley-Dickson operand on both measures.

## Validation

Every command runs from the repository root on a machine with python-flint, numpy and sympy; arithmetic is integer and
rational, so the result carries no platform dependence. A check on the compute host with four `parallel.py` workers
and one BLAS thread each measured these times.

| Command | Result |
|---|---|
| `"$PYTHON" -B -W error scripts/cd_astro_nulling.py --check docs/evidence/cd-astro-nulling/result.json` | exit 0, 9 s with four workers |
| `"$PYTHON" -B -W error scripts/cd_astro_nulling.py --self-test` | exit 0, 1.4 s; calibration on the textbook and Bracewell combiners, six mutation controls |
| `"$PYTHON" -B -W error -m pytest -q tests/test_cd_astro_nulling.py` | 35 passed |
| `"$PYTHON" -B -W error -m pytest -q tests/test_cli_record_checks.py -k group10` (gate `core-record-check-10`, one worker) | exit 0, 21 s |
| `"$PYTHON" -B -W error scripts/cd_astro_nulling_extension.py --check docs/evidence/cd-astro-nulling/extension_result.json` (gate `core-cd-astro-nulling-extension-check`, all workers) | exit 0, 251 s with 32 workers at load average 64; through `ci/run_gates.py --gates core-cd-astro-nulling-extension-check`, PASS in 254.5 s on 32 workers (3,824 CPU seconds) |
| `"$PYTHON" -B -W error scripts/cd_astro_nulling_extension.py --self-test` | exit 0, 0.8 s; family sizes, orbit coverage, a non-affine mutant, the four-term maximum, the 3/8 witness sparse against dense, a straddling verdict, both baselines |
| `"$PYTHON" -B -W error -m pytest -q tests/test_cd_astro_nulling_extension.py` | 11 passed |
| `"$PYTHON" -B -W error -m pytest -q tests/test_cli_self_tests.py -k cd_astro` (rows of gate `core-self-test-09`) | exit 0, 1.7 s for both rows |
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
| `result.json` | 39cd6e3a09e0c083a6999c9c5ddc95678937323bfdc4297daf4d5e556a160629 |
| `general_sample.json` | 5e4fe4fdb652faff576fc4884926b6c1b91b543acc400be7d8a07510d31e6d01 |
| `general_sample_qrng.json` | a5187fcbd6250a406ea55ba90ae3307d7a009882cc0c67f3fb51ee7a7bf6f5e9 |
| `docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json` (seed of the QRNG sample) | ffd901aba8f3fa2d132762a2a219b1c22b66cd7286f494580b7d448f656cc2dd |
| `scripts/cd_astro_nulling.py` | e082dfcc7334493d6ddc76f2497b38e2912d956a6d603978094bb1d4501d6809 |
| `tests/test_cd_astro_nulling.py` | 238476c185f513b5992d39d3a1cfe257b3b5b68447095d284b45df844d9dc8ac |
| `extension_result.json` | 446ab0a7d772cd4c9d49c5abc2b1d4225d03a5728b31ecce5783fc0b7467e0aa |
| `scripts/cd_astro_nulling_extension.py` | 28ce8566884762fe52d1337250744459aa55270620ed95ea292c8427d48f03bd |
| `tests/test_cd_astro_nulling_extension.py` | 50b686559bc6e7a53329907b0d9c0041d2de197d0e48be231ef796037d2fbabf |
| `predictions-extension.md` | 64dcebeceb7f39ee8c4fd783b6a20fc5d26d2c4f5195770d9b37464257fa765b |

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
first histogram is withdrawn ([predictions.md](predictions.md), section "Deviation of the first search").

**Where this record departs from the exploratory runs.**

- The 200 integer points and 300 positive vectors of the exploratory run came from a seeded generator. This record
  enumerates them deterministically (orthogonal equal-norm pairs of vectors with entries -2..2, taken from evenly
  spaced positions of the whole cube, so the first coordinate takes each value of -2..2 about 40 times; 300 distinct
  vectors from a fixed integer formula whose first three entries encode the index in base 9), so the only seed in the
  producer is the QRNG-allocated one below.
- Prediction timing. Predictions 1 to 6 of [predictions.md](predictions.md) entered git with the first result, so
  their pre-run timing rests on the scratch file digests recorded there; the QRNG prediction Q1 was committed before
  its run (commit 5aea8dd5e). Two predictions missed: K2 predicted 0 kernels and the exact result is 2 kernels with 0
  live (a miss on the kernel count, none on the live count); C1 predicted random complex rows and the record uses the
  fixed integer construction.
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
so the earlier paper is the one to cite. The arbitrary-aperture construction is Laugier, Cvetojevic and Martinache 2020,
"Kernel nullers for an arbitrary number of apertures", A&A 642, A202, doi 10.1051/0004-6361/202038866 (arXiv 2008.07920).
Its Sect. 4.2 reports that the largest number of independent kernel nulls it obtained for a non-redundant array always
equaled the number of independent closure phases, (N - 1)(N - 2)/2, an observation from its designs (10 kernel nulls
for its six-input combiner) and not a proof; this record derives the bound from the dimension count above.

## Residual risk

- The search covers operands with leading coefficient 1 and phases in {1, -1, i, -i}: four terms (the exhaustive
  XOR-closed family and two retained general samples), six terms with index XOR 0 and eight-term cosets. The best
  searched values are 8 live kernels and throughput 3/8, both from eight-term cosets. Six-term sets with nonzero XOR,
  non-coset eight-term sets and four-term sets outside the XOR-closed family (whose throughput is uncomputed) stay
  open; the claim "no operand beats the textbook design" holds on the searched sets and the measure each computes.
- The first general sample (seed 20261209) is a retained draw from a Mersenne Twister seed that is not a quantum-random
  value; the QRNG sample answers that by drawing again through the seed route. Both samples cover about 770 of the 35,960
  four-subsets.
- Throughput assumes phase-incoherent planet light and the passive scaling 1 / sigma_max(M). The ordering of the
  compared designs holds for that incoherent mean only. A coherent field changes it: for E_x = (-1)^bit4(x), dark row
  16 of L(e2 + i e10 + i e18 + e26) carries 2 + 2i (measured exactly), so a dark port of the 32-output operand receives
  light that an incoherent mean averages away.
- The kernel definition is the quadratic-phase cancellation at the on-axis star with the all-ones field. Combiners
  that put the star on a nonuniform field, or that use amplitude as well as phase kernels, fall outside it.
- The sedenion criterion is the published theorem of invariant 1; this record checks it on finite sets (210 two-term
  elements, 200 points, six violation families) and does not re-prove it.
- The upper bound on live kernels (N - 1)(N - 2)/2 is a dimension count over the real quadratic and odd response
  forms; the retained exhaustive search is evidence on the A_5 family and does not extend the bound.
