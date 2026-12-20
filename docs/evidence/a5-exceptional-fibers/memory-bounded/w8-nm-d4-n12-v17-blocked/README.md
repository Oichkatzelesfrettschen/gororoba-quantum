# W8 N = 12 d = 4: blocked residual echelon in engine v17

Inputs: w8-nm.sing (p = 32009), all products, `--quotient --stream-products --echelon compact --chunk 64 --reduce-batch 2048`, 1 worker, 8 BLAS threads, 12 GB `a5-run` scope on the compute workstation, 2026-12-20. `PREDICTION.md` holds both predictions, each recorded before its timed run, and their outcomes.

| Engine | --residual-rref | reduce s | rref s | rebuild s | closure s | total s | peak |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| d670a3b88 (first blocked version) | blocked | 18.0 | 55.8 | 4.8 | 95.9 | 196.2 | 1.13 GiB |
| d670a3b88 | flint | 18.2 | 49.8 | 4.8 | 89.7 | 200.7 | 1.32 GiB |
| b46c331f3 (column-restricted, lazily reduced, panel 256) | blocked | 17.7 | 18.1 | 4.5 | 57.6 | 153.1 | 1.09 GiB |
| b46c331f3 | flint | 17.6 | 55.5 | 4.9 | 96.5 | 203.9 | 1.35 GiB |

The ranks are identical in all four records and equal the retained v16 and v17 records. `v1-residual-calls.jsonl` holds the 73 residual calls of a capture run: shape, rank, pivot span, density, and the time of each backend on the same matrix. Every call returned equal arrays. Files prefixed `v1-` belong to the first version, and the unprefixed files to the second. The flint row is the control of each pair. Its spread (49.8 s and 55.5 s) measures host noise, since another task's GPU benchmark shared the host.
