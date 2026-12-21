# uint16 transfers in engine v18: prediction

Recorded 2026-12-21, before the runs it predicts.

Observation (exploratory profile, workstation, one synthetic N = 16 reduce batch: 15,300 basis rows, 8 panels of
1,024 columns, batch 2,048, p = 32009; two repeats): converting the uint16 operands to int32 on the host and copying
them took 0.12 to 0.21 s per batch against 0.033 to 0.068 s for the product; uploading uint16 and widening on the
device took 0.032 s; device-resident panels took 0.010 s. Resident panels would save about 0.02 s per batch over the
uint16 upload (under 10 s over 379 batches) and need a host copy of every rebuilt panel, so this change keeps panels on
the host.

Change under test: `GpuBatchedEchelon` uploads its uint16 operands as uint16 and widens them to int32 on the device,
and downloads results as int16 (residues below 32,513 fit), viewed as uint16. `fiber_rank_v18.py` also records the
RssAnon, RssFile and RssShmem split at the end of the closure.

Inputs: the N = 12 cpu, N = 12 gpu and N = 16 gpu commands of [PREDICTION.md](PREDICTION.md), same host, venv and lease
rule, after the device suite passes on the same head.

Controls: the four retained gpu records (`n12-gpu`, `mem-n12-gpu`, `n16-gpu`, `mem-n16-gpu`).

Predicted:
- T1: every rank equals the retained records.
- T2: `reduce_upload_bytes` is half the retained value at both sizes (5,363,125,786 at N = 12, 141,412,504,154 at
  N = 16), since every uploaded operand is uint16.
- T3: at N = 16, reduce plus rebuild at most 200 s (247.5 s and 252.9 s retained) and closure at most 720 s (749.1 s and
  757.6 s).
- T4: at N = 12 the gpu closure is at most 53.6 s, the larger retained value.
- T5 (the anomaly of [README-memory.md](README-memory.md)): at N = 12 the gpu run's closure-end RssFile exceeds the cpu
  run's by at least 0.3e9 B, so file-backed library pages carry most of the 0.59e9 B VmHWM excess.

Counts against: a rank change stops the route. A closure at or above 749.1 s at N = 16 refutes the transfer mechanism.
An RssFile difference below 0.3e9 B refutes T5 and leaves the excess anonymous, to be found in the device staging.
