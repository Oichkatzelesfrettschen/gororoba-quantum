# Predictions for the read-gap case and the carryover screens

Written and committed before `scripts/q147_read_gap_power.py` and `scripts/msq_screen_null.py`
computed any power. The planted values come from retained records and are planning inputs, not
evidence: the qubits below were selected on the records that forecast them.

## Model

Part W (two reads in one circuit, a delay tau between them). With c = 1 - e01 - e10, population p
before the first read and m = e10 + c p, the measured difference is
`D_w(tau) = P(m2=1 | m1=1) - P(m2=1 | m1=0) = c [c p (1-p) / (m (1-m))] s exp(-tau / T)`,
where s is the survival of one read and e10, e01 are P(1|0) and P(0|1). An x between the reads
changes the sign for level 1 and leaves level 2 or a readout fault unchanged.

Part B (one circuit per job, consecutive shots, gap g set by the repetition delay). The slope
`D_b(g) = cov(x_j, x_j+1) / (m (1-m))`, baseline taken at shot offsets of at least 2 ms, carries the
same factors: excited fraction, baseline, both readout errors and `s exp(-g / T)`.

## Decision rules and thresholds

- Errors are delete-one jackknife standard errors over 32 contiguous shot blocks.
- Presence: D / se > 3.
- Sign, Part B at g = 32 us on the x_history arm and Part W at tau = 0 on the x arm: D / se < -3 reads
  "level 1 carries"; D / se > 3 reads "a carrier the x does not move"; otherwise undecided.
- Lifetime: weighted least squares of D = A exp(-t / T) over the four times of the arm without the x,
  formed on the rate k = 1/T as k +- 1.96 se and inverted, so a k interval that reaches 0 has no upper
  end on T. "T1 scale" when the T interval overlaps [0.6, 1.4] T1 and is not wider than T1;
  "shorter than T1" when its upper end is below 0.6 T1; "no decay on the T1 scale" when its lower end
  is above 1.4 T1; otherwise unresolved. A qubit whose presence test fails at the shortest time gets
  no sign or lifetime verdict.

## Predicted power (probability of the correct verdict)

| Cell | Planted | Prediction |
| --- | --- | --- |
| W, q147, level 1, T = T1 = 350 us, D_w(0) = 0.77, m = 0.069 | sign and "T1 scale" | at least 0.99 each |
| W, q147, T = 175 us | "shorter than T1" | at least 0.9 |
| W, q147, T = 2 us (ring-down) | "shorter than T1" | at least 0.99 |
| W, q147, flat in tau | "no decay on the T1 scale" | at least 0.9 |
| B, q58, D_b(32) = 0.69, m = 0.075, T = T1 = 250 us | presence, sign, "T1 scale" | 1.0, 1.0, at least 0.9 |
| B, q58, half that slope | the same | 1.0, 1.0, at least 0.7 |
| B, q62, D_b(32) = 0.54, m = 0.017 | presence | at least 0.99 |
| B, q147, D_b(32) = 0.055, m = 0.024 | presence | 0.5 to 0.9 |
| B, q147, D_b(32) = 0.008, m = 0.024 | presence | below 0.15 |

Falsifier of the plan: a predicted bound that the simulation misses is reported as missed, and the
thresholds above stay.

## Carryover screens of the measurement-sequence successor

Reader screen: a qubit passes when `A (|D| + z se) < 0.0047`, z the one-sided normal quantile at
0.05 / 32, A the departure shift per unit excitation (1.59 median, 2.31 largest of the retained run).
Persistence screen: a qubit passes when the one-sided 95 percent Clopper-Pearson upper bound of the
persistence, at level 0.05 / 32, lies below 0.1.

- Null: at D = 0.0047 / A and at persistence 0.1, the Clopper-Pearson 95 percent upper bound of the
  pass rate lies below 0.01 for both screens.
- Power: a healthy qubit (D = 0.0006, persistence 0.022) passes the persistence screen in at least
  0.99 of replicates; it passes the reader screen at A = 1.59 in 0.4 to 0.7 of replicates with 12
  readers and at least 0.8 with 24, at 5600 shots; at A = 2.31 with 24 readers in under 0.6.

## Revision of 2026-12-27 (UTC): the Part W sign rule

The rule above for Part W is defective and is replaced; its text stays as the record. An x between the reads also
flips the ground majority, so `P(m2=1 | m1=0)` rises to about 1 - e01 and `D` of arm F is negative whether or not the
x moves the carrier. The first power record planted the baseline 0.047 in that arm and so repeated the error; its
Part W sign column is withdrawn. Part B keeps its rule, since a reset and the repetition delay sit between the x and
the next read.

Revised rule, on the first-read-1 class alone, with `F1 = P(m2=1 | m1=1)` in arm F and `N1` the same in arm N at
tau = 0: a sign verdict needs `(N1 - 0.5) / se > 3`, since a class that is mostly misread ground reads 1 after the x
under either hypothesis. Then `(F1 - 0.5) / se < -3` reads "level 1 carries", above +3 "a carrier the x does not
move", otherwise undecided.

Predicted power, q147 planted with N1 = 0.817 and 16384 shots, for a fresh seed: sign at least 0.99 for level 1
(F1 near 0.18) and for each x-immune cell (F1 near 0.99). The lifetime predictions stand.

## Revision of 2026-12-27 (UTC): a 4 us time in Part W

Written and committed before the script computes any power on these times, and before any data: no job, dry run or
quota read has been made. The earlier text stays as the record.

Times. Arm N takes tau = 0, 4, 32, 128 and 384 us. Arm F waits 4 us between the first read and the x, so arm N at
4 us is its control. Part B keeps its four gaps.

Reason. With 0, 32, 128, 384 us a planted 2 us ring-down, the main rival of a level-1 carrier in Part W, has decayed
by the second time and its lifetime reads unresolved. Photons left in the readout resonator also shift the qubit
frequency, so an x that follows the read at once can fail and read as a carrier the x does not move. The published
linewidths, none for Heron r2, put the photon life under 0.1 us (inference,
`docs/notes/ibm_quantum/heron-r2-readout-resonator.md`), so 4 us is long against it and short against T1 = 350 us.

Sign rule. `N1` and `F1` are taken with arm N at tau = 4 us and arm F with its 4 us delay; the thresholds stay.
A class that reads near ground at 4 us is not admitted, so a 2 us ring-down (`N1` near 0.15) gets no sign verdict,
and no verdict is its correct outcome. Part B's x follows the read with no delay: a positive `x_history` sign there
rejects level 1 only when arm F on the same qubit reads the same.

Predicted power (probability of the correct outcome), 400 replicates, a fresh seed (value 503 of the same draw):

| W cell, q147 | Presence | Sign | Lifetime verdict |
| --- | --- | --- | --- |
| level 1, T = 350 us | at least 0.99 | "level 1 carries", at least 0.99 | "T1 scale", at least 0.99 |
| T = 175 us, x-immune | at least 0.99 | "x does not move", at least 0.99 | "shorter than T1", at least 0.99 |
| T = 2 us, x-immune | at least 0.99 | no verdict, at least 0.99 | "shorter than T1", at least 0.99 |
| flat, x-immune | at least 0.99 | "x does not move", at least 0.99 | "no decay", at least 0.99 |

The Part B cells keep the predictions of the first table.
