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
