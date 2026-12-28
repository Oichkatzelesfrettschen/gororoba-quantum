# Review record: the Ascella submission gate, the runner-image writer and the main-branch check runs

Tier T3 (`.github/` and `ci/` paths). Both readers read the same head on one brief on 2026-12-23: agy on gemini-4-neon-low (ran the tests, the forecasts and the wrapper) and
opencode-go/subq-savant-1.4-free (file reads only; its shell calls were refused). The commits were rebuilt with the fixes before the first push, so each "Fixed" names the commit by its subject.

| Reader | Finding | Disposition |
|---|---|---|
| agy 1 | `forecast_correct` loops over eight settings in series, 5 s | Fixed in "ascella_cz_one_job": `ordered_map`, as `ens.eligible_floor` does |
| agy 2, Savant 7 | the wrapper of the producer needs `HOME` or `XDG_DATA_HOME` | Boundary: its only caller is `ci/runner_image.sh`, whose container runs as root with `HOME` set; elsewhere it stops before the producer starts |
| agy 3, Savant 13 | dark counts lower the number of eligible events (394 against 449 without them, at the mean dark count of 2026-12-22), the comment said raise | Fixed in "ascella_cz_one_job": comment and message corrected, with both figures |
| agy 4, Savant 11 | "worst settings" and "for each detector" are wrong: the range covers all eight settings, and 42,900 is a mean | Fixed in "ascella_cz_one_job" |
| Savant 1, 3 | no retained computation of the least fractions 0.754 and 0.977, and one stored reading under test | Fixed in "ascella_cz_one_job": an audit test recomputes both over the 15 readings |
| Savant 2 | the hard-coded dark counts are held to no record | Fixed in "ascella_cz_one_job": the test takes the mean dark count from the retained read, which keeps no single values |
| Savant 4 | the power table assumes 0.77 and 0.98, above the floors | Fixed in "ascella_cz_one_job": the case document states the lower power near the floors |
| Savant 5 | a very large dark rate breaks the first-order model and can divide by zero | Fixed in "ascella_cz_one_job": above 0.1 dark clicks an attempt the gate refuses; the read of 2026-12-22 gives 0.04 |
| Savant 6 | "changed in submission_policy alone" was outside its reach | Refuted as a doubt: agy read the diff, one added key; the digest is bound |
| Savant 8 | a later change of the wrapper that alters records would not move the image digest | Boundary: the wrapper sets no variable the producer reads |
| Savant 9 | two dispatches at one commit still share a group | Boundary: they would check the same bytes |
| Savant 10 | confirms the setting classes and one reading | None needed |
| Savant 12 | the test's text claims a check of the event forecast | Fixed in "ascella_cz_one_job": the test now makes that check |

Both readers find that no path sends the case without the gate. agy recomputed all 15 readings and holds a floor on the worst setting right for a test over all eight; Savant calls it conservative. It stays: a refused
plan costs nothing, and a job costs 217 of 600 seconds.

Second pass, 2026-12-23, the owner's choice: grok-4.7 at high effort on the resolved head, with the diff in its brief (a first run ended at its limit of six minutes without a report).

| Finding of Grok | Disposition |
|---|---|
| 1: 419 events and 0.41 to 0.65 cannot be recomputed from public figures; the mean dark count on every detector gives 394 events, 0.49 and 0.63 | Fixed in "ascella_cz_one_job": those figures stand in the comment, the case document and the test |
| 2: the comment of the workflow describes the shared group | Fixed in "pr workflow" |
| 3: the bare wrapper needs `HOME` | Boundary, as in the first pass: `ci/runner_image.sh` stops on an unset `HOME` before it |
| 4: "at least 0.977" is a rounding of 0.976697 | Fixed in "ascella_cz_one_job": above 0.976, and the audit test compares four decimals |
| 5: the power table starts from 0.77 while the least stored fraction is 0.754 | Boundary: the case document states the lower power near the floors; a new table changes the preregistered case |
| 6: the comment of the wrapper names the wrong file of Perceval | Fixed in "runner_image_records" |
| confirms the 15 readings, the independence of the two floors, the arguments of the wrapper and the workflow expression | None needed |

The Advisor, last among the local readers, 2026-12-23: the boundary on `HOME` was unverified (checked: `ci/gate_env.py` keeps `HOME=/root` in the container, and two fresh containers with twelve importing processes each raise no warning); the pull-request body held old figures (fixed); the limit of 0.1 dark
clicks is no key of `submission_policy` (Boundary: it guards the forecast, and a new key would rebuild the bound case); c87bd012e was pushed with a failing test of a rounded figure, which the next commit fixes. Hosted Codex round, d99af94ac: this record had no inbound link (fixed in the review index).
