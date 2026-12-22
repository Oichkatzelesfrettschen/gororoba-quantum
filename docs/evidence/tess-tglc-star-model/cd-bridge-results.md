# Cayley-Dickson structures as detector inputs

The detector consumes three kinds of structure: a sign-flip family for its null calibration, a track family for its
stack, and an estimator for its per-bin amplitudes. Each Cayley-Dickson structure enters, if at all, through one of
the three. The table gives each candidate, the mechanism by which it could enter, the check, and its verdict.
[detector-falsification.md](detector-falsification.md) holds the claim this record tests: "no structure of the
de Marrais hierarchy has yet improved a detector score".

| Candidate | Entry point | Check | Verdict |
|---|---|---|---|
| Sign tables of the 2^n-dimensional algebras, n = 1 to 8 (complex numbers to the 256-ions) | sign-flip family | exhaustive finite check: each table T satisfies T T^T = T^T T = 2^n I for n = 1 to 8 (workstation, `cd_core.cd_sign`); the test `TestSignFlipFamilies` keeps n = 1 to 6 | reduces to the Walsh family: every column-orthogonal +-1 family gives the sign-flip null one mean square |
| Bentness of the sign table (gororoba-math `Tower.signWalsh_sq`) | sign-flip family | derivation below | adds no calibration information |
| Dyadic doubling as a tree shift-and-stack | track family | cost model and stage 1 timing below | not built for the square (4 minutes a search); open for the full CCD (about 14 core-hours a direction) |
| Box kites, sand mandalas, kite-chain middens (`demarrais_structures.py`, to 8192 dimensions), A_5 fibers | none found | search for a map into the three entry points | no mechanism; recorded as a negative |

## Sign-flip families share one null

Let h_1, ..., h_K be +-1 vectors over the bins with sum_k h_k(t) h_k(t') = K delta(t, t'), the column orthogonality of a
Hadamard matrix restricted to its first N columns. The flipped statistic S_k = sum_t h_k(t) w_t a_t / sqrt(sum_t w_t)
then has mean square over k

    (1/K) sum_k S_k^2 = sum_t w_t^2 a_t^2 / sum_t w_t,

whatever the family. The Sylvester (Walsh) family and every Cayley-Dickson sign table therefore calibrate the same
mean square; `TestSignFlipFamilies.test_families_share_the_mean_square_null` checks the identity for both at 45 bins
and order 64. The families differ only in higher moments and in the sequency ordering of their rows, which the
Walsh diagnostic uses to separate drift from white noise. A bent table's flat Walsh spectrum spreads a slow drift over
every row, which is the opposite of the sequency separation the diagnostic needs. Bentness is therefore the wrong
objective for drift suppression.

The finite check fixes the Hadamard property to 256 dimensions; hypothesis: it holds at every dimension, which this
record has not proved. gororoba-math proves a neighbouring statement at every level, `dot_add_mul_isum` (I + R_s is a
skew Hadamard matrix, restated in lean/Challenge/ImaginarySum.lean); its matrix has entries sign(a, a XOR c), a
permutation of each row of the sign table, so it does not carry the sign table's own row orthogonality. Prior work: Ren and Zhao, "Hadamard transforms and analysis on Cayley-Dickson algebras",
J. Math. Anal. Appl. (2024), doi 10.1016/j.jmaa.2024.128240, found by an OpenAlex title search and not read here.
This record claims no novelty for the orthogonality.

Evidence class: finite check (exhaustive to 256 dimensions), derivation, and a deterministic unit test. The check
ran before this record existed and without a written prediction, so it is exploratory.

Falsifier: a sign-flip family whose rows are not column-orthogonal and which calibrates the reversed-track null of a
held-out field better than Walsh, scored by the absolute calibrated reverse score over five sectors.

## Dyadic tree stack

A tree shift-and-stack (the Brady and fast discrete Radon recursion) sums N frames along every linear track in
O(N log N) per pixel by doubling: two half-length stacks combine into one at each level, the same recursion as the
Cayley-Dickson doubling and the fast Walsh transform. The recursion holds for straight tracks only. The track of a
distant body seen from TESS bends by the reflex parallax, 1.24 pixels of largest departure from its chord over the
sector 19 bins at 57 au (measured by the stage 1 timing unit), so the tree cannot stack the full track. For each trial distance the stage 1 search subtracts the reflex path first; hypothesis: the
remaining intrinsic motion is linear to within 0.1 pixel over a sector, which would make a tree over it exact; the
departure from linearity is unmeasured. The tree pays only when the
brute-force stack dominates the run time. The stage 1 search stacks each distinct integer track once (brute force with
duplicate tracks removed), and its measured time decides whether the tree is worth building.

Falsifier for building it: stage 1 search time below one hour for the 140 pixel square; a tree then saves less than
the cost of validating it against the brute force on the square.

Measured (sector 19, 190 bins of 140 by 140 pixels, one core of the compute workstation): 4,001, 593 and 109 velocity
trials at 30, 57 and 100 au took 58.4, 9.2 and 1.7 seconds, about 15 milliseconds a trial, with every trial a distinct
integer track. The count scales as Delta^-3, so the 14-distance grid holds about 15,000 trials and one search takes
about 4 minutes. The falsifier holds for the square: the tree is not built there, and the doubling recursion enters
the detector only as the fast Walsh transform it already uses. The full CCD holds (2048 / 140)^2 = 214 squares' worth
of pixels, so the same brute force costs about 14 core-hours per search direction before margins and injections; that
number, not the square's, decides whether stage 2 needs the tree.

## Box kites, sand mandalas and A_5

A box kite is a set of six assessors (pairs of units whose sums and differences are zero divisors) at 16 dimensions;
sand mandalas and kite-chain middens organize the box kites of higher dimensions; the A_5 fibers are an incidence
structure of the exceptional slice program. Each is a combinatorial pattern of the multiplication table. The detector
uses that table only through its signs, which reduce to a Hadamard family (above); zero-divisor annihilation patterns
select index pairs of the 2^n units, and a sector has no such pairing of its bins, pixels or trial tracks. No map from
these structures into a sign-flip family, a track family or an estimator was found, so none can change a detector
score yet.

Evidence class: inference from the entry-point analysis; a negative, sampled over the structures the repository
implements (`demarrais_structures.py` to 8192 dimensions and the A_5 ledgers).

Falsifier: a concrete map from one of these structures into one of the three entry points that raises the calibrated
forward score, or lowers the absolute reverse score, on a held-out field relative to the Walsh and Huber baseline.
