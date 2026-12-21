# Sector 19 CCD search code review

The T3 brief (`docs/local/briefs/blind-s19-ccd-code.md`, ignored) hands agy on Neon low the stage 2 search code at
4be56f403 and 28f8e56fd: the GPU star fit against the CPU route, the grouped and batched stack against shift_sum, the
first-maximum tie rule, the window medians, and the admission arithmetic of `admit`. The report exits 0 and stays in
the ignored review directory.

| Finding | Disposition |
|---|---|
| F1: a kept pixel with zero flux fails the whole frame in the GPU fit's weight | survives; fixed in 49d01c8d1 (a nonfinite weight drops its row). All 225 tiles had completed, so no tile carried the fault |
| F2: injection pixels extrapolate the frame WCS beyond the CCD | refuted: every injection pixel lies on the science area; the slice only shifts CRPIX, and a test holds the sliced WCS to the frame WCS |
| F3a: a peak that fails the orbit split is labeled a new candidate | survives; fixed in 49d01c8d1 (label "unvetted") |
| F3b: KA-3 prints ratios of bodies without a peak | survives; fixed in 49d01c8d1 |
| Claim 5: torch.max over a batch keeps the first maximal track | measured on the workstation build (torch 2.16.0+cu132): first index, as the sequential strict update keeps |
| Claim 2: the gelsy rank cutoff never bites | open: stage 1's rank records show about 8 decades of margin; a direct check on stage 2 frames is pending |
| Conjecture: the reversed null is not uniform over cores | tested after the passes: the 50 highest reversed peaks fall in 23 cores (chi-squared 144.6 on 63 degrees of freedom); the mechanism is in detection-budget.md |

The fused kernel and the stage 3 detector postdate the brief. gpucheck holds the fused kernel to the batched route
with identical track indices on a synthetic cube, and the timing run reproduces stage 2's peak lists for cores 2,2
and 4,1 row for row (value gaps at most 2e-4, the TSV's printed precision). The deeper read on Carbon medium takes the
reconciled open items and the stage 3 results.

## Deep read: agy on Carbon medium

The brief (`docs/local/briefs/blind-s19-ccd-deep.md`, ignored) hands agy on `gemini-4-carbon-medium` a review copy at
0a322e2ce with eight claims and their falsifiers: the null mechanism, the Chaos, RW137 and 143991 misses, the rank
margin, the Huber ceiling, the fused kernel, the background selection and the forced-measurement rule, plus stage 1,
Rice and Laughlin (2020), the TNO-2 records and four proposals. The report (33 kB) exits 0 and stays in the ignored
brief directory. Each finding was checked against the source before its disposition.

| Finding | Disposition |
|---|---|
| Seed literals `seed=0` (empirical_null) and `default_rng(7)` (gpucheck) sit outside the seed ledger | survives; fixed in bb5c2e52f with ANU draw 2026-12-20T224850Z, indices 0 and 1, and two allocation rows |
| `FLUX_DISTANCES[k % 4]` with `k = 4 * core + m` ties each flux factor to one distance (2x at 40 au, 1x at 60 and 80, 0.5x at 33); `injections` has the same tie | survives; S3-2 keeps the set so its comparison with stage 2 stays like for like, and mode `grid` (bb5c2e52f) crosses factors with distances under `PREDICTIONS-blind-s19-ccd-stage3-grid.md` (333e93a1e) |
| `V_from_WD81_scale` divides a stage 3 snr by a stage 1 robust score, and fails for a value at or below 0 | survives; fixed in bb5c2e52f (NaN for stage 3 and for a value at or below 0). The stage 2 column stays as written: VS2 sits at the Huber ceiling, so its 20.97 is a bound |
| Results narrative: WD81 at 0.4 px and orbit thresholds 4.53 and 5.12 disagree with admission.tsv (0.25 px; 6.41, 6.40; 5.25, 5.09) | survives; corrected in blind-s19-ccd-results.md |
| Claim 1: the 0.60 lag-one correlation is of the matched-filtered psi(z), and the stationary-sum arithmetic ignores the zero-velocity trial's parallax motion | survives; corrected in detection-budget.md (one pixel would give 2.8 to 3.1; the moving trial decorrelates, 2.2 at 40 au below 2.5 at 80 au) |
| Claim 1: the surrogate script sits in scratch with no committed code or seed | survives; open: the surrogate and selection scripts stay exploratory until committed with QRNG seeds |
| Claim 2: copies at "catalog flux" carry 1.5 to 1.8 times the photometric flux, and are forced, not blind, scores | survives; measured: WD81's own median amplitude in the stage 2 cube is 0.91 e/s, so 1.43 e/s is 1.57 times it. Chaos's miss stays a threshold effect on its own blind peak (12.69 against R = 13.31) |
| Claim 3: RW137's 36 percent compares an amplitude with a score-equivalent flux | survives; corrected to 57 percent of 0.72 e/s. The offset scan peaks below its empty-row controls (4.99 against 1.3 to 6.6), so the image does not confirm the position; corrected |
| Claim 3: 143991's plain stacks reflect a few negative outlier bins, not a uniform background | boundary: both readings stay hypotheses; per-bin residual histograms on core 7,1 decide |
| Claim 4: the stage 2 star fit runs QR and an SVD rank test, not gelsy, and bright or masked tiles can close the margin | survives as an open check: all 225 tiles completed, so no tile-bin failed the test, and the minimum margin over the 42,750 tile-bins is unlogged |
| Claim 5: the ceiling bound and VS2's clipping | sound; no change |
| Claim 6: NaN batches in torch_search, an unchecked fused window, int32 plane offsets, a late `TRITON_DEFAULT_FP_FUSION` | window and fusion flag fixed in bb5c2e52f, with gpucheck cases; int32 refuted for these sizes (padded planes under 5e6) and now refused above 2^31; NaN batches and int32 track indices are boundary (the fused route skips NaN; indices stay under 16,000) |
| Claim 6: equality untested on edge cores | refuted by measurement: on cores 0,0 and 7,7 the fused route reproduces stage 2's 400 peak rows each, positions, distances and velocities identical, values within 1e-4 (the printed precision) |
| Claim 7: V3 ran at k = 10 where the record fixes the k V2 selects (30) | survives: a deviation from PREDICTIONS-decorrelated-background.md; V3k30 is untested |
| Claim 7: stage 3 adds the empirical null after selection, which the selection's s gate did not see; V4 keeps 2.1 times V2k30's signal | survives as a disclosed deviation (the stage 3 record names the null before its run); V4 and V4 with few modes under the empirical null is the successor test |
| Claim 7: the empirical null floors its variance at 1e-12 | survives; fixed in bb5c2e52f (NaN below 64 pooled samples or at zero variance). Self-contamination by real bodies stays boundary: 24 tracks over a 101 px box, Huber-clipped |
| Claim 7: the selection omits the 2 px trial-grid score | survives: disclosed in the results |
| Claim 8: no verdict rests on a forced score | sound; no change |
| Stage 1's BS-3 used the TNO-2 cone's own constant, so its rows stand | survives; the results claim that BS-3 measured another cone's flux is withdrawn |
| Stage 1's 2x injections reach 15.5 to 16.8 at 45 to 80 au, so the 14.5 ceiling claim is false | survives; corrected |
| Rice and Laughlin cover 70 to 800 au; stage 2 stops at 103.6 au | survives; the agreement is narrowed to 70 to 103.6 au |
| Han comparison divides WD81's score by another core's null and omits their inverse-variance weights and the 0.84 local factor | survives; corrected (7.1 with core 1,6's null; factor 1.4) |
| The two papers have no docs/SOURCES.json entry | boundary: SOURCES.json lists the library's note files; the papers' bytes and transcriptions are in the public documents repository |
| TNO-2: bodies beyond about 55 au linger within 3 px across the 1.5 to 5 day window and self-subtract | boundary: injected copies share the loss, so completeness includes it; a path-exclusion mask is a successor test |
| Proposals: per-core thresholds fail, V4 with few modes is the strongest upgrade, star-model changes help only near bright stars and seams, fast movers need 30 min cadence or wider margins | recorded as successor work with their cheapest tests |

## Free reader: opencode

The brief (`docs/local/briefs/blind-s19-ccd-opencode.md`, ignored) hands six claims about the pooled buffer, the fused
kernel, the empirical null's support guard, the V2k30 background, the crossed grid and `admit3` at e90f580b7 to the
free OpenCode rows through `workspace/opencode-redteam.sh` (gororoba-infrastructure). Seven Zen free rows refused with
the free limit or a missing variant; `opencode/nemotron-3.5-lightning-free` answered (9,450 characters) and marks all
six claims as holding, each with the lines it read. It raises no finding, so no disposition is due.
