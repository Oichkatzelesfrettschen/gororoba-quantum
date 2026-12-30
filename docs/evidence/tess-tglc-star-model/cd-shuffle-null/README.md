# Cayley-Dickson shuffle null for the shift-and-stack search

A CCD-level test compares the largest of the 64 forward core maxima with the largest of M null core maxima. When
all 64 + M maxima are jointly exchangeable with a unique winner, the forward maximum is the largest with chance 64/(64 + M): 0.5 at M = 64, the
reversed pass alone. A program-wide chance of 0.05 over 8 tests sets 64/(64 + M) = 0.05/8, so M = 10,176 null core
maxima per test. The reversed pass supplies one realization. This directory tests a family of realizations built from the
Cayley-Dickson sign table: left multiplication by a basis unit, read as an operation on time bins.

## Mechanism

- Left multiplication by e_p maps component q to index p XOR q with sign cd_sign(2^k, p, q)
  ([cd_core.py](../../../../gororoba_quantum/cd_core.py)). The mode cdP of
  [blind_search_ccd.py](../blind_search_ccd.py) search3 gives bin q the score images of bin p XOR q; cdsP also
  multiplies them by the sign. The shuffle acts after the background, on (u, f, w): the background estimate is the
  forward one, and bin q carries the background-subtracted images of bin p XOR q.
- For 2^k bins, time reversal t -> 2^k - 1 - t is XOR with 2^k - 1: this identifies the index maps. Equality of whole passes also requires preprocessing to commute with reversal.
- e_p (e_p e_q) = -e_q for basis units p != 0 at every level (gororoba-math `lean/GororobaMath/CayleyDickson/Tower.lean`,
  theorem `negSign_xor_right`, sha256 `9cff477ba586a4c7b3b7d9924022917007cb7ef5fc95cb634d8102bc3265bccb`, commit `6f2d08db3`),
  so cd_sign(p, q) = -cd_sign(p, p XOR q): each pair of bins
  {q, p XOR q} carries opposite signs, and equal residuals sampled at the same pixel cancel pairwise. This uses skew symmetry alone.
- The sign matrix is Hadamard at every level from 2 to 256 (T1), so distinct rows are orthogonal. Only nonidentity rows are balanced against the all-ones row.
- The cube holds 189 bins, where every unit from 1 to 255 keeps at least 122 and cd_shuffle admits all of them. The dated records
  state 140 bins and 127 units ([erratum](ERRATUM-T4-bin-count.md)). One family that proves exchangeable would supply
  255 realizations, 16,320 null core maxima per CCD-level test: 1/256 per test and 0.03125 over 8 tests. The full T4
  run rejects exchangeability for both families, so neither supplies them.

## What survives the observation map

Write L_p for the matrix with column q equal to e_p e_q, and P for restriction to the observed bins.
The signed gather reads y_q = sign(p,q) x_(p XOR q). On column vectors it implements
A = P L_p^T P^T = -P L_p P^T for nonzero p. Keep this orientation for one-sided maxima.
A squared is minus the diagonal live-bin mask, while the unsigned weight permutation squares to
the positive mask. Among the 255 admitted units at 189 bins, 63 retain 186 or 188 bins, 64
retain 128 and 128 retain 122. Full-table orthogonality alone cannot establish identical score laws after masking.

For static image B and a track sampling positions r_q, each live pair contributes
sign(p,q) times [B(r_q) - B(r_(p XOR q))] to the unweighted signed sum. A four-bin track
r_q = q across a static row [1,0,0,0] at p = 1 sums to one. Every fixed column sums to zero.
See the [operator tests](../../../../tests/test_tess_cd_shuffle_null.py).

### Which two-term isometries survive cropping?

For distinct nonzero labels i,j let U = (L_i ± L_j)/sqrt(2). In the full space
U U^T = I ± (L_i L_j^T + L_j L_i^T)/2. The cross term is minus the
anticommutator, so its vanishing is the Clifford relation for this pair.
For orthogonal U and coordinate embedding E = P^T, the observed operator B = P U E satisfies

    I - B^T B = ((I - E P) U E)^T ((I - E P) U E).

Thus zero leakage is necessary and sufficient. Each input column sends its two entries to
distinct rows. No sign choice can cancel a lost entry. In fact even without assuming U orthogonal,
unit column norms after restriction require both labels to preserve the observed prefix.

For n bins let h be the largest power of two dividing n. XOR labels below h permute each
aligned block of h indices. The subgroup of all prefix-preserving labels acts freely, so its
order divides n and is a power of two, at most h. The exhibited h labels exhaust it.
At n = 189, an odd count, only zero remains, so none of the 2,499 full-space supports
restricts to an isometry on the searched cube. At n = 140, the count the dated records state, 1, 2 and 3
remain; all three unordered pairs anticommute on the full 256 coordinates and hence restrict to isometries.
Both counts hold for this fixed normalization and prefix. It says nothing about
renormalized masks, noise invariance or exchangeability.

T4 measures a necessary mean under tie-free joint exchangeability. With four shuffles, the count K
below the reference must be uniform on 0 through 4 under that hypothesis. A reference fixed at zero
and a random permutation of (-2,-1,1,2) gives K = 2 every time. It passes a mean check exactly
while the reference never wins. Even uniform within-core ranks would leave dependence across cores
and the forward winner probability untested. The registered band is read as a diagnostic only
([dated record](AMENDMENT-T4-full-reading.md), written during the run with no full-set score opened by its author).
For a new validation, preserve ties, support and core identities, report all five rank counts,
and calibrate the complete maximum on held-out null fields with the same selection and preprocessing.
Do not change the pilot thresholds retrospectively.

The [pilot reader](t4_analyze.py) selects the diagonal only. Run
`python t4_full_analyze.py STAGE2 V4_EVIDENCE` with the [full reader](t4_full_analyze.py) for the
[amendment](AMENDMENT-T4-full.md) and [erratum](ERRATUM-T4-full.md).
The reader stops on a missing file, a missing or repeated rank-1 row and a non-finite value among the 448 off-diagonal
scores and 56 reverse references.
It reports the fraction of cores below the reference for each unit beside the family mean,
since units on opposite sides of the reference can average to 0.5.
It retains strict comparisons even on ties, reports ties separately and labels
the registered band without asserting validity. The descriptive correlation counts each
horizontally or vertically adjacent pair of retained cores once and is undefined for constant ranks.
Both families fail the registered band ([full result](RESULT-T4-full.md)), so the registered rule rejects
exchangeability with the reversed pass, and the limit on a "holds" verdict does not enter that result. The rule's
sd of 0.047 assumes independent cores. Exchangeability within each core does not supply that independence, and full
dependence across cores would give 0.354.

## Records

| Test | Record | State |
|---|---|---|
| T1 sign matrix Hadamard, T3 constant-source leakage | [prediction](PREDICTION-T1-T3.md), [result](RESULT-T1-T3.md), [bin-count erratum](ERRATUM-T4-bin-count.md), [script](t1_t3_sign_table.py) | T1 holds; T3 leakage exactly 0 (mechanism above) |
| T4 shuffle maxima against the reversed pass, CCD 3 V4 | [prediction](PREDICTION-T4.md), [pilot amendment](AMENDMENT-T4-pilot.md), [pilot result](RESULT-T4-pilot.md), [script](t4_analyze.py), [full-set amendment](AMENDMENT-T4-full.md), [its reading](AMENDMENT-T4-full-reading.md), [erratum](ERRATUM-T4-full.md), [2-adic prediction](PREDICTION-T4-full-2adic.md), [full result](RESULT-T4-full.md), [bin-count erratum](ERRATUM-T4-bin-count.md), [full script](t4_full_analyze.py), [control prediction](PREDICTION-T4-controls.md), [axis prediction](PREDICTION-T4-axis.md), [control result](RESULT-T4-controls.md), [registered reader](t4_controls_analyze.py), [table script](t4_controls_table.py) | pilot: signed prediction (runs lower) fails at 0.562; unsigned 0.656 inconclusive. The 8 diagonal cores cannot decide exchangeability (sd 0.125 under independent tie-free exchangeable cores); full set on the 56 off-diagonal cores: unsigned 0.714 and signed 0.723, both fail high (+4.5 and +4.7 sd under independent cores), with core rows 4 to 7 above rows 0 to 3 by 0.8 sd (cd) and 2.3 sd (cds) in an exploratory split ([cross-card control](CONTROL-T4-cross-card.md)); both inequalities of the 2-adic prediction hold, which lost images or any other narrowing would also satisfy; neither family serves as a larger null; controls: 45 lost images lower the maxima (-0.151 +- 0.045, cause open), and so does the new order for unit 9 (-0.201 +- 0.047), while units 83 and 121 stay unresolved in that term; the time axis shifts them by -0.001 +- 0.019 |
| T6 two-term realizations at every level, dims 8 to 512, and partner sums against Levratti ZD(n) (exact) | [prediction](PREDICTION-T6.md), [result](RESULT-T6.md), [dim 512 and Levratti](RESULT-T6b-T6c.md), [scripts](t6_levels.py), [partners](t6c_partners.py), [per pair](t6d_perpair.py) | holds: C != 0 exactly on the two-term zero divisors; Z(N) = 2 Z(N-1) + (2^(N-1)-1)(2^(N-1)-2) for N = 4 to 9 (finite checks; the recursion, the palindrome and nullity = d/2 are gororoba-math theorems, mapped in [the proof map](RESULT-T6e-proof-map.md)); per pair at dims 16 to 128, nullity of L_x = partner count = d/2, and the partner sums equal ZD(4) to ZD(7) |
| T7 associator count (theorem) | [prediction](PREDICTION-T7-associator.md), [control amendment](AMENDMENT-T7-control.md), [result](RESULT-T7-associator-theorem.md), [closed form](RESULT-T6f-closed-form-and-associator.md), [script](t7_associator.py) | proved: #{x : (e_a e_x) e_b = e_a (e_x e_b)} = 4 + d(a, b) is gororoba-math `card_associates`; the M = 16 to 1024 runs (0 mismatches; flip35 and QRNG-seeded random-table controls 29 and 191) replay it on the cd_core table; the count does not identify the sign convention, since a transposed or basis-twisted table (`--twist`) also gives 0 mismatches |
| T5 two-term realizations against the zero-divisor corpus (exact) | [prediction](PREDICTION-T5.md), [result](RESULT-T5.md), [script](t5_two_term.py) | holds: the 42 zero-divisor pairs fail, the 63 others are orthogonal |

Each prediction and amendment was written outside the repository before the run it governs, and the commit history
shows only part of that order: PREDICTION-T4.md and AMENDMENT-T4-pilot.md precede RESULT-T4-pilot.md by 35 minutes,
while T1 to T3 and T5 entered with their results; PREDICTION-T5.md gives its write time in its first line.

## Two-term realizations (T5 settled the structure; data use open)

A sedenion zero divisor (e_i + t e_j) gives the realization (L_ei + t L_ej) u / sqrt 2, which mixes each output bin
from two input bins and annihilates the bin-pair pattern e_k + s e_l of its partner.

### A variance check that detects the kernel

On the full space with white input of covariance I, output covariance is
U U^T = I ± C/2. Every diagonal entry equals one because the two source indices
are distinct. Per-bin variances cannot detect the kernel. The off-diagonal
entries pair a with b = a XOR i XOR j. If C[a,b] is nonzero, it is ±2.
On each such pair the two normalized sum and difference directions have
variances 0 and 2 in some order. All other coordinates have variance one.
This proves nullity d/2 directly for d nonzero rows of C. It also gives
a test using the contrast of the two directional variances, retaining
the sign and the pair labels. Use the actual masked covariance B Σ B^T
when restricting the prefix or fitting a nonwhite background.

For centered Gaussian inputs a pair of identical outputs has probability 1/2 of a
positive maximum. Independent standard normals give 3/4 and a perfectly
anticorrelated pair gives 1. Both singular cases have the same eigenvalues.
The direction of a shift in track maxima requires the track geometry,
preprocessing and joint law. A kernel by itself cannot predict it.
