# Review of the time-series adapters

Pull request 1650, tier T3. Subject: `timing.py`, `series.py` and their controls.

| Reader | Head | Verdict |
|---|---|---|
| opencode auto-t3 (deepseek-v4.1-flash) | 380b033d7 | fix first |
| agy gemini-4-neon-high | 380b033d7 | fix first |
| opencode iceman-free | 9c486ffea | fix first, documents only |
| agy gemini-4-neon-high | 9c486ffea | fix first |
| Advisor | a9fccc889 | fix first: seeds |
| Codex, hosted | d2311c7d5 | one finding |
| vibe mistral-5-0-flash | 01782a710 | fix first, documents only |
| agy gemini-4-neon-high, period sets | c282c6951 | fix first |
| vibe mistral-5-0-flash, period sets | 44c5b014d | fix first, error bars only |
| opencode auto-t3 (deepseek-v4.1-flash), period sets | 44c5b014d | fix first |
| Andorra Code, period sets | 44c5b014d | land |

| Finding | Disposition |
|---|---|
| `Scan.kept` ignores the cross term of the quadratures, and A6 fails once it is right | Fixed in 08bffa0fe with a test that fails before it; A6 reported as failed |
| J0509+0856: one session and an omitted red component explain the peak | Confirmed by a run of its own; on the page |
| Leaving out the worst of 55 sessions lowers any peak, so the reading of J1022+1001 falls | Confirmed; the claim is withdrawn and the script holds the control |
| Sessions split at midnight | Fixed: sessions are parted by gaps of half a day |
| The days of the two instruments were paired by a date that changes at noon | Fixed; U1 is 55 percent and still fails |
| "Expected statistic 60" is the signal part | Boundary: stated under Limits |
| A4 and U5 use one linear solver twice; A7 and U8 are partly built in | Boundary: stated on the pages |
| False alarms are drawn from the model that is tested | Boundary: stated on both pages |
| Two passes of ten in U4 are "not surprising" | Refuted: at 1 percent each the chance is 0.4 percent; the page says so |
| No pulsar with red noise in its parameter file is in the first set | Boundary: stated |
| `series.py` has no test and no guard for short or constant series | Fixed |
| PINT and enterprise_extensions hold parts of this | Boundary: stated; neither gives a scan over many noise draws here |
| Seeds written as dates | Fixed in 06850d230; replication beside the first records |
| Stale figures, replay lines, summary row | Fixed |
| The hypothesis that a small share explains the wrong periods is refuted as worded: same share, other outcome | Confirmed; narrowed to a condition that all misses meet and most such plantings pass |
| The scans with one session left out run one after another (Codex) | Fixed, and in `follow_up.py` as well: 62 to 15 s and 27 to 9 s with 6 workers at a load of 20; counts equal, values within 5e-6 |
| The figures behind U1 have no record | Fixed: script and record added |
| The 200 draws at the planted frequency are not in the record | Boundary: the number stands in `follow_up.py` |

Period sets, after c282c6951:

| Finding | Disposition |
|---|---|
| A name has no detection threshold: pure noise gets one | Confirmed: 2.2 percent of 46,000 noise draws. `timing.named` takes a least statistic; 0.6 percent are left. On the page |
| The red noise of a timing file ends at 30 cycles in the span, and 26 of the 46 files hold none, so the 11 high peaks of the published residuals come from the model | Confirmed on all 46: 2 are left with the chain's red noise over the whole band. The sentence that the release's noise model is too quiet is replaced |
| The same explains J1730-2304 and J0023+0923 | Confirmed in the exploratory run, with larger signals: 44 wrong names become 2 for the first, 43 become 26 for the second. At the first amplitudes the wrong names of J1730-2304 become silence |
| Random trials are even in frequency, so 70 percent lie under 100 days | Confirmed; the page gives four bands of period |
| One resolution element admits a factor of two near the span | Confirmed; the page gives the share within 10 percent |
| A refused frequency never blocks a name | Boundary: on the page and in the docstring |
| No error bar on P2, P3b and P6; P3b also reads the random trials | Error bars added for P2 and P3b; both kinds are in the table, and the stricter reading passes |
| A fixed count of 200 in P7 | Fixed |
| J1741+1351 gets no name without the gap | Confirmed; named on the page |
| `published_peaks.py` holds no digests and imports the package under a second name | Replaced by `period_sets_checks.py`; every script of the branch uses one import path |
| The changed method, with a least statistic and noise over the whole band, was never tested by a prediction (DeepSeek, Andorra, Mistral) | Accepted: PREDICTIONS-period-sets-full-noise.md fixed in ca4b2304f before the run, at the amplitudes of the first test. Six of seven hold; Q4 fails at 87.5 percent for 90, so the changed method does not replace the first |
| The error bars of the wrong names come from no script (all three) | Fixed: `period_sets_score.py` and `period_sets_checks.py --table` give them |
| "Under 1 percent at 30 days" is false for spans under 8 years (DeepSeek, Andorra) | Fixed: 0.5 to 2.4 percent |
| 9 of 11 needs the noise carried to 30 days; the 30 frequencies give 6 | Fixed |
| `right` counts trials without a name (DeepSeek) | Refuted for the verdicts: they use `named_right`; `peak_right` is a count of its own |
| The control of the Kaggle run is not kept (Mistral) | Fixed: period-sets-control.json |
| The red noise of the chain is not compared with that of the timing file (Andorra) | Done for the 20 pulsars that hold both; on the page |
| The larger amplitudes and the 2,000 draws of the exploratory run | On the page; the predicted run uses the first amplitudes and 10,000 draws |
| The drop is taken at the nearest grid step, and the coverage counts one resolution element (Gemini) | Boundary: both were fixed in the predictions; it makes the coverage of P1 larger than 95 percent |
| "Over 6 years" is coded as at least 6; the steps of an element are fixed at 3 (Gemini) | Boundary: no pulsar lies at 6 years, and the grid has 3 steps to an element |
| `versions.txt` does not say which run wrote it (Gemini) | Both runs gave the same bytes |
| No replay line; the present code writes more fields than the fresh record (Mistral) | Fixed: on the page |
| The least statistic is drawn from the noise model of the scan (DeepSeek) | On the page |
| The 30-frequency chain model takes its drop from the timing file's noise (DeepSeek) | Boundary: only the names of noise and of the published residuals under that model use it, and the page quotes neither |
| That a timing file holds 30 frequencies is not in the record (Andorra) | Read from the 20 files with PINT: 30 in each |

Advisor, at f6f9edf05: fix first. The records are replayed with the present code on two pulsars; three sentences now agree with the failed Q4; its cause, shallow red noise carried past its fitted range, is on the page.

Delta read, Gemini Neon high, at 496bee240: fix first. Three rounded figures, the cause of the loss of J1730-2304, a stale line of this record, the table without a script and the missing digests of the noise chains are fixed. It confirms that the stricter form was fixed before its run and that the changes of the scripts change no result.
