# How a cz settles: 151 is withheld by a narrow margin, 109 comes back within 17 dt but not by one law

**Verdicts by the rule fixed before the run: 151 with 138 "tips"; 109 with 118 "uneven".** The [case](../../../docs/evidence/kingston-cz-settling/case.md) asked how long a pulse has to wait behind a cz at 151 until its place no longer matters, and how short a rest brings the gate of 109 back. One job, 528 circuits of 1,024 shots, 24 s charged, sent once on the owner's approval of 2027-01-01T01:57Z. Neither verdict names a time.

- **151:** two of the readings along z lie 0.31 apart, over the bound of 0.25, so the rule reads no curve. One kind of circuit, with both pulses at once behind the cz, decides that, and it came close to withholding 109 as well. The numbers that the case predicted came in all the same.
- **109:** most of what a rest adds is there after 8 to 17 dt, but the six rests fit neither an exponential nor a step: chi squared 30 and 33 against a bound of 26. The curve is not monotone: with 118 in 0 it dips at 70 dt, and that one point carries 11 of the 30. Without that point the chi squared is 15 and the bound holds, so "uneven" hangs on it; the dip is there in each of the four passes.
- **Not foreseen,** and read from the table, since the rule withholds both verdicts at 151: there a rest of 8 dt turns the qubit *back*, by 0.71 and 0.53 rad over seven cz, before longer rests turn it forward.

## What a rest adds

G(R) in rad over seven cz, against seven in a row; errors 0.035; 1 dt is 4 ns.

| Center, neighbor in | 8 dt | 17 | 34 | 70 | 310 |
|---|---:|---:|---:|---:|---:|
| 151-138, 0 | **-0.71** | -0.51 | -0.12 | 0.31 | 0.47 |
| 151-138, 1 | **-0.53** | -0.47 | -0.13 | 0.08 | 0.24 |
| 109-118, 0 | 0.33 | 0.51 | 0.53 | 0.41 | 0.50 |
| 109-118, 1 | 0.16 | 0.27 | 0.21 | 0.22 | 0.16 |
| 53-52, 0 | 0.02 | 0.04 | -0.11 | -0.06 | -0.02 |
| 53-52, 1 | 0.02 | 0.05 | -0.03 | -0.02 | -0.09 |
| 67-66, 0 | 0.11 | 0.04 | -0.06 | 0.01 | 0.04 |
| 67-66, 1 | -0.04 | -0.03 | -0.10 | -0.05 | -0.07 |

The swing back at 151 stands in each of the four passes and both states, between -0.47 and -0.80 rad at 8 dt ([passes.json](../../../docs/evidence/kingston-cz-settling/passes.json)). If the phase that the pulses see were all frequency, the waits would add -0.09 and -0.11 rad at 8 dt: each of six waits adds what each of seven flips shows twice, 6/14 of the change of D. So most of the swing is in the gate that follows a short rest, or in a phase within the first 4 dt that no pulse sees. This job cannot part the two.

Between passes the turns differ by no more than shots make them: chi squared 335 for 336 degrees of freedom over the turns of all four centers, 76 for 84 at 109. So the errors above are not too small for what changes between passes; an error that one circuit keeps through all passes would not show there.

## The phase behind the cz

D(d) in rad, by the start of the first pulse; errors 0.04.

| Center, neighbor in | 0 dt | 2 | 4 | 8 | 16 | 40 | 120 | misfit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 151-138, 0 | -0.13 | -0.28 | -0.33 | -0.37 | -0.37 | -0.23 | -0.03 | 0.08 |
| 151-138, 1 | -0.11 | -0.31 | -0.36 | -0.37 | -0.43 | -0.25 | -0.03 | -0.02 |
| 109-118, 0 | 0.03 | -0.05 | -0.07 | -0.09 | -0.09 | -0.03 | -0.03 | -0.10 |
| 109-118, 1 | 0.18 | 0.03 | 0.02 | 0.03 | 0.04 | 0.09 | 0.05 | -0.03 |

53 and 67 stay under 0.2 rad at every start. Without the check on z the rule would say "front by 4 or 8, settled by 120" at 151. That is exploratory: the check was fixed before the run, and it failed.

**Why it failed.** With 138 in 0, z reads 0.14 with both pulses at once behind the cz and -0.16 with the first pulse 8 dt behind it. No reading passes 0.2 alone. The same circuit with both pulses at once reads 0.15 to 0.20 at the other three centers too, with the neighbor in 0, and under 0.06 with it in 1. That lift decided the check at every center, with the neighbor in 0:

| Center | greatest z (bound 0.2) | spread (bound 0.25) | the same without "both at once" |
|---|---:|---:|---:|
| 151 | 0.163 | **0.306** | 0.163, 0.227 |
| 109 | 0.196 | 0.175 | 0.071, 0.050 |
| 67 | 0.162 | 0.228 | 0.073, 0.139 |
| 53 | 0.146 | 0.117 | 0.063, 0.034 |

So 109 was admitted by 0.004, with an error of 0.02, and 151 would pass without these circuits. The last column was read after the fact; the verdicts stay as the rule gave them. That pattern has no explanation here, and the job cannot tell whether the pulses alone make it: the circuits without cz were not read along z.

## The predictions

| Prediction | Outcome |
|---|---|
| 1. The pair adds 0.32 and 0.29 rad again, within 0.10 (0.65) | in range: 0.32, 0.25 |
| 2. The misfit stays under 0.15 at 151 (0.85) | in range: 0.08, -0.02 |
| 3. D(8) is -0.44 and -0.49 within 0.12, larger than D(0) (0.6) | in range: -0.37 and -0.37, off by 0.07 and 0.12, the second just in range; D(0) is -0.13 and -0.11 |
| 4. and 5. The front and the end at 151 | no curve read, given 0.1 and 0.05 |
| 6. The phase at 109 is flat (0.8) | holds |
| 7. The rest that brings 109 back | no rest named, given 0.08 |
| 53 "flat" and "nothing added" (0.75) | holds; so reads 67, which had no forecast |

Predictions 1 to 3 concern 151, whose verdict is withheld. They support the picture that a pulse reads the phase at its place, and do not settle it.

## What it changes

- **109-118:** a rest of 17 dt, 68 ns, adds as much as one of 310 dt or more, in both states. A time for it needs a law that the job does not give.
- **151-138:** no advice for a compiler. The turn that a rest adds changes its sign between 34 and 70 dt, so one number for "rested" cannot fit all rests there. Where a pulse may stand is not settled, since the curve of the phase is withheld.

**Open.** Why a short rest turns 151 back; whether the swing has more than one turn between 0 and 17 dt, where only 8 was played; whether it sits in the gate or in the first 4 dt; whether it depends on the state of 138, as -0.71 against -0.53 suggests; why z lifts with both pulses at once and the neighbor in 0.

## Checks and limits

- The run was planned and checked on the committed case, 9913a328e, and the check passes on the submitted record. The rule and [passes.py](../../../docs/evidence/kingston-cz-settling/passes.py) recompute their files with `--check`. After the run only the rounding of one table in the file of the rule changed, so that every processor writes the same bytes.
- The planted angle came back within 0.042 rad at all four centers; the share of right readings moved by at most 0.011 between passes; no watched quantity moved by more than 0.18 rad between pairs of passes, against 0.4.
- One job, one calibration, two couplers with an effect. The sums run over seven cz and do not part one from another. Two outside readers recomputed the tables from the counts with code of their own and found no number off by more than 0.01; the [record](../../../docs/archive/reviews/kingston-cz-settling-case/README.md) lists what they changed.
