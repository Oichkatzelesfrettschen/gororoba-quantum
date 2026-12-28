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


## Direct robust score replay

The table replay opts into the breakpoint solver for the robust score.
For a fixed MAD scale, each clipped residual changes slope only where
it enters or exits the Huber core. Integrating the slope across the
sorted boundaries gives the location from one interval. The solver
checks its score residual and uses the iterative implementation when
the direct calculation cannot qualify a root. Both paths use the same
variance mask, initial weighted-median scale and sandwich error.

The retained 23-array benchmark compared 2,061 robust track calls.
The greatest absolute S/N difference was 1.48 × 10⁻¹². Both paths
preserved all 20 published tables. The direct prototype rejected
all 12 calibration mutants and took 0.569 seconds median versus
0.872 for the iterative replay at one worker and one BLAS thread.
These warm timings exclude archive acquisition and pixel photometry.

The Walsh replay also retains the read-only sequency maps for small
dyadic lengths. Maps depend only on transform length. Larger maps
use the direct calculation to bound retained memory. The score and
control masks use the same natural-order indices.

The scoring-only entry point defers stellar-fit imports and the SciPy
rank statistic until a subcommand needs them. With direct Huber scoring
and the Walsh cache in both arms, three fresh-process timings give
1.081 seconds for eager imports and 0.715 seconds for deferred imports,
at the respective medians. The retained-score replay and the separate
rank diagnostic both pass.
