# Results: narrow cross-sector record of the CCD 3 core 5,7 peak (sectors 59 and 73)

Superseded reading (2026-12-26): the peak is the trans-Neptunian object 2018 PO175 ([ZTF stack results](blind-s19-ccd3-ztf-stack-results.md)). The measurements below stand; their reading as noise does not. The test recovered no injected body at this flux, and its family (34.65 to 38.115 au) does not hold the body, which was 39.4 au away.

Record: [PREDICTIONS-blind-s19-ccd3-cross-sector.md](PREDICTIONS-blind-s19-ccd3-cross-sector.md), with its amendments, committed before any score, injection or null. Scorer: [blind_s19_ccd3_cross_score.py](blind_s19_ccd3_cross_score.py) at bf6f4b7bd (on main). Seed: `qrng:docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json#514` (value 9792), used once; index 515 (value 14787) seeded the one-realization timing run on the same family, whose output is not retained. Both indices are rows of the `reserved` section of docs/evidence/qrng_seeds/allocations.json, which names this record as their consumer, since each seed reached the scorer on the command line; the retained narrow/meta.json records 9792 as seed_value in a JSON file the literal scan does not read, and no other retained file of the runs records either value in a seed position. Retained outputs: [cross-sector/narrow/](blind-s19-ccd3/cross-sector/narrow/).

## Run

- Family: 79,629,356 members in one slab ([family.json](blind-s19-ccd3/cross-sector/narrow/family.json)). Covering radius of the 3,000 test orbits: median 0.133 px, 90th percentile 0.229 px, largest 0.405 px in sector 59, and 0.178, 0.308 and 0.542 px in sector 73; every test orbit has a member, and both sectors meet the covering bar. The lattice-rule scan, which searches the 8 immediate neighbors of each member on the four-parameter narrow lattice, finds 9 of the 79,629,356 members without a neighbor within 1 px at every covered bin (`rule_failing` in family.json); a farther neighbor of those 9 is not searched.
- Null: 1,000 realizations, split by chunk over two devices: shard 0/2 on an RTX 4090 (8,398 s) and shard 1/2 on an RTX 4070 Ti (10,088 s). `null-merge --shards 2` keeps each realization's larger maximum. Both shards hold the same seed and offsets. Each chunk belongs to one shard: the merged directory holds 1,216 even chunks from shard 0 and 1,215 odd chunks from shard 1, 2,431 in all, and the 1,216 shard-0 chunks match shard 0's own copy byte for byte.
- Null-offset exclusion: 4 of 1,004 drawn pairs rejected (0.4 percent), checked on 32 sampled base members per slab, so the fraction is a lower bound, as the record states.
- Injections: 16 off-lattice test orbits at each of 0.45, 0.68 and 0.91 e/s, each in its own copy of the strips and scored against the same null; 239 s, 242 s and 211 s for the three fluxes on the RTX 4070 Ti.
- The narrow family has one slab, so the memberless-slab paths that PR 1360 fixed do not arise here.

## Outcome

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| J-2 (the peak) | observed joint p above 0.01 | J = 4.514 at slab 0 member 46,088,278; p = 0.985 against 1,000 null maxima (median 5.095, 95th percentile 5.769, range 4.17 to 6.75) | holds: noise |
| Discovery standard | p at or below 0.001 with both sector scores above their 95th null percentiles and point-like stamps | p = 0.985; S59 = 3.60 (null 95th percentile 4.63), S73 = 2.78 (5.08). The shape rule is undefined here: it takes its width interval from at least two power injections recovered at the thresholds of the power items (0.68 e/s at p 0.01, 0.91 e/s at p 0.001), and none were (the one 0.91 e/s recovery at p 0.01 has p = 0.003), so the point_like false entries of score.json are defaults, not measured failures (stamp widths 0.797 and 0.230) | not met on p and both sector scores |
| J-1 (power) | at 0.68 e/s, at least 12 of 16 injections at p at or below 0.01 | 0 of 16 | fails |
| J-3 (power at discovery) | at 0.91 e/s, at least 12 of 16 injections at p at or below 0.001 | 0 of 16 | fails |

The secondary single-sector statistics S59only and S73only do not exist on this family: every member is tested in both sectors, so they carry no value (null in [score.json](blind-s19-ccd3/cross-sector/narrow/score.json)).

Recovery curve, injections at p at or below 0.01:

| Flux (e/s) | Recovered at p 0.01 | Recovered at p 0.001 | Median injected J | Injected J range |
|---:|---:|---:|---:|---:|
| 0.45 | 0 of 16 | 0 of 16 | 2.91 | 1.92 to 4.71 |
| 0.68 | 0 of 16 | 0 of 16 | 3.68 | 2.66 to 5.51 |
| 0.91 | 1 of 16 | 0 of 16 | 4.48 | 3.33 to 6.32 |

## Reading

- The core 5,7 peak is consistent with noise on this family: its joint statistic sits below 98.5 percent of the null maxima.
- J-1 failing makes the record a bound only, as it pre-registered. The Bound item states the flux above which a body would have been found through the recovery at p 0.01; that recovery is 0, 0 and 1 of 16 at the three fluxes, so no tested flux qualifies and the data exclude no body on the narrow family at or below 0.91 e/s.
- The low power follows from the trials factor of 79.6 million members: an injection is scored by the largest J among the members near its track (83 to 619 members), and that local J (median 4.48 at 0.91 e/s) is compared with null maxima taken over the whole family (median 5.10). The observed J is itself a whole-family maximum, so it is not compared with the injected local J here.
- J-3 failing means the discovery standard cannot be met by a body at or below 0.91 e/s on this family. A larger flux grid, or a family with fewer members, is the route to a bound; either needs its own record.

## Diagnostic: near and far offsets

The record registers, as a diagnostic and not a gate, the null maxima from offsets of 8 to 24 px against those beyond 40 px. With the family's Chebyshev metric and both sectors' offsets in the class, 15 realizations fall in the near class and 372 in the far class. Near-offset maxima run lower: median 4.898 against 5.156 (two-sample Kolmogorov-Smirnov p = 0.009). Nearby noise therefore differs from distant noise in the direction that makes far offsets the more demanding null; with 15 near realizations the size of the difference is loose. The offsets are in [null-offsets.tsv](blind-s19-ccd3/cross-sector/narrow/null-offsets.tsv), in realization order beside [null-maxima.tsv](blind-s19-ccd3/cross-sector/narrow/null-maxima.tsv).

## Retained files

[cross-sector/narrow/](blind-s19-ccd3/cross-sector/narrow/) holds score.json and meta.json (strict JSON; the merged meta.json records `shard` [0, 1] by the merge command's convention for one whole pass, with `shards` 2 beside it; each non-finite value written as null; the scorer's own outputs, with -Infinity, stay in the run's scratch), family.json, the three injection tables, null-offsets.tsv (the four pixel offsets of each realization), and null-maxima.tsv (the 1,000 realization maxima of J, S59only and S73only, and the sector scores at each J maximum).
