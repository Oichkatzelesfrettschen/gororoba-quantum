# Approval and readout of the A5-669 replication on Garnet

`CASE.md` beside this file keeps the case as the owner approved it.

## Approval

The owner approved on 2026-11-30 (question tool, 19:13 UTC): "Approve mock + Garnet (Rec.)", for `cases.json` sha256
`ceb9d5ffc972462559dc59d04472e24cd131adebc7b4b954e6af1c3e35f693da`.

| Run | QC | Job id | Billed | Credits | Kept shots per circuit |
|---|---|---|---|---|---|
| `results/iqm/runs/2026-11-30T211951Z-garnet_mock-a5-complex-kernel-garnet-replicate-kernel` | garnet:mock | 01a22e54-22ed-76f8-9cf6-f7c3fd1dda40 | 0 | 0 | 896 to 997 (mock bits are random; acceptance and estimate only) |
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
