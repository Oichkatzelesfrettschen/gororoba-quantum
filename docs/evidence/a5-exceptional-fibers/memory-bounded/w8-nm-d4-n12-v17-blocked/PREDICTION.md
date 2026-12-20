# Prediction: blocked residual echelon in engine v17 (W8 N = 12 d = 4)

Recorded 2026-12-20 before the timed run.

Observation: in the v17 records of `../w8-nm-d4-n12-v17-batched/`, `rref_flint` takes 47.2 s of the 84.3 s closure (1 worker, 8 BLAS threads, --reduce-batch 2048; 176 batches, 43,079 residual rows). A profile of one call at 245 x 5,100 (rank 60) takes 0.311 s, of which converting Python objects (tolist, nmod_mat construction, entries) is 0.284 s and the echelon itself 0.027 s. `rref_blocked` returns the same arrays in 0.026 s. At 2,048 x 5,100 (rank 500) the times are 3.97 s against 0.90 s.

Inputs: w8-nm.sing (p = 32009), `--quotient --stream-products --echelon compact --chunk 64 --reduce-batch 2048`, 1 worker, 8 BLAS threads, `--residual-rref blocked`, on the compute workstation under `a5-run`.

Control: the same command with `--residual-rref flint`, run in the same session.

Prediction:
- the ranks are identical to the retained records: r_12 = 1,644; rank_W 2772/2729/2757/2757; r_N 425/415/402/402;
- the closure rref stage is at most 10 s, against 47.2 s retained and the control's value;
- the closure is at most 50 s.

Counts against it: any rank that differs; an rref stage above 15 s; a closure above 60 s.

## Outcome of the first prediction (engine at d670a3b88)

Failed. The ranks were identical, but the rref stage took 55.8 s with `--residual-rref blocked` against 49.8 s for the flint control (`v1-blocked-b8t1w.json`, `v1-flint-b8t1w.json`), and the closure took 95.9 s against 89.7 s. The profile behind the prediction used random rank-k matrices, whose pivots all fall in the first k columns, so the first version stopped after one panel. A capture of every real residual (`v1-residual-calls.jsonl`, 73 calls, all equal to flint) shows pivots spread across about 3,700 columns. The time sits in a few calls: 2,048 x 5,152 at rank 1,395 (5.2 s flint, 8.4 s blocked) and 1,643 x 3,744 at rank 212. The first version rewrote the whole matrix through gathered copies and a full modulo on every panel.

## Revised prediction (recorded 2026-12-20, before the second timed run; engine with the column-restricted, lazily reduced rref_blocked, panel 256)

Evidence: on the 12 captured residuals saved every eighth call, the revised `rref_blocked` takes 8.27 s in total at panel 256 against 19.67 s for rref_flint (10.42 s at panel 128, 10.32 s at panel 512), and every result is equal.

Inputs and control: as above.

Prediction:
- the ranks are identical to the retained records;
- the rref stage is at most 25 s (the sample ratio 0.42 applied to the control's 49.8 s gives 21 s);
- the closure is at most 65 s.

Counts against it: any rank that differs; an rref stage above 30 s.

## Outcome of the revised prediction (engine at b46c331f3)

Held. Ranks are identical (r_12 = 1,644; rank_W 2772/2729/2757/2757; r_N 425/415/402/402). The rref stage took 18.1 s against 55.5 s for the flint control in the same session, and the closure 57.6 s against 96.5 s (`blocked-b8t1w.json`, `flint-b8t1w.json`). Scope peaks were 1.09 GiB against 1.35 GiB (`a5-run-peaks.jsonl`). One run each, with a GPU benchmark of another task sharing the host (load average near 7).
