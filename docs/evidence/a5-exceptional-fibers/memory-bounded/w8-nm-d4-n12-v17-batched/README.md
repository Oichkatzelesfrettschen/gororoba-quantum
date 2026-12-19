# W8 N = 12 d = 4: batched closure echelon (engine v17) against v16

Inputs: w8-nm.sing (sha256 585a946d...), p = 32009, all products, `--quotient --stream-products --echelon compact --chunk 64`,
12 GB `a5-run` scope, one run each on the compute workstation, 2026-12-19. A single-threaded job of another session
shared the host during the runs. `*.json` is engine stdout, `*.err` its stderr, `a5-run-peaks.jsonl` the `a5-run` end
records (peak_kB is the scope peak).

| Engine | workers / BLAS threads | --reduce-batch | products s | closure s | total s | peak |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| v16 | 4 / 2 | - | 50.5 | 103.9 | 206.5 | 1.24 GiB |
| v17 | 4 / 2 | 2048 | 48.7 | 95.7 | 189.8 | 1.48 GiB |
| v16 | 1 / 8 | - | 49.7 | 95.2 | 198.7 | 1.09 GiB |
| v17 | 1 / 8 | 2048 | 47.5 | 84.3 | 189.7 | 1.39 GiB |

Ranks: r_12 = 1,644, per-block rank_W 2772/2729/2757/2757 and r_N 425/415/402/402 are identical in all four records (true).

v17 closure stages (seconds, summed over blocks): 4 workers / 2 threads: reduce 28, rref 46.8, rebuild 4.8; 1 worker / 8 threads: reduce 16.4, rref 47.2, rebuild 4.4; 176 batches, 43079 residual rows.

Prediction (closure at most 60 s at batch 2048, 8 threads, 1 worker): not met, 84.3 s. Ranks matched. The 8-thread v17 closure is 11 percent below the 8-thread v16 closure. `rref_flint` on the residual takes 47 s of the 84 s. The 4-worker / 2-thread v16 closure of this rerun (103.9 s) is below the retained 175.4 s; the retained figure came from an earlier host state.
