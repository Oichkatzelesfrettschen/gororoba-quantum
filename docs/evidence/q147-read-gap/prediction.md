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
