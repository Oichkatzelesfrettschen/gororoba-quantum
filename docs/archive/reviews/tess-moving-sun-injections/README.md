# Review of the injections drawn from a moving-Sun model

Pull request 1657, tier T3. Subject: `docs/evidence/tess-tglc-star-model/injections-moving-sun/`.

| Reader | Head | Verdict |
|---|---|---|
| Advisor, before the records were read | a08d63841 | two defects in the scoring |
| agy gemini-4-neon-high | 4da5e218d | fix first |
| opencode auto-t3 (deepseek-v4.1-flash) | 3bcf306fd | fix first |
| vibe mistral-5-0-flash | 3bcf306fd | fix first |
| Advisor | dc6dcf46e | fix first, small points |
| Codex, hosted | 54e6b700e | two findings |

| Finding | Disposition |
|---|---|
| I9 has no number to compare when no member is near; I6 would mix the family with the Sun | Fixed in 52119a79c, before scoring |
| The lost position table may have another cause; look for the retained bytes | Confirmed in part: the table of 673 rows stays lost; one of 649 rows on the same hourly grid gives the family byte for byte, and the strict control is back |
| I8 cannot fail: more than 10 members near a peak bar a pass at any flux | Confirmed from the records; the headline no longer rests on it |
| I2 and I6 say little about the model error | Confirmed; stated |
| I3 and I4 carry the decision and leave a small loss open | Confirmed; the headline says so |
| The exploratory losses fit noise at another place in the image | Accepted as a rival; both readings stand beside each other |
| Percentages and medians of I3 and I8 name no arm or base | Fixed |
| "Median does not fall" is false at 0.68 e/s | Fixed: the paired change is meant |
| I0 compares fewer fields than the text says | Fixed: the fields are named |
| The bend of 0.05 pixel and the light time have no record | Fixed: `track_checks.py`; light time is 0.03 pixel and not 0.02 |
| Both arms on CCD 4 may use different pixel maps | Refuted by a run: equal within 1.5e-5 pixel |
| One copy of the images for 16 bodies on CCD 4, no fallback to the nearest member | Boundary: stated |
| Serial n-body paths; types; a set without members | Fixed; under the changed code CCD 4 returns its whole record and CCD 3 equal rows for three bodies at two fluxes |
| The types check blocks the merge | Refuted: the hosted check passed on that head; the two errors are fixed all the same |
| `horizons_table` caches by name and not by query | Boundary: the script is pinned by digest; a work row holds it |
| The records hold no sha256 of the families | Fixed: `family-sha256.txt`, the lines of the check that precedes the run |
| `pm.T0` is a module global, and the patched `Sky.track` is keyed by body and image | Boundary: one epoch per run; a track is replaced only when every row of a call is planted |
| The second amendment gives 5e-6 for the difference of the families | Boundary: that is the ratio of the lattice sizes; the member counts differ by 7e-6. Amendments keep their text |
| When was the substitute run read? | At 01:40 UTC, after the last change of a rule at 01:17; on the page |
| The error of the model Sun is 0.02 pixel on the propagator page and 0.014 here | The first is a bound from the distance in au, the second a measurement on 32 bodies |
| Verdict per set missing; the radii of the two holes differ (Advisor, dc6dcf46e) | Fixed |
| Serial loops of `track_checks.py` take 0.25 s (Advisor) | Fixed: on the worker pool, equal output |
| The scorer passes a run of one body with no control row (Codex) | Fixed in 35fbcf40b: it raises unless every body, arm, flux and retained row is there |
| The scan for near members runs serially over 1.94 million tracks for each body, arm and flux (Codex) | Fixed by a smaller search instead of the pool: candidates come from one sorted bin and narrow bin by bin, once per arm. 32 paths take 0.7 s at a load of 32, where one full scan took about 25 s; 12 of 12 paths give the same members |
