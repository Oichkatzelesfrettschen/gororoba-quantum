# Per-bin amplitudes behind the GLS scores

Each `.npz` file holds the arrays `amplitudes`, `variances` and `time` that `../gls_forced_recovery.py` wrote for one
field and sector: the forward track, 84 offset tracks and the reverse track, one column per time bin. `ed138` and `tno2`
(2010 WD81) name the field. The rest of the name is the run, whose settings come from the linked result
pages and are not replayed:

| Run | Background lags | Variance and unit | Scored in |
|---|---|---|---|
| `gls` | 1.5 to 5.0 days | relative floor 1e-6, matched-filter unit | [gls-walsh-results.md](../gls-walsh-results.md), [gls-robust-results.md](../gls-robust-results.md) |
| `gls-tmax3` | 1.5 to 3.0 days | as `gls` | [gls-window-results.md](../gls-window-results.md), [gls-robust-results.md](../gls-robust-results.md) |
| `gls-flux` | 1.5 to 5.0 days | as `gls`, with the unit-response kernel | [gls-flux-results.md](../gls-flux-results.md) |
| `gls-gap`, `gls-gap-tmax3` | as above | at least 4 samples on each side, floor 0.1 of the patch median, unit-response kernel | [gls-gap-results.md](../gls-gap-results.md) |

The five `.tsv` files are track tables of ED138 runs that no other directory holds. `manifest.tsv` gives each file the
`SECTOR/STEM` name of its run, which the `npz` columns of the score tables use, with its size and sha256. Sector 93 of
ED138 has no file, since its 140 pixel square leaves the science pixels.

```sh
"$PYTHON" -B docs/evidence/tess-tglc-star-model/gls-bins/gls_bins_replay.py              # 5 score tables, 15 track tables
"$PYTHON" -B docs/evidence/tess-tglc-star-model/gls-bins/gls_bins_replay.py --self-test  # twelve damaged copies, each refused
```

The replay recomputes four robust tables and the flux combination at their printed digits, and 15 track tables to 1e-9
relative; every array feeds at least one of them. It uses the scoring code that wrote the tables, so it binds arrays to
published numbers and tests neither that code nor the photometry before it, which reads the TESS cutouts. The published
tables carry no bin times, so `time` is held to its digest, length and order alone.

A different null or estimator can be scored from these arrays without another cutout run: a permutation of time bins, a
forward-minus-reverse contrast or a multitaper estimate.
