# Reviews of the case on short rests behind a cz

The [case](../../../evidence/kingston-cz-short-rests/case.md) was read before any job was sent. Readers ran in a worktree of the reviewed commit, with one brief of eleven claims to falsify.

| Reader | Commit | Outcome |
|---|---|---|
| Andorra Code, Qwen 4 35B | cec7461aa | fix first |
| OpenCode, Nemotron 3.5 Lightning | cec7461aa | proceed, all claims confirmed. Given no weight: it derives the factor of "pairs" from wrong counts |
| OpenCode, Iceman | cec7461aa | no report; stopped after 15 minutes without output |
| OpenCode, DeepSeek v4.1 Flash, high | 451b7e34d | fix first |

## Findings and what was done

| Finding | By | Disposition |
|---|---|---|
| In "other" the time between two cz with 138 grew with the rest, so a slow memory of their coupler read as a phase of the qubit | DeepSeek | Accepted. The wait behind the second cz is now 620 dt less the rest, and a test holds the time to one value |
| "A phase that runs on shows in no kind" is false for one that never settles | DeepSeek | Accepted. The sentence now names its condition, and the bound that the last job gives |
| A second coupler that is disturbed reads as "qubit" | both | Stated in the case as the limit of "qubit"; no gate-level circuit found that removes it |
| A narrow smooth dip reads "ripples", and ripples of 0.01 rad are missed at some periods and phases; the text claimed more than the record | both | Accepted. The parts are called "slow curve" and "fast parts", and seven faults show what is missed |
| A dip at another rest reads "not reproduced" | both | Accepted. New verdict "moved to R" |
| The least length of 0.1 lets a large loss pass | DeepSeek | Accepted: 0.5 |
| Rests 0, 4 and 17 of "pairs" and "other" serve no number | DeepSeek | Accepted for all but 0 of "other", which now places the dip. The job fell from 31.7 to 25.9 s |
| The dependence on the state of 138 is not asked, and one rz cannot cure it | DeepSeek | Accepted in the text; every number is kept for each state. The phase of 138 is listed as not read |
| "No leak", "no loss of signal" say too much | both | Accepted. Both are now limited to the main cause, and the length is said to be that of the mean |
| Circuits without cz last 21 dt longer at the three other stars | DeepSeek | Stated in the limits. The subject is exact, and the wait stands before the superposition |
| The check on z reads few rests | DeepSeek | Stated in the case. More circuits along z would cost more than the check is worth |
| "Pairs" should show 3/7 | Andorra | Refuted: plain has six rests and pairs three; the last wait is long in both |
| A circuit with the predicted rz would prove the cure | DeepSeek | Refuted: an rz commutes with the cz, so it adds a known angle and tests nothing |
| "Legs" serves no number | both | Kept: eight circuits without which the planner refuses the star |
| Seeds and model shots are not held by exposure_holds | DeepSeek | Kept as in the earlier jobs: they do not change what is played or charged, and the command of the case fixes them |
| A few bounds and lifetimes unstated | Andorra | The margin of the ceiling and the lengths of the circuits are stated |
