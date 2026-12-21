# Review reconciliation: floor-edge audit

Brief: [brief.md](brief.md), on commit 05a48b02b. Readers: agy on gemini-4-neon-low (exit 0; a first run on the same
brief exited 5 because the tree changed under it and is set aside) and opencode/nemotron-3.5-lightning-free (exit 0,
read while the inventory-definition commit landed; it confirmed all five claims and raised nothing). agy recomputed
all 44 rows of both count tables with 0 differences and confirmed 200 retained rows per (core, shell) in CCD 3 and per
core in CCD 4, the largest floor margin being -0.61.

| Finding | Reader | Disposition |
|---|---|---|
| V2k30 and V4k10 hold 1 to 3 shell 1 peaks in the band, so their Z comes from the control shells | agy | survives: the P1-2 verdict says so and names V4 and V4k3 as the variants that carry the test |
| The reversed maximum always lies in the band, biasing E_s down by up to 1 in small shells | agy | survives: stated in the Reading; shell 1 values are negative, so no verdict moves |
| sqrt(F + V) assumes independent peaks; one source can raise several | agy | survives: stated in the Reading, with core 5,0 as the example |
| `ccd4()` writes the union truncation count into both direction columns | agy | survives: per-direction counts; counts.tsv byte-identical (both sets empty) |
| `ccd3()` takes the truncation floor after the catalogued exclusion | agy | survives: the floor reads the retained rows before exclusion, as `ccd4()` does; counts.tsv byte-identical |
