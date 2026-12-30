# Review of the far-shell statistics of the sector 19 search

Pull request 1382: the joint fit of a slow body and a pixel constant, the noise scale of a track against its length, and the
half-pixel test, under [the evidence record](../../../evidence/tess-tglc-star-model/README.md). Tier T3.

## Readers

- First pair, on the head 700284173: `agy` (gemini-4-neon-low) and opencode (subq-savant-1.4-free, high). The second could not run a shell.
  `joint_fit.py` and the tests changed under it while it read, which its report states.
- Three further readers that the owner chose through the question tool, after the first findings were resolved: opencode on
  kimi-k3.1-pro at 6c213106c, a free opencode model (nemotron-3.5-lightning; flint-v1.1 ended without a report) started at the same head, and
  `grok` (high) at 4971257c4. The tree moved to 4971257c4 while the free model read. A first `grok` run at 6c213106c ended at a time limit of
  six minutes without a report.
- The Advisor read the branch at f7f2692f9, before the three further readers, and at 977db99df, after them.

## Findings

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | V4 dropped a track with too little coverage and the joint fit kept it; missing null samples entered V4's scale as zeros | agy | survives | one rule for both in `track_scores` and `best_maps`, twelve cores run again, tables replaced; the counts move by at most 3 of 288 and the median ratio of reversed maxima now misses its ceiling |
| 2 | The tests leave the search, the reversal, the normalization and the scoring unread | agy, Savant | survives | tests of the track sums, the lag order, the norm in both directions, the mirrored times, the shared coverage, the null scale, the counts and the rescaling |
| 3 | "No gain beyond the shells" rests on rescaled peaks | agy | survives | the result says so beside the figure |
| 4 | The sources of the coincident maxima were said to be missing from the catalogs | agy, Savant | refuted claim, replaced | a dwarf nova of the star list lies 0.7 pixels from the variable pixel; `vet_maxima.py` gives the pixel and its distance for every maximum |
| 5 | The box of 15 by 7 pixels was chosen after the pairs were seen | agy | survives | stated |
| 6 | The covariance of an injected cube holds the bodies, the threshold comes from the clean cube | Savant | tested, claim holds | prediction committed first; 202 200 203 with the clean covariance against 200 199 198, all V4 cells and maxima unchanged |
| 7 | Track length and distance go together in the bank | Savant | survives | `track_scale.py separate`: length at fixed distance -0.76 to -0.96, distance at fixed length at most 0.19 |
| 8 | The 150 au counts do not reproduce (139 and 200 against 140 and 201) | Savant | rejected | the scorer printed 140 and 201 from the tables of that head |
| 9 | The norm uses rounded lags | Savant | rejected | the stack sums at the same whole-pixel shifts, so these are the lags of the statistic |
| 10 | The clip and the dropped time patterns are outside the norm | Savant | survives | stated under Limits |
| 11 | Prediction 5 is a second draft; the index called 1.008 a gain | Savant | survives | both stated |
| 12 | The forward maxima of the joint fit may run above its reversed ones | Advisor | survives | 0.48 +- 0.18, V4 -0.14 +- 0.22; counts also given above the larger of both passes |
| 13 | The outburst had no committed series | Advisor | survives | column `course` of `maxima-vetted.tsv` |
| 14 | The order of the covariance cannot cause the forward excess, since (Rs)'RGR(Rs) = s'Gs | Kimi | survives | removed as a cause; `compare_banks.py` finds equal norms and opposite motion on all twelve cores |
| 15 | The variable pixels were not tied to the named stars | Kimi | survives | on core 4,2 the star lies 3.7 pixels away and the attribution is withdrawn |
| 16 | The wording softens the failed half-pixel prediction | Kimi | survives | title, index and pull request say that the predicted gain fails |
| 17 | Direction, path shape and starts are not held fixed in the length test | Kimi | survives | stated |
| 18 | Mutations of the ratio, of `separate` and of the half-pixel step pass every test | Kimi | survives | three tests added |
| 19 | The norm of the joint fit depends on the direction of the track, which explains the excess | free model | rejected | `banks.tsv`: the norms of both banks agree within 1 percent |
| 20 | The index leaves out the two failed predictions | grok | survives | both named in the index |
| 21 | The probability 0.0002 was computed for a window read from the pairs | grok | survives | removed |
| 22 | A swap of the phase index in `track_score` passes every test | grok | rejected | the mutation fails `test_forced_score_finds_the_moving_source` |
| 23 | The summary kept the reversed maximum as threshold that the next section calls too low | Advisor, second read | survives | the summary takes the larger of both passes |
| 24 | The committed `clean_covariance.py` had not run, since its tables came from an earlier wrapper | Advisor, second read | survives | the committed script at core 1,6 gives both tables back byte for byte |
| 25 | The sign-flip value and the membership of the two stars in the mask had no committed source | Advisor, second read | survives | the scorer prints the sign flip; both names stand in the mask table, whose digest the prediction gives |
| 26 | The trial bank of the track-scale tool is built in a serial loop | hosted Codex | survives | the banks, the star list, the bank comparison, the vetting and the forced test map their items through `parallel.ordered_map`; the loops that stay serial take 3 to 41 ms |
| 27 | A dropped start still enters the mean and spread of its tracks in the per-track scale | hosted Codex | survives | excluded, with a test that fails without the fix; all twelve cores run again |

Findings: 27. Survives and fixed 21, claim replaced 1, claim tested and held 1, rejected 4.

## Order of runs and commits

- While the tables of the corrected run were made, `joint_fit.py` changed once: `Stack` gained the parameter `device` with its old value as
  default, and a docstring.
- The prediction for the clean covariance was written before its first run and committed while the runs were under way, with no table
  opened.
- The commits from f27b7d956 on, with `compare_banks.py`, the sign-flip output and this record, were read by the Advisor alone or by no reader.

## Hosted round

One round of Codex read 53327faf4 and raised findings 26 and 27. The code after it was checked by replay and read by no reviewer:

- The star list, `banks.tsv`, `maxima-vetted.tsv`, `scale-0-2.tsv` and `forced-0-3.tsv` come back byte for byte.
- Both sets of joint-fit tables were made again on all twelve cores. Every cell of the scale over one core is unchanged; cells of the scale per
  track move by at most 0.025, and no figure of the result changes.

## Evidence class

Findings 1, 6, 7, 12, 14, 15, 19 and 22 are settled by a run, the others by a source read. The runs on the detector data used one GPU; the scorer
and the tests replay without it.
