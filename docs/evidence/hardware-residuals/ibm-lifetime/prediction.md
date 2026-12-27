# Prediction: what carries a repeated 1 on ibm_kingston

Written and committed before any outcome of the records in `inventory.json` is counted for
this statistic. The inventory reads register widths, shot counts, timing and circuits only.

## Records and what they lack

56 jobs outside the twelve state-preparation runs that the exploratory read used. Jobs
before 2026-11-28 had their columns read by the periodogram and burst analyses of
`../ibm/REPORT.md`; no analysis there joins one circuit to the next. Jobs from 2026-11-28
on appear in no analysis of that report; they are the fresh subset.

- One job (2026-10-27T204605, 6 qubits, slot 98 us) holds consecutive-shot lifetimes below
  250 us. Its arms are prep0 and remeasure.
- No record holds the x_history arm (an x after a ground read). The two arms of the
  exploratory read cannot be compared on unread data.
- Every other job has a slot of 0.26 to 32 ms. The information lies between circuits i and
  i+1 of one shot, 31 to 290 us apart under IBM's documented column-wise order.

## Model and estimator

Per qubit, a 1 persists to the next read with probability s exp(-gap / T), with s the
survival of one read and reset and T a lifetime; readout errors are P(1|0) and P(0|1).
The estimator is in the docstring of `analyze.py`: aligned minus shifted covariance,
ratio of sums over every qubit. Class P (driven predecessor) reads
`(1 - e01 - e10) s exp(-gap / T)` for a population that answers the x (level 1). Class G
(ground predecessor) reads the persistence of whatever makes a ground qubit read 1, times
an attenuation at most 1.

Assumptions: column-wise order; the reset of the next circuit acts on every qubit it
reads; one s and one T per pooled fit (qubits differ, so the fit is a summary).

## Synthetic study (`synthetic.json`)

On the real adjacent-pair design with 1 percent ground ones and 1 percent readout error:
(10 percent ground ones in the drift case) planted (s, T) of (0.8, 250 us), (0.8, 95 us) and (0.5, 250 us) return T of 249.7, 95.6
and 249.7 us. The s and T separate through the pairs near 261 us; from the 31 to 33 us
pairs alone the standard error of T is 56 to 204 us. Those long-gap pairs belong to other
jobs and qubits than the short ones, so the separation rests on homogeneity. Planted drift
with no persistence reads zero through the shifted baseline, and 0.032 through the
unshifted estimator in class G.

A chain whose level 1 survives the reset gives a positive excess without the x and a
negative one with it. A chain whose level 1 the reset clears while level 2 survives gives
a positive excess in both. Readout errors alone give zero in both. So the arms would
separate these, and the unread records cannot run that test. The exploratory read saw a
positive excess in x_history; that observation is spent and tests nothing here.

## Predictions

Expected: class G at 31 us is positive (0.1 to 0.7) and exceeds class P, a sign of a
persisting population that the reset and x do not treat as level 1.

| Hypothesis | Prediction | Rejected when |
| --- | --- | --- |
| Level-1 excitation surviving an imperfect reset | P at 31 us positive; G <= P on matched qubits and runs; fitted T within 0.6 to 1.4 of the median calibration T1; per-qubit P slope rises with T1 | the 95 percent interval of G - P lies above 0, or P is consistent with 0 |
| Leakage to level 2, level 1 removed by the reset | G at 31 us above P on matched qubits and runs | the interval of G - P lies at or below 0 |
| Readout errors alone (white), readout excitation leaving no state | G and P are 0 | the interval of G at 31 us lies above 0 with the controls passing |
| Drift slower than 2 ms | the shifted estimator reads 0 | as above |

Intervals are the estimate plus or minus 1.96 jackknife standard errors.

## Controls, each able to fail

- Order: the same-PUB consecutive-shot excess (kind S, gap of one slot, at least 1 ms)
  stays below a quarter of G at 31 us, and the last-PUB to first-PUB pairs (kind W) agree
  with their class within 3 standard errors. A failure makes the verdict "not identifiable".
- Common mode: the predecessor of another qubit (kind X) stays below a quarter of its class.
- Shuffle: successor shots in SHA-256 order (kind H) read 0 within 3 standard errors.
- Planted parameters and planted drift: the synthetic study above.
