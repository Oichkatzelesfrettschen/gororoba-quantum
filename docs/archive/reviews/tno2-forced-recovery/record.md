# Review record: TESS TNO-2 forced recovery (PR 1309)

Tier T3 (workspace/review_tier.py: over 300 lines). Readers on head 21958f72a, one brief
(docs/local/briefs/tno2-forced-recovery.md, ignored): agy on gemini-4-neon-low and opencode-go/subq-savant-1.4-free,
then the Advisor, whose findings close the table; a short agy pass reads the repair diff from 21958f72a. The hosted Codex round is omitted (owner, 2026-12-18; Codex usage spent until 2026-12-21). Fixes land in 3a6ffb562, de239afa5 and 9ed1f0c7e, and an agy pass on gemini-4-neon-low reads the repair diff 21958f72a..9ed1f0c7e.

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
| F1 to F4 precede the fetch; the G and P addenda follow some scores | refuted for F1 to F4: 58d7c016f is committed at 17:41:58 UTC and the first probe cutout file dates 17:44:20 UTC (file times on the workstation); boundary for the addenda, whose timing the record states |
| F4 "without a pixel fetch" while a probe cutout exists | survives: "without a science-square fetch" |
| L(theta) is a sufficient condition; corner reach 5 (|cos| + |sin|) | survives: the record names the exact lattice count of support_geometry.py |
| 1.75 calibration factor undefined; sector 19 reaches 3.01 at the 1.80 ratio | survives: the record gives both ratios and states that sector 19 reaches the threshold |
| "Every peak sits on a track-aligned streak" overstates sector 104 | survives: limited to the row-aligned sectors, with the sector 104 peak stated |
| F2 sentence stated as fact; "agree with the expected depth" overstates sector 73 | survives: labeled inference; the 1.3-unit gap is stated |
| The measured columns of support-geometry.tsv come from outside the script | survives: the record names their sources |
| Identification numbers sit in no table | survives: tno2-identification.tsv |
| Window end 2024-12-19 in code against 2024-12-18 in the record | refuted: the code bound is 2024-12-19 00:00 UTC inclusive of 12-18; the record now states the bound |
| WINDOWS applies in plan only; non-atomic scores writes | boundary: sector 86 never reaches run (its square lies off the science pixels); scratch outputs carry sha256 in tno2-forced-outputs.tsv |
| Empty-window index in plan; unused inside | survives for the index (plan now skips an empty window); boundary for inside, which the run log prints |
| tf.source None and argv checks in flux_sensitivity.py; empty stack and argv in ed138_stack_diagnostic.py | survives: guards added |
| The two scripts assume different sector 39 directories | refuted: each takes a different argument (support_geometry.py runs from the ED138 evidence tree, flux_sensitivity.py takes the controls directory); both replays reproduce the committed tables |
| Census written at the end, non-atomically; zero-based pixel assumption | survives for the write (partial file, then replace); boundary for the offset: the nearest census decision, sector 86, lies 10 pixels beyond the last science column, so a one-pixel convention changes no row |
| Self-reference lines | survives: rewritten in 3a6ffb562 and the corrections commit |
| Rice and Laughlin window and magnitude explain the miss | survives with an added fact: their search covered camera 1 CCD 4 of sector 19, so footprint is excluded |
| 2 to 13 times; flux scale agreeing; off opposition | survives (Advisor): restated as S/N ratios, the 1.75 normalization factor stated, the opposition cause replaced by the eccentric-orbit computation |
| tno2-forced-inputs.tsv lacks a final newline | survives: fixed |
| 3550 / Delta right to 0.05 percent | superseded by the agy finding on orbital motion |
| Flux scale agrees with Han within 12 percent in e-/s; conjectures C1 to C4 for the gap | survives: recorded under the open items with their cheapest tests |

## agy on the repair diff (gemini-4-neon-low)

| Finding | Disposition |
|---|---|
| Rate, eccentric correction (2.61) and gap ratios recompute from the tables | holds (computed by the reader) |
| Added guards change no committed output | holds |
| Stale commit list and self-reference in the review record | survives: the commit list names de239afa5 and 9ed1f0c7e |
| Self-references in the results record (the streaks above, this record) | survives: rewritten |
| Sector 66 streak reading stated flat | survives: labeled an inference from the stack images |
