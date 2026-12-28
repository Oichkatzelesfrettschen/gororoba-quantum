# Review reconciliation: the cross-survey stack statistic

First reader: agy, gemini-4-neon-high, on the host in a detached worktree, on the brief beside this file, at commit
e88baddda (eleven findings; the run ended with exit 5 because a concurrent worktree creation wrote branch tracking
entries to the repository configuration, and the report was complete). Second reader: OpenCode Zen, iceman-free, on a
second-pass brief that carried the dispositions below and asked for the derivation, the weakest prediction and what is
missing, at commit 11fe39e60 (exit 0, three findings). Raw reports are in the ignored local review directory of the
primary checkout.

## First reader

| Finding | Disposition | Evidence and fix |
|---|---|---|
| A1. `consistency` drops a survey with scale 0 and data | survives, fixed | A survey with D above 0 enters Q, and the degrees of freedom count such surveys less one; the reader's two scenarios are tests |
| A2. The level over all pairings of controls is anticonservative | survives, fixed | `level` returns the level matched by index, (b + 1) / (K + 1), and beside it the share over all pairings as a tail estimate that is no level. Prediction P7, registered before its run on a seed of its own, measures both: 9.1 percent of null trials at 1/11 for the matched level, 2.8 and 7.05 percent at 1/101 for the pairing |
| A3. `family_level` accepts transposed, one-dimensional and three-dimensional controls | survives, fixed | Shape checks with the survey index in the error; the reader's four scenarios are tests |
| A4. `combine_table` takes the prior scale from N / D and fails on negative fluxes | survives, fixed | The scale is the largest reference flux; a rescaling leaves every output unchanged to 1e-9 |
| A5. Q by subtraction loses precision at large z | survives, fixed | Q is a sum of squared residuals; the scenario at 1e8 and 1e9 returns 8.0 |
| A6. `joint` accepts a negative D and a nonzero N at D = 0 | survives, fixed | One validator in `joint`, `consistency`, `level`, `family_level` and the table reader |
| A7. The noise balance of the synthetic world multiplies where it divides | survives, fixed | A helper with a test at scale 2; no retained value moves, since the scale of survey A is 1 |
| A8. P6 has no lower falsifier and reads the anticonservative pairing | survives, recorded | P6 stays as registered and is called weak; P7 is the test of the level |
| A9. `stamp` and `gather` lack guards | survives, fixed | A nonpositive or non-finite sigma raises; a masked pixel leaves both sums |
| A10. Eight mutations leave the tests green | survives, fixed | Tests until each fails |
| A11. The index row quotes 0.29 +- 0.07 e/s without its dominant error | survives, fixed | The row names the 0.3 mag flux-scale systematic of the ZTF value |

The seed: the synthetic world first ran on a seed registered for another search. A value of its own comes from an
existing quantum draw, is allocated in the seed ledger, and the amendment that names it and registers P7 was committed
before the first run on it. Both reads are retained.

## Second reader

| Finding | Disposition | Evidence and fix |
|---|---|---|
| B1. The code of P7 existed one commit before the amendment that wrote its intervals, and the opening sentence counts P6 as met beside the others | survives, fixed in the text | The opening sentence separates P6. RESULT.md says that only P7a is a derived interval, that P7b and P7c were written around shares a review simulation had given and so replicate it on a registered seed, and that the history cannot show no share was read before the amendment; it gives the shares of the reused seed's fifth stream (0.09135, 0.0286, 0.07105), which a test now holds |
| B2. Limits omit a sigma that is a systematic | survives, fixed in the text | Limits say that the model takes every sigma as noise of known variance and every scale as known, so the combination of two real surveys whose errors are flux-scale systematics compares fluxes and is no likelihood |
| B3. No unit test holds a tie in the matched level | survives, fixed | A matched control equal to the observed value counts; turning the comparison strict fails the test |

The reader derived the half-normal Bayes factor and checked it against numerical integration at three points (ratio 1
to 3e-16), recomputed the AB309 tables and two rows of the requirement table, and confirmed each. Its three mutations
all fail the tests.

## Last reviewer

The Advisor read both tables against the code, the record and the first reader's report. It confirmed the fourteen
dispositions and asked for three changes, all made: the source of the P7b and P7c intervals is checked against the
first reader's report (0.0301 at equal scales and 0.0698 at scales (1, 0.1)), so the disclosure sentence of RESULT.md
stands; the shares of the reused seed are given exactly and held by a test; and the description of the change says
which mutations ran on the final text and which on a reader's copy.
