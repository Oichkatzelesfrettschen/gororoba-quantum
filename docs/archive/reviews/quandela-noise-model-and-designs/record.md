# Review record: a mesh noise model, wrong routing states and two device designs

Pull request 1371, tier T3 (gate files and a provider case). `agy` on gemini-4-carbon-medium and `opencode` on subq-savant-1.4-free read fb77f6ecc, and
`agy` on gemini-4-carbon-medium read the resolved head 4c19e3739.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | The one-setting jobs of the opening-budget case send no seed | carbon | survives | the case is withdrawn; the successor's test holds both jobs to the seeded form |
| 2 | Three retained openings at 1,500 samples failed, which the case leaves out | carbon | survives | checked on all 75 retained settings; the three sit in jobs where every setting fails (finding 17) |
| 3 | The small and large jobs differ in form | Savant | survives | case withdrawn |
| 4 | The fit has 8 degrees of freedom | carbon, Savant | survives | refitted within a circuit |
| 5 | First derivatives vanish on dark modes, so the distance bound is wrong | carbon, Savant | survives | the leak comes from the exact channel; no bound is stated |
| 6 | The mean change of outcomes near 1/4 is zero by normalization | carbon | survives | argument removed |
| 7 | A common rail change explains part of the scatter | carbon | survives | fitted: 2,599 on 426 falls to 1,903 on 424 |
| 8 | The two tomographies differ in samples | Savant | survives | stated |
| 9 | Four truth-table settings have no stored run, and seconds mix two sample sizes | carbon | survives | designs recomputed |
| 10 | A shorter pair or another job would serve better than 106 s | both | survives | one job of 52 s with a stored control replaces the four |
| 11 | The reader of the override case ignores the load settings and a control after a right job | carbon, second read | survives | both decide now; tests cover each pattern |
| 12 | The conditional control favors one direction, and jobs inherit state | carbon, second read | survives | stated with its rate; a report to the provider waits for a reversed pair |
| 13 | Retained October jobs name input modes | carbon, second read | survives | the case names them and keeps the switching as a rival |
| 14 | A worst case of 0.38 is wrong | carbon, second read | survives | withdrawn with the reader's figures |
| 15 | 29 of 55 Ascella submissions were missed | carbon, second read | survives | all are counted; none exceeds 90 % |
| 16 | The rule to open on another mesh rests on three jobs and on loads of 10,000 samples | carbon, second read | survives | stated |
| 17 | "The budget is not the cause" does not follow, since the failing openings at 1,500 samples sit in override jobs | Advisor | survives | conclusion withdrawn; openings are split by budget and override |
| 18 | Setting 0 of the override job is an opening and decided | Advisor | survives | reported only; setting 1 leaves with it when it does not pass |
| 19 | The measured spread 0.0515 is a constant in the noise model | Savant | boundary | it is the value of an established claim, which the module names |
| 20 | `plan` checks credits and not the seconds left | carbon | boundary | the procedure reads `qd_usage` first; a check in the runner is separate work |
| 21 | Stopping on a void or intermediate opening biases the reading | carbon, Savant | survives | the four-job series is withdrawn; the successor states the bias of its control rule |
| 22 | The per-setting solve of the homogeneity fit runs serially | hosted Codex | survives | solved as arrays for all settings at once; the time is recorded in the docstring |

The one hosted Codex round read 25c2dfbca.

Findings: 22. Survives and fixed 20, boundary 2.
