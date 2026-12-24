# Review record: the difference between the two associator-predecessor jobs (pull request 1413)

Brief: [brief.md](brief.md); the second reader had the same brief with the dispositions of the first pass. Tier T3: more than 300 changed
lines and a path under `ci/`. Raw reports stay in ignored files.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| Advisor, first read | advisor tool | 3019eb61b | the steady dark-rate reading was untested against the pattern by predecessor; led to B1 to B3 |
| agy | gemini-4-neon-high | 902aa170f | 5 findings, 3 conjectures |
| opencode | opencode-go/deepseek-v4.1-flash#high | 24adaf7de | 6 findings, 4 conjectures |
| Advisor, last read | advisor tool | 14cb1db87 | 2 findings on the wording |

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | Advisor, first | a job-wide dark rate raises the clicks after every kind of predecessor alike; the counts do not | Fixed in dd3c6c208: read by iteration, with the eight runs of one circuit as control |
| 2 | agy 1 | D4 holds on samples of exactly two clicks, the filter of the fit that set its limit | Fixed in 24adaf7de: both readings stand; it fails as worded |
| 3 | agy 2 | the background of job 01 has a step, and the ratio 1.98 averages two regimes | Fixed in 24adaf7de, and per shot in the commit of this record |
| 4 | agy 3 | a likelihood ratio is subtracted from a Pearson sum, and jobs of different size are compared | Fixed in 24adaf7de: the four runs of a setting are added in each job |
| 5 | agy 4 | the visibility differs between settings inside a job | Fixed in 24adaf7de |
| 6 | agy 5 | text slips on the transmittance mean, the weights, the widened errors; the claim lists no prediction files | Fixed in 24adaf7de for the text. Boundary: the persistence stays uncentered, as the prediction defines it, and the claim cites the record, which links both prediction files |
| 7 | opencode 1 | a shift for each setting fits better than a common one (11.0 on 3) | Fixed in 14cb1db87: the shift is an average |
| 8 | opencode 2, 6 | `validate` leaves keys unread and has loose thresholds | Fixed in 14cb1db87 for the keys a statement rests on. Boundary: the thresholds state the claims, and `--check` compares every digit |
| 9 | opencode 3 | the cut at iteration 10 is chosen after the counts | Fixed in 14cb1db87: every cut and a trend are fitted, and the text says so |
| 10 | opencode 4 | the schedule paragraph has no key | Fixed in the commit of this record: `targets_by_predecessor` |
| 11 | opencode 5 | the 86.54 % read lacks its source | Fixed in 14cb1db87 |
| 12 | Advisor, last 1 | the roles alternate, so a source that depends on time alone gives both one rate per shot; late in job 01 it does not | Fixed in the commit of this record: 1.32 +- 0.07 after iteration 10, 0.97 +- 0.09 before; the excess is open |
| 13 | Advisor, last 2 | "depends on the route" rests on four settings | Fixed in the commit of this record: the route is a hypothesis |

## Conjectures from the readers

- The October swings have a period of 2 to 3 iterations and reach modes 4 to 7 (agy, spectra of two jobs). Open.
- Mode 8 alone is dispersed in the November CZ jobs, by leakage or by one channel (agy). The dispersion by mode is recorded; the cause is open.
- Predecessor iteration 8 of job 01 is an isolated dropout (opencode). Open.

## Checks

At the commit of this record: `--check`, `--self-test` and 22 tests pass. The full test lane is not run.
