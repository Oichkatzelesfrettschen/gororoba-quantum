# uint16 transfers, paired on one host: prediction

Recorded 2026-12-21, after [README-transfer.md](README-transfer.md) and before any run it predicts. It tests the
transfer change apart from host load; it does not rescore T3 of [PREDICTION-transfer.md](PREDICTION-transfer.md).

Host: the build host's RTX 4070 Ti (12 GiB), the command pinned to six of its twelve CPU threads (`taskset -c 6-11`,
the owner's allowance), venv with Python 3.13, torch 2.14.1+cu130, CuPy 14.2.0, python-flint 0.9.0, NumPy 2.5.5 and
SciPy 1.18.1, the versions of the workstation venv.

Arms: A is the engine and `modular_echelon_gpu.py` at 26e92e412 (int32 uploads); B is the same files at b970b0f3c
(uint16 uploads and int16 downloads, the code of 93d50d3bd merged with main). Each run is the N = 12 gpu command of
`tx-n12-gpu` (`fiber_rank_v18.py` on `w8-nm.sing`, levels 4 to 12, `--reduce-device gpu`), in the order
A B B A B A A B, one at a time.

Measured per run: `closure_stages` reduce + rebuild (the stages the change touches) and rref (host-only, the control).

Predicted:
- Q1: every run gives r_12 = 1644 and the per-block ranks of `tx-n12-gpu`.
- Q2: `reduce_upload_bytes` is 10,726,251,572 in every A run and 5,363,125,786 in every B run.
- Q3: in each of the four adjacent pairs (A1 B1, B2 A2, B3 A3, A4 B4) B's reduce + rebuild is below A's.
- Q4: the mean of B's reduce + rebuild lies at least 1.0 s below A's (the workstation's single runs differ by 2.0 s
  to 2.3 s).
- Control: the two arms' mean rref differ by at most 10 percent; a larger difference marks the host as drifting and
  the run as inconclusive.

Counts against: a pair with B at or above A, or a mean difference below 1.0 s with the control met, refutes a transfer
saving at N = 12 on this host. A rank change stops the route.
