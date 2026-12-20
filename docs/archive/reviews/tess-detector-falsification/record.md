# Review record: TESS detector falsification and the sector 19 blind search (gororoba-quantum PR 1320)

Tier T3 (`workspace/review_tier.py`: 28 files, 2,603 lines, numerics). Reviewed head 5f6b1f198; one brief
(docs/local/briefs/tess-detector-falsification.md, ignored) for every reader. Readers: agy on gemini-4-neon-low
(exit 0, 11,767 bytes), and the free opencode route `auto-free`, where muse-ember, deepseek-v4.1-flash, flint,
hy4-flash and mimo-v2.6-flash refused with provider.free-limit or no-route and nemotron-3.5-lightning answered (6,323
characters). Raw reports stay in docs/local/reviews/tess-detector-falsification/.

A repair pass by agy on gemini-4-neon-low (5f6b1f198..96b05d3a7, report agy-neon-low-repair.md) justified the five
repair claims and noted three limits: the guard is a sufficient condition for the grid's distances, its `times`
argument was unused, and the overwrite check ran after the stack. All three are fixed in the commit after 96b05d3a7.

## Dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy | the time-reversed search is no null near quadrature, where TESS's tangential speed falls below the escape speeds | survives as a general limit: fixed in 8d0ba8413 by `reversal_null_guard`, which refuses such a field; sector 19 passes with 1.622e-2 against 8.739e-3 au/day (blind-s19-results.md, "Conditions of the null") |
| 2 | agy | `clean_cube` keeps one sample per side and the 1e-6 floor, bypassing the four-sample rule and the 0.1 floor of `gls_matched_patch` | boundary: PREDICTIONS-blind-s19.md froze that cleaner; a successor prediction record adopts the rule |
| 3 | agy | `matched_filter` uses truncated kernels at the border | refuted: F and W sum over the same truncated footprint, so z = F / sqrt(W) keeps unit variance under the null; truncation costs power, not calibration |
| 4 | agy | the escape speed takes the heliocentric distance as D + 1 au, which overstates it off opposition | survives, negligible here: measured 30.947 against 31.0 au and 59.409 against 59.462 au, so the disks are 0.09 percent small (blind-s19-results.md); exact distance belongs to a successor grid |
| 5 | agy | `score_images` scales by the centred MAD and clips the uncentred z; no test checks the unit spread of T | refuted as a bias (the cleaner subtracts each pixel's temporal median, and a frame-wide offset enters the forward and reversed stacks alike); survives as a test gap, fixed in c30f491a3: on QRNG-seeded white bins the robust stack's spread matches the matched filter's within 5 percent (diagnostic run: 0.942 against 0.944) |
| 6 | agy | `blind-*-injected.npy` is written and never read | boundary: the frozen driver writes it; `injscore` recomputes the exact t0 positions |
| 7 | agy | conjecture: the x = 16 to 26 band is a bleed column or strap | open, recorded in blind-s19-results.md with its test (per-column residual statistics against bright Gaia stars) |
| 8 | agy | conjecture: 1x completeness falls with the injected row | open, recorded with its test (summed weight along the injected tracks) |
| 9 | agy, nemotron | stage 2 needs per-square track centres and a partition into squares with margins | carried to the stage 2 row: per-square WCS centres, squares of 256 pixels with margins of at least the largest half-track excursion (about 60 pixels at 30 au) |
| 10 | nemotron | the escape bound matches its prediction text and is correct | refuted in part by finding 4: it matches the text, and the text's D + 1 au is an approximation |
| 11 | nemotron | conjecture: masking the band and rerunning tests whether 2010 WD81 persists | boundary: 2010 WD81 sits at (70, 71), outside the band; a masked rerun changes the frozen null and needs its own prediction |

A test written during the review failed first: the unit-spread test on the stride-permuted quantile field read 0.30.
The same statistic on white bins reads 0.94, equal to the plain matched filter, so the field (whose neighbouring values
follow a sawtooth) and not the statistic was at fault; the committed test draws white bins from ANU QRNG
draw-2026-10-18T083548Z index 0.
