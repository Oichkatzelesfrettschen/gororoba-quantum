# Review of the injections drawn from a moving-Sun model

Pull request 1657, tier T3. Subject: `docs/evidence/tess-tglc-star-model/injections-moving-sun/`.

| Reader | Head | Verdict |
|---|---|---|
| Advisor, before the records were read | a08d63841 | two defects in the scoring |
| agy gemini-4-neon-high | 4da5e218d | fix first |
| opencode auto-t3 (deepseek-v4.1-flash) | 3bcf306fd | fix first |
| vibe mistral-5-0-flash | 3bcf306fd | fix first |

| Finding | Disposition |
|---|---|
| I9 has no number to compare when no member is near; I6 would mix the family with the Sun | Fixed in 52119a79c, before scoring |
| The lost position table may have another cause; look for the retained bytes | Confirmed: the table was found, the family matches byte for byte, and the strict control is back |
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
| Serial n-body paths; types; a set without members | Fixed; the records return under the changed code |
| The types check blocks the merge | Refuted: the hosted check passed on that head; the two errors are fixed all the same |
| `horizons_table` caches by name and not by query | Boundary: the script is pinned by digest; a work row holds it |
