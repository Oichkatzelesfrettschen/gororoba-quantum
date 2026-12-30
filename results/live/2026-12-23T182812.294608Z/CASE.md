# Kingston four-qubit Grover depth law

Awaiting approval. Nothing is submitted.

## Question

Does the retention of a four-qubit Grover search on ibm_kingston follow a geometric depth law
through three iterations, and does the same data measure the bias of low-depth amplitude
estimation on this chip?

The marked probability after k iterations is P_k = sin²((2k + 1)θ) with sin θ = 1/4:
0.0625, 0.4727, 0.9084 and 0.9613 at k = 0 to 3. The retention is
λ_k = (p_k − 1/16) / (P_k − 1/16). A loss that removes the same fraction of the search plane
in every iteration gives λ_k = A r^k, and then f = λ_3 − λ_2²/λ_1 = 0. A coherent rotation
error, leakage or a depth-dependent loss moves f.

The oracle carries its marked string, so the job searches nothing unknown. It measures how a
chip executes the iteration (Smolin, Smith and Vargo, arXiv:1301.7007, on compiled
demonstrations whose answer is known), and it claims no speedup: a quadratic speedup needs
error-corrected scale before it pays (Babbush et al., arXiv:2011.04149).

## Prior work and the open result

- The three-qubit Garnet run (docs/design/iqm-garnet-grover-depth-sedenion-walsh.md, Result)
  measured f = −0.122 ± 0.039 on mark 101 (λ = 0.831, 0.730, 0.519), outside its calibrated
  model at z = −3.4, and f = 0.061 ± 0.041 on mark 011. The third iteration retained less
  than the first two predicted on one mark only; the mechanism is open.
- Khan and Faryad (arXiv:2611.16398) reduce noisy Grover search to Bloch-type equations in the
  search plane; under a global depolarizing channel the retention decays geometrically and
  the rotation is not slowed. docs/design/iqm-garnet-grover-plane-model.md applies that frame
  to the Garnet circuits.
- Suzuki et al. (arXiv:1904.10246) estimate an amplitude without phase estimation by maximum
  likelihood over circuits at several iteration counts; Giurgica-Tiron et al.
  (arXiv:2012.03348) analyze depth-limited schedules under depolarizing noise. The k = 0 to 3
  series here is such a schedule, so the run also reads that estimator's bias on hardware.
- AbuGhanem (arXiv:2406.16018) characterizes three-qubit Grover search on IBM 127-qubit
  devices; this case adds a fourth qubit, a third depth and a preregistered depth statistic.

## Design

Twenty circuits (gororoba_quantum/grover4_depth.py): marks 1011 and 0100 at k = 0, 1, 2, 3,
plus the readout pair 0000 and 1111, each twice. The two marks complement each other bit by
bit, so the asymmetric part of a wire's readout error enters them with opposite signs, and a
mark-dependent f separates the oracle from that part. A symmetric flip moves both the same way. ANU draw docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json
gives the transpiler seed (index 0), the simulator seed (index 1) and, from index 2, a
Fisher-Yates order of the ten cells. The order consumes indices 2 to 10, values 61451, 62579,
16167, 28335, 61774, 2973, 34906, 28591 and 58541, without a rejection. The first three-iteration cell moves to position zero,
since the first member fixes the layout of all others. The order is then mirrored, so a
linear drift over the job adds the same total to both copies of every cell. That common shift
of every frequency still moves f; the mirror removes only the differences between cells.

The compile starts from a star template (wire 0 on a degree-three qubit, live_run
TILE_TEMPLATES): 37, 75 and 113 CZ at k = 1, 2, 3. This dry run places three disjoint
replicas, physical qubits [104, 105, 106, 117], [58, 70, 71, 72] and [57, 66, 67, 68].
The cap is five, and three passed the placement floor. Replicas share each PUB, so the
count leaves the charge unchanged. The corner qubits 0 to 4 and 16 are excluded.

## Exposure and price

20 circuits × 26,624 shots = 532,480 executions at the default 250 µs repetition delay,
classified readout, no suppression and no twirling. The 23 settled ibm_* jobs at 250 µs in
results/live/qpu-job-inventory.json fit 2.10 s + 269.5 µs per execution, with largest residual
0.51 s, so this job predicts 145.6 s. The ceiling is 160 s. The reserve is 60 s, so the job
needs 220 s free. The account holds 108 s at planning and 271 s from 2026-12-27 (Pacific),
when earlier usage returns. Runtime billing can differ from this fit. The settled charge is
reported against 145.6 s.

## Predictions

The calibrated Aer model of this dry run (depolarizing gates, T1/T2 idle, readout) gives,
pooled over both copies:

| mark | p_1 | p_2 | p_3 | λ_1 | λ_2 | λ_3 | f |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1011 | 0.4064 | 0.706 | 0.6808 | 0.8386 | 0.7607 | 0.6879 | -0.0021 |
| 0100 | 0.414 | 0.7148 | 0.6915 | 0.8569 | 0.7711 | 0.6998 | 0.0059 |

The model is geometric within its sampling error. The data standard error of f is about
0.0037 per mark at 2 × 26,624 × 3 shots. That se is binomial for the pooled frequency of
these three fixed placements, and the binomial variance of a sum over placements with
different p is at most the pooled-p value, so it is conservative for that estimand; it is not
an se over a population of placements. The maximum-likelihood counting angle, fitted with the
noiseless law to the model's noisy frequencies, reads 0.1661 and 0.1677 against
asin(1/4) = 0.2527 (bias -0.0866 and -0.0849).

## Decision rules

Fix these before the run. Compute f per mark with gororoba_quantum/grover4_depth.py
depth_statistic, pooling both copies and every healthy placement. Compute its model
counterpart from this record's summary with the same function (model n = 2 × R × 26,624 for the R placements the run-day
record holds; R = 3 here).

1. Depth law: |f − f_model| > 3 √(se² + se_model²) on a mark rejects the
   calibrated incoherent model on Kingston for that mark. Inside
   the bound, no bend beyond the model is resolved at 113 CZ on this chip. The Garnet value −0.122 would sit near 23 combined SE.
2. Oracle or readout: a difference in f between the two marks beyond 3 SE marks a
   mark-dependent effect. The asymmetric part of each wire's readout error enters the two
   complementary marks with opposite signs, and the readout pair measures it.
3. Placement: f per placement is descriptive only (three placements carry no
   independent-trials bound across sites).
4. Counting: report the counting angle and its bias against asin(1/4) and against the
   model's bias, descriptively.

## Void and stop

Void the job on incomplete custody, an invalid compiled trace or a calibration change within
the job. Exclude a placement, and name it, when its observed readout-pair assignment falls
below 0.90 on any wire. Run one job with one attempt. Stop on any refusal, uncertain send or
failed check. A resubmission needs a new approval.

## Why the device

Aer with the calibrated model stays near the geometric law (model f within ±0.006 of zero).
Only the device supplies the coherent CZ and single-qubit errors, leakage and crosstalk that
could bend the depth law. The question concerns the device itself, which the repository
routing admits for IBM hardware below 16 qubits.

## Commands

Dry run (this record), from gororoba_quantum/ with GOROROBA_IBM_ACCOUNT empty:

```sh
"$PYTHON" live_run.py --out ../results/live --groups grover4_depth --backends ibm_kingston \
  --shots 26624 --rep-delay 0.00025 --max-execution-seconds 160 --max-total-execution-seconds 160 \
  --reserve-seconds 60 --min-remaining-seconds 30 --max-replicas 5 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0-4,16 --seeds 1 \
  --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#0 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#1
```

Submit, after approval and once usage() leaves at least 220 s, from the repository root:

```sh
sh scripts/approved_run.sh --check '"$PYTHON" ../scripts/preflight_check.py --provider ibm "$RUN"' -- \
  (the dry-run flags above)
```

The submit plans afresh on the live calibration. A changed layout or calibration value
writes approval_required and sends nothing.
