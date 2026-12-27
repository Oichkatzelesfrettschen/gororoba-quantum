# Review of the Kingston phase correction case

Subject: [the case](../../../../results/live/2026-12-27T201407.978905Z/CASE.md), 2026-12-27. Readers: agy (Neon, T2) and OpenCode (free seat). Both rebuilt circuits and confirm that the correction cancels the assumed phase and changes nothing else.

| Finding | Verdict | Change |
|---|---|---|
| A second coherent error moves theta and turns a true correction into "open" (agy) | confirmed: theta 0.30 for a phase of 0.14 | the verdict rests on the variance alone; theta is weighted by contrast and only reported |
| The rise that the control asks for is met ninety times over (agy) | confirmed | the control asks that the correction at 0.16 rad raises V, which it does not where the phase is present |
| "Refuted" can hide another coherent error (OpenCode) | confirmed | stated |
| A second error does not imitate the correction (both) | confirmed: at most 0.004 of the draws | in the power table |
| The check before sending does not look at the rz (OpenCode) | confirmed for the check; the runner fixes the transpiler to level 0 | the compiled circuits of the dry run were read: 41 of 41 in every arm and placement |
| The result is carried too far (both) | confirmed | limited to this coupler and calibration |
| One control may be left out (OpenCode) | so meant: with both out the job is void | none |
