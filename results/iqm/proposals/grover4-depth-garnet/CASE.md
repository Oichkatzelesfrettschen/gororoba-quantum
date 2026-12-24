# IQM Garnet arm of the four-qubit Grover depth law

Status: held, not submitted to `garnet`. The review of 2026-12-24 found that the design confuses ordinary drift with a
bend (section "Why the case is held"). The `garnet:mock` job `01a2a61f-5910-723a-b485-358dc82527dd` accepted the bytes at
0 credits with a compile estimate of 8.12 s. The bytes
below are built with `build --live` against Garnet calibration set `092df1e6-353e-47ee-bec8-700b0bde5bd5` (read
2026-12-24T03:28Z) and pass `check` in the pinned `iqm-pin` environment (`docs/PYTHON.md`, Defaults). Garnet replaces its
set about daily, and a new set means a rebuild, a new digest and a fresh approval.

- Case directory: [grover4-depth-garnet](../../cases/grover4-depth-garnet/cases.json), built by
  `scripts/iqm_grover4_depth_case.py`.
- `cases.json` sha256 `8a4a72c142700d957e23bd7e7b15025b9abda18f52bbae9b5b35d54bad45509d`; `prediction.json` sha256
  `16d5833120fd6d6c95811ef621dd6485e0ad06646b3bbc58eff7ec641232113b` (bound as `prediction_sha256`).
- Backend `iqm:garnet`, pay-as-you-go 0.50 credits per second. Balance 30.00 credits, expiring 2027-01-01T00:00Z
  (December 31, 4:00 PM Pacific), read 2026-12-24.
- Companion case: [ibm_kingston](../../../live/2026-12-23T182812.294608Z/CASE.md), the same twenty logical circuits.

## Question

On one Garnet calibration, does the marked-state retention of the four-qubit Grover search of marks 1011 and 0100
follow the geometric law lambda_k = A r^k through three iterations, beyond what the calibrated noise model predicts?
The statistic is f = lambda_3 - lambda_2^2 / lambda_1
with lambda_k = (p_k - 1/16) / (P_k - 1/16), P_k = sin^2((2k + 1) asin(1/4)) = 0.0625, 0.4727, 0.9084, 0.9613 at k = 0 to 3.
f is zero under any geometric law, and a common multiplicative loss keeps it zero. Readout is affine in p, so it moves
f; the model carries it at its calibrated values, and the readout pair measures it in the job.

The oracle carries its marked string, so the circuits search nothing unknown and give no speedup for any classical
search: they measure how the chip executes the Grover iteration (Smolin, Smith and Vargo, arXiv:1301.7007, on compiled
demonstrations with known answers).

The retained three-qubit Garnet Grover run (`docs/design/iqm-garnet-grover-depth-sedenion-walsh.md`) read f = -0.122
against the model's +0.010 on the line QB20-QB16-QB17. This case asks whether a bend appears in the four-qubit search on
Garnet, and the Kingston case asks the same on a second vendor's chip with the same circuits.

## Why a simulation cannot answer it

`iqm_sim` carries depolarizing PRX and CZ, idle T1 and T2 and readout assignment, and no coherent error, leakage or
crosstalk. Its loss is per gate, not per iteration, so it reads f near zero but not at zero (+0.018 and +0.009 here,
from uneven gate counts per iteration and readout). A bend beyond the model needs an error that the model omits, which
only the chip shows.

## Mechanism and circuits

- Logical circuits: `gororoba_quantum/grover4_depth.py` `logical(mark, k)`. Hadamards on all four wires, then k
  iterations of a phase oracle on the mark (X on its zero bits, a multi-controlled Z, X) and the inversion about the mean.
  `readout(bits)` prepares 0000 or 1111.
- Native compilation: qiskit `transpile` at optimization level 3 onto the star (wire 0 at the center, wires 1 to 3 its
  leaves), basis r and cz, then converted to Garnet prx, cz and measure, with each run of prx between two CZ fused into
  one and the residual Z frame carried through the CZ (`iqm_garnet_followup.fused`). Fusion halves the prx count (372 to
  183 at k = 3 for mark 1011) and raises the predicted marked probability at k = 3 from 0.316 to 0.365 on the calibration of 2026-12-23. The transpiler seed is index 40 of
  `docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json` (the Kingston case takes indices 0 and 1, and its order reads
  nine values from index 2 without rejections; `order()` refuses to read index 40 or beyond).
- Every native circuit's noiseless outcome distribution equals the logical circuit's law to 1e-9
  (`compile_star`), and the self-test requires a circuit with its CZ removed to fail that check.
- Qubits: every star of a degree-three qubit and three neighbors on the calibration (36 stars, every one scored), ranked by the model's mean
  marked probability at three iterations over both marks. This build picks QB14 with leaves QB9, QB13 and QB18
  (score 0.3427; next QB4 with QB3, QB5 and QB9 at 0.3247). A rebuild ranks again.
- CZ count: 0, 37, 77 and 115 at k = 0 to 3 (the Kingston compile has 0, 37, 75 and 113); prx count 4, 60, 123 and
  183 or 184.

## Operands and order

One job of 20 circuits at 20,000 shots each (400,000 executions), heralding `zeros`, one active-reset cycle
(`iqm_signed_probe.OPTIONS`). Members are the eight search cells (two marks times four depths) and the readout pair, each
twice, in the Kingston case's order: a QRNG shuffle of the ten cells, the first k = 3 cell moved to the front, then mirrored.
A drift linear in position shifts every pooled frequency by one common constant, so it adds no difference between cells;
the common shift still moves f (0.01 in every frequency moves it by about +0.007, 1.1 se).

`m1011_k3_a m0100_k1_a ro1111_a ro0000_a m1011_k0_a m0100_k0_a m0100_k2_a m0100_k3_a m1011_k2_a m1011_k1_a | m1011_k1_b
m1011_k2_b m0100_k3_b m0100_k2_b m0100_k0_b m1011_k0_b ro0000_b ro1111_b m0100_k1_b m1011_k3_b`

## Estimators and the preregistered rule

Fixed in `prediction.json` (`decisions`) and implemented by `analyze`:

- Void: the readout pair gives each wire's assignment fidelity; a wire below 0.90 voids the job.
- Per mark, the marked frequency p_k pools both copies over the kept (heralded) shots. f and its delta-method standard
  error come from `grover4_depth.depth_statistic`.
- Bend: z = (f - f_model) / se. |z| > 3 reads "bend beyond the model"; otherwise "no bend beyond the model". The
  comparison is against f_model (+0.018 and +0.009), not against the geometric law's 0.
- Reported beside it, deciding nothing: z_geometric = f / se against the geometric law's 0. On the model's own
  frequencies it reads +3.0 for 1011, so a device that follows the geometric law exactly would read near -3.0 against
  the model; the verdict names the model as its null for that reason.
- Mark dependence: z of the two marks' f difference; |z| > 3 reads "mark-dependent".
- Reported, deciding nothing: the maximum-likelihood counting estimate of theta (Suzuki et al., arXiv:1904.10246) and its
  bias against asin(1/4).
- A run on `garnet:mock` is refused by the shared reader (`garnet_followup_analysis.read_job`). A run of other case bytes or
  another calibration set is refused by the digest and calibration checks.

## Predictions and power

The model:

| Mark | p_0 | p_1 | p_2 | p_3 | lambda_1 | lambda_2 | lambda_3 | f_model | se at 33,600 kept shots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1011 | 0.0601 | 0.3132 | 0.4145 | 0.3332 | 0.6112 | 0.4162 | 0.3012 | +0.018 | 0.0059 |
| 0100 | 0.0649 | 0.3211 | 0.4384 | 0.3522 | 0.6304 | 0.4443 | 0.3223 | +0.009 | 0.0062 |

- The se column takes the kept fraction of the retained Garnet Grover jobs (0.84 of 40,000 shots per depth and mark). A
  3 se threshold resolves a bend of about 0.019 from the model.
- The retained three-qubit bend (-0.122) would read about -21 to -24 se here.
- The counting estimate reads theta = 0.120 against asin(1/4) = 0.253 under the model for 1011, a bias of -0.133 rad. Noise
  biases the estimator, and the job measures that bias.
- Kingston comparison: the IBM case predicts f = -0.002 and +0.006 with se 0.0037, lambda_1 of 0.84 to 0.86 on 37 CZ.
  Garnet's lambda_1 is 0.61 to 0.63 on the same CZ count.

## Cost

- Execution prediction: 6.876 s from `execution_seconds`, the sum of `schedule_model_garnet` of
  `docs/evidence/iqm-billing-v4/billing_v4.json` and `BILLING_MODELS["v3"]` of `scripts/iqm_measurement_sequence.py`
  (`garnet_fits.v3` of the same record, entered by this change as the first case sized from it) (fixed 0.135 s, 13.0 us per circuit-shot, 1.257 s per second of shots
  times summed circuit duration).
- Calibration of that model: on the retained Garnet Grover job `01a20023-427c` it predicts 2.240 s against 1.999 s
  executed (test `test_price_model_reproduces_the_retained_garnet_grover_job`, band 0.26 s). One job carries the test,
  and its residual (0.24 s) sits near the band; the ceiling's 3 s margin covers a miss ten times that size.
- Billed seconds: ceil(runtime), with runtime = compilation (0.44 s on the retained job) plus execution, so about 8 s
  and 4 credits.
- Ceiling: `max_credits` 6.0 on `garnet` (12 s; the collector cancels at 11 s), 0.0 on `garnet:mock`.
- Balance after the expected charge: about 26 credits of the 30, which expire unused on December 31.

## Steps before a submission

1. Rebuild with `build --live` when Garnet's calibration set differs from the one above, then `check` in `iqm-pin` on the
   compute workstation; commit the rebuilt case and record the new digests here. The `check` gate and `garnet_followup_analysis.read_job` (which compares the run's
   `cases.json` with the committed one) both refuse a run of uncommitted bytes.
2. Owner approval quoting the new `cases.json` sha256 for the `garnet:mock` job; `submit --dry`, then the mock submit
   and `collect`, which report acceptance and the compile estimate only.
3. Owner approval quoting the same digest for `garnet`; `submit --dry` and the submit with `--max-credits 6.0`,
   then `collect` at once.
4. If the calibration set changes between the mock run and the QPU run, rebuild and ask again.

## Hardware-probe rules

`docs/notes/algebra_circuit_rules.md` ("Hardware probes") binds a case that reads an algebraic property. This case reads a
noise statistic, and meets the rules that carry over: a mutated circuit fails the ideal check, the arms are mirrored about
the job's center, the k = 0 circuits are the arm whose ideal signal is uniform, the digest binds the prediction, and mock
runs and other calibration sets are refused. No kernel-minus-control difference applies. A coherent first-order error is
the effect under test, so nothing in the job cancels it.

## Why the case is held

Computed on the committed prediction (33,600 kept shots per depth and mark):

- The compile measures the marked bits on different qubits at k = 1 (QB13, QB18, QB9, QB14) and at k = 2 and 3 (QB9, QB13,
  QB18, QB14), and `analyze` applies no readout correction. A rise of the QB18 error on a prepared 1 from 0.037 to 0.09, which
  passes the 0.90 void floor, moves f by +3.0 se for mark 1011 and -3.9 se for 0100; the same on QB13 moves it by -3.9 and
  +3.4 se. Each 0.01 of such a rise moves f by about 0.65 se.
- The mirrored order cancels a linear drift and leaves a quadratic one: k = 3 of mark 1011 sits at positions 0 and 19, k = 1 at
  9 and 10. A quadratic drift of -0.02 at the ends of the job moves f by -3.6 and -2.8 se.

A successor keeps one measurement order at every depth, corrects p_k with the readout pair, balances the squared
positions over the depths, and names the decision that each verdict changes.

## Falsifiers

- The statistic sees a planted bend: a geometric retention gives f = 0 and a third-iteration drop in p_3 of 0.03 or 0.08
  is resolved (`tests/gororoba_quantum/test_grover4_depth.py`). At 33,600 kept shots a drop of 0.03 is about 5 se.
- The analyzer on synthetic runs of the model device (`iqm_garnet_followup.synthetic_run`): the model reads "no bend
  beyond the model" for both marks; 0.05 moved off mark 1011 at k = 3 reads a bend on 1011 alone and "mark-dependent";
  a 15 % flip of wire 0 in the 0000 preparation voids the job; a `garnet:mock` run is refused
  (`tests/test_iqm_grover4_depth_case.py`).
- A mutated circuit (CZ removed) fails the ideal check (self-test).
- The price model misses the retained Garnet Grover job by more than 0.26 s (test).

## Retention plan

The run directory under `results/iqm/runs/`, the analysis JSON beside the retained Grover analyses, and the
`docs/state/research_state.json` entry, in the change that retains the run. The claim follows in a later change.

## Residual risk

- The star is chosen by the model, which omits coherent error; the chosen qubits may carry a larger coherent error than
  a lower-ranked star.
- At 115 CZ the predicted marked probability at k = 3 is 0.33 to 0.35, well above 1/16. A device loss twice the model's would
  bring it near 0.15, where lambda_3 is still resolved but f has a larger se.
- The bytes were built on the build host and reproduce byte for byte under `iqm-pin` on the compute workstation
  (`check` and both gates, 2026-12-24).
- Readout drift from the calibrated values enters f uncorrected; the 0.90 void floor bounds it and the readout pair
  reports it.
- The planned se takes a kept fraction of 0.84; the retained reader constant is 0.856, so the planned se is slightly
  conservative.
- The price model's split into schedule and excess terms is not identified, only their sum (13.0 us per circuit-shot);
  one retained job calibrates it.
- The Kingston and Garnet compiles differ (113 against 115 CZ at k = 3, different single-qubit decompositions), so
  the comparison is the same logical circuits, not the same native circuits.
