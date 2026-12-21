# GPU closure products in engine v18

Prediction: [PREDICTION.md](PREDICTION.md), committed at 6dab13da0 before any timed run. Runs 2026-12-21 on the compute
workstation (RTX 4090 Laptop GPU, GPU venv of the prediction), engine sha256 prefix 92a67a8695e49247
(fiber_rank_v18.py at 6dab13da0; later commits change its bytes), each under
`a5-run --lease workstation` on an idle GPU; exit 0 for all four. `tests.txt` holds the device suite (30 passed),
the `.json` files the records, the `.err` files the progress logs and `a5-run-ledger.jsonl` the scope peaks.

| Run | closure s | reduce s | rref s | rebuild s | other s | total s | upload GB | peak (a5-run) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N = 12, cpu (control) | 54.9 | 16.6 | 17.7 | 4.3 | 16.3 | 145.9 | 0 | 1.10 GiB |
| N = 12, gpu | 53.3 | 13.7 | 17.6 | 3.5 | 18.5 | 146.6 | 10.7 | 1.09 GiB |
| N = 16, v17 (reference) | 1,944.1 | 1,148.9 | 332.4 | 242.3 | 220.5 | 3,065.4 | 0 | 4.91 GiB |
| N = 16, gpu | 749.1 | 161.9 | 313.2 | 85.6 | 188.4 | 1,794.0 | 282.8 | 4.89 GiB |

"other" is the closure time outside the three stages. Upload is `reduce_upload_bytes` (int32 operands sent to the
device).

- P1 held. Every rank equals the retained records: r_12 = 1,644 with rank_W 2772/2729/2757/2757 and r_N
  425/415/402/402; r_16 = 4116 with rank_W 15364/15264/15315/15315 and r_N 1017/1005/1047/1047, in 4 rounds and
  379 batches with 76,764 residual rows, as v17.
- P2 failed on its bound and held on its order: the gpu closure (53.3 s) is below the control (54.9 s) and above 45 s.
  At N = 12 the products are a 21-second share of the closure, so the device can remove little.
- P3 failed: 749.1 s against the predicted 700 s, 2.60 times faster than v17's 1,944.1 s. Reduce fell 7.1 times
  (1,148.9 s to 161.9 s) and rebuild 2.8 times; the prediction assumed about 150 s for the two together, and they took
  247.5 s.
- P4 held: 4.89 GiB peak against 8 GiB.

Mechanism of the shortfall (hypothesis): the two device stages moved 282.8 GB to the device, 1.1 GB/s over their
247.5 s, because every batch uploads the whole basis panel set as int32 converted from uint16 on the host. Resident device panels
would remove most of that traffic; a profile of one N = 16 batch that separates conversion, transfer and product time
decides it. The residual echelon (313.2 s, host) is now the largest closure stage.

Scope: one prime, one case per size, one run each. The N = 16 reference is v17's record on the same host in another
venv, so its ratio mixes the engine change with the venv; the ranks are host-independent. The host-only stages bound
the venv's share: singular 433.3 s against 462.9 s, products 603.3 s against 623.3 s and residual RREF 313.2 s against
332.4 s, within 7 % of v17.
