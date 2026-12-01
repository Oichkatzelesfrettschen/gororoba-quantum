I'll review PR 1112 read-only: first the workspace and checkout guides, then the diff and the four claims against the case files and the Garnet run.

The guides are loaded. Next I take the branch diff and the case files the four claims name.

The branch adds two commits on top of an older main. I will compare the replicate script with the parent case and read the preregistered rule, the approval, and the analysis.

The s124 rule lives only in `CASE.md`, and that file's commit is later than the job stamp. I am checking the approval quote, the two case builds, and a fresh analysis from the raw counts.

The case file's clock is 19:11 UTC, before the 21:20 submission. Next I recompute the analysis and compare the two case builds.

The scratch file was blocked, so I will recompute the analysis in the interpreter and compare the layouts directly.

Claim 2 holds. Claim 1 does not. Claim 3 holds for the subtracted estimator, and the approval's shift arithmetic matches the counts. Claim 4's owner phrase and digest match the submission; the git commit that adds `CASE.md` is later than the job.

The review used `git diff origin/main...HEAD`, the case files, and the CI interpreter `ci-py3.14.7` (qiskit 2.6.2, package dated 2026-11-08). No provider call. `~/venvs/iqm-pin` is not on this host.

## Claim verdicts

| Claim | Verdict | Evidence |
|---|---|---|
| 1. Script changes only name, shots, and ceiling, and `check` matches the bytes | Falsified | Computed |
| 2. Verdict is "complex strata within tolerance" and every preregistered control holds | Holds | Computed from the raw run |
| 3. s124 rule reads "recurs" at 4.8 standard errors, bounded by the s808 shift | Holds for the subtracted estimator | Computed |
| 4. `CASE.md` predates submission, and the approval quote is exact | Quote and digest hold; git time does not predate the job | Record |

## Findings

**1. `check` does not reproduce the stored s124 circuit.** Computed. On the replicate directory, `scripts/iqm_complex_kernel_replicate.py check` exits 1 at `scripts/iqm_complex_kernel_case.py:875`:

`results/iqm/cases/a5-complex-kernel-garnet-replicate/circuits/s124-real-plus-00.json differs from the build`

The same command on the parent case fails at the parent copy of that same file. Plan order (`order_plan`) checks eight s808 circuits first; those eight match, and the first s124 file does not. A direct `build_operand` for s124 chooses the retained layout `[2, 0, 3, 1]` and seed `37071`, and the IQM JSON has 122 instructions. The stored file has 116. Both have 29 CZ gates. Two `structural_compile` calls agree with each other (`two_compiles_equal True`) and disagree with the file. `diff -q` on the two `circuits/` directories lists no s124 file, and both s124 files are 13506 bytes, so the replicate stored the parent s124 bytes. The parent bytes already fail this interpreter. The replicate claim that the build matched under `check` is false here. The job that ran is the stored file: `cases.json` sha256 `ceb9d5ffc972462559dc59d04472e24cd131adebc7b4b954e6af1c3e35f693da` matches the case directory, both run directories, and `submission.json`.

**2. Three operands are different circuits on the same star.** Computed. `diff -q` reports every s016, s412, and s808 file different and every s124 file identical. Retained layouts:

| Operand | Parent layout | Replicate layout | Physical qubits now | Visibility of the old layout on the new set | Visibility of the chosen layout |
|---|---|---|---|---|---|
| s016 | `[3, 2]` | `[1, 2]` | QB3, QB8 | 0.963195 | 0.963844 |
| s412 | `[2, 3, 0, 1]` | `[2, 0, 3, 1]` | all four, permuted | 0.758778 | 0.760639 |
| s808 | `[2, 3, 1]` | `[2, 1, 0]` | QB8, QB3, QB13 | 0.881719 | 0.886652 |
| s124 | `[2, 0, 3, 1]` | same | unchanged | 0.697701 | 0.697701 |

`build_operand` (`scripts/iqm_complex_kernel_case.py:443`) keeps the layout with the largest predicted visibility. `structural_compile` (`:132`) is calibration-free once the layout and seed are fixed. The script does not edit that rule. The built circuits still differ, because the rule reads the new calibration. Each winning margin is under 0.005. `CASE.md:29-31` says the patch is held fixed and the calibration set is the variable. The qubit set is the same. The wiring of s016, s412, and the null is not.

**3. The star is centred on QB8.** Proved. `rank_stars` (`scripts/iqm_complex_kernel_case.py:221` and `:227`) puts the centre at index 2. `prediction.json` patch is `["QB13", "QB3", "QB8", "QB9"]`, and `cz_product` of that row is 0.989955. `CASE.md:29` says "centred on QB9". The row centred on QB9 is the second star, `["QB10", "QB14", "QB9", "QB8"]`. The parent `CASE.md:88` has the same misnaming. The CZ product in the new prose is the first row's product.

**4. The s124 rule's "recurs" is the pooled subtracted nullity.** Computed. `analyze_run` equals `analysis.json` (`analysis_equal True`). Subtracted s124 is 4.790146 with standard error 0.165852, so z = 4.764, which rounds to the stated 4.8 and clears 3. `CASE.md:17` cites the first run as 4.70 ± 0.13. That is the subtracted value 4.704785, z = 5.256, from the 2026-11-28 `analysis.json`. The same sentence's raw nullity is 4.834. The rule's N_c is the subtracted estimator.

The unsubtracted s124 excess is +0.4068, z = 2.946, which is under 3 and above 2, so the same numeric thresholds call it unresolved. `CASE-approval.md:50` writes that figure as "+0.41 (3.0 standard errors)". One-decimal rounding of 2.946 is 2.9. The common shift is `-8 * r_null = 0.383355`. Adding it to each raw nullity reproduces the subtracted nullity to the printed digits (`recon` equals `sub` for s016, s412, and s124). The approval's statement that one negative null lifts all three readings is the estimator algebra (`a5_complex_kernel_decision.py:135-140`), and the arithmetic matches. After the null cancels, the s124 excess over s412 is 0.0459 with standard error 0.195 (z = 0.24). The approval does not claim a separated s124 excess.

The two halves of the job, copies 0–1 against 2–3, both still verdict "complex strata within tolerance". Subtracted s124 z is 2.97 in half 0 and 3.77 in half 1. The pooled rule still reads "recurs". The call is not uniform through the job.

**5. The Garnet verdict recomputes.** Computed. All four controls are true: mutation z = 45.70, null ratio = -0.04792 (limit 0.08), s016 visibility = 0.954 (floor 0.5), drift z = 0.547 (limit 5). Subtracted distances from 16, 12, and 4 are 0.360, 0.744, and 0.790, all inside 2.0. `decision.rule` is identical across the two predictions, and its `source_sha256` equals `sha256sum` of `gororoba_quantum/a5_complex_kernel_decision.py` (`e13820fca30e74cc4334b9967aab98ff78eb4aa7ea9c63c0971a89645c91c809`). The coherent-audit acceptance table `complex_strata_within` is identical. The audit's predicted numbers differ with the calibration. Half-to-half z is not one of the four controls (`iqm_complex_kernel_analyze.py:74-77`). s016-cplx half-to-half z is 3.519 here and 4.564 on the first run. The sentinel control still passes.

**6. The approval phrase and the digest match; the commit clock does not predate the job.** Record. `submission.json` stores `Owner approved 2026-11-30 (question tool, 19:13 UTC): "Approve mock + Garnet (Rec.)" for cases.json ceb9d5ff…`. `CASE-approval.md:7` quotes those owner words and that digest. The wrapper ("The owner approved on", the extra word "sha256") is a paraphrase of the `--approval` string. `submitted_at` is `2026-11-30T21:20:21Z`. The commit that adds `CASE.md`, `49ecc3c73`, is `2026-11-30T21:24:41Z`, and it is the parent of the results commit, which has the same timestamp. On this worktree the inode mtime of `CASE.md` is `2026-11-30 11:11:20 -0800` (19:11:20Z), before the stated approval and the job. The prose has predictions and no counts from the run. The inode clock is not a git attestation.

**7. The replicate script assigns a fourth name.** Proved. `scripts/iqm_complex_kernel_replicate.py:21-26` sets `CASE`, `OWNER_BOUND_CREDITS`, `CEILING_CREDITS`, and `SHOTS`. `OWNER_BOUND_CREDITS` is unread by `build_from`. The only other read is `tests/scripts/test_iqm_complex_kernel_case.py:173`. It does not change circuits, the rule, or the audit.

**8. The mock "Billed" cell does not match the mock receipt.** Measured, low consequence. `CASE-approval.md:12` lists the mock as billed 0. The mock `results.json` has `billed_seconds` 3.0, `billed_credits` 0.0, and a compile estimate of 5.635904 s. The prose's 5.64 s is that estimate. Mock bits stay out of the analysis.

## What the change asserts beyond the evidence

The commit message and `CASE-approval.md:38-42` state a second-set confirmation on one patch. The s124 instruction bytes are the parent bytes, and they fail `check` on this interpreter. The null that the subtraction uses was recompiled onto a different layout. The noise model predicted null ratios -0.00332 and -0.00490 (`prediction.json` `null_ratio_predicted`). The measured null moved from +0.01621 to -0.04792. The model that chose the new layout does not account for the shift the approval treats as a common calibration offset.

The check that would settle the wiring is a same-layout s808 circuit on set `3dc26f68`, decided by the preregistered null ratio. The check that would settle the byte claim is `check` on the interpreter that wrote the files. That interpreter is not on this host.

## Conjectures

The subtracted s124 recurrence is carried by the second half and by the shared null. Falsifier: a pooled z under 3 when half 1 is weighted equally with a same-layout null. Cheapest test already run: half 0 is z = 2.97. A same-layout null on this set is the next measurement.

s016's complex arm moves inside the job (half-to-half z 3.5 here, 4.6 on the first run) while the sentinel drift stays under 1. Falsifier: that half-to-half z falls under 2 on a third set with the s016 layout held fixed. Cheapest test: the half-to-half column already stored in both `analysis.json` files.

The layout flip is a noise-model tie break, and the measured null move is a coherent effect the audit omits. Falsifier: the same-layout null ratio on this set stays near -0.048. The retained visibility gap on s808 is 0.0049, and the predicted null barely moves, which already weighs against the layout change as the whole of the measured shift.

## Steelman

The submitted job is the stored case: one Garnet job, calibration `3dc26f68`, 3,800 shots, 6 s billed, 3.0 credits, kept fraction 0.893207, at least 3,203 shots on every circuit. The preregistered analyzer, reapplied to the raw counts, returns the stated verdict with all four controls true. The s124 rule, read on the subtracted estimator the case used for the first run, returns "recurs" at 4.8 standard errors, and the approval's common shift of 0.383 is the exact null correction. The script's circuit, rule, and audit functions are the parent module.

The result does not show that a second calibration of the same wiring reproduced the first run. s124's bytes are the parent bytes and do not rebuild here. The null, s016, and s412 were laid out again. The centre is QB8.
