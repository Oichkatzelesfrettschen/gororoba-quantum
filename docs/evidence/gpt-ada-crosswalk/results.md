# Results: GPT-Ada physics preprints and archive keyword audit

Each section answers one prediction of [predictions.md](predictions.md) (commit 11ecfd39f) or
[predictions-general-subspace.md](predictions-general-subspace.md) (commit 9c26ef585), both recorded before the runs.
The exact checks are `scripts/gpt_ada_crosswalk_checks.py` (output reproduced by its test
`tests/scripts/test_gpt_ada_crosswalk_checks.py`). Runs: 2026-12-21 UTC on the compute workstation (WSL CachyOS, Python
3.13.18, sympy 1.14.0, OMP and OpenBLAS threads 1); the full script to level 7 takes about 2 s.

## P1. Norm-multiplicative basis spans: confirmed

| n | dim A_n | rho(2^n) | anticommuting imaginary pairs | largest basis span | maximal spans |
|---|---|---|---|---|---|
| 2 | 4 | 4 | 3 | 4 | 1 |
| 3 | 8 | 8 | 21 | 8 | 1 |
| 4 | 16 | 9 | 63 | 9 | 2 |
| 5 | 32 | 10 | 171 | 10 | 4 |
| 6 | 64 | 12 | 435 | 11 | 8 |
| 7 | 128 | 16 | 1059 | 12 | 16 |

The chain span e_0..e_7, e_8, e_16, ... gives zero exact norm residuals on four rational operands at every level; a
generic rational operand gives a nonzero residual from n = 4 on and zero at n = 2, 3 (the control). At n = 4 the
63 anticommuting pairs and the 42 remaining index pairs (105 in all) agree with the persona-corpus note.

## P7. General subspaces of A_6: confirmed, with one deviation

The prediction named 40 starts per case; the run used 12 per case (deviation, recorded here). L-BFGS-B on the defect F
with an analytic gradient (directional check -16630.59942802647 against -16630.599428528025):

| algebra | k imaginary generators | best F over 12 starts | worst F |
|---|---|---|---|
| A_5 | 9 | 1.5e-28 | 4.4e-28 |
| A_5 | 10 | 1.0000000000000 | 1.0000000000000 |
| A_6 | 10 | 1.1e-27 | 4.5e-27 |
| A_6 | 11 | 1.0000000000000 | 1.0000000000000 |

A floor of exactly 1 is the cost of one generator collapsing to zero under the orthonormality penalty. The numerical
evidence and the proof below agree: no 12-dimensional norm-multiplicative subspace exists in A_6.

Proof (inference from published results, written here; formal port owed). An element a of A_n satisfies
|a x| = |a| |x| for all x exactly when it is alternative, since L_conj(a) L_a = |a|^2 I is the identity
conj(a)(a x) = (conj(a) a) x. Moreno, *Alternative elements in the Cayley-Dickson algebras* (arXiv math/0404395),
Proposition 3.1 and Theorem 3.3: for n >= 3 a pure element of A_(n+1) is alternative exactly when its doubly pure part
(r a, t a) has a alternative in A_n, the two halves linearly dependent, plus any multiple of the new unit e_(2^n). A
linear space of pairs whose halves are always dependent is a linear space of 2 x 2^n matrices of rank at most one, so it
shares a column space (dimension at most the pure-alternative maximum V_n of A_n) or a row space (dimension at most 2).
Hence V_(n+1) = max(V_n, 2) + 1 with V_3 = 7, and the largest norm-multiplicative subspace has dimension n + 5 for
n >= 3. It equals rho(2^n) exactly for n = 3, 4, 5.

## P2. Kitaev-Wen register of the Craig construction: confirmed

The register R' carries sixteen SU(5) components (1, 10 and 5) of a right-handed Weyl field whose spinor indices the
pairing contracts with J = i sigma_2: 16 x 2 complex modes, 64 Majorana components. The paper states that the ten
Hermitian pairing matrices on R' anticommute with tau_z and satisfy the Clifford relations: eleven generators, which is
rho(64) - 1, the maximum. Source: the transcription in gororoba-documents-private (paths in the crosswalk note).

## P3. Three-term volume potential: confirmed by the paper itself; coefficient replay not run

The symbolic window 1/4 < A C / B^2 < 49/192 (equivalently 192/49 < B^2/(A C) < 4) holds, and the paper states the
same window as its eq. (minimum-abcwindow). The relative width is 1/48 in A C / B^2, and for exponents p < q < r the
upper endpoint is q^2/(4 p r). The tier-one potential A/L^9 - 2 sqrt(A B)/L^12 + B/L^15 equals the square
L^-7 (sqrt(A)/L - sqrt(B)/L^4)^2, the zero-energy endpoint of its own window. The radial exponents follow from the
scaling ansatz: flux r_3 (two long directions) -24, flux r_1 and r_2 and the Casimir winding sum -21, wall flux -18.

Not run: the numerical value of A C / B^2 at the paper's flux choice through ds-frontier's `reproduce.py`; the
session's permission layer refused the remote package install and run. The command is in the crosswalk note.

## P4. E8: confirmed

`appendix-f/check_root_traces.py` of ds-frontier (commit 17e778f) prints "All 36 normalized entries agree:
Tr248/30 = Tr27/3." gororoba-math's E8-bar is a germ-ideal stratum of the A_5 Rees scripts and its root exchange is the
substitution i -> -i (lean/GororobaMath/CayleyDickson/E8ConjugationIdeal.lean); the shared word is a name collision.

## P5. FoldMerge as homotopy transfer: confirmed

With m_1 = 0 the n = 3 Stasheff relation reads m_2(m_2 x 1) = m_2(1 x m_2), so no m_3 rescues a nonassociative m_2;
the octonion basis triple (e_1, e_2, e_4) has a nonzero associator. A contraction (p, i, h) with zero differential would
also need i p = id on A_4, impossible in dimensions 16 and 8. The poster's barycenter beta u + alpha v is the left
Perron vector of the two-state stochastic matrix (exact check: limit 11/8 at alpha = 1/3, beta = 1/5, u = 7, v = -2).

## P6. Archive keyword audit: the count prediction fails; the content prediction holds

After removing paragraphs that recur in three or more conversations, 25 (tulip), 150 (fold-merge) and 120 (surreal)
conversations keep at least one assistant paragraph with mathematical notation, against the predicted fewer than 40. The
mechanism: the three words became working vocabulary across unrelated threads (an 8087 floating-point thread carries
383 assistant uses of "surreal"), so the notation filter admits software and shader threads. Every defining passage read
from the densest threads reduces to an existing record or fails a check; the verdicts are in the crosswalk note.
Sampling conditions: the current-node branch of each conversation in `conversations-*.json` of the 2026-10-27 export;
`codex-*.json` and `shared_conversations.json` were not searched.
