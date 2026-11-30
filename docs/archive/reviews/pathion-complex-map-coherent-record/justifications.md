# Justifications: PR 1100 review findings

Reviewer: agy Neon low, at head 35d6c8f94 (brief and report beside this file). Each finding is checked against the source, and the Advisor reviews last.

1. **The twirled templates' x gates include non-DD gates, so the pulse ratio is wrong.** Refuted for the twirled arm, valid in part for the DD arm.
   - On the twirled template of PUB 1, all 724 x gates sit in `barrier x delay x barrier` groups: an XX pair inside each box's idle slot, so each is a decoupling pulse. The reviewer's bound of x ≤ 2/3 of delays assumes the delay-x-delay form, which the boxed schedule does not use.
   - The check found that the DD arm's recompiled PUBs 3 to 10 carry 8 x gates of the circuit itself, with no delay beside them.
   - Fixed: `qubit_profile` counts as a pulse only an x with a delay beside it on its own qubit, and reports the other x gates as `circuit_x_measured_qubits` ([8, 0] on PUBs 3 to 10). The ratio range stays 3.62 to 4.16. The claim cites 4.16, the ratio on PUBs 0 to 2, which the two arms compile alike (Advisor).
2. **Per-replica normalization by a near-zero visibility dominates the profile.** Valid, and it changes the result.
   - The baseline pair-B v_out reads -0.0616 on replica 2.
   - Fixed: the record adds a pooled normalization (mean v over the replicas, divided by mean v_out). Under it, the baseline-to-DD delta loads on the sign classes: p 0.028, R² 0.218 against 0.182 for the bits, with L_A -0.40, L_M +0.18 and U -0.03.
   - P1b records this as added after review, and the claim, the correction section and the PR body state both normalizations.
   - The Advisor asked whether the loading only restates the estimator shift. The pooled class means give N_C_hat(B) = 8 + (6 v_M - 2 v_A) / v_U = 10.15 and 12.03 against the measured 9.75 and 12.04, so it does. The claim moves the loading to its boundary as the same line of evidence.
3. **"0.25 to 0.43 of its delay" cites no field of the record.** Valid. Fixed: `template_diff.delay_total_ratio_range` = [0.249, 0.434], and the text says "total delay".
4. **"The baseline and twirled arms compile identically" overstates the check.** Valid. Fixed: the claim says they "share every qubit's CZ partner order".
5. **Synthesis: pair A's complex member was not recompiled, but its real twin was.** Accepted as stated. The claim names e_1 + e_3 among the recompiled members, so pair A's estimate and c(e_1 + e_3) carry the confound, and e_1 + i e_3 alone does not.
6. **Conjecture: the DD arm's routing avoids a worse edge.** Recorded as an open hypothesis, with its zero-QPU test: summed calibrated CZ error per routing, and a paired Aer replay of both ISA files under one calibration. It is not run in this PR.
