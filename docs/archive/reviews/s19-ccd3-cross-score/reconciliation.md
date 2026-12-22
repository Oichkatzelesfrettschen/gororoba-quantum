# Cross-sector scorer read before the first score: reconciliation

Target: blind_s19_ccd3_cross_score.py and its tests at 72d70143b/6ddf612cb (branch tess/s19-ccd3-wide-cross-sector). Brief: brief.md beside this file.
Readers: agy gemini-4-neon-low (first run exit 3, `agy models` timed out; rerun exit 0, agy-neon-low-2.md); opencode nemotron-3.5-lightning-free (exit 0, no findings, claim 6 unverified).

| Finding | Disposition |
|---|---|
| agy 1: off-strip bins of a tested member clamped onto edge pixels and summed; flat clamp crosses rows and bins | survives; fixed in dc490c195 (uncovered bins read a zero pad entry; clamp removed); test fails before the fix (0.811 vs 1369097.5). Parent check: both callers (sector_scores, null-timing) pass only members coded tested (line 769), so covered bins stay 64 px inside and an offset of at most 64 px stays in range. |
| agy 2: no test for torch parity of scores, joint/single, radial_limit/InfeasibleSlab, outcome gates, parse_seed, MIN_COVERAGE | survives; tests (b) to (f) in a392a5630 (21 pass). Outcome-class branching of score_cmd remains untested (residual). |
| agy 3: realizations count differs from p denominator | survives; fixed in a392a5630 (finite count recorded and used for the 999 rule). |
| agy 4: stale docstring J = S | survives; fixed in a392a5630. |
| Mythos (core 5,7 red team) on the same code: flat offset wraps rows and bins | same source as agy 1; counted once. |
| opencode: no findings | no change. |

Delta read (agy gemini-4-neon-low on 6ddf612cb..a392a5630, exit 0, agy-delta.md): claims 1 and 2 hold. Its finding that the margin test never called Scorer, and that the coverage boundary was untested, survives; both are fixed in the commit after a392a5630 (the margin test now compares Scorer gathers at the four margin corners with direct pixel reads for shifts of up to 64 px; the boundary test pins MIN_COVERAGE at the record's 0.5). Its finding that the realizations count of score_cmd has no test survives as a residual.

Shard read (agy gemini-4-neon-low on fe1b5af4b, exit 0, agy-shard.md): claims 1 to 3 hold (exact merge, identical offsets, merged keys match score and inject, no data-file collision). Its low findings survive and are fixed in the commit after fe1b5af4b: --shards below 1 and a shard count that disagrees with the files now stop the merge, and the null exclusion runs on the CPU in every command, so shards on different GPUs draw identical offsets (the merge refuses mismatched offsets either way). Exact float ties between shards resolve to the lower shard index where the single pass resolves to the lower chunk: boundary, a tie has measure zero in float scores.

Residual: a malformed qrng: string is rejected in qrng_seeds.resolve, untested here; no runtime range assertion on base + off (callers guarantee it). The fix diff takes a short delta read before the hosted round. The 1.7e-6 s per member per realization timing predates the fix; re-time with null-timing before any null.
