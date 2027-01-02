# Reconciliation: the EPTA release in PINT, and J1022+1001 in it

Pull request 1695, tier T3. The second pass read [brief.md](brief.md) on the corrected head.

| Pass | Reader | Head | Result |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | 71c18d6dd | seven findings, fix first |
| 2 | opencode, deepseek-v4.1-flash | 50a1a7d9b | eleven points, fix first |
| 2 | andorra, qwen4-35b | 50a1a7d9b | three findings, proceed |
| 2 | vibe, Mistral 5 Flash | 50a1a7d9b | not run: it ended after 57 steps without an answer |

## First pass

| Finding | Disposition |
|---|---|
| Noise under the names `rn`, `cn_4.0_gp` and `expd` is passed over, in 8 pulsars | survives: read, and a name that is not read is an error; chi-square holds in 25 of 25 after it, 23 before |
| Commands with digits or in lower case are taken for arrivals | survives: refused |
| "Seven pulsars differ" in `DR2full` | survives: six |
| A refit of the noise takes most of a 196-day signal | survives: said, and measured again below |
| The period could be there only in the years of NANOGrav | survives: those years were scanned alone; neither period is in them |
| G3 and E1 could hardly fail | survives for G3: said. Boundary for E1: its predictions name the 24 files seen before |
| No row in the map of the documents, no guard for missing arguments, few tests of the noise | survives: added |

## Second pass

| Finding | Reader | Disposition |
|---|---|---|
| The statistic of 1,253 at 30.9 days after a refit does not come back | opencode, andorra | survives: the page gives the numbers of all readers as theirs; the first had freed dispersion and error scale too. A measurement with a record follows with the whole-band fit |
| All 7 surplus arrivals of J1024-0719 lie after `FINISH`, not 6 | opencode | survives: corrected; the first lies 15 seconds after it |
| `rejoin` moves 31 arrivals of J1738+0333 by a turn | opencode | boundary: that is its purpose; the claim stood in the brief alone, and no other pulsar moves |
| The brief gives 453 and 1,912 | opencode | boundary: numbers of the first head, in the brief alone |
| An arrival without receiver or group ends in an unclear error | opencode | survives: refused by name, with a test |
| "Power of the wavelength" should read frequency | opencode | refuted: dispersion noise grows with the square of the wavelength, as the code has it |
| The tests of the noise share the formula of the code | opencode | boundary: the chi-square of 25 pulsars is the check from outside |
| The amplitudes of NANOGrav stand in no record | andorra | survives: the scan reads them from the NANOGrav file |
| The sign in `expd-1.0` is dropped without a word | andorra | survives: a comment; the data fix the sense |
| Refitted noise alone reaches 21.9 in 1 percent of the draws, for 21.0 under fixed noise | opencode | survives: said beside the refit |
| `flags` fails on a line without flags | opencode | survives: repaired, with a test |
| No test holds the split arrivals of J1738+0333 or the count after `FINISH` | opencode | boundary: the release is not in the repository; `reproduce.py --score` holds both against its record, and a synthetic split is tested |
| G4 holds by 20.65 for 20.99 | opencode | boundary: the page says "closely" |
| F1 is near trivial, since all 25 counts are equal | andorra | boundary: the counts were not known before the load; the older release had failed on six |
| A proper test fits the noise and the signal together | opencode, andorra | open: the whole-band fit on the following branch |

## The Advisor

Read 3109dbcf0.

| Finding | Disposition |
|---|---|
| The scorer had not run on the record with the NANOGrav entry | done: it prints the entry and G1 to G4 hold |
| The numbers of the last refit could not be replayed from this pull request | survives: taken out; the page gives the numbers of the readers as theirs |
| The reason given for the small differences between two runs was not shown | survives: measured over six runs. The numbers move by at most 6 parts in a million with the threads and with the order of the work |
| Parts of compound findings had no row, and the test of a line without flags was lost | survives: rows and test added |
| No reader has read the scan of the NANOGrav file and the refusal of an arrival without receiver | survives: put to the hosted round |

## The hosted round

Codex read d8596667c.

| Finding | Disposition |
|---|---|
| The scans of the two releases run one after the other, against the rule for loops over independent items | survives: the four scans of the record go through `parallel.ordered_map`, 21 s for 43; the record stays and every number comes back within 3 parts in a million (the commit message says ten million, which held for one of three runs) |
