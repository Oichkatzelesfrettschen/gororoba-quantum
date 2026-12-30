# How the turn of qubit 151 grows with the number of cz: open by the rule

**Verdict by the rule fixed before the run: open.** The [case](../2026-12-30T014527.335868Z/CASE.md) asked whether the larger turn of the
first cz with qubit 138 returns after a rest. With 138 in 0 a rest of 70 dt gives 0.56 ± 0.14 of the way back and one of 310 dt 0.89 ± 0.21. With 138 in 1 the
rule gives no share, since a full return would add only 0.22 rad and the rule asks for 0.3. The case states that limit. One job, 138 circuits of
4,096 shots, 22 s charged, sent on the owner's approval of 2026-12-30.

**What the job shows beyond the rule: at two of the three couplers that can be read, a cz in an unbroken row turns the qubit by another angle than a cz
with a rest behind it.** This was read after the verdict, by [rested.py](../../../docs/evidence/kingston-cz-growth/rested.py), and needs a run of its own to stand.

| Coupler, neighbor in | 7 cz in a row | a rest of 70 dt behind each adds | a rest of 310 dt behind each adds | one wait of 310 dt behind the last adds |
|---|---:|---:|---:|---:|
| 151-138, 0 | 0.95 | **0.37** ± 0.02 | **0.58** ± 0.03 | 0.08 ± 0.02 |
| 151-138, 1 | 0.82 | **0.14** ± 0.02 | **0.29** ± 0.03 | 0.03 ± 0.02 |
| 109-118, 0 | -0.30 | **0.35** ± 0.03 | **0.39** ± 0.03 | -0.04 ± 0.03 |
| 109-118, 1 | -0.14 | **0.22** ± 0.03 | **0.23** ± 0.03 | -0.01 ± 0.03 |
| 53-52, 0 | -0.14 | -0.04 ± 0.03 | -0.03 ± 0.03 | 0.02 ± 0.03 |
| 53-52, 1 | -0.14 | 0.00 ± 0.03 | -0.05 ± 0.03 | 0.03 ± 0.03 |

Turns in rad, less the turn at rest; the errors are those of the shots. At 109-118 a rest of 70 dt, 0.28 us, takes the negative turn of the row away: +0.05 and
+0.08 rad, ± 0.03, are left after seven gates. Seven first gates would give -0.12 ± 0.15 with either state of 118, so rested gates read like first ones there. The rule calls that row "equal", by a chi squared of 59.8 against a bound of 60, and so never looked at its rests.

## The turn of 151 by the number of cz

| cz in a row | 1 | 2 | 3 | 4 | 5 | 7 | 10 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 138 in 0 | 0.23 | 0.49 | 0.67 | 0.76 | 0.87 | 0.95 | 1.07 | 1.24 |
| 138 in 1 | 0.15 | 0.40 | 0.52 | 0.62 | 0.69 | 0.82 | 0.95 | 1.22 |

- **The first gate does not stand out.** The second adds 0.26 and 0.25 rad, as much as the first within 2.6 errors. The turn of a gate falls from the
  third on and ends at 0.03 to 0.05.
- **One effect that recovers at one rate does not fit.** The best such law misses the row and the rests by a chi squared of 64 and 30 for 6 degrees of
  freedom. A scatter of 1.5 times that of the shots would leave 13 for 138 in 1, which is no clear miss. The row alone passes the bound of the rule.
- **An effect of the preparing pulse or the reset that fades within 2170 dt does not make it.** A wait of that length before the first of seven cz changes the turn by at most 0.05 rad.
- **After one gate the qubit stands still**, within 0.054 rad at all five waits up to 8.7 us. z drifts from -0.01 to 0.08 over 16 cz with 138 in 0, more than the
  stored T1 explains, and stays under the 0.15 of the prediction.
- **138 has unequal angles too, the other way:** with 151 in 1 it has turned by 0.01 rad after 4 cz and by 0.44 after 16. With three points that is a lead.

## What may cause it

- **Overlap of gates that follow at once.** If the tail of a gate's pulse reaches into the next gate, a rest that outlasts the tail gives the angle of a gate that stands
  alone. That fits 109-118, where 70 dt do most of it. At 151-138 more is needed: 310 dt add more than 70 dt do.
- **A coupler that must recover.** With 310 dt behind each gate, seven gates turn 151 by 1.53 and 1.11 rad, where seven first gates would give 1.60 and 1.04, each ± 0.15. It stays possible, but not with one rate: the second gate would have to turn less than the first, and it turns more by 0.03 ± 0.04 and 0.10 ± 0.04.
- **Waits that turn the qubit themselves.** A steady shift during the waits is out: 310 dt would add 4.4 times what 70 dt add, and they add 1.6 and 2.0 times
  as much, at 109-118 1.1 times. A shift that fades within about 100 dt and needs several gates before it stays possible at 151-138 with 138 in 0, where one wait behind
  seven cz adds 0.08 rad, 3.7 errors. At 109-118 such a wait adds nothing.
- An exchange with a mode of the coupler or a defect is not excluded.

**Next check.** An X pulse in the middle of each wait takes off any phase that the wait itself adds and leaves that of the gates; two cz with a barrier alone and with
16, 70 and 310 dt between them read the overlap. That is about 28 circuits for both couplers at once, and needs a case and an approval of its own.
*Corrected the same day:* one pulse in each wait turns the sign of every second gate and takes off the gates too, and does not balance a shift that fades. The
[next case](../2026-12-30T213302.027496Z/CASE.md) puts a pulse and its inverse at the two ends of each wait instead.

## Two jobs, five hours apart

Turn by 16 cz less that at rest, in rad, ± 0.02 to 0.03 each; read after the verdict. The earlier report gives turns with the turn at rest in them (1.14 where this table has 1.19).

| Coupler, neighbor in | [2026-12-29](../2026-12-29T205902.175833Z/RESULT.md) | 2026-12-30 |
|---|---:|---:|
| 151-138, 0 and 1 | 1.27, 1.19 | 1.24, 1.22 |
| 151-150, 0 | -0.31 | -0.49 |
| 151-152, 0 | 0.34 | 0.36 |
| **53-52, 0 and 1** | **1.36, 1.37** | **-0.48, -0.44** |
| 53-39, 0 | -0.32 | -0.42 |
| 53-54, 0 | -0.16 | -0.26 |
| 109-118, 0 and 1 | -0.69, -0.28 | -0.75, -0.32 |
| 109-108, 0 | -0.17 | -0.20 |
| 109-110, 0 | 0.09 | 0.06 |

**The phase of 53-52 changes its sign**, from +0.09 to -0.03 rad a gate. The others move by at most 0.1 rad over 16 gates, but for 151-150 at 0.17. The
unequal angles at 151-138 are there in both jobs.

**The published calibration does not show it.** The calibration of the second job is stamped 2026-12-29T18:14:02-08:00, less than four minutes before it was sent. But none of its 352
entries of a cz and none of its 156 of an sx differs from the first; only readout values do. Whether pulses were tuned without a new entry, or the coupler drifted, cannot be told. The case took the new
stamp for a new calibration of the gates, which these records do not support.

## The predictions

| Prediction | Outcome |
|---|---|
| 1. recovers, or equal, at even odds | neither: the phase is there with unequal angles, and "recovers" is not reached |
| 2. no turn over 0.1 rad in any wait, z within 0.15 | holds at 151 |
| 3. 53 with 52 equal, at 0.05 to 0.12 rad | **fails**: "open", at -0.03 rad in the mean of 16; one turn fits with 52 in 0 and misses narrowly with 52 in 1 |
| 4. the ZZ part from 138 and from 151 within 0.01 rad a gate | holds: 0.0046 and 0.0053 |
| 5. planted angle within 0.05 rad at 151 | holds: 0.010 |
| 6. 67 with 66 equal, between -0.06 and 0.02 rad | not read: void |

**67 with 66 is void**: 66 keeps its 1 in 0.54 to 0.55 of the shots over 9.2 us, where its stored T1 of 75 us gives 0.88. With 66 in 0 the
star can be read, against the rule: T(16) - 4 T(4) is -0.48 ± 0.08 rad at 67, so its gates do not turn by one angle about z; one tilted rotation, repeated, does fit. With 66 in 1 it is 0.01 ± 0.08. Beside gates of the other neighbors 151 turns
the same within 0.03 rad; 53 turns by 0.17 and 0.11 more after 16.

## The two conditions

- The machine played all 138 circuits at the planned length plus one number, 2245 dt, and all 80 arms of the centers and their target neighbors with the planned waits
  ([played.py](../../../docs/evidence/kingston-cz-growth/played.py)).
- "open" rests on no single arm. Seven rests of 310 dt span 2,310 dt, where 2.7 kHz between two circuits give 0.15 rad. Three separate long waits agree on the
  offset of 151 within 0.3 kHz with 138 in 0 and 1.2 kHz with 138 in 1.

## What it changes

Nothing in a circuit yet. An rz of one size cannot take the phase of 151-138 off, because the turn of a gate lies anywhere from 0.03 to 0.26 rad and depends on what
stands before and behind it. At two couplers of this job, gates in an unbroken row did not give the phase of a cz that stands apart, as it does in many kernel circuits.

## Limits

One job. The effect of the rests, the comparison of the two jobs and the law were read after the verdicts, over four couplers. The cz of 151 last 20 dt and the others 17, and the
schedule lets all rows end together. So the other three centers start 3 dt later for each gate than 151, and in rows their gates overlap with those of 151 in part. Seven gates with and without rests share
that shift, so it does not make the effect of the rests. The rule's bound of 0.3 rad was too coarse
for 138 in 1, and its order of verdicts hid the rests of 109-118.

An outside reader recomputed the numbers from the counts and corrected the first text ([record](../../../docs/archive/reviews/kingston-cz-growth-case/README.md)).
`"$PYTHON" scripts/kernel_cz_growth_rule.py RUN --check RUN/cz_growth.json`, `rested.py --check` and `played.py --check` recompute the readings.
