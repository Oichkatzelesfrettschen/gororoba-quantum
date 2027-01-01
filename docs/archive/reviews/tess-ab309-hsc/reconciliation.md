# Reconciliation: (2015 AB309) in single Subaru exposures

Pull request 1682, tier T3. The brief of the second pass is [brief.md](brief.md); the first pass read claims 1 to 5.

| Pass | Reader | Head | Verdict |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | dcd499cb7 | fix first |
| 2 | vibe, mistral-5-0-flash | 1b5c76cde | fix first |
| 2 | andorra, its free model | 1b5c76cde | proceed, two wording fixes |
| 2 | opencode, deepseek-v4.1-flash | 1b5c76cde | fix first |
| - | the Advisor | 1fde8b35a | fix the record before the hosted round |
| 3 | hosted Codex | 0baafae7c | four findings |

None of them read the code of 4da43a004 to 1fde8b35a (the pixel map by two matrix products, one filter pass for two jobs, the star fit and plate check, the month left out) before the Advisor, who read its results and
not its lines. The hosted round is asked for that range.

## First pass

| Finding | Disposition |
|---|---|
| The record gives two night offsets for three nights and blames reference stars for the step between months | survives: three offsets given; the fitted orbit takes the step up, and the plates agree with Gaia stars within 0.022 arcsec |
| Fit errors are for one axis, unscaled, and divide by a variance of zero | survives: column named `axis_error`, scaled by the scatter, pixels without variance left out |
| The box of the catalogued orbit stands up to 0.95 arcsec off its center | survives: the box follows that orbit |
| A single exposure has no floor on its weight; an empty box writes a place | survives: floor added, an empty box writes no place |
| HF-4 and HF-6: the hole of the mask moves the maximum, which the record does not say | survives: said |
| The distance to the bright star is in no table | boundary: read from the images, and the record says so |
| IMAGE-SOURCES says that no fetch passes a login; README hides the failed predictions | survives: both corrected |
| "Its earlier place is empty in the later group" has no table | survives: sentence removed |
| Tests miss `places()`, `score_stage()`, `report_text()` | boundary: the gate replays the text; residuals of 0.017 arcsec and a month predicted to 0.07 check `places()` against the sky |
| Cheapest refuting test: one orbit through the published and the Subaru places | done: HO-1 to HO-3 |

## Second pass

| Finding | Reader | Disposition |
|---|---|---|
| The record gives the error range of the first run, 0.004 to 0.024 | all three | survives: 0.005 to 0.027 |
| The list of changes after opening leaves out the scaled errors and the rewrite for speed | vibe, opencode | survives: both listed |
| HF-5 does not say from where the 0.3 arcsec count | vibe, andorra | survives in the record: 9 from the group's home-box place, 8 from its median fitted place, 7 from the orbit. The prediction keeps its text, which names the group's place |
| "0.2 mag fainter than the fits" holds for two of four groups | vibe | survives: the two are named |
| The home job filters the same pixels again | vibe, opencode | survives: one pass serves both, same tables |
| The planted job could reuse the filtered image too, by linearity | opencode | boundary: true up to rounding, which would change the last digits of the tables |
| The places "for each stack" are places of the ZTF orbit, with an assumed error | opencode | survives: table, code and text say so |
| The gap of 2018 and 2019 is over a grid of dates; its error joins both axes | opencode | survives: said |
| The time scale of `mjd_mid` is not shown | vibe, opencode | survives: the header's start equals its UT to 0.01 s and its mean time in TAI is 36 s later |
| The agreement is in-sample; leave a month out | vibe | done: HL-1, 0.43 and 0.09 errors |
| The plates are not tied to Gaia | andorra, opencode | done: HL-2 and HL-3, 0.021 arcsec at most |
| Another catalogued body could stand there | vibe, opencode | done: SkyBoT lists one, 97 arcsec or more away |
| `eased` checks its knots and no other place | opencode | boundary: on one pair of plates the largest error over 640,000 places is 3.5e-9 pixel, and a test refuses a rough plate |

## The Advisor

| Finding | Disposition |
|---|---|
| The pull request's existence was not read back | done: open, draft, head 1fde8b35a |
| HF-5 had no disposition | survives: above |
| SkyBoT puts the catalogued body 15 arcsec off, not 12 | survives: corrected; its answers were not retained |
| This record was missing, and the description counted three repairs | survives: both written |
| Code after 1b5c76cde has no reader | survives: stated above and put to the hosted round |

## Hosted round

| Finding | Disposition |
|---|---|
| Nine independent fits run one after another | survives: both loops go through `parallel.ordered_map`, 8 s in place of 19 |
| A place without a star would return the predicted place with an error of zero | survives: a fit without a star has infinite errors, and `center_of` refuses a height below 5 errors. The 21 retained places are unchanged, so none was of that kind |
| A median can hide exposures that miss on both sides | survives: the table now has the worst single exposure, 0.086 arcsec and 1.06 errors |
| The planets' tables begin after the first Pan-STARRS night | survives: they begin in 2009-11 and a date outside them is refused. No distance moved by more than 0.02 arcsec |

The commit that answers this round has no later reader; its checks are the tests, the replayed report and the unchanged tables.
