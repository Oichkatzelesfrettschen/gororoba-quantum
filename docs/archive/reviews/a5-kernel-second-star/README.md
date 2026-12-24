# Review: A_5 kernel circuits on a second Garnet star, and the held Grover depth case

Tier T3 (hardware and spend). Three `agy` passes on `gemini-4-neon-high` (`workspace/agy-review.sh`), on the host with the repository's
interpreter and tests. Each ended with exit 5 for branch-tracking entries that other worktrees wrote to the shared git config; the reviewed tree was
clean. Input class public. The Advisor read the design before the build. It timed out twice on the final bytes, so the approved job had no outside
read of its last version, which the owner was told before approving it.

## Grover depth case on Garnet, head 09a95620f

Verdict: skip as written. The author recomputed the first two rows.

| Finding | Disposition |
|---|---|
| The compile reads the marked bits on other qubits at k = 1 than at k = 2 and 3, so a readout rise inside the void floor moves f by 3 to 4 standard errors | Confirmed (+3.0 and -3.9 on QB18, -3.9 and +3.4 on QB13): the case is held |
| The mirrored order leaves a quadratic drift, worth -3.6 and -2.8 standard errors at an amplitude of -0.02 | Confirmed: the case is held, and the Kingston case, which shares the order, waits for a new one |
| No outcome changes a next action | Accepted: the case is held |
| Realistic coherent errors stay inside 3 standard errors; the comparison with ibm_kingston is confounded by the compile | Not recomputed; both stand as reasons to hold |
| A second star for the A_5 complex kernel case is the better use of the credits | Taken by the owner's choice of 2026-12-24 |

## Second-star case, head f7ee68451

Verdict: change before running.

| Finding | Disposition |
|---|---|
| Garnet plays two SX pulses for every PRX angle but a quarter turn, while `exact_law` scales the angle | Confirmed in the captured IQM documentation and by computation. The verdict on whether gate errors account for the reading is removed; the case states the effect of both models |
| The linear probe inversion compresses large errors and aliases | Fixed: arcsine of the difference of two trains of opposite sign, with no size at saturation; planted errors of 0.035 and 0.05 are recovered |
| Leakage or a quadratic drift reads "recurs; beyond" | The account verdict is removed; the case states drift and leakage as residual risk |
| Single-sign probes move with readout drift | Fixed: the two signs cancel an offset, tested at 0.03 |
| An unresolved s124 visibility raises, and the account rule is one-sided | Fixed: "no reading", tested; the account rule is removed |
| The outcome table collapses verdicts and names work that no plan holds | Fixed: three outcomes, each tied to the boundary of the retained claim |
| 9 s and 4.5 credits against 5.0; the overrun margin is 0.19 s above its floor; an age is wrong | Fixed: 5,000 shots, 4.5 to 5 credits, both ages. The job billed 6 s, 3.0 credits |

## Final change with the retained run, head 47e0aa955

Verdict: change first; the reader's own tally, simulator and comparison with `origin/main` confirm the numbers, the probe signs and the unchanged defaults. Its report file was
lost in a restart of the host and read back from the reader's session store.

| Finding | Disposition |
|---|---|
| Neither new document has an inbound link | Fixed: rows in `docs/README.md` and in the index of this directory |
| The new gate and the Grover case gate declare no `replays` | Fixed: both declare the three records, exempt in `ci/runner_image_records.json` because an approval binds their bytes |
| The conditional phase grows by 33 percent at three times the loss, not 25; the mock ran on its own calibration set | Fixed in `CASE.md` |
| `decide` divides by a zero standard error | Fixed: "no reading", tested. Boundary for `probe_sizes`: `split_counts` refuses an empty circuit before it |
| The bound rule says "within" 2 standard errors and the code tests strictly below | Boundary: equality has no weight in the counts, and the approved text keeps its bytes |
| The shifts of a pulse error depend on how a negative angle is sent | Confirmed; settled from the source of iqm-pulse, which folds the angle. `scripts/iqm_a5_pulse_model.py` recomputes the shifts and fits: the compiler's rule predicts no displacement for either first-star run. A first version of the correction (c52698a24) called a pulse error a live explanation and is withdrawn |
| The probed errors explain neither the lost signal nor the offsets | Added to `CASE.md` |
| Readout offset on QB11; unused second bit of the CZ probes; the half-to-half comparison is left out | Boundary: the two signs cancel the offset, and the reader finds no drift between the halves (at most 1.7 standard errors) |

## Correction, head 8b36a036e

`auto-t3` of `workspace/opencode-redteam.sh`, answered by `opencode-go/deepseek-v4.1-flash#high`, exit 0, tree clean. Verdict: change first. The reader reproduced
`pulse-model.json` byte for byte, the unchanged defaults and the bound records.

| Finding | Disposition |
|---|---|
| `CASE.md` and this record still state the withdrawn explanation beside the new script | Fixed: that commit left both files out; they land in the commit that adds this section |
| The first-star mean before the subtraction is 4.62 +- 0.09, not 4.67 | Refuted: 4.62 is the unweighted mean; weights 1/se^2 give 4.667 +- 0.086 and 0.97 standard errors |
| `compiler_prx` compares angles at 1e-8, the compiler at NumPy's relative tolerance as well | Fixed, tested; no angle of the case lies in the band |
| Other starting points of the fit lower the residual by at most 0.7 percent and move s124 by at most 0.04 | Added to `CASE.md` |
| s412 and the null under all probed errors read 11.98 and 8.19, against 11.94 and 8.17 from the earlier reader's simulator | Fixed: `CASE.md` states about 12.0 and about 8.2 |

## Last read: the Advisor, head 595836779

The Advisor checked the correction table against `pulse-model.json` and confirmed the refutation of the 4.62 mean.

| Finding | Disposition |
|---|---|
| The compiler version live during the November runs was not checked | Fixed: the functions are equal in 14.0.3, 15.0.0 and 16.1.1; `CASE.md` names the versions and wheel digests |
| The case omits that 2 percent is ten times the probed errors of the second star | Added to `CASE.md` |
| The known failure of the first case's builder may run in the hosted lane | Refuted: `test_builder_regenerates_the_retained_case` carries the audit marker, which the lane leaves out |
| The pull-request text omits the pulse model and the withdrawal | Fixed |

## Hosted Codex round, head aca2faa3c

| Finding | Disposition |
|---|---|
| The replay of the retained run sits in the hosted suite | Fixed: it carries the audit marker |
| `iqm_a5_pulse_model.py` starts its own process pool | Fixed: it maps through `parallel.ordered_map`; the record keeps its bytes |
| The clean-probe check passes on an unresolved probe | Fixed: every probe must resolve |

## Open

- Retained coherent audits of the complex-kernel cases keep the angle scaling until a successor replaces them.
- The builder of the first complex-kernel case no longer reproduces two of its four circuit families; the failure precedes this change.
