# Results: GPT-Ada physics preprints and archive keyword audit

Each section answers one prediction of [predictions.md](predictions.md) (commit 11ecfd39f) or
[predictions-general-subspace.md](predictions-general-subspace.md) (commit 9c26ef585), both recorded before the runs;
a later commit replaced a work-ledger row identifier in predictions.md with its description and changed nothing else.
The exact checks are `scripts/gpt_ada_crosswalk_checks.py`, whose test `tests/scripts/test_gpt_ada_crosswalk_checks.py`
asserts the table below through level 7; the numerical search of P7 is `scripts/gpt_ada_general_subspace_search.py`,
with its test on the sedenions. Runs, unless a section dates its own: 2026-12-21 UTC on the compute workstation (Python 3.13.18, sympy 1.14.0,
numpy 2.5.5, scipy 1.18.1, OMP and OpenBLAS threads 1); the exact script to level 7 takes about 2 s.

## P1. Norm-multiplicative basis spans: confirmed

| n | dim A_n | rho(2^n) | anticommuting imaginary pairs | largest basis span | maximal spans |
|---|---|---|---|---|---|
| 2 | 4 | 4 | 3 | 4 | 1 |
| 3 | 8 | 8 | 21 | 8 | 1 |
| 4 | 16 | 9 | 63 | 9 | 2 |
| 5 | 32 | 10 | 171 | 10 | 4 |
| 6 | 64 | 12 | 435 | 11 | 8 |
| 7 | 128 | 16 | 1059 | 12 | 16 |
| 8 | 256 | 17 | 2499 | 13 | 32 |

Level 8 comes from `--max-level 8` (exit 0), an exploratory extension past the prediction. Every imaginary basis unit
satisfies L(e_i)^2 = -I and L(e_i)^T = -L(e_i) through level 8. The chain span e_0..e_7,
e_8, e_16, ... gives zero exact norm residuals on four rational operands at every level; a generic rational operand
gives a nonzero residual from n = 4 on and zero at n = 2, 3 (the control). At n = 4 the 63 anticommuting pairs and the
42 remaining index pairs (105 in all) agree with the persona-corpus note, and the 42 equal, as a set, the index pairs of
every signed two-term sedenion zero-divisor row of `cd_core`. Exact determinants of L(e_i + s e_j), taken modulo
2147483647 and 2147483629 under the Hadamard bound 2^(dim/2), extend the coincidence: at A_4, A_5 and A_6 the element is
singular for both signs exactly when the pair fails to anticommute (84, 588, 3036 singular; 126, 342, 870 invertible).
An independent exact rank count with python-flint 0.9.0 at A_6 gave the same partition.

## P7. General subspaces of A_6: confirmed, with one deviation

The prediction named 40 starts per case, and the run uses 40. L-BFGS-B minimizes the
defect F of `scripts/gpt_ada_general_subspace_search.py` (its docstring defines F) with an analytic gradient
(directional check -293.5461748165835 against -293.546174552757). Start s of each case draws from numpy's generator
seeded [seed, dim, k, s] with seed = qrng:docs/evidence/anu_qrng/draw-2026-12-16T055945Z.json#732 (5755). Three earlier
runs of 12 starts (two with arithmetic seeds, one with this seed) gave the same pattern and are superseded. The run records are in
[p7-search/](p7-search/d64k11.json):

| algebra | k imaginary generators | best F over 40 starts | worst F | starts below 1e-20 |
|---|---|---|---|---|
| A_5 | 9 | 7.0e-29 | 4.4e-28 | 40 |
| A_5 | 10 | 1.0 | 1.000000000000024 | 0 |
| A_6 | 10 | 5.9e-28 | 5.1e-27 | 40 |
| A_6 | 11 | 0.9999999999999999 | 1.0000000000000335 | 0 |

A floor of 1 is the cost of one generator collapsing to zero: its Gram diagonal contributes (0 - 1)^2 = 1, and every
Clifford term containing it vanishes, since that term carries 2 g_ij I with g_ij = 0. The numerical evidence and the
proof below agree: no 12-dimensional norm-multiplicative subspace exists in A_6.

Proof (inference from published results, written here).

Lean proves the bound over the reals for every n >= 3 [T]:
`gororoba-math:lean/GororobaMath/CayleyDickson/NormMultiplicativeSubspace.lean` (merge commit `ecc35aad6`, sha256
`c109fba0a55a04084b51f57a92c691e138e6f044177e69cd72e4424cb8b84386`), on the axioms propext,
Classical.choice and Quot.sound. `normMul_iff` is step 1, `NormMul.exists_eq` the form of step 4,
`common_column_or_row` step 5, `isGreatest_finrank_normMul` the maximum n + 5, and `hurwitzRadon_eq_add_five_iff` the
equality exactly at n = 3, 4, 5. The file follows Moreno and proves the statements it uses, among them the pure-element recursion of step 4 (Theorem 3.3).
`gororoba-math:lean/GororobaMath/CayleyDickson/TwoTermSingularity.lean` (merge commit `ecc35aad6`, sha256
`f804f8e062e1189c2ebf010eb0f9b4a80aed73b98a94796fb9f0f65fe0fe7945`) proves
steps 7 and 8. Its sets hold n + 5 units, e_0 among them, and removing e_0 gives the sets of n + 4 imaginary units of
step 7: `card_maximumPairFree` counts 2^(n - 3) of them, the sets of largest size and not every set maximal under
inclusion, and `mem_maximumPairFree_iff_normMul` ties them to norm-multiplicative spans. For distinct imaginary units and
real a, b not both zero, a e_i + b e_j annihilates a nonzero element exactly when a^2 = b^2 and the units do not
anticommute (`exists_mul_eq_zero_iff`).

1. Norm-multiplicative means alternative. L(conj a) = L(a)^T in every A_n: L(e_0) = I, and for an imaginary basis unit
   L(e_i)^T = -L(e_i) is the statement e_i(e_i x) = -x, the alternativity of the canonical basis units of every
   Cayley-Dickson algebra (checked exactly through A_8 here); the identity follows by linearity. Then
   |a x|^2 = <x, L(a)^T L(a) x> = <x, conj(a)(a x)>, which equals |a|^2 |x|^2 for all x exactly when
   conj(a)(a x) = (conj(a) a) x for all x; with conj(a) = 2 Re(a) - a this is (a, a, x) = 0.
2. Reduction to pure elements. A norm-multiplicative subspace of dimension d meets the pure elements in dimension at
   least d - 1, and adding e_0 to a linear space of pure alternatives keeps every element alternative. The maximum is
   therefore V_n + 1, with V_n the largest dimension of a linear space of pure alternative elements of A_n.
3. Base case. Every octonion is alternative, so V_3 = 7.
4. Recursion. Moreno, *Alternative elements in the Cayley-Dickson algebras* (arXiv math/0404395, Proposition 3.1 and
   Theorem 3.3; doubling convention matched to `cd_core` in
   [the paper note](../../notes/papers/math-0404395.md)): for n >= 3 a pure element of A_(n+1) is alternative exactly
   when it is (r a, t a) + s e_(2^n) with a pure alternative in A_n. Let U be a linear space of pure alternatives of
   A_(n+1) and pi the projection that removes the e_(2^n) coordinate. The kernel of pi on U lies in R e_(2^n), so
   dim U <= dim pi(U) + 1, and pi(U) is a linear space of pairs (r a, t a), that is of 2 x 2^n matrices (r, t)^T a^T of
   rank at most one.
5. Rank-one lemma. A linear space M of matrices of rank at most one has a common column or a common row. Two nonzero
   elements u_1 v_1^T and u_2 v_2^T of M with u_1, u_2 independent and v_1, v_2 independent sum to a rank-two matrix,
   so any two elements share a column or a row. If two elements X, Y have independent columns, they share a row v, and
   every Z in M has row v, since otherwise its column would be parallel to both columns of X and Y. With a common
   column (r, t) the rows a span a linear space of pure alternatives of A_n, of dimension at most V_n; with a common
   row the columns span at most R^2. Hence dim pi(U) <= max(V_n, 2).
6. Conclusion. V_(n+1) <= max(V_n, 2) + 1, and the chain e_1..e_7, e_8, ..., e_(2^n) attains it, so V_n = n + 4 and the
   largest norm-multiplicative subspace has dimension n + 5 for n >= 3. With rho(2^n) = 8a + 2^b for n = 4a + b, the
   deficit rho(2^n) - (n + 5) = 4a + 2^b - b - 5 vanishes exactly at n = 3, 4, 5 among n >= 3; for n <= 3 the whole
   algebra is norm-multiplicative and its dimension equals rho(2^n).
7. Maximal unit sets. A set of imaginary basis units spans pure alternatives exactly when its members anticommute
   pairwise under left multiplication, since L(a)^2 = -|a|^2 I on the span polarizes to {L_i, L_j} = 0. Let such a set
   in A_(n+1), n >= 3, have the maximal size V_n + 1. Equality in steps 4 and 5 puts e_(2^n) in the set and gives
   dim pi(U) = V_n >= 7 > 2, so pi(U) has a common column. A unit below 2^n has column (1, 0) and one above has (0, 1), so
   the other V_n units are all e_a or all e_(a + 2^n), with {e_a} a maximal set of A_n. Conversely, let {e_a} be a
   maximal set of A_n. Every element of the span of {e_a} and e_(2^n) is (a, 0) + s e_(2^n), and every element of the
   span of {e_(a + 2^n)} and e_(2^n) is (0, a) + s e_(2^n), with a pure alternative, so both lifts span pure
   alternatives by the criterion of step 4. The number of maximal sets therefore doubles from 1 at n = 3 and is
   2^(n - 3).
8. Two-term elements. Let P = {L_i, L_j}/2 for distinct imaginary units. L_i L_j e_q is a sign times e_(i^j^q), so
   P e_q is 0 or a sign times e_(i^j^q), and P is symmetric because L_i and L_j are skew. (L_i + s L_j)^2
   = -2 I + 2 s P. If the units anticommute, P = 0 and L(e_i + s e_j) is invertible. Otherwise P acts on some span of e_q and
   e_(i^j^q) by [[0, c], [c, 0]] with c = 1 or -1, whose eigenvalues are 1 and -1, so -2 I + 2 s P has a kernel for
   both signs s. Hence L(e_i + s e_j) is singular exactly at non-anticommuting pairs, for every n and both signs.

## P2. Kitaev-Wen register of the Craig construction: confirmed

The register R' carries sixteen SU(5) components (1, 10 and 5) of a right-handed Weyl field whose spinor indices the
pairing contracts with J = i sigma_2: 16 x 2 complex modes, 64 Majorana components. The paper states that the ten
Hermitian pairing matrices on R' anticommute with tau_z and satisfy the Clifford relations: eleven generators, which is
rho(64) - 1, the maximum. Source: the transcription in gororoba-documents-private (digests in the crosswalk note).
A_6 left multiplication carries ten such generators. The A_7 chain carries eleven on R^128, and its volume element
omega = L_1 ... L_11 squares to I, commutes with the chain and has trace 0, so each of its two 64-dimensional
eigenspaces carries the eleven-generator family: the register is a half of A_7.

## P3. Three-term volume potential: confirmed by the paper itself; coefficients recomputed inside the window

The symbolic window 1/4 < A C / B^2 < 49/192 (equivalently 192/49 < B^2/(A C) < 4) holds, and the paper states the
same window as its eq. (minimum-abcwindow). Both ends are open: at B^2/(A C) = 192/49 the stationary quadratic has a
double root and no minimum, so the prediction's half-open interval [192/49, 4) closes one end wrongly. The relative
width is 1/48 measured from the lower end of A C / B^2; the prediction's 1/49 measures the same interval of
B^2/(A C) from its upper end. For equally spaced exponents p < q < r = 2q - p the upper endpoint is q^2/(4 p r) and the
relative width (q - p)^2/(p r). Unequal spacing gives no window in A C / B^2 alone: rho -> lambda rho multiplies
A C / B^2 by lambda^(2q - p - r), so a positive minimum at one ratio recurs at every ratio. The script's witness is
p, q, r = 1, 3, 4 with (A, B, C) = (10, 1000, 4500), ratio 9/200, whose single positive local minimum (near
rho = 7.29) has a positive value. A reviewer's witness (A = B = 1, C = 0.1) gives a negative minimum (about -98) and
does not show the point.

The tier-one potential A/L^9 - 2 sqrt(A B)/L^12 + B/L^15 equals the square L^-7 (sqrt(A)/L - sqrt(B)/L^4)^2, the
zero-energy endpoint of its own window. The radial exponents follow from the scaling ansatz: flux r_3 (two long
directions) -24, flux r_1 and r_2 and the Casimir winding sum -21, wall flux -18.

Replay (2026-12-21, x86_64 Linux, Python 3.12 with the pinned requirements, Lean 4.35.0 with the
pinned Mathlib; prediction recorded at 23:32:56Z before the run, sha256 91d88542c0bd276fc9c5d1fd06bf3b14b233c1d9b0b58e4d21fc227f2946605b,
held in the workspace infrastructure records). ds-frontier 17e778f: 439 of 440 `SHA256SUMS` entries match, and the
one miss is `.gitignore`, which the manifest lists and the tree lacks. `python reproduce.py --paper main.tex` exits 0:
all 30 commands complete, the 35 further displays, three tables and both well grids agree with the manuscript, and the
five figure-data files agree within the runner's rtol 2e-8 and atol 2e-7. 5 of 17 reference transcripts match line for
line; the 12 others differ. The runner prints the first nine lines of each difference, and the shown lines differ in
floating-point output: most values near 1e-12 relative (V/M_4^4 = 7.018805036722e-35 against the reference
7.018805036716e-35), and rounding-level gradients by factors (2.1e-13 against the reference 3.4e-13), the platform and
rounding effect the runner names. `appendix-f`:
`check_root_traces.py` reports all 36 entries agree; `lake build CheckBundle WallLevelChecks` exits 0 (3891 jobs);
the four `lake env lean` runs exit 0 and print 13 axiom reports, each [propext, Classical.choice, Quot.sound].
Deviation from a warning-free build: the build prints Mathlib linter warnings in the authors' modules (unused simp
arguments and tactics, an unnecessary `<;>`) and eight deprecated names, none an error and none a `sorry`.

Coefficients (2026-12-22, prediction 3 of the same record: A C / B^2 inside the window, fit residual at most 1e-6).
The paper's eqs. (minimum-rhoscaling) and (minimum-abccoefficients) write the three-term ansatz in the seven lengths.
`ds_frontier_ray_fit.py` samples ds-frontier's `check_minimum.py` energy at 49 points |log rho| <= 0.12 on the ray
through its fitted minimum (winding cutoff 3800, 943986 representatives, the pinned environment of the replay):

| shears on the ray | A C / B^2 | fraction of the window above 1/4 | largest fit residual over V |
|---|---|---|---|
| zero, as in the paper's eq. (minimum-abc) | 0.2510760 | 0.207 | below 1e-12 |
| held at the minimum's values | 0.25073 | 0.140 | 4.1e-8 |

The first residual is rounding: 5.4e-13 on the workstation and 8.7e-13 on a second x86_64 host. On that second host
ds-frontier's stationary-point solver stops without convergence at cutoff 2200, at 1, 2 and 6 BLAS threads alike, and
converges at 3000 and 3800; on the workstation it converges at 2200 as well. Every value here is from cutoff 3800.

Both ratios lie inside (1/4, 49/192), so prediction 3 holds. The residual of the second row is the cross term of flux
r_2 with the shears. The energy density holds (r_2 + l_B d_w d_y)^2/4 with dimensionless shears that stay fixed on the
ray, r_2 = q n_2/(YUWZ) ~ rho^(-11/2) and l_B = 8q/(UVFZ) ~ rho^-4, so with the Weyl factor rho^-10 the cross term
scales as rho^(-39/2), outside the three exponents. A fourth basis function of that power lowers the residual to 1e-12
with coefficient -2.4436e-7, against -2.4437e-7 computed from the lengths and shears; the r_1 term, 1.6e-11, is
negligible. At zero shears the fitted coefficients agree with the paper's formulas at the same cutoff to 2e-14, and the
positive terms exceed the remaining energy by (A + C)/(A - B + C) = 456. At fixed lengths and zero shears the ratio
grows as g_eff^2, so the window holds the integers g_eff from 79795 to 80621 around the paper's 79966; this range
ignores the readjustment of the lengths.
`dst_ratio_at_printed_minimum` recomputes the first row from the paper's printed six-digit lengths with its own winding
sum (cutoff 2200): 0.25108, radial minimum at rho = 1.0020; its test rejects g_eff = 79700 and 80700.

## P4. E8: confirmed

`appendix-f/check_root_traces.py` of ds-frontier (commit 17e778f), run from a clone on the workstation, prints "All
36 normalized entries agree: Tr248/30 = Tr27/3." gororoba-math's E8-bar is a germ-ideal stratum of the A_5 Rees
scripts, and its root exchange is the substitution i -> -i (lean/GororobaMath/CayleyDickson/E8ConjugationIdeal.lean);
the shared word is a name collision.

## P5. FoldMerge as homotopy transfer: confirmed

With m_1 = 0 every m_3 term of the n = 3 Stasheff relation carries m_1, so the relation reads
m_2(m_2 x 1) = m_2(1 x m_2) up to sign under any convention, and no m_3 rescues a nonassociative m_2 [T]; the octonion basis triple
(e_1, e_2, e_4) has associator 2 e_7 [E]. No other differential on O helps, since the arity-two relation makes m_1
a derivation of the product. Ungraded, every derivation of O is skew, so m_1^2 = 0 gives m_1^T m_1 = 0 and m_1 = 0; the
convention D(ab) = D(a) b - a D(b) gives D(1) = 0 and then D(b) = -D(b). A Z grading of O sits in degree 0, because
the powers of a homogeneous element of nonzero degree would be nonzero in infinitely many degrees, so m_1 of degree 1
is 0. For a Z/2 grading with odd part 0 an odd m_1 is 0. Otherwise left multiplication by a nonzero odd u is injective
and exchanges the two parts, so the even part is a four-dimensional unital subalgebra, a quaternion algebra H. The
grading map is an automorphism, hence an isometry, so the parts are orthogonal and O is the double H + H u [T]
(compare Elduque, *Composition algebras and their gradings*, 2009, Theorem 3.2). The odd superderivations of that
grading form the zero space (`octonion_differentials`, exact rank; the quaternions, as control, have a two-dimensional
one) [E]. Hence no uncurved A-infinity structure on O, in these three conventions, has the octonion product as m_2
[T]. A contraction (p, i, h) with zero differential would also need i p = id on A_4, impossible through dimension 8.
The poster's barycenter beta u + alpha v is the left Perron vector of the two-state stochastic matrix, and both
coordinates tend to (beta u_0 + alpha v_0)/(alpha + beta) (exact check: 11/8 at alpha = 1/3, beta = 1/5,
u = 7, v = -2).

## P6. Archive keyword audit: the count prediction fails; the content prediction holds

After removing paragraphs that recur in three or more conversations, 25 (tulip), 150 (fold-merge) and 120 (surreal)
conversations keep at least one assistant paragraph with mathematical notation, against the predicted fewer than 40.
The mechanism: the three words became working vocabulary across unrelated threads (an 8087 floating-point thread
carries 383 assistant uses of "surreal"), so the notation filter admits software and shader threads. Every defining
passage read from the densest threads reduces to an existing record or fails a check; the verdicts are in the
crosswalk note.

Sampling conditions: the current-node branch of each conversation in the conversation files of the owner's 2026-10-27
ChatGPT export, 846 conversations with a keyword hit; the Codex task files, the shared-conversation list and the HTML
rendering were not searched. "Recurring" means a paragraph whose normalized text occurs in three or more
conversations; the prediction said "recur verbatim" with no threshold, and the threshold was set before the counts were
read. The counting scripts stay with the private export, so the counts are a record the public tree cannot replay.

Extension (exploratory, 2026-12-21, no prediction recorded before it ran): the rest of the export. The 42 Codex task
files hold 6 hits, all identifiers (a `Genesis.FoldMerge` module name) or uses in passing. The library list holds 26
hits, all names of uploaded files; the shared, group, sectioned and feedback lists hold none. The non-current branches
hold 1,673 hits in 135 conversations, 10 of those conversations outside the first sample; 800 of the hits repeat text of
the sampled current branch. Each of the 46,010 hits of the HTML rendering
decodes, in at least one of two passes, to a JSON string that the conversation files hold. The decoding takes two passes with different chunk overlaps:
11 fold-merge hits stay undecoded in the first and 7 surreal hits in the second, and each hit decodes in one of them.
The new claim classes, five rows in the crosswalk note, follow the P6 content
prediction. One survives: an uploaded surreal Cayley-Dickson audit whose two sedenion zero-divisor pairs vanish in
`surreal_sedenion_zero_divisors`. One fails by cardinality: a separable Hilbert space cannot hold an injective image
of No. The other three are standard formulas quoted, or undefined terms.
