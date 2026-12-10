# Predictions and deviation recorded before the runs

Each section below carries one prediction file verbatim, with its recorded UTC time in its first line and the sha256
of the original file. The predictions were written before the runs they test; the exact record of this directory
replays them. The producer's definition of a combiner and of a live kernel is the one stated in each prediction.
The host line of the search prediction names a private machine and is shortened here; the digest is that of the
original text.

## Zero-divisor criterion and octonion identity

Original file PREDICTIONS.md, sha256 69a4be36c616c50afa92b291344fc55917bb6c14d63145224ca7f2cd8b2eb90e.

# Predictions, recorded 2026-12-09T23:45:04.025Z before the exact run

Inputs: integer Cayley-Dickson product (a,b)(c,d) = (ac - conj(d) b, da + b conj(c)), the cd_core doubling; exact rank by
Fraction Gaussian elimination; sympy over Z[a0..a7] for the octonion identity.

P1. Two-term sedenions e_i + s e_j (1 <= i < j <= 15, s = +-1): nullity 4 exactly when i <= 7, j >= 9, j != i + 8
    (84 elements); nullity 0 otherwise (126). Falsifier: any element whose nullity disagrees.
P2. Random integer sedenions a = (p, q) with Re p = Re q = 0, |p|^2 = |q|^2, <p, q> = 0: nullity 4 for every one.
    Each single-condition violation (shift Re p, shift Re q, scale q, add p to q): nullity 0. Falsifier: one disagreement.
P3. Every strictly positive integer vector: nullity 0 (it fails Re p = 0). Falsifier: a positive vector of nullity > 0.
P4. Characteristic polynomial of L^T L for a = e1 + e10: x^4 (x - 2)^8 (x - 4)^4. Falsifier: any other factorization.
P5. Octonions: L_a^T L_a = (a.a) I as a polynomial identity over Z[a0..a7]; hence chi2(L_a x) = |a|^2 chi2(x).
    Falsifier: any nonzero entry of L_a^T L_a - (a.a) I.
P6. Control: A_5 two-term real nullity histogram over 465 unordered pairs (sign +1): 0:171, 4:84, 8:84, 12:126.

## Kernel counts of named combiners

Original file PREDICTIONS-kernel.md, sha256 03a1cde93676419434fec5c57b60c58097f36112f667ba675b618380276115b6.

# Kernel-null count predictions, recorded 2026-12-09T23:54:02.158Z before the run

Definition: inputs E_k = exp(i phi_k), on-axis star phi = 0 (field = all ones). Dark output r: sum_k M_rk = 0.
Near phi = 0 a dark intensity is phi^T H_r phi with H_r = Re(conj(m_r) m_r^T). A kernel observable is a combination
of dark intensities whose quadratic terms cancel; count = (#dark rows) - rank{vec H_r} (exploratory float64, tol 1e-9).

K0 control known-good: 4-input two-stage nuller (3 dark rows orthogonal to ones, then pairwise +-i/sqrt2 splitting
   into 6 outputs): predict 3 kernels. Falsifier: any other count (then the counter is wrong).
K1 control known-bad: bank of pairwise Bracewell couplers (E_k - E_l)/sqrt2: predict 0 kernels.
K2 real L(e1+e10), 16 inputs: predict 0 (outputs are signed pairs).
K3 complex L(e1 + i e3) in A_5, 32 inputs: predict 0 (pairwise couplers by A5-629).
K4 real L((e1 - e10 + e18 + e25)/2) in A_5: rows mix 4 inputs; prediction: undecided, count recorded as found.

## Four-term search

Original file PREDICTIONS-search.md, sha256 b5c9b51137bb6c16e0ff6375989a58c750e84d83460cf73b9203bbce47585904.

# Predictions, recorded 2026-12-09T23:56:36.813Z before the exact replay and the search

Host: the build workstation under WSL (numpy 2.2.6, sympy 1.14.0, scipy 1.17.1; host line shortened for the repository).

R1 exact replay over Q(i) of kernel_count.py and kernel_live.py: K0 6 dark / 3 kernels / 3 live; K1 4/0/0;
   K2 8/2/0; K3 0/0/0; K4 3/0/0; K4b 14/7/4; every live kernel exactly odd (even part identically zero).
   Falsifier: any exact count that differs from the float run.
S1 search over a = e_p + t1 e_q + t2 e_r + t3 e_s in A_5, t in {1,-1,i,-i}: exhaustive over the XOR-closed sets
   (p^q^r^s = 0) and 50,000 seeded draws of general sets. Score: live kernel rank for the on-axis star (all ones).
   Prediction: XOR-closed maximum <= 8 (at most one per 4-input coset block); no operand reaches 24, the count of
   8 copies of the 4-input two-stage design. Falsifier: an XOR-closed operand above 8, or any operand at 24 or more.
   General sets: no prediction; the maximum is recorded as found.
S2 the top operands of S1 are replayed exactly as in R1.

## Exact full run of the search

Original file PREDICTIONS-exact-full.md, sha256 adf4f30490d0289baf7ba7d991e0ae71aa98556907219a7bc8d695efc01ddc5b.

# Prediction, recorded 2026-12-10T00:24:22.616Z before the exact full run

kernel_search_exact.py recomputes every operand of kernel_search_v2.py (the 79,360 XOR-closed and 49,280 general
evaluations, same seed and order) in exact integer arithmetic (numpy int64 Gaussian-integer parts, python-flint
fmpz_mat nullspace and rank). Prediction: the exact live histograms equal the v2 float histograms bin for bin
(XOR-closed 0:70120 1:2184 2:3780 3:672 4:1512 5:336 6:756; general 0:49072 1:188 2:20), so the maxima are 6 and 2.
Falsifier: any bin that differs; each differing operand is listed.

## Closure-phase ceiling and throughput

Original file PREDICTIONS-ceiling-throughput.md, sha256 cbd6f01bef9ac47f7f395067ffe6b0f4fc9fa95aa91403070deed44ea336b045.

# Predictions, recorded 2026-12-10T01:06:22.486Z before the run

C1 ceiling: a generic passive combiner on N inputs whose dark rows span the full complement of the star vector
   (random complex rows orthogonal to ones, 2 * C(N,2) of them) has (N-1)(N-2)/2 live kernels, for N = 4, 5, 6, 8.
   Falsifier: any other count. (Tests the reviewer's closure-phase ceiling on small N; N = 32 gives 465.)
T1 throughput, defined as: scale M by 1 / sigma_max(M) (a passive device), planet field E_k = exp(i theta_k) with
   independent uniform phases; throughput = E[sum over dark rows |m_r . E|^2] / N = (sum over dark rows ||m_r||^2) /
   (N sigma_max^2) exactly, since cross terms average to zero. Reviewer's values: textbook 22 %, complex four-term
   (e1 + i e10 + e18 + i e25)/2 4.3 %. Prediction: my definition may differ; recorded as found, with the definition.
D1 dominance: no four-term operand reaches the 4-input kernel-nuller's 0.75 kernels per input (exact maximum 6/32 =
   0.19); the throughput maximum over operands with at least one live kernel is recorded as found.

## Deviation of the first search

Original file DEVIATION-search.md, sha256 fe88af89ead9ee53e71461b97f4232fb20c4a29156f7405d12ac8d26b5ec2edd.

# Deviation, recorded 2026-12-10T00:20:22.338Z

The exact replay of the float search's top XOR-closed operands, [0, 1, 16, 17] with three phase patterns, reads
live 0 where the float search read live 8. Mechanism: kernel_search.py ranked the response with the relative
threshold 1e-9 * sv[0], so a response that is pure rounding noise (every singular value near 1e-16) counted at full
rank. kernel_search_v2.py uses the absolute threshold 1e-9 (the responses are O(0.1) to O(1) when live, as in
kernel_response.json). The v1 histogram is withdrawn; the v2 run and its exact replay replace it. The predictions in
PREDICTIONS-search.md stand unchanged and are tested on the v2 output.

## QRNG general sample

Recorded 2026-12-10T02:34:02.146Z before the run, and committed before the run.

Inputs: the retained ANU draw docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json, value index 0 (55329), as the seed of
one Python Mersenne Twister generator; 800 four-index subsets of {0..31} drawn with `sample` from all 4-subsets in
`itertools.combinations` order; the subsets with a nonzero XOR kept; all 64 phase patterns per kept subset; the first
50,000 operands. Control: the earlier sample of this record (seed 20261209: 770 sets, 49,280 operands, live histogram
0: 49072, 1: 188, 2: 20), whose result stands unchanged.

Prediction Q1: the maximum live-kernel count over the QRNG sample's operands is at most 2, and under 1 percent of its
operands have any live kernel. Falsifier: any operand with 3 or more live kernels, or a live fraction of 1 percent or
more.
