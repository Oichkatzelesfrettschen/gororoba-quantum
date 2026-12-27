# Per-bin amplitudes behind the GLS scores

Each `.npz` file holds the arrays `amplitudes`, `variances` and `time` that `../gls_forced_recovery.py` wrote for one field and
sector: the forward track, 84 offset tracks and the reverse track, one column per time bin. `tno2` is 2010 WD81. The
suffix `tmax3` marks a 3.0 day window against 5.0 days, `gap` the four-sample variance rule and `flux` the flux-unit run.
The `.tsv` files are the track tables of the ED138 runs that no other directory holds.

[../gls-robust-results.md](../gls-robust-results.md) and [../gls-gap-results.md](../gls-gap-results.md) score these files.
`manifest.tsv` maps each one to the name in the `npz` column of those tables, with its size and sha256.

```sh
"$PYTHON" -B docs/evidence/tess-tglc-star-model/gls-bins/replay.py
```

The replay recomputes the 18 published rows of the robust tables from these arrays, 180 cells, and requires equality at the
printed three decimals. It tests the scoring step alone: the arrays come from the TESS cutouts, which it does not read.
Sector 93 of ED138 has no file, since its 140 pixel square leaves the science pixels.

With the arrays at hand, a different null or estimator can be scored without another cutout run: a permutation of time
bins, a forward-minus-reverse contrast or a multitaper estimate each start from here.
