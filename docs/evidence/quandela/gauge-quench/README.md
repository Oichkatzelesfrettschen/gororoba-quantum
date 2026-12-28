# Two Belenos jobs on a five-mode gauge ring, 2026-12-14

Two `qpu:belenos` jobs of one photon read a small Z2 gauge model encoded in five modes. The owner approved each before its send (`approval` in `submission.json`). They stood outside every repository until 2026-12-23. [`scripts/belenos_gauge_quench.py`](../../../../scripts/belenos_gauge_quench.py) recomputes
[`result.json`](result.json) from the retained counts.

| Job | Run | Settings of 2,000 samples | Seconds | Submitted (UTC) |
|---|---|---:|---:|---|
| ba8ccf19 | [gauge_quench job-00](../../../../results/quandela/runs/2026-12-14T030917Z-qpu_belenos-gauge_quench-job-00) | 17 | 109 | 2026-12-14T03:09:17 |
| 55b52321 | [gauge_direct job-01](../../../../results/quandela/runs/2026-12-14T031935Z-qpu_belenos-gauge_direct-job-01) | 21 | 139 | 2026-12-14T03:19:35 |

## Encoding

The antiperiodic four-link ring has twelve allowed states, which reduce to five equal-amplitude classes of sizes 1, 4, 2, 4 and 1 on modes 16 to 20. One photon enters mode 20. Each setting is one five-mode unitary: it prepares the ground state without
pinning, applies exp(-i t (K + E - W)) and rotates into the eigenbasis of the operator it reads. A sample scores the eigenvalue of its mode when it holds one click there and 0 otherwise, over all recorded samples. One-photon settings show
classical wave interference; the jobs are an encoded simulation and measure no gauge field.

## Rules, as written

[`rules.txt`](rules.txt) holds both notes in full, copied from the prediction files of the two source directories.

- First job, note stamped 03:09:56 on the host clock, 39 s after the provider's submission time and before the collection at 03:13:26: "Each route needs >=80% of all recorded samples exactly one photon in the intended port. [...] Loop mean(t=1) minus mean(t=0)
  needs >=0.30. A failed control withdraws any dynamics interpretation. [...] One job cannot measure run-to-run reproducibility." The clocks do not prove that the note preceded the send, so the reading counts as exploratory.
- Second job, note stamped 03:17:57, before the submission at 03:19:35, though no commit or receipt shows that order, so this reading counts as exploratory too: "Predict the direct H expectation is constant at -2.386538 and equals axial+2 area-loop, at t=0,1, in both port orders. Reject optical consistency if either pooled drift exceeds 0.15 in magnitude or
  the pooled discrepancy at either time exceeds 0.15. [...] Require 80% correct on each of five routes. [...] Hold mechanism inference without source-20 cone qualification."

## Readings

- **Routing.** All five routes of each job deliver at least 96.7 % and 97.0 % correct events. On 2026-12-14, sixteen days after the jobs of 2026-11-28 in which input 20 lost its routing, the chip routed from input 20 on these circuits.
- **First job.** The loop rises by 0.5855 (counting error 0.022) against 0.6111 predicted; both limits hold. The energy summed from three settings should stay at -2.3865. It reads -2.1446 at t = 0 and -1.7417 at t = 1, a drift of 0.403 with a counting error of 0.064.
- **Second job.** The rule, met by an ideal device, rejects optical consistency. Pooled over two port orders, the direct energy drifts by 0.089 (0.025) and the sum by 0.196 (0.047), and they differ by 0.104 at t = 0 and 0.211 at t = 1, against limits of 0.15. Between the two port orders the direct energy differs by up to 0.27 and the sum by up to 0.45.

What follows: a value read from one optical network does not carry over to another at the level of 0.1 to 0.45 hopping units, so the drift of the first job is no sign that energy is not conserved. Eleven of the twelve energies lie above the ideal, the direction in which an event
outside the five modes, or with two clicks, moves a negative mean, since it scores 0. Those events do not account for the whole drift: 0.296 remains when only single clicks inside the block count (stated in the original report and not recomputed here). A photon lost without a click
leaves no sample at all, because the jobs ask for one detected photon, so a loss that depends on the mode can also contribute and is not measured here. Which optical error sets the difference is open.
