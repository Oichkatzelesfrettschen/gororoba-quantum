# Review of the calibrated offset scatter error and the two held-out arrays

## Brief

Six claims: the error ratios of the calibration; the match of the model to the fields; the scores of the two held-out arrays; the page reads
the outcome as a refutation; the published verdict stays "undecided"; the bias of sector 12 comes from the scale factors. The falsifier of
each is a fault of the generator or of the rule, a recomputation that differs, or a sentence that keeps the refuted part alive.

The prediction page stands at 10f883a10 byte for byte. The code of the rule changed twice after it: a comparison now fails on a missing
bias, and the sweep over shifts takes a step, which is one outside the self-test. The records of both arrays reproduce byte for byte after
both changes.

## First pass

Gemini Neon high read 7b4bac1ac and answered "fix first". Its wrapper reported a changed Git configuration: another reader's worktree was
added to the repository during the run. The tree it read was clean. It reproduced both held-out scores from the arrays on its own.

| # | Finding | Disposition |
|---|---|---|
| 1 | "the bias of the published ratios is what noise gives" is wider than the evidence and cites the wrong column | Fixed in f962f30e8: the modeled noise does not explain it, with the rates in `explore.json` |
| 2 | the corrected error takes "drop" over no remedy in sector 66 across two errors, and the rate beyond two errors rises | Fixed in f962f30e8: both stated, the rate in `calibrate.json` |
| 3 | the true ratios treat the tracks as equal in formal variance | Fixed in f962f30e8: they use the mixture of the 84 tracks. The error ratios did not move |
| 4 | four properties of the measured arrays are missing from the limits | Fixed in f962f30e8: listed, and the scatter per side is simulated |
| 5 | 400 draws run in a serial loop | Fixed in f962f30e8: one batched product |
| 6 | a comparison passes on NaN, and the self-test is thin | Fixed in f962f30e8 |
| 7 | the row of the jackknife errors counts a value inside its range | Fixed in f962f30e8 |

## Second pass

DeepSeek V4.1 Flash and Mistral 5 Flash read f962f30e8. Both confirmed the seven fixes and the two scores, and answered "fix first".

| # | Finding | Disposition |
|---|---|---|
| 1 | the self-test exceeds the time budget of a test with two workers (both readers) | Fixed in 77aace3fa: one shift in twelve, 3 s on a loaded host. The 43 s and 97 s were measured while other jobs held the host |
| 2 | the calibration and the held factors use the half turn, the held-out rule the median over all shifts | Boundary: the page names the control in both places, and the median over all shifts has no calibration of its own. For the three scored fields the half turn is the registered control. The wins of the held-out arrays stand at 3.2 errors or more |
| 3 | lag 8 departs as far as lags 10 and 12 (both readers) | Fixed in 77aace3fa |
| 4 | 0.24 is the value at lag 10 alone | Fixed in 77aace3fa |
| 5 | a block takes at most 12 of the 42 tracks of a side | Fixed in 77aace3fa |
| 6 | the scatter of 0.25 to 0.31 does not match the range of the record | Boundary: the page gives the three ratios of "scaled", the wider range includes "drop" over none. The sentence now names them |
| 7 | "not explained by normal noise" is wider than the model, and two fields share a body | Fixed in 77aace3fa |
| 8 | `calibrate --check` does not end within 5 minutes on two workers | Fixed: the page states the cost of both replays |

Conjectures left open: a fit that includes lag 8 may move the error ratio or the bias of sector 12, and the bias left after holding the
factors may belong to the ratio of scatters. The cheapest test of each is a run of 100 arrays with the shape of sector 12.

## Advisor

Ruling on 6c1f6da45: fix first, without a further reader. Its five points concern the record and stale checks: the label of row 2, the missing
row 8, the sentence on the rule, the exit status of the first pass, and a rerun of every replay on the final head. The test passes on two
workers in 2.3 s, and the four records reproduce.

## Hosted round

Codex read b3001ffd9 after one round that failed on its side, and left one finding.

| # | Finding | Disposition |
|---|---|---|
| 1 | the lag correlations of the 400 synthetic arrays run in a serial loop | Fixed in the commit that adds this section: one worker per array through `parallel.ordered_map`. Both records reproduce byte for byte |
