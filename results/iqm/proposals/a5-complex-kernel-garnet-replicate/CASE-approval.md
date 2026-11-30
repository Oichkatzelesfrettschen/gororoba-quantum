# Approval and readout of the A5-669 replication on Garnet

`CASE.md` beside this file keeps the case as the owner approved it.

## Approval

The owner approved on 2026-11-30 (question tool, 19:13 UTC): "Approve mock + Garnet (Rec.)", for `cases.json` sha256
`ceb9d5ffc972462559dc59d04472e24cd131adebc7b4b954e6af1c3e35f693da`.

| Run | QC | Job id | Billed | Credits | Kept shots per circuit |
|---|---|---|---|---|---|
| `results/iqm/runs/2026-11-30T211951Z-garnet_mock-a5-complex-kernel-garnet-replicate-kernel` | garnet:mock | 01a22e54-22ed-76f8-9cf6-f7c3fd1dda40 | 3 s (mock, unpriced) | 0 | 896 to 997 (mock bits are random; acceptance and estimate only) |
| `results/iqm/runs/2026-11-30T212019Z-garnet-a5-complex-kernel-garnet-replicate-kernel` | garnet | 01a22e54-874d-70d7-80b9-74abd3e8e5e3 | 6 s | 3.0 | 3,203 or more of 3,800 (kept fraction 0.893) |

The mock compile estimated 5.64 s. On Garnet the job ran 0.298 s of compilation and 5.439 s of execution, for a runtime of
5.738 s. The prediction was 4.70 s of execution, a 5.14 s runtime and 3.0 to 3.5 credits. The balance after the run is 4.75 credits,
which lapse 2026-12-01T00:00Z.

## Readout

`analysis.json` comes from `scripts/iqm_complex_kernel_analyze.py` under the unchanged rule. Mock runs are excluded. Values are
given +- one standard error.

| Operand | Ideal (complex) | N_c | Null-subtracted N_c | Case prediction (subtracted) | Set a8782702 (A5-669) |
|---|---|---|---|---|---|
| s016 (e_1 + i e_3) | 16 | 15.98 +- 0.12 | 16.36 +- 0.15 | 16.04 | 15.81 +- 0.13 |
| s412 (e_1 + i e_26) | 12 | 12.36 +- 0.14 | 12.74 +- 0.17 | 12.15 | 11.99 +- 0.13 |
| s124 (e_1 + i e_18) | 4 | 4.41 +- 0.14 | 4.79 +- 0.17 | 3.94 | 4.70 +- 0.13 |

The controls:

- s808 null ratio: -0.048. The first run read +0.016.
- s016 visibility: 0.954.
- Inner-outer drift: z 0.55.
- s412 plain mutation: -0.603 +- 0.013, which is 45.7 standard errors below zero.
- Each control holds.

**Verdict: complex strata within tolerance.** All three subtracted readings lie within 2.0 of 16, 12 and 4, and the mutation
reads below zero, so the A5-669 falsifier is not met on a second calibration set on one star.

Preregistered s124 reading: Delta = 4.79 - 4 = +0.79, with s = 0.166, so Delta = 4.8 s. This is at least 3s, so by the
preregistered rule the displacement recurs on a second set on one patch.

Two observations bound that reading:

- This run displaces all three subtracted estimates upward: s016 by +0.36 (2.3 s) and s412 by +0.74 (4.5 s). The first run
  displaced s124 alone.
- The s808 null moved from +0.016 to -0.048. Subtracting a negative null raises every estimate by a common amount.

Before the subtraction the displacements are smaller: s124 is +0.41 (3.0 standard errors), s412 +0.36 (2.6) and s016 -0.02. The
three subtracted estimates share the one null reading, so they are correlated, and the s124 excess is not separated from that
common shift. Hypothesis: the s124 displacement on set a8782702 and the common upward shift here have different mechanisms; s124
exceeds the other two strata on both sets before subtraction (+0.41 here against +0.36 and -0.02). The next discriminating
reading is a second star on one set, which separates the patch from the encoding.

## Corrections after the local review (codex and grok, 2026-11-30)

The measured result stands: `analysis.json` recomputes byte for byte from the raw files (codex), and every control holds.
The case text above and in CASE.md overstated four things.

- **The calibration set is not the only variable.** `rank_stars` picked the first run's four qubits, but `build_operand` ranks
  logical layouts by the predicted visibility on the live set. It re-chose the layouts of s016 ([3, 2] to [1, 2]), s412
  ([2, 3, 0, 1] to [2, 0, 3, 1]) and the s808 null ([2, 3, 1] to [2, 1, 0]), each by a predicted margin under 0.005. Their
  64 circuit files differ from the first run. Only the 16 s124 circuits are byte-identical, so s124 alone compares one
  circuit across two sets. The run is a calibration-adaptive rebuild on the same star, and the null's shift from +0.016 to
  -0.048 mixes a set change with a layout change.
- **The s124 rule was stated before the run and bound by no digest.** CASE.md was written at 19:11 UTC, before the 21:20 UTC
  submission, but it entered git at 21:24 UTC. The digest-bound `cases.json` and `prediction.json` carry only the original
  rule. The s124 reading is therefore a stated threshold applied after the run, not a repository-proved preregistration.
  A future case binds such a rule inside `prediction.json`.
- **The star is centred on QB8.** `rank_stars` puts the centre at index 2 of the patch (QB13, QB3, QB8, QB9). CASE.md, like
  the parent case, says QB9.
- **The mutation falsifier** fails whenever the s412 plain mutation does not read below zero by at least five standard
  errors (`a5_complex_kernel_decision.py`), not only when it reads non-negative. The reading here is 45.7 below.

Two numbers are sharpened:

- Before subtraction, s124 sits 2.95 standard errors above 4, not 3.0.
- After the common null cancels, s124 exceeds s412's excess by 0.046 +- 0.195. No s124-specific excess is separated from
  the common shift.

The noise model predicted null ratios of -0.0033 and -0.0049 for the two builds (`prediction.json`). The measured
null moved from +0.016 to -0.048, so the model accounts for neither reading. A same-layout s808 circuit on set
3dc26f68 is the measurement that separates the set from the layout.

Split by halves of the job, the subtracted s124 reads 2.97 and 3.77 standard errors (grok). The s016-cplx half-to-half z is
3.52, which is not one of the four controls.

The byte check: `iqm_complex_kernel_replicate.py check` matches under ALIENWARE `~/venvs/iqm-pin` (qiskit 2.6.2, aer 0.18.2,
numpy 2.5.4), and so does the parent case's check under `~/venvs/gq-max`. Both reviewers saw s124-real-plus-00 differ under
the build host's `ci-py3.14.7`, and the parent case fails there the same way. That host dependence belongs to the parent
builder and is not new here.
