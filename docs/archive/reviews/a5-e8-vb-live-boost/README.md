# Review of the live-boost pilots for E8-bar -> VB

Pull request 1132 (ledger rows A5-739 and A5-740): transversality of the boost direction, coupled arcs with the
threshold calibration, and the ninth-coordinate runs at the retained basepoint. Reviewers chosen by the owner: codex
(gpt-daybreak-blue, high, read-only, MCP servers off except arxiv and zbmath) and agy Neon (gemini-4-neon-medium, with
computations on the compute workstation), on one brief (claims 1 to 8 with falsifiers); the Advisor last.

## Findings and dispositions

| Finding | Reviewer | Disposition |
|---|---|---|
| `nine_coordinate.py` documents a `--check` it lacks; its records have no gate; scripts written into the run directory | codex (blocking), Neon | Fixed: `--check-local` and `--check-axis` rerun into a temporary directory, require their controls and compare the retained record; gates `core-a5-e8-vb-nine-coordinate-local` and `-axis`; scripts run from temporary files. The capped global runs (`nine.json`) stay ungated, stated in the docstring. |
| Controls use `all(...)` over filtered populations and pass vacuously if a population is missing | codex | Fixed: `manifest_complete` requires the item manifest (204 runs by kind). |
| The G_2 control accepted difference order -1 | Neon | Fixed: it requires an observed order at or above the threshold (all twelve are exactly k + 4m). |
| A5-739 swaps the components (generic arcs lie on V(P2), special on V(P1)) | Neon | Fixed in the ledger. |
| Arc counts (192, 180, "168 boosted") | codex, Neon | Fixed: 204 runs, 24 fixed and 144 coupled arcs, 24 calibrations, 12 mutation controls. |
| "The generic family meets the threshold exactly" overstates k = 5 (no difference through the truncation) | codex | Fixed in the plan: exact for k = 1, 2, 3, at least the threshold for k = 5. |
| New limits also arise on the special family at k = m (the leading vector shifts by a boost term) | Neon (computed from the log) | Accepted; the plan says so. |
| "At any multiplier level" is ambiguous | codex | Narrowed to every power of the retained pivot Pfaffian, a unit at z0. Neon's reading (local and formal refutation covers every denominator nonzero at z0) supports the same scope. |
| A5-739 uses J for the Schur ideal | Neon | Fixed: the Schur ideal is I. |
| A5-740 should state the containment direction of the m^8 bound | Neon | Fixed. |

Both reviewers supported claims 1 to 7 (Neon replayed the transversality, the arcs record and the axis check on the
compute workstation; codex read only). Claim 8 was refuted as submitted and is fixed above. Two conjectures from the
reviews (the weighted-degree-3 boost term of the special family and the support of the boost-dominant vector in
V(P1 + P2)) are recorded in the plan with their cheapest test, not run.

## Advisor verdict (last)

The Advisor accepted the fixes and asked, before the hosted round, for: the arc rows through `parallel.ordered_map`
(the record reproduces byte for byte); N1 replayed in the gated local record (each case's selected indices recorded
and required equal to the retained ten); the k = m finding replayed (18 of 18 arcs projectively distinct from the
fixed limit); the eight-variable calibration's Nakayama failure recorded as open, since the boost axis cannot explain
it there; a rerun of every check and both new gates at the final head; the ledger IDs re-read and main merged; and the
PR body updated. The merge waits for the owner after the Codex round.
