# Closure memory term of engine v18: outcome

Prediction: [PREDICTION-memory.md](PREDICTION-memory.md), committed at b734fca58 before these runs. Engine sha256 prefix
1025da7a86e9686d (head 68dd8cd68), workstation, same commands and lease rule as [README.md](README.md); exit 0 for all
three. Records: `mem-*.json`, progress logs `mem-*.err`, scope peaks in `a5-run-ledger.jsonl`.

| Run | closure VmHWM B | corrected closure term B | ratio | scope peak B | closure s |
| --- | ---: | ---: | ---: | ---: | ---: |
| N = 12, cpu | 792,338,432 | 1,407,155,264 | 0.56 | 1,175,838,720 | 55.3 |
| N = 12, gpu | 1,377,284,096 | 1,512,668,224 | 0.91 | 1,171,742,720 | 53.6 |
| N = 16, gpu | 3,978,362,880 | 5,288,041,024 | 0.75 | 5,229,948,928 | 757.6 |

- M1 held: every rank equals the retained records at both sizes.
- M2 held: each closure VmHWM is below its corrected term.
- M3 failed at N = 12 cpu (0.56), where the corrected term is an upper bound only. At N = 12 gpu (0.91) and N = 16 gpu
  (0.75) M3 stays undetermined: both ratios include the unexplained excess below, and without its 0.59e9 B they fall to
  about 0.52 and 0.64. [PREDICTION-transfer.md](PREDICTION-transfer.md) (T5) tests the excess.

Product-stage VmHWM of the main process: 620,728,320 B (N = 12 cpu), 625,725,440 B (N = 12 gpu) and 5,080,375,296 B
(N = 16), against product terms of 917,632,704 B and 5,373,847,680 B. The N = 16 scope peak (5.23e9 B) sits beside the
product-stage VmHWM, not the closure's, so the old 7.87e9 B closure term overstated the run by 2.6e9 B and the product
stage sets the peak.

Anomaly: at N = 12 the gpu closure VmHWM (1.38e9 B) exceeds the cpu run's by 0.59e9 B and exceeds the gpu run's own
scope peak (1.17e9 B). Hypothesis: VmHWM counts file-backed pages of the CUDA and torch libraries mapped when the device
starts, which the memory cgroup charged elsewhere; the RssAnon and RssFile split of /proc/self/status at the closure
peak decides it.

Timing replicates the first runs: N = 16 closure 757.6 s (749.1 s before), reduce 163.6 s, rref 316.1 s, rebuild
89.3 s, 282.8 GB uploaded.
