# The first gates at 151 and 138 turn more, and a rest brings that back

**Verdict by the rule fixed before the run: open.** The [case](../2026-12-30T014527.335868Z/CASE.md) asked whether the larger turn of the
first cz returns after a rest. With qubit 138 in 0 it does: 0.56 of the way after 70 dt and 0.89 after 310 dt. With 138 in 1 the
rule gives no share, since a full return would add only 0.22 rad and the rule asks for 0.3. The case states that limit. One job, 138 circuits of
4,096 shots, 22 s charged, sent on the owner's approval of 2026-12-30.

**In radians the rest acts in both states** (read after the verdict, [rested.py](../../../docs/evidence/kingston-cz-growth/rested.py)). A wait of 310 dt behind each of seven cz adds 0.58 ± 0.03 rad with 138
in 0 and 0.29 ± 0.03 with 138 in 1. The seven gates then turn 151 by 1.53 and 1.11 rad, where seven first gates would give 1.60 and 1.04, each ± 0.17.

## The turn by the number of cz

Turn of 151 in rad, less the turn at rest, ± 0.025:

| cz in a row | 1 | 2 | 3 | 4 | 5 | 7 | 10 | 16 | 7, rest 70 | 7, rest 310 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 138 in 0 | 0.23 | 0.49 | 0.67 | 0.76 | 0.87 | 0.95 | 1.07 | 1.24 | 1.32 | 1.53 |
| 138 in 1 | 0.15 | 0.40 | 0.52 | 0.62 | 0.69 | 0.82 | 0.95 | 1.22 | 0.96 | 1.11 |

- **The first gate is not special.** The second adds 0.26 and 0.25 rad, as much as the first or more. The turn of a gate falls from the
  third on and ends at 0.03 to 0.05.
- **One effect that dies away at one rate does not fit row and rests together.** The best such law misses the ten turns by a chi squared of 52 and 26 for 6
  degrees of freedom. The row alone stays under the bound of 30 that the rule sets (13 and 16 for 5), though not by a good fit.
- **Neither the preparing nor the reading pulse makes it.** A wait before the first of seven cz changes the turn by at most 0.05 rad, one behind the last by 0.08 ± 0.03 and
  0.03 ± 0.03.
- **After one gate the qubit stands still**, within 0.05 rad at all five waits up to 8.7 us. z stays within 0.09 at every count.

## What the rest does not settle

A coupler that recovers explains the rests. So may waits that turn the qubit by themselves once gates have come before. If each of the seven waits added
what one wait adds behind seven gates, that would be 0.57 and 0.22 rad, each ± 0.25, which is the whole effect. What one wait adds behind a single gate is too
little with 138 in 0 (2.8 errors) and enough with 138 in 1. A wait behind two, three and four cz, read more often, would separate the two.

## Two calibrations

Turn by 16 cz, less that at rest, in rad, ± 0.025 each. The machine was calibrated between the two jobs.

| Coupler, neighbor in | [2026-12-29](../2026-12-29T205902.175833Z/RESULT.md) | 2026-12-30 |
|---|---:|---:|
| 151-138, 0 | 1.27 | 1.24 |
| 151-138, 1 | 1.14 | 1.22 |
| 151-150, 0 | -0.32 | -0.49 |
| 151-152, 0 | 0.33 | 0.36 |
| **53-52, 0** | **1.49** | **-0.48** |
| **53-52, 1** | **1.53** | **-0.44** |
| 53-39, 0 | -0.19 | -0.42 |
| 53-54, 0 | -0.02 | -0.26 |
| 109-118, 0 | -0.72 | -0.75 |
| 109-118, 1 | -0.36 | -0.32 |
| 109-108, 0 | -0.20 | -0.20 |
| 109-110, 0 | 0.06 | 0.06 |

**A calibration can reverse the phase of one coupler and leave others as they were.** 53-52 goes from +0.09 to -0.03 rad a gate, and all three couplers of 53 move the
same way. The three of 109 stay within 0.04 rad after 16 gates, and so does the uneven growth at 151-138. A correction needs a
reading after each calibration, and the uneven growth is not an accident of one.

## The predictions

| Prediction | Outcome |
|---|---|
| 1. recovers, or equal at even odds | the phase is there and is not equal; "recovers" is not reached |
| 2. no turn over 0.1 rad in any wait, z within 0.15 | holds at 151 |
| 3. 53 with 52 equal, at 0.05 to 0.12 rad | **fails**: "open", at -0.03 rad in the mean of 16 |
| 4. the ZZ part from 138 and from 151 within 0.01 rad a gate | holds: 0.0046 and 0.0053 |
| 5. planted angle within 0.05 rad at 151 | holds: 0.010 |
| 6. 67 with 66 equal, between -0.06 and 0.02 rad | not read: void |

109 with 118 reads "equal", at -0.047 and -0.024 rad a gate. **67 with 66 is void**, since 66 keeps its 1 in 0.55 of the shots over 9.2 us. Its
published T1 of 75 us would keep 0.88. Beside gates of the other neighbors 151 turns the same within 0.03 rad.

## The two conditions

- The machine played all 138 circuits at the planned length plus one number, 2245 dt, and all 72 arms of the four centers with the planned waits
  ([played.py](../../../docs/evidence/kingston-cz-growth/played.py)).
- "open" rests on no single arm. The rest of 310 dt seven times over spans 2,310 dt, where 2.7 kHz between two circuits give 0.15 rad; the return with 138 in 0 is four times that, with
  138 in 1 twice. The rest of 70 dt spans 630 dt and adds 0.37 and 0.14 rad.

## What it changes

Nothing in a circuit yet. An rz of one size cannot take this phase off, because the size depends on the gates and rests before: 0.03 to 0.26 rad.
Where a kernel circuit leaves long rests between the cz of 151 and 138, the size of a first gate is the better guess, 0.23 or 0.15 rad.

## Limits

One coupler of four shows it. Errors are those of the shots. The statements in rad and the law were made after the verdict. The rule's threshold of 0.3 rad was too coarse for
the state with 138 in 1, and earlier shots gave no reading of T(1) to set it by. Which device mechanism does this stays open.

`"$PYTHON" scripts/kernel_cz_growth_rule.py RUN --check RUN/cz_growth.json`, and `rested.py --check` and `played.py --check` recompute the readings.
