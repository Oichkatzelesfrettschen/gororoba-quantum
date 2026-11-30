# Advisor: PR 1100 (last reviewer)

Each Advisor item and its disposition.

1. **The string-encoded floats meet the float-free test by encoding, not by exactness.** Fixed. The record holds plain floats, written inside the runner image with `ci/runner_image_records.py write` and bound with `add` in `ci/runner_image_records.json`. `check` passes, and the host replay also matches.
2. **The P1b sentence may restate the estimator shift and is too strong for a statement.** Fixed.
   - The record now carries each arm's `pair_b_class_means_pooled` and `n_c_hat_pair_b_from_class_means`: 10.15, 12.03 and 11.93, against the measured 9.75, 12.04 and 12.05.
   - The loading is the same line of evidence as the N_C_hat shift, and the claim says so in its boundary.
3. **The PR title and body are stale.** Fixed. The body now states the archives, `Closes #1095`, the five historical IBM reads, and each recompiled run's commit and flags.
4. **The pulse ratio 3.6 to 4.2 mixes compilation and boxing.** Fixed. The claim and correction cite 4.16 on the three PUBs the two arms compile alike.
5. **The no-randomization layered arm is stated as fact.** Fixed. It is worded as a proposal "if the runtime can build one".
6. **Prose-pinned claims.** No change needed. The registry accepts them, and that evidence class needs no replay gate.
