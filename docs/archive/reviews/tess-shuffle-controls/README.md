# Review of the controls for the low shuffle maxima

Pull request 1391: the control modes flip and revdP, their 280 runs and
[the result](../../../evidence/tess-tglc-star-model/cd-shuffle-null/RESULT-T4-controls.md). Tier T3.

## Readers

- First pair: `agy` (gemini-4-neon-low) at 990cc13d2, and opencode (subq-savant-1.4-free, high), started at the same head. The
  second had no shell, and the tree moved to 329f57edf while it read, as its report states.
- Three further readers that the owner chose through the question tool: opencode on deepseek-v4.1-flash (high) and a free model
  (nemotron-3.5-lightning, after flint-v1.1 met its free limit) at 8ac1d9d59, both without a shell; and an NVIDIA model
  (nemotron-3-ultra-550b), which saw the text of its brief only. Its first brief, with code, table and tests, ended at the output
  limit without a report on three models and with a lost connection on the fourth; a short brief on the result page of f3873653e
  gave a report.
- The Advisor read the branch at f3873653e with this record in draft, after the five readers.
- No reader with access to the files read the changes to `t4_bin_checks.py`, the test of the pooled lines, the parallel reads or the corrected
  estimate before the hosted round; the Advisor alone saw the first, second and last.

## Findings

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | Shuffle minus revdP holds more than the order: the axis with lost images, the mirrored empty bins, the signs | agy, Savant | survives | the result lists the three; unit 9 against flip and units 83 and 121 against unit 127 are free of the axis, and a test fixes the property of unit 127 |
| 2 | The empty bins sit elsewhere in a shuffle than in revdP | agy, Savant | survives in part | XOR by P is its own inverse, so the positions left empty are the bins lost; what remains is the mirrored axis of finding 1 |
| 3 | "Two causes each lower by 0.15 to 0.20" and "the time axis adds nothing" exceed the evidence | agy | survives | the first paragraph names the units, the unresolved terms and the measured axis shift |
| 4 | About 550 cores is the size for even odds | agy | survives | 560 for even odds, 1,140 for a probability of 0.8 |
| 5 | No test sees the images that prepare_core and search_prepared hand over, nor the lines of the table script | agy, Savant, DeepSeek | survives | tests of the images of all four passes without torch, of every base and of every printed pooled line; the three mutations of the search script and the one of the table script that agy named fail them |
| 6 | "Was a fluctuation" states a cause for the +0.062 of the diagonal cores | Savant | survives | the result gives both values and their difference |
| 7 | The estimate from the time variance does not describe the control | Savant | survives | 15,898 of 15,943 tracks stay distinct, so the result speaks of separation between neighbors and marks the estimate |
| 8 | No committed script gives the variance ratio 0.857 | DeepSeek | survives, and withdraws a conclusion | the ratio had been taken over all bins; over the scored images it is 0.501, which gives a fall of 0.12 against the measured 0.151 +- 0.045, so the estimate no longer excludes the route; t4_bin_checks.py prints it |
| 9 | The spread of 0.26 is a standard deviation | Savant | survives | stated |
| 10 | Fourteen figures of the result do not follow from the table | DeepSeek | rejected | an independent sum with awk gives the printed values; the reader had no shell |
| 11 | From the table the bound is 497 and 1,002 cores | DeepSeek | rejected | follows from the means of finding 10 |
| 12 | Units 83 and 121 do not share the axis of unit 127 | nemotron-lightning | rejected | all three take the forward preparation; the reader names the image order an axis |
| 13 | Unit 127 keeps short lags, so it does not isolate the order | nemotron-ultra | rejected | the lags of the pairs are what the order changes |
| 14 | The estimate leaves out the parallax and the scale | nemotron-ultra | held already | the paragraph states both |
| 15 | The hypothesis on terms that do not add up is not tested | nemotron-ultra | held already | labeled as a hypothesis with its check |
| 16 | The axis record was amended and does not say that the diagonal scores were read | Savant | rejected | the record gives those scores; the amendment, one count, was committed before the 56 runs began |
| 17 | The matched filter may not commute with the reversal for an asymmetric ePSF | Savant | rejected | it filters each image by itself with one kernel, so the order of the images does not enter |
| 18 | The cause of the lost-image term rests on one estimate; the coverage rule is a competing cause | Advisor | survives | coverage and merged tracks are counted and excluded; two routes stay open, with the check that separates them |
| 19 | The page explains one term by two mechanisms without saying so | Advisor | survives | both stand as open routes |
| 20 | The table script and the registered reader read 560 and more files in a serial loop | Advisor | survives | one job per mode through `parallel.ordered_map` (0.49 s in series); the reversed peaks take 83 ms; both outputs are unchanged |
| 21 | The title still says "two causes" | Advisor | survives | changed |
| 22 | The two counts of distinct tracks run in series without a recorded time | hosted Codex, one round at 9ab350105 | survives | a set over the track bytes takes 60 ms for both counts, noted in the code; the counts are the same |

Findings: 22. Survives and fixed 14, rejected 6, held already 2.

## Evidence class

Finite computation on one cube of sector 19, CCD 3. The merged search script gives the core and shell tables of flip, cd121, revd37 and
revd121 at core 0,1 back byte for byte.
