# Closure memory term of engine v18: prediction

Recorded 2026-12-21, before the runs it predicts, after the runs of [README.md](README.md).

Observation: the preflight of v17 and v18 charges the residual echelon 96 bytes per entry
(`modular_echelon_batched.RREF_BYTES_PER_ENTRY`, sized for `rref_flint`), while `rref_blocked`, the default since
v17, holds 32. The closure stage term is 7,873,239,616 B at N = 16 and 2,082,438,208 B at N = 12, and the
measured scope peaks were 5,255,786,496 B (N = 16 gpu, 4 workers) and 1,173,430,272 B (N = 12 gpu, 1 worker). A scope
peak mixes the product stage, its workers and the closure, so it cannot test the closure term.

Change under test: v18 charges 32 bytes per residual entry with `--residual-rref blocked`, adds a `device_staging`
term with `--reduce-device gpu` (4 x batch x widest block for the int32 left factor, plus 3 x 4 x widest x 1,024 for the
right panel, the accumulator and its download), and records `stage_peak_rss_bytes`: the main process's VmHWM over the
product stage and over the closure, reset between them through /proc/self/clear_refs.

Corrected closure terms: N = 12 cpu 1,407,155,264 B, N = 12 gpu 1,512,668,224 B, N = 16 gpu
5,288,041,024 B.

Inputs: the commands of [PREDICTION.md](PREDICTION.md) for N = 12 cpu, N = 12 gpu and N = 16 gpu, same host, venv and
lease rule.

Predicted:
- M1: the ranks equal the retained records (the change touches the preflight and the record only).
- M2: each measured closure VmHWM is at most its corrected closure term (the corrected preflight stays an upper bound).
- M3: each measured closure VmHWM is at least 0.6 of its corrected term (the bound is not loose by more than that).

Counts against: a closure VmHWM above its corrected term refutes M2 and means the 32-byte term, or another term, under-
counts; the measured excess names what to add. A ratio below 0.6 refutes M3 and leaves the term as an upper bound only.
