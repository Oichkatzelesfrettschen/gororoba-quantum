# Reconciliation: wrong periods against the share a timing fit leaves

Pull request 1694, tier T2. All readers had [brief.md](brief.md); the first had it without the line on the fixes.

| Pass | Reader | Head | Result |
|---|---|---|---|
| 1 | agy, gemini-helium-medium | 3363b00b2 | ten findings, fix first |
| 2 | opencode, iceman-free | 04e70e545 | seven findings, fix first |
| 2 | opencode, nemotron-3.5-lightning-free | 04e70e545 | one finding, fix first |
| 2 | vibe, Mistral 5 Flash | 04e70e545 | ten findings, fix first |
| 2 | andorra, qwen4-35b | 04e70e545 | seven findings, fix first |

## Findings

| Finding | Reader | Disposition |
|---|---|---|
| T2 cannot fail in the first two ranges, since under 5 percent of the trials get a name | agy, iceman, vibe, andorra | survives: the README and the predictions say so |
| T3 is no contrast: the bare peak is wrong in half the trials at the largest share too | agy, iceman, andorra | survives: said |
| The linear error of a ratio is too small where names are few, by up to 64 percent | agy | survives: errors leave out one pulsar at a time. vibe, iceman and andorra compared them with a bootstrap, within 10 percent where given |
| Two pulsars carry more than half of the names of the last range | agy | survives: said, with J2214+3000, whose six names are all wrong |
| The bare peak improves with the share at one strength, so strength alone does not decide | agy, iceman | survives: two causes told apart |
| Small shares were said to lie at the year, its half and the span; that was not measured | agy | survives: measured on all twelve, and two pulsars add the orbit and its fractions |
| No script gives the 474 periods | vibe, andorra | survives: the record holds them and the scorer prints them. andorra's count of 480 comes from another grid |
| The seed is in no ledger | iceman, andorra | survives: a quantum draw, a second run, the same four verdicts |
| The scorer prints no counts | iceman, nemotron, vibe | survives: it does |
| One cell reads 3 and the text 4 for 3.5 | vibe, andorra | survives: gone with the second run |
| An empty range would make a verdict depend on the order of the list | vibe | survives: such a record is refused |
| Half of the candidate periods are drawn near the lines, unsaid | iceman, vibe | survives: said |
| "Whatever its period" is wrong: the fit takes 66.5 percent at one period of J1640+2224 | andorra | survives: the range is that of the medians, and the text says so |
| The share leaves out the noise of the file, and the strengths do not | andorra | survives: said |
| A share of 0.20 stands on a finer grid where the amendment says 0.15 | vibe, andorra | survives: added there |
| Amplitudes in microseconds are missing | agy, iceman, vibe | survives: in the record and the README |
| No prediction on T4's range was possible before the amendment | andorra | boundary: the amendment says that the upper ranges were empty |
| A missing RELEASE ends in a type error | andorra | survives: refused |
| Periods of a narrow range repeat; noise is shared by both strengths | agy, iceman | boundary: the first is said; the second pairs the strengths and enters no error |
| Names of two parameters and a docstring | agy, vibe | survives: corrected |
| The record lacks the commit and the digest of the release | iceman | boundary: the README of the folder names the release, and the predictions the commits |

## The Advisor

Read eecdf6297 and found nothing that blocks.

| Finding | Disposition |
|---|---|
| No reader has read the repairs after 04e70e545 | survives: the errors that leave out one pulsar, the run with the drawn seed and the two refusals are put to the hosted round |

## The hosted round

Codex read fed2ae239.

| Finding | Disposition |
|---|---|
| `planted` builds 500 signals one by one, and `shares` 20 scans, against the rule for loops over independent items | survives for `planted`: one batched product, 2.2 s for 18 to 21 s at the largest pulsar; the repeated run gives every count again and the other numbers within 7 parts in a hundred million. Boundary for `shares`: its 20 parts are memory blocks of one batched product, inside a worker of the map over the pulsars that already holds every core |
