# Reconciliation: the EPTA release in PINT, and J1022+1001 in it

Pull request 1695, tier T3. The second pass read [brief.md](brief.md) on the corrected head.

| Pass | Reader | Head | Result |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | first head | seven findings, fix first |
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
| The statistic of 1,253 at 30.9 days after a refit does not come back | opencode, andorra | tested: with the red noise alone fitted again it stays at 1,660 to 1,980 over eight phases. The first reader had freed dispersion and error scale too; the page gives both |
| All 7 surplus arrivals of J1024-0719 lie after `FINISH`, not 6 | opencode | survives: corrected; the first lies 15 seconds after it |
| `rejoin` moves 31 arrivals of J1738+0333 by a turn | opencode | boundary: that is its purpose; the claim stood in the brief alone, and no other pulsar moves |
| The brief gives 453 and 1,912 | opencode | boundary: numbers of the first head, in the brief alone |
| An arrival without receiver or group ends in an unclear error | opencode | survives: refused by name, with a test |
| "Power of the wavelength" should read frequency | opencode | refuted: dispersion noise grows with the square of the wavelength, as the code has it |
| The tests of the noise share the formula of the code | opencode | boundary: the chi-square of 25 pulsars is the check from outside |
| The amplitudes of NANOGrav stand in no record | andorra | survives: the scan reads them from the NANOGrav file |
| The sign in `expd-1.0` is dropped without a word | andorra | survives: a comment; the data fix the sense |
| A proper test fits the noise and the signal together | opencode, andorra | open: the whole-band fit on the following branch |
