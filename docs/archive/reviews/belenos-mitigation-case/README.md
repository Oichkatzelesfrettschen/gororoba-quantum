# Review record: Belenos mitigation case

Four outside readers read commit 22b717cde on 2026-12-28; each asked for repairs. A second check tried 29 mutants on the
repaired commit 840000696. Every finding was recomputed here before a change.

| Finding | Found by | Verdict | Change |
|---|---|---|---|
| A large one-way drift gives the wrong band in 8 to 9 % of the draws at places the test left out | GLM 5.3, DeepSeek 4.1 Flash, Mistral 5 Flash | confirmed | a drift beyond 0.5 is not read; the simulation covers the places between |
| The error rests on the scatter of older runs, so a noisy night gives a sure wrong band | Iceman, DeepSeek | confirmed | the larger of the retained scatter and that of the arm |
| `next_job` and `gate` have no tests; a mutant that sends after a failed job passes | GLM | confirmed | tests on a sound, a failed, a canceled and a moved case |
| An opening setting between the two limits: void or left out | GLM and DeepSeek disagree | the rule of the input-override case decides | left out with setting 1; a wrong mesh still voids |
| A failed job also reads "a mesh served differently" | GLM, DeepSeek, Iceman | confirmed | only sound jobs are compared |
| A `k` that is no number reads as "another processing" | Mistral | confirmed | not read |
| The 0.06 of 2026-12-28 has no source | DeepSeek | confirmed | the `t_out` stands in the text |
| No way back after a step dies | GLM | confirmed | the procedure names `recover` |
| The retained December default job answers the question by its scatter | DeepSeek | not taken: redrawn counts show that the default ran, not what it divides by | none |
| The simulation draws modes 20 and 21 as independent | second check | confirmed | correlation -0.95 carried; the rates rise from 0.6 to 3.4 % |
| A shift of each job as a whole gives 6 to 10 % | second check | confirmed on days with little spread | in the record; the gate falls from 0.08 to 0.07 |
| 12 mutants of the error, the counts check and the slicing pass | second check | confirmed | tests with pinned figures |
