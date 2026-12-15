# Kingston selector pulse history at matched duration

One default IBM Open Plan job tests whether two X gates increase the
absolute error probability on selector 58 relative to a matched idle,
and whether idle increases it relative to immediate preparation.
The device supplies actual concurrent drive, reset history and scheduling
that Aer cannot measure. A simulation tests the compiled ideal and screens
assignment health. A negative simultaneous interval contradicts the
corresponding increase. An interval containing zero leaves direction open.

## Exposure and stopping rule

The dry record binds 288 static circuits × 16,384 shots = 4,718,592 shots.
Use one pinned replica, initialization on, classified readout, 20 µs
repetition delay and suppression off. At 4 ns per tick, two seconds plus
all shot delays and compiled duration bounds gives 107.560146 seconds.
The preceding job costs 68 seconds against 48.813 modeled. Applying
that ratio gives about 150 seconds. Budget 150 expected, 190 capped
and 30 reserved from 259 remaining at planning. Use one guarded attempt
after approval and merge. Stop on any failed check or uncertain send.
Retain every receipt and raw response. A missing receipt triggers
reconciliation by recovery tags.

## Assignment and controls

Target bits map to 51, 50, 58, 52. Joint circuits add the same prepared
word on 65, 64, 77, 66. Only 58 receives the intervention. A common
barrier starts preparation after baseline, a 16-tick delay, or two
8-tick X gates separated by a barrier. Each X lasts 32 ns. The compiled
critical path must increase by exactly 16 ticks for both interventions.
These synchronized preparations differ from the earlier selector-only
barrier design. Historical effects guide sizing only.

ANU draw draw-2026-12-14T231942Z.json supplies indices 0 and 1 for
compilation and simulation. Starting at index 2, the first 32 uint16
values below 65532 select the six lexicographic permutations of
(base, idle, xx) modulo six. Each word from 0 through 15 receives one
target and one joint triplet. The first 96 positions precede twelve
cycles of four joint computational phase cells. Reverse the whole half
for the remaining 144 positions. Each matched pair of copies has
zero-based position sum 287. A linear list trend cancels exactly.

## Statistical decisions

For each view (target, joint low, joint high comparator), count selector
bit flips including double errors per word and copy. Divide the sum by
524288 for each rate. Divide the difference of the selector-zero and
selector-one counts by 262144 for signed asymmetry. Estimate XX minus
idle, idle minus baseline and XX minus baseline for both coordinates.
The first two contrasts sum to the third. Equal increases in both
conditional errors leave asymmetry unchanged.

The primary randomization family contains the first two rate contrasts
for each target context. Condition on the third arm's slot per word.
Sum both copy differences before enumerating all 65536 sign assignments
across words. Count absolute totals at least as extreme as observed.
Reject the sharp pairwise null at 80 times the extreme count at most
65536 (four tests at 0.0125 each). This requires independent uniform
assignment, assignment-blind slot execution and absence of interference
between slots. Mirrored copies share one draw. Comparator tests and
total changes serve as diagnostics. A common timing window leaves
chronological drift unresolved. Report every window and whether windows
are disjoint in submitted order. Even disjoint windows leave nonlinear
time drift possible. Keep randomization conclusions conditional.

Separately estimate D(−i) and D(+i) as factor +1 minus factor −1
on the target score (Walsh mask 5 + Walsh mask 9)/2 and report
D(−i) minus D(+i). Each phase cell has 393216 shots. Positive signs
for D(−i) and the interaction test persistence. These are computational
readout contrasts. They do not measure rotated coherence.

A separate simultaneous interval family covers 18 selector contrasts
and three phase contrasts. For independent shots across distinct
circuits and within each circuit, signed scores in [−1,1] give radius
sqrt(14 times squared weight norm divided by shots), rounded outward
in counts. The union bound is 42 exp(−7) below 0.05. Shared wires and
contrasts require no independence for that union. Serial dependence
can invalidate shot bounds. Report lag-one counts and both copy shifts.
Keep the two families separate.

| Quantity | Squared norm | Shots per mean | Radius in counts | Sufficient count shift for 90% directional power |
|---|---:|---:|---:|---:|
| Rate | 1/64 | 16384 | 1916 | 3062 |
| Asymmetry | 1/16 | 16384 | 1916 | 3062 |
| Each D | 2 | 393216 | 3319 | 5303 |
| Interaction | 4 | 393216 | 4693 | 7499 |

Add the one-sided radius with exponent 2.5 and one count for strict
separation. This bounds each interval's directional power individually,
conditional on healthy stable sampling. The permutation test has a
different power curve. At the earlier point estimates, rescaling gives
3494 and 4914 total extra errors, 5400 for D(−i) and 7584 for interaction.
Splitting the total between pulses and duration can leave both unresolved.

## Custody and interpretation

Run scripts/gram_echo_check.py with the case path and --plan before
approval and with --report RUN after collection. Reject mismatched
programs, receipt, calibration changes within or between circuits,
missing timing, register or histogram discrepancies. Void inference
if any prepared bit succeeds below 0.75 or any assignment contrast
falls below 0.8 in any copy, view or arm. Preserve void acquisitions.
A positive matched contrast implicates the drive sequence under the
assignment assumptions. It includes state excursions during the pulses.
An idle contrast includes scheduling. Neither uniquely identifies a
microscopic mechanism.

The count identities and curvature counterexample live in gororoba-math
at lean/GororobaMath/KernelMap/SelectorEcho.lean, commit
2b7f12e30022c5c01a3a216492bd9f2e7f66b625, SHA256
54ea0df8263ff91bbd90f5f997c5a37a925c0c1d91cc50a14817d6050b63c898.

## Approval

The owner approves one attempt at 5d52809bf.

> approved if kingston is back up
