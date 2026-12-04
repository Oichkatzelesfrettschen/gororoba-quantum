# Identifiability of the scalar mutations B_t: exact check of an outside analysis and a successor design

`result.json` is the output of [`scripts/a5_scalar_mutation_identifiability.py`](../../../scripts/a5_scalar_mutation_identifiability.py)
`--out`; `--check` recomputes it and compares bytes, and `--self-test` runs fourteen controls in normal and `-O` modes:
eleven pair a property on the record's input with a mutated product, convention or input on which it fails (one per
prediction), and three feed `validate` a tampered record. [predictions.md](predictions.md) holds I1 to I11, which
entered git in a commit of their own (a499e8119) before the producer commit. Every prediction held on the first
complete run; the review round of 2026-11-29 then widened the validation without changing a verdict
([review record](../../archive/reviews/a5-scalar-mutation-identifiability/README.md)).

The record answers one question: which statements of an outside analysis of the scalar-mutation family, supplied by the
owner on 2026-11-29 for the successor rule of issue [#1067](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/issues/1067),
hold exactly. Notation, the product convention and the family B_t = (R^32, *_t) follow the
[scalar-mutation record](../a5-scalar-mutation/README.md); J_t = L^(t)_(e_1), G_t = J_t^T J_t, D_t scales the real
coordinate by t, i is the external complex scalar, and Q is the definite twist diag(7/5, 1/5) on (e_2, e_3).

## Arithmetic and independence

The producer builds every product from `gororoba_quantum/cd_core.py` (`cd_multiply_exact`) in Fraction arithmetic and
decides each rank, characteristic polynomial and trace with python-flint `fmpq_mat` and `fmpz_mat`. It imports
nothing from `scripts/a5_scalar_mutation.py`, so claims that the scalar-mutation record also covers (1, 2, 4, 8, 9)
are recomputed by a second implementation. Two lines of evidence stay shared: the convention of `cd_core` and the
derivations of the scalar-mutation record, which this record restates and does not re-derive.

## Verdicts

| # | Claim | Verdict | Evidence in `result.json` |
|---|---|---|---|
| 1 | L^(t)_u = t D_t^-1 L_u D_t^-1 for pure u; nullity invariant for t != 0 | confirmed on 36 pure operands (31 units and five multi-term points of nullity 4, 8, 12, 16 and the type-C W8 point) at t = 1/2, 2, -3; the twist Q is congruent to A_5 by no D_t at e_1 + e_10 | `claim1_congruence`, `claim1_twist_proportional_at_e1+e10` |
| 2 | spec(J_t) = {+-i} once and {+-it} fifteen times | confirmed: the characteristic polynomial is (x^2 + 1)(x^2 + t^2)^15 at t = 1/2, 1, 2, -3 | `claim2_charpoly_matches` |
| 3 | N_t(q) = [q^2 = 1] + 15 [q^2 = t^2] for x_q = 1 + (i/q) e_1 | confirmed on the 25 cells t in {1/2, 1, 2, -3, -1}, q in {1/2, 1, 2, 3, -3}, the owner's 16-cell table included | `claim3_claim5_witness` |
| 4 | Tr(G_t^k) = 2 + 30 t^(2k); normalized variance (15/256)(1 - t^2)^2 | confirmed for k = 1 to 4 at all 31 imaginary units and t = 1/2, 1, 2, -3; the variance is a consequence of the k = 1 and k = 2 laws, not a separate check | `claim4_moments` |
| 5 | Tr[(L^(t)_(x_q))^dagger L^(t)_(x_q)] = 32 + (2 + 30 t^2)/q^2 | confirmed on the 25 cells of claim 3 | `claim3_claim5_witness` |
| 6 | t e_0 + i e_3 lies in ker L^(t)_(e_1 + i e_2) | confirmed in the cd_core convention at t = 1/2, 1, 2, -3; t e_0 - i e_3 does not | `claim6_kernel_vector_residual` |
| 7 | [e_1, e_1, e_2]_t = (t^2 - 1) e_2 | confirmed at t = 1/2, 1, 2, -3 and at the degenerate t = 0 | `claim7_associator` |
| 8 | conjugation maps B_t onto B_(-t); the Gram trace classifies the family (attributed to PR 1057) | confirmed on all 1,024 basis pairs at t = 1/2, 2, -3; statement 4 of the scalar-mutation record states both; the producer reads the current text, and `git show 36fa79c79:docs/evidence/a5-scalar-mutation/README.md` (the merge of PR 1057, lines 84 to 94) shows the same sentences | `claim8_conjugation_failures`, `claim8_classification_text_present` |
| 9 | unit Gram traces of Q: 32, 31.04, 32.96 at e_1, e_2, e_3 | confirmed: 32, 776/25, 824/25 | `claim9_twist_gram_traces` |
| 10 | bilinear maps vanishing on the 868-dimensional zero-pair span: 32 (1024 - 868) = 4,992 dimensions | confirmed as arithmetic: the 156 forms of ledger row A5-692 have exact rank 156 and vanish on the 40 zero tensors of four zero divisors (nullity 4, 8, 12, 16), which bounds the span above by 868; the lower bound 868 is A5-692's rank modulo 32009, inherited | `claim10_form_rank`, `claim10_form_violations` |
| 11 | the retained s124 residual 0.704785 lies about 5.26 standard errors from the exact 4 | confirmed by readback of the retained `analysis.json` of job 01a22041: 4.704785, standard error 0.134095, z = 5.26; the job id and the verdict are read with them | `claim11_garnet` |

No claim of the checklist is refuted. Claim 10 counts maps that vanish on the span; it classifies no product with the
same zero-product geometry, as the analysis itself states.

## A finding beside claim 11

The case's own noisy prediction for s124 is 3.948193 (`predicted_nullity_subtracted`), below the exact 4, so the
retained estimate sits 5.64 standard errors from the case prediction, farther than from the exact value. Before the
null subtraction the s124 estimate is 4.834440 with standard error 0.110601, 7.54 standard errors above 4; the shared
null offset lowers it. At s016 and
s412 the distances are -1.73 and -0.92 standard errors from the prediction. The three null-subtracted estimates share
the s808 null reading, so their errors are correlated, and a z of 5 here is no independent 5-sigma event. Sampling
error does not account for the s124 displacement, which ledger row A5-669 records at 5.2 standard errors; the
distances from the case prediction and before the null subtraction are this record's additions. Calibration bias, the
noise model and the encoding remain candidate mechanisms, and this record separates none of them. The A5-669 verdict (within the preregistered
tolerance of 2.0 nullity units) stands.

## Successor design (proposal)

The surviving claims change what a successor experiment can measure. Every pure-complex nullity, the whole complex
kernel map of A5-669 included, takes the same value in every B_t with t != 0, so no repetition of that observable at
any precision separates A_5 from its mutations. The observables that separate them are continuous or non-pure:

- the ordinary-pair amplitude of J_t (eigenvalue +-i t against the exceptional +-i). In the analysis's two-qubit
  selector circuit the selector Z expectation is (1 - r^2)/(1 + r^2) with r = t/q, which moves at first order in
  r - 1 (hypothesis until a circuit is compiled); the normalized contrast of the squared singular values (1 - r)^2
  and (1 + r)^2 of one ordinary block, -2r/(1 + r^2), which is the analysis's selector X law 2 eta r/(1 + r^2) at eta = -1, is stationary at
  r = 1, so the readout must weight the squared moduli 1 and r^2;
- the two rotation rates of exp(theta J_t), 1 on <1, e_1> and |t| on the fifteen ordinary planes, read as transfer
  probabilities sin^2(theta) and sin^2(t theta) against a delay ladder; the [spectral-clock record](../a5-spectral-clock/README.md)
  derives the laws and the aliases and finds that both of its compiled forms program t;
- the non-pure witness x_q, whose nullity [q^2 = 1] + 15 [q^2 = t^2] is 16 at q^2 = t^2 = 1 and 1 at q^2 = 1 != t^2, so
  an encoding keeps the exceptional and ordinary blocks apart with their multiplicities 1 and 15;
- the kernel orientation t e_0 + i e_3 at e_1 + i e_2, a one-qubit witness of |t| whose preparation must stay separate
  from the operator, or it tests state preparation alone;
- the basis associator (t^2 - 1) e_2, which compares two multiplication paths;
- the Gram quadratic form u -> Tr((L_u)^T L_u) on the pure subspace, (2 + 30 t^2) I_31 for every B_t; anisotropy
  excludes the scalar family (the twist Q gives 32, 31.04 and 32.96). Among the definite twists isotropy forces
  membership, and the Gram coefficients of one pair of units separate every non-scalar definite twist from every B_t
  ([twist-moment record](../a5-twist-moments/README.md), A5-729 and A5-730).

### Twist discrimination readout

The definite twists form the alternative family that the Gram form separates (pool row MATH-308).

- **Readout.** The readout is the Gram pair of two imaginary units e_i and e_j: the coefficients h(e_i) and h(e_j), and,
  for an off-diagonal witness, h(e_i + e_j) as well.
  - Every B_t makes h(e_i) = h(e_j) = 2 + 30 t^2 (normalization: h(u) = Tr((L_u)^T L_u) on the 32 coordinates, unit u),
    and every B_t makes the cross coefficient h_ij = (h(e_i + e_j) - h(e_i) - h(e_j)) / 2 equal to 0.
  - A diagonal witness is two unequal diagonal values (Q1: 776/25 and 824/25 at e_2 and e_3). An off-diagonal witness
    is a nonzero h_ij, read from the three evaluations.
  - By A5-729 every non-scalar definite twist has such a pair.
- **What the form determines.** The Gram form determines Q^2, not the sign of Q.
- **Definiteness premise.** The readout rests on definiteness. The indefinite involution qind (-1 on e_10) has an
  isotropic form and passes every Gram-pair test.
- **One fixed pair (A5-736).** For the fixed pair (e_1, e_2) the invariant J of the
  [twist-invariant record](../a5-twist-invariants/README.md) vanishes exactly at B_t (t != 0) among the definite twists. J
  combines Tr(L_u^T L_u), Tr(L_u^2) and Tr((L_u^T L_u)^2) of each unit. It is an operator-trace invariant, and no
  circuit that reads it is designed.
- **Secondary checks.** The pair fourth moments of A5-730 are secondary checks, not a uniform single-pair test or a
  demonstrated hardware observable. hypothesis: non-diagonal definite twists match B_t on all seven pair moments of
  (e_1, e_2); unretained float probes found such twists (twist-invariant predictions, "Scratch runs").
- **Shots.** More shots of the Garnet nullity comparison answer a different question, since every nullity is the same
  in every B_t.

A first campaign, as the analysis proposes it, takes t in {1/2, 1, 2} as the comparison family, t = -1 and t = 0 as
isomorphism and degeneration controls, and t in {0.95, 1.05} for resolution only. It interleaves orientations, block
types, reference circuits and drift sentinels, and rotates the ordinary pair. Its decision has three outcomes:
distinguished, compatible within a stated margin, and unresolved; a failure to reject t = 1 counts as no evidence of
equality. Before any case is written, the preregistration names:

1. the circuits and their compiled CZ counts on the chosen device, with a coherent-error audit per amplitude path;
2. the fixed normalization C of the cancellation test, shared by every hypothesis, since a per-hypothesis
   renormalization hides the magnitude under test;
3. the mutation control: the ideal observable must change when the mutation is removed (the arms of
   [Hardware probes](../../notes/algebra_circuit_rules.md#hardware-probes));
4. a blind arm whose multiplication operator is built independently of the analysis and whose t the analysis does not
   see; withholding t guards against analyst bias only, since a t that a gate angle supplies is still read back from
   the encoding, not discovered in the algebra;
5. the shot budget from the analysis's first-order law n >= 2 phi k^2 / (V^2 epsilon^2): n kept shots per comparison
   class, phi the dispersion factor, k the decision threshold in standard errors, V the visibility and epsilon the
   first-order signal, with the submitted count n divided by the kept fraction, each taken from retained Garnet
   records (an unverified planning law until a case derives it);
6. why a noise simulation cannot answer the question, and the coherent parameters each first-order observable depends
   on, measured in the same job ([Hardware probes](../../notes/algebra_circuit_rules.md#hardware-probes));
7. the expected seconds and credits.

The campaign is a proposal only. No hardware job follows from it without a written case and the owner's approval
([AGENTS.md](../../../AGENTS.md#hardware-services)). The [label-swap record](../a5-mutation-label-swap/README.md)
checks a follow-up to this design: the label swap cancels gains and leaves additive offsets, a dark-selector arm is the
one requirement this list lacks, and the pair-A twins ran on different ordered schedules on two of the three devices.

## Replay

    "$PYTHON" -B -W error scripts/a5_scalar_mutation_identifiability.py --check docs/evidence/a5-scalar-mutation-identifiability/result.json
    "$PYTHON" -B -W error scripts/a5_scalar_mutation_identifiability.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_scalar_mutation_identifiability.py --self-test

The record takes about 2 seconds of wall time (8 CPU seconds) and each self-test about 4 seconds on the build host,
under the pinned interpreter `ci-py3.14.7` with python-flint 0.9.
