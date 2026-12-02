# IQM Garnet replication of the A_5 complex kernel case on a later calibration set

The case reruns the one-job Garnet reading of ledger row A5-669 (case `results/iqm/proposals/a5-complex-kernel-garnet/`,
run `results/iqm/runs/2026-11-28T034418Z-garnet-a5-complex-kernel-garnet-kernel/`) on calibration set
`3dc26f68-137a-464b-9fb4-e835859d472a`, read live on 2026-11-30. `scripts/iqm_complex_kernel_replicate.py` builds it with the
circuits, operand order, star rule, decision rule and noise audit of `scripts/iqm_complex_kernel_case.py` unchanged. Three things
differ: the case name, 3,800 shots in place of 5,800, and a 7.0-credit ceiling in place of 10.5. The balance holds 7.75 credits
that lapse 2026-12-01T00:00Z.

`cases.json` sha256: `ceb9d5ffc972462559dc59d04472e24cd131adebc7b4b954e6af1c3e35f693da`.

## Question

A5-669 states its own falsifier: a rerun on another calibration set whose null-subtracted N_c leaves the 2.0 tolerance of 16,
12 or 4, or whose s412 plain mutation reads non-negative at 5 standard errors. Does the reading hold on a second set?

The case also asks a second question. The first run's s124 estimate sat 5.26 standard errors above the exact 4 (4.70 +- 0.13).
The identifiability record (`docs/evidence/a5-scalar-mutation-identifiability/README.md`, "A finding beside claim 11") names three
candidate mechanisms and separates none of them: calibration bias, the noise model and the encoding. Does the displacement recur?

## Why a simulation cannot answer it

The question is whether one device reproduces a reading across two calibration sets. A noise model built from either set predicts
s124 at 3.95, below 4 (the first case's `predicted_nullity_subtracted`), so it cannot produce the observed displacement. Only a
second device reading can show whether the displacement follows the set.

## Patch

`rank_stars` ranks the live set's stars by the written rule, and it picks the first run's star again (QB13, QB3, QB8, QB9, centred on
QB9; CZ product 0.989955 against 0.991283 on set `a8782702`). The device patch is therefore held fixed, and the calibration set is
the variable. The full ranking is in `prediction.json` (`star`).

## Estimators and the preregistered rule

The decision rule is the first case's, unchanged (`prediction.json` `decision.rule.source_sha256` `e13820fc...`): tolerance 2.0,
s016 visibility at least 0.5, null ratio at most 0.08, drift |z| at most 5, resolution z 5. The analyzer is
`scripts/iqm_complex_kernel_analyze.py`. The two runs are never pooled, since the rule admits one calibration set per analysis.

A5-669 verdicts:

- **holds on a second set**: the verdict is "complex strata within tolerance" and the s412 plain mutation reads below zero at 5
  standard errors;
- **refuted**: any subtracted N_c leaves the 2.0 tolerance, or the s412 plain mutation reads non-negative at 5 standard errors;
- **no reading**: a control fails (null, s016 visibility or drift).

The s124 displacement is preregistered here and reported, not decided. Let Delta be N_c(s124) - 4 with its standard error s:

- Delta >= 3s: the displacement recurs on a second set on one patch, which weighs against a set-specific calibration bias;
- |Delta| < 2s: the displacement does not recur, which favors a set-specific calibration bias;
- otherwise: unresolved.

The same rule applies to s016 and s412 with their own ideal values. The three subtracted estimates share the s808 null, so their
errors are correlated.

## Predictions and power

`prediction.json` predicts "complex strata within tolerance", z 19 to 70 for the six side tests, and a null ratio of -0.005. It
plans 3,800 shots at a kept fraction of at least 0.5, which is 7,600 kept shots per orientation of a kind. The first run's
standard error of 0.13 at 5,800 shots scales to about 0.16 here. If the displacement recurs at its first size of 0.70, it sits
about 4.4 standard errors from 4.

## Cost

There is one job: 80 circuits x 3,800 shots = 304,000 executions, with active reset (1 cycle) and all-zeros heralding.

| Item | Value |
|---|---|
| Expected execution | 4.70 s |
| Expected runtime | 5.14 s |
| Expected billed | 6 s (3.0 credits; billing v3 says 3.5) |
| Ceiling | 7.0 credits (14 s, cancel at 13 s) |
| 2.2 times overrun | 11.3 s, which clears the cancel threshold by 1.69 s |

The first run billed 8 s against an expected 7.11 s.

## Steps before a submission

1. `check` rebuilds the case offline from `calibration/` and compares bytes.
2. The owner approves the digest for a `garnet:mock` run (0 credits): `submit --dry`, then `submit` and `collect`. That run reports
   acceptance and the compile estimate only.
3. The owner approves the identical digest on `garnet` with `--max-credits 7.0`: `submit --dry`, `submit`, then `collect` at once.
4. The analyzer runs on the run directory, and the readings enter a reply and a ledger row.

If the default set changes before the send, `submit` refuses the retired set. The case is then rebuilt with `--live`, which gives a
new digest and needs a new approval.

## Falsifiers

- The A5-669 falsifier above.
- A mock or QPU refusal of the body voids the case before any credit is spent.

## Retention plan

The run directory, its analysis and the case directory enter `docs/state/research_state.json` in the change that retains them. The
claim (an A5 ledger row) follows in a later change.

## Residual risk

- One patch on two sets cannot separate the noise model from the encoding. A different patch would, and it needs credits the
  balance lacks.
- The ceiling covers a 2.2 times overrun. A larger overrun triggers the collect-side cancel and spends up to 7.0 credits with no
  measurements.
