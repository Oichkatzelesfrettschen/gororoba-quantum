# Predictions: GPT-Ada physics preprints and archive keyword audit

Recorded 2026-12-21 UTC before any check below was run. Each prediction names its inputs, control, predicted
result and the observation that counts against it. The results land in `results.md` beside this file; a deviation
is reported as the finding and this file keeps its bytes.

Conventions: A_n is the real Cayley-Dickson algebra of dimension 2^n built by `gororoba_quantum/cd_core.py`
(A_3 octonions, A_4 sedenions, A_5 dimension 32). L_a is left multiplication. rho(m) is the Hurwitz-Radon number:
for m = 2^(4a+b) times odd, rho(m) = 8a + 2^b.

## P1. Norm-multiplicative linear subspaces of A_n (Hurwitz-Radon test of the Craig pairing structure)

- Claim: the linear span W of e_0 and a set S of imaginary basis units satisfies |a x| = |a| |x| for every a in W
  and x in A_n exactly when the operators L_s (s in S) pairwise anticommute.
- Prediction: the largest such basis span has dimension 8, 9, 10, 11, 12 for n = 3, 4, 5, 6, 7, attained by
  span{e_0..e_7} plus e_8, e_16, e_32, e_64 as available. The Hurwitz-Radon bound rho(2^n) = 8, 9, 10, 12, 16 caps
  every linear norm-multiplicative subspace, so the bound is attained at n = 3, 4, 5.
- Confidence: n <= 5 high (construction plus bound); n = 6 value 11 about 60 percent; n = 7 value 12 about 50
  percent.
- Control: the same search over A_2 returns dimension 4 (the quaternions), and exact norm residuals on random
  rational operands vanish for a in W and fail for a generic a in A_4.
- Against: a clique larger than rho(2^n) minus 1 (a bug), a basis clique of 12 at n = 6 (refutes the n = 6 value),
  or any nonzero exact residual |a x|^2 - |a|^2 |x|^2 for a in the predicted span.

## P2. Kitaev-Wen pairing count in the Craig construction

- Claim: the ten Hermitian pairing matrices plus the particle-hole sign tau_z form eleven anticommuting generators.
  In Majorana form these are eleven anticommuting real complex structures, and the smallest real space carrying
  them has dimension 64 = 2^6, since rho(64) - 1 = 11 and rho(32) - 1 = 9.
- Prediction: the register on which the paper states the Clifford relations has real dimension a multiple of 64.
- Against: a stated register of real dimension below 64 carrying all eleven relations (the count then needs another
  structure, for example a complex-linear Clifford action).

## P3. Three-term volume potential of De Luca, Silverstein and Torroba (arXiv 2612.30255)

- Claim: for V(rho) = A rho^-18 - B rho^-21 + C rho^-24 with A, B, C > 0, a local minimum exists iff
  B^2 / (A C) >= 4 * 18 * 24 / 21^2 = 192/49, and its value is positive iff B^2 / (A C) < 4. The positive-minimum
  window is the interval [192/49, 4), of relative width 1/49 = (3/21)^2.
- Prediction: exact symbolic check confirms the interval; the coefficients the paper or its code ds-frontier prints
  for this tier, where available, put B^2/(A C) inside the window.
- Against: the paper's minimum lies outside the window, meaning the stated three-term form is not the potential
  minimized.

## P4. E8 in ds-frontier against E8 labels in gororoba-math

- Claim: `appendix-f/check_root_traces.py` of ds-frontier reports all 36 normalized trace entries equal with
  Tr248/30 = Tr27/3.
- Prediction: 36 of 36 agree. Separately, the gororoba-math names E8 and E8-bar at the A_5 strata are labels of
  zero-divisor strata, not the Lie algebra e8, so the contact with the paper is a name collision there; the E8 root
  checks of chatgpt_archive_checks.py are the workspace's Lie-E8 objects. Confidence 70 percent.
- Against: a gororoba-math stratum defined through the e8 root system or its Weyl group.

## P5. FoldMerge kernel as homotopy transfer from A_4 to A_3

- Claim: a contraction (p, i, h) of the sedenions onto the octonions with zero differential requires
  i p = id on A_4, impossible for dimensions 16 and 8, so the stated A-infinity transfer is ill-posed as written.
- Prediction: the dimension count settles it; the FoldMerge poster's barycenter invariant beta u + alpha v is the
  left Perron eigenvector of the two-state stochastic matrix, an elementary identity.
- Against: the archive text supplies a nonzero differential on A_4 with homology A_3.

## P6. Archive keyword audit

- Prediction: after removing paragraphs that recur verbatim across conversations, fewer than 40 conversations keep
  assistant-side mathematics under the keywords tulip, fold-merge or surreal, and every surviving mathematical
  claim either reduces to an existing record (the surreal transfer audit of the work ledger, the valued tower of gororoba-math PR 161, the FoldMerge
  poster) or fails a check.
- Against: a surviving checkable claim with no existing record.
