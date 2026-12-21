# Reconciliation: in-sector vetting of the CCD 3 core 5,7 peak (PR 1332)

Round one read head f51ba972d (tier T3: a hard-numerics record) on the brief beside this file. agy on
gemini-4-neon-low wrote a complete report and exited 5 on branch tracking entries alone, which a concurrent worktree
creation in the shared checkout wrote; the report's content is unaffected. The free OpenCode rows were spent: eight
attempts (muse-ember, deepseek-v4.1-flash, flint, hy4-flash, mimo-v2.6-flash, nemotron-3.5-lightning, with and
without the high variant) ended on free limits, a missing variant or a context overrun, and the run was stopped before
the tree changed under it.

| Finding | Disposition |
|---|---|
| VF-1 samples 6 of about 80 track pixels, so a stationary source between midpoints passes it | survives as wording and a new exploratory measure: `score` now writes the stationary score at every weighted track bin (largest 1.990 against the 2.077 percentile), the results say VF-1 samples six pixels, and VF-1 itself stays as registered |
| The per-bin profile and the 2010 GV78 crossing rest on files the record did not retain | survives: [track-bins.tsv](../../../evidence/tess-tglc-star-model/blind-s19-ccd3/vetting/track-bins.tsv) holds the per-bin scores and [crossings.tsv](../../../evidence/tess-tglc-star-model/blind-s19-ccd3/vetting/crossings.tsv) with `horizons.json.gz` holds the Horizons check, which reproduces 1.12 px at bin 0 and 4.37 px at bin 1 |
| "Only the sector 59 and 73 stacks can" separate a mover from a noise maximum overstates while the null scale is unchecked | survives: the null-scale check ran under [its own record](../../../evidence/tess-tglc-star-model/PREDICTIONS-blind-s19-ccd3-null-scale.md) and the results now cite it |
| VK queries asteroids only | survives as a post-review addition: `known` queries comets too and returns none; VK-1 keeps its registered asteroid query |
| Conjecture: snr and robust rank the peak differently because the core is quieter, or because 24 tracks underestimate its null scale | tested: the 24-track scale moves 1.3 percent across fresh draws and 0.6 percent at 200 tracks, and core 5,7 carries a scale of 1.26 to 1.31 against 1.40 to 1.48 at the cores that set R, so the quieter-core reading holds ([results](../../../evidence/tess-tglc-star-model/blind-s19-ccd3-null-scale-results.md)) |

Course points from the session's own check, before the rerun: the Horizons command parser now fails on a name it does
not recognize and checks the target line of each answer; the sb_ident answers are written before the Horizons step;
the per-bin table keeps BTJD to 1e-6 day (six significant figures held it to about four minutes).

## Round two

The second round read the fix diff f51ba972d..65b89ec1e on [brief2.md](brief2.md): agy on gemini-4-neon-low (exit 0,
claims 1, 2, 3, 5 and 6 confirmed) and the NVIDIA route on a copy carrying the null-scale and cross-sector records
inline (nemotron-3.5-super-vl-120b; claims 2 to 4 checkable there, confirmed).

| Finding | Reader | Disposition |
|---|---|---|
| The cross-sector discovery standard leaves "point-like" unquantified, and the dense family's density unstated | agy | survives: the record adopts the CCD 4 shape rule (fitted width inside the central 95 percent of recovered injections' widths) and the lattice rule of the cross-sector tool, amended before any fetch |
| A 32 px margin leaves about 4,000 valid offsets per sector for 1,000 realizations | agy | survives: the margin is 64 px (about 16,000 valid offsets) and offsets are drawn without replacement within each sector |
| Mean scale of 5,2 reverse printed 1.349, the TSV gives 1.34848 | agy | survives: 1.348 |
| Horizons CSV parsing drops blank columns, so a presence flag would shift RA | agy | survives: fixed columns 3 and 4; the test row now carries both flags, and the offline replay reproduces crossings.tsv |
| A named numbered asteroid ("433 Eros (A898 PA)") fails the name parser | agy | survives: the pattern admits a name before the designation, with a test |
| The 200-track draw reuses QRNG index 11 | agy | survives as a stated deviation: the record declared it, it breaks the one-use rule, and no verdict depends on independence of draw11 and the 200-track draw; the results say so |
| A small-jitter null (3 to 5 px) would calibrate the family maximum better | NVIDIA | refuted: offsets of 3 to 5 px put the moved tracks inside a real body's PSF (kernel sigma 0.8 px), so the null would absorb the signal it is meant to exclude; the rigid offset keeps the pixels members share. The record adds a near-against-far diagnostic of the null maxima |

## Advisor

The Advisor read both rounds and the fixes at 3ebcda60d.

| Finding | Disposition |
|---|---|
| A rigid family offset can carry the body in both sectors through another member, which caps the joint p above 0.001; J-1 measures power only at 0.01 | survives: offset pairs that put a moved member within 2 px of an unmoved member's track at every covered bin in both sectors are redrawn, from the family geometry alone, and J-3 registers power at 0.001 (b5ad0fad7) |
| The record's Limits sentence, which the owner quoted as artificial, still read as physics | survives: a census over 15 to 80 au at up to twice the escape speed (6f22026fd) measures the arc's distance freedom, and the Limits now name the band and the speed cut as grid limits with the measured deviations; the owner chose one wide fetch serving the narrow test and a separately registered free-distance test |
| CI unread on the final heads, PR bodies stale | survives: bodies rewritten; checks read before the merge |
| The T3 reader offer was owed | survives: asked through the question tool; the owner chose one hosted Codex round, then merge |
| "The quieter residual belongs to the pixels" outruns one reversed point 124 px away | survives: softened, with the scale map over the core's windows named as the check that would settle it |

## Hosted Codex round

One round on ac32c6948 (requested through `scripts/codex_review_request.sh`).

| Finding | Disposition |
|---|---|
| P1: the 200-track draw reuses QRNG index 11; the one-use rule has no exception | survives: index 0 of draw-2026-12-21T200802Z.json; the probe reran, every other row is byte-identical, NS-1 and NS-2 hold (d5e2f0061) |
| CI: the seed-provenance gate rejects the probe's `seed=0` default; the null-scale test leaves blind_search_ccd on CCD 3 and fails a later test in the same process | survives: the default is None and the test restores the CCD it found (d5e2f0061); tests/ci/test_seed_provenance.py and the three TESS test files pass together |

## Post-Codex read

agy on gemini-4-neon-low read ac32c6948..2df961fb6 on [brief3.md](brief3.md) (exit 0): all five claims confirmed,
including a single-process run of the null-scale, blind-search and seed-provenance tests (97 passed).

| Finding | Disposition |
|---|---|
| The uniqueness assertion compares resolved seed values, which two ledger indices can share by chance; the rule is about distinct ledger entries | survives: the test compares (record, index) pairs |
