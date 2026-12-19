# Review record: TESS TNO-2 forced recovery (PR 1309)

Tier T3 (workspace/review_tier.py: over 300 lines). Readers on head 21958f72a, one brief
(docs/local/briefs/tno2-forced-recovery.md, ignored): agy on gemini-4-neon-low and opencode-go/subq-savant-1.4-free,
then the Advisor. The hosted Codex round is omitted (owner, 2026-12-18; Codex usage spent until 2026-12-21). Fixes land
in 3a6ffb562 and the commit that adds this record.

## agy (gemini-4-neon-low)

| Finding | Disposition |
|---|---|
| TNO-2 stack averages residuals without the temporal cleaner, yet the docstring and record compare it with the cleaned ED138 stacks | survives: docstring and record corrected (3a6ffb562) |
| 3550 / Delta omits the body's orbital motion; the row-aligned limit sits near 55 au | survives: record uses 3548 (1 - R^-1/2) / Delta (3a6ffb562) |
| P1 states the amplitude in e-/s while flux_sensitivity.py works in flux ratio | survives: the record discloses the unit and when it was found (3a6ffb562); the decision rule is unchanged |
| os.chdir without restore, no Horizons target check, no scale guard (flux_sensitivity.py); chdir and argv (support_geometry.py); docstring outputs and unguarded scatter (ed138_stack_diagnostic.py) | survives: fixed in 3a6ffb562; a replay reproduces every flux-sensitivity and geometry value |
| plan() continues past a probe ValueError | boundary: the sector 86 probe lies off CCD 4 by design, and the loop prints the reason |
| support_geometry.py omits the energy rule of patch_amplitude | survives: the record states the partial count is an upper bound that equals the measurement on these fields |
| 84 offsets in the formula; ED138 93 has 69 | survives: corrected |
| "with the image playing no part" omits the sector 39 mask bins; "The record below" | survives: corrected |

## Savant (opencode-go/subq-savant-1.4-free)

| Finding | Disposition |
|---|---|
| F1 to F4 precede the fetch; the G and P addenda follow some scores | refuted for F1 to F4 (58d7c016f precedes every input commit, by git log); boundary for the addenda, whose timing the record states |
| F4 "without a pixel fetch" while a probe cutout exists | survives: "without a science-square fetch" |
| L(theta) is a sufficient condition; corner reach 5 (|cos| + |sin|) | survives: the record names the exact lattice count of support_geometry.py |
| 1.75 calibration factor undefined; sector 19 reaches 3.01 at the 1.80 ratio | survives: the record gives both ratios and states that sector 19 reaches the threshold |
| "Every peak sits on a track-aligned streak" overstates sector 104 | survives: limited to the row-aligned sectors, with the sector 104 peak stated |
| F2 sentence stated as fact; "agree with the expected depth" overstates sector 73 | survives: labeled inference; the 1.3-unit gap is stated |
| The measured columns of support-geometry.tsv come from outside the script | survives: the record names their sources |
| WINDOWS applies in plan only; non-atomic scores writes; census parsing by column index | boundary: sector 86 never reaches run (its square lies off the science pixels); scratch outputs carry sha256 in tno2-forced-outputs.tsv |
| tno2-forced-inputs.tsv lacks a final newline | survives: fixed |
| 3550 / Delta right to 0.05 percent | superseded by the agy finding on orbital motion |
| Flux scale agrees with Han within 12 percent in e-/s; conjectures C1 to C4 for the gap | survives: recorded under the open items with their cheapest tests |
