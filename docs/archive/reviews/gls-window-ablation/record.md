# Review record: GLS background-window ablation (PR 1316)

Tier T3 by size (622 lines, most of them generated tables). Readers on one brief
(docs/local/reviews/gls-window-ablation/brief.md, ignored) at head 2e7d7b66f: agy on gemini-4-neon-low through the
adversarial-review script, and opencode-go/subq-savant-1.4-free with its shell limited to `ls`, reading the working
tree; the Advisor reads last. The hosted Codex round is omitted (owner, 2026-12-18; Codex usage spent until
2026-12-21).

| Reader | Finding | Disposition |
|---|---|---|
| both | Claims 1, 2 and 4 (prediction order, T_MAX wiring, verdicts against the pre-registered text) | hold (agy read the commits; Savant could not run git) |
| agy, Savant | "All of its later lags fall in the gap" is wrong: the first cadence after the gap (+0.077 d, lag 2.93 d) lies in the window and admits the bin | survives: restated, with the per-pixel count marked as read from the geometry |
| agy, Savant | The sector 73 cluster reaches 2.74 days after the gap, past the stated 2.3 | survives: 1.6 to 2.7 days |
| agy, Savant | At the first cadence after the gap the reversed path passes within about half a pixel of ED138, so the mid-sector argument does not exclude the object | survives as a measurement: `contrib` now prints the bins within 0.5 day of mid-sector; that bin's share is -0.47 (bin S/N -10.6), so the object lowers the reverse score |
| Savant | The ED138 sector 66 forward of 20.52 is unexamined; raw S/N moves 44.05 to 49.67 while the null scatter halves | survives: stated, with the forward's largest share (2.07 of 49.67) from `gls-window/ed138-66-contrib.tsv` |
| Savant | The window sets the per-pixel variances too, so the ablation separates support from weights only partly; sector 73's valid bins are unchanged | survives: stated beside GW-3 |
| Savant | The 1e-6 variance floor is the sharper half of the defect | survives as open work beside the minimum-sample rule |
| Savant | `combine`, `drift` and `fluxscale` read the 5.0 day file after a T_MAX run | survives: the docstring says so |
| Savant | The summary lines in README.md and gls-walsh-results.md drop the qualification | survives: both restate the reading as the prediction's |
| Savant | The dates 2026-12-20 conflict with an environment date of 2026-12-19 | refuted: the records use UTC; the run began 2026-12-20 02:22 UTC, 2026-12-19 in Pacific time |
| agy | Commit 5e76c7960 also restores the final newline of two tables | boundary: the PR body names the restoration; the bytes are unchanged otherwise |
| agy | Skeptic: sector 19 has an offset track above it at both windows | survives: stated (5.80 against 4.51, 6.51 against 5.17) |
| agy | Conjecture: the pooled MAD collapses when one side holds far fewer samples; falsifier: variance ratio against min(n_left, n_right) over offset tracks | open: per-pixel counts are not retained; carried to the minimum-sample work |
| Savant | Conjecture: every gap between 1.5 and 5 days leaves a run of single-sided bins with sub-median variances | open, as above |

## Advisor

| Item | Disposition |
|---|---|
| The repair diff 2e7d7b66f..HEAD (new `contrib` rows, rewritten gap-edge section) needs a reader | done: the agy pass below |
| The PR body describes the old `contrib` and an unqualified GW-3 | survives: body rewritten |
| Do the offset tracks share the sector 73 gap-edge variances? | measured: `gapvar` writes `gls-window/gap-variance.tsv`; they do in part (offset median 0.42 and 0.35), and the forward sits below their lower quartile, so the text now says the score concentrates on bins whose variance is low for every track and lowest for the forward |
| The minimum-sample rule, the variance floor and a gap-aware variance | carried to a ledger row, outside this PR |
| T3 offers further readers, and the merge is the owner's | asked through the question tool |

## agy repair pass (gemini-4-neon-low, diff 2e7d7b66f..01361a358)

| Finding | Disposition |
|---|---|
| Claims 1 to 4 (`contrib` and `gapvar` match their docstrings; every quoted number matches its table; the gap geometry; the sector 73 reading) | hold (proved by the reader) |
| The usage string omits `gapvar` | survives: added |

