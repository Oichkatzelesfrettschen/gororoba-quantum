# Review of the strap or scatter study

Pull request 1623, tier T3 (over 300 changed lines, a path under `ci/`). Every finding was checked against the source or
the retained tables before a change.

## First reader: agy, gemini-4-neon-high, on f8dfe98dc

| Finding | Check | Disposition |
|---|---|---|
| 1. The scatter after the gap is far above the formal error in the far field too; S/N by formal errors compares unlike quantities; sqrt(160/170) is the wrong reason | reproduced: 3.8 to 15 times in the far field, 0.98 to 1.04 elsewhere; weight share 0.06 to 0.10 | taken: the results name two effects, the S/N over the offset scatter stands beside the formal one, the sentence on 160 of 170 bins is gone. It led to the scaled remedy, predicted (RM-4, SS-8) and tested on field 4. The far field's bin medians, all negative, are stated |
| 2. Ten of thirteen verdict clauses can be deleted unseen | reproduced | taken: each clause has a case that breaks it alone |
| 3. The track correlation pairs tracks across the path | reproduced (0.890 against 0.955 in field 3) | taken: pairs stay on one side, with a test |
| 4. `match` leaves out the level of 300, meets NaN on a flat stretch, and admits a single broad hump | read in the code | level and flat stretch taken, with tests. The rule stays as registered: the results say that it admits one hump and that it sets no bound at moves under 20 columns |
| 5. SS-4 is weak: a stretch without a strap passes, and a constant of -50 passes | reproduced (-0.016 and -0.051) | taken: called weak in the table and the text, with the assumptions of the identity and the mean over the score at the path (-0.001, -0.18, -0.03) |
| 6. A move changes the stars, the variance and the kept bins; `center_column` is a corner of the window; the tracks span one column, not 0.4 | reproduced (94 values lost in field 3, variance by 2.5 to 5) | taken in the text; the record gives the column range of the window. The prediction keeps its sentence, and the results correct it |
| 7. The screen favors fields where the strap leads | agreed | taken: stated, with field 2 as the check |
| 8. Three additions, one without a time; git alone does not date the runs; the mask | read in the file, the logs and the raw profiles | taken: the time of SS-6, `runs.tsv`, and the 3 to 4 percent between the strap pairs |

Not done: other directions of motion and a source planted before the star subtraction. Both stand as limits in the results.

## Second reader: opencode-go deepseek-v4.1-flash, high, on 774506eeb

| Finding | Check | Disposition |
|---|---|---|
| 1. A ratio of scatter to formal error does not show an understated error; row structure gives the same | the pattern over the tracks repeats between neighboring bins at 0.84 to 0.96, against a baseline of 0.42 to 0.58 | taken: the headline is the ratio, and the cause is open |
| 2. The S/N over the offset scatter is unfair, since scaling shrinks the scatter | the weights of a track come from the tracks across the path, 16 rows or more away; no pixel is shared | kept as the measure, since a source has to stand out from the offset tracks; the text gives the lower formal S/N (12.8 against 14.8) and says where the gain lies |
| 3. The lower bound of SS-8 and the exact bounds are untested | reproduced | taken, with tests at each bound |
| 4. Three figures differ from the records | reproduced | taken |
| 5. "Common sign" contradicts field 2 | agreed | taken: a signed profile over the columns |
| 6. A missing bin reads as a failed SS-8 | reproduced | taken: the script stops |

## Last local reader: the Advisor, on e4a2f7d8e

| Finding | Check | Disposition |
|---|---|---|
| 1. The headline had moved from one untested cause to another, row structure, against a baseline that is not zero | agreed: quiet bins repeat at 0.42 to 0.58 one bin apart and near zero eight apart | taken: the headline is the ratio that SS-8 tests, and the comparison stands under "Exploratory" as a hypothesis with its baseline |
| 2. The new files had not run beside the tests that read the tree | agreed | see "Checks" |
| 3. The count of mutants was stale, and the times of the runs stood in job logs alone | agreed | taken: recount, and `runs.tsv` |

## Hosted round: Codex, on 877a6644a

| Finding | Check | Disposition |
|---|---|---|
| 1. Tied values get an order in the rank correlation, and two constant bins read as alike | reproduced on synthetic bins; the retained tables hold no tie | taken, with a test |
| 2. A field with a zero offset median stops the scoring | read in the code | taken: the share of the bias is then empty, with a test |
| 3. A window cut short by the end of the table still gives SS-8 | reproduced | taken: the script stops, with a test |

The retained records replay unchanged after the three changes.

## Checks

Of the one-line mutants of the verdict clauses and statistics, 46 of 46 fail an unmarked test. The run of the
tree-reading tests beside the new ones is given in the pull request.
