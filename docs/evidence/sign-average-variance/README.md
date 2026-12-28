# What a sign average keeps, and what its spread holds, in four programs

Four programs of this repository average over signs or over realizations: Pauli frames on IBM Heron, compiled meshes
on Belenos, sign vectors on the operators of the 32-dimensional Cayley-Dickson algebra A_5, and sign flips of time
bins in the TESS fits. This record states the arithmetic they share, tests it on each, and marks where the likeness
ends. [PREDICTION.md](PREDICTION.md) was committed before the runs of parts A, B, C and E. Part D was written before
its run and committed after it, because a lint error stopped the commit and not the run. Of the twelve predictions
seven hold and five fail.

## The shared arithmetic

For a real symmetric M and random signs h, the mean of h^T M h is trace(M) and its variance is 2 * sum over i != j of
M_ij^2. The mean holds the diagonal, and the spread holds the rest. This is textbook (the Hutchinson trace estimator).
A Pauli twirl is the same projection on another object: it keeps the diagonal of a channel in the Pauli basis. The two
are one group average, and no map carries a channel of one program to a covariance of another.

| Program | Diagonal, in the mean | Off the diagonal, in the spread | Status |
|---|---|---|---|
| A_5 | the norm of a | the nullity of L_a, for operands e_i +- e_j | proved below |
| IBM | errors that no frame removes, share 0.025 | coherent error at first order, share 0.975 | measured, [job of 2026-12-27](../../../results/live/2026-12-27T044443.777443Z/RESULT.md) |
| TESS | variance of single bins, 0.17 to 0.23 | correlation of bins along a track, 0.77 to 0.83 | computed here, exploratory |
| Belenos | error that all meshes of a block share, 0.31 +- 0.11, largely tied to the output modes | error that a new mesh redraws | computed here, exploratory |

The Belenos row is a variance split over realizations and no sign average. A coherent angle t also leaves a
second-order part in the mean: a twirl turns it into a contrast factor near cos t, so frames alone do not restore the
contrast that a correction of the angle does ([second
job](../../../results/live/2026-12-27T224405.674268Z/RESULT.md)).

## Result 1: Walsh inputs cannot see a kernel

**Every operand a and every Walsh vector h satisfy |a h| = |a| |h|, at every level.** Right multiplication by the
all-ones vector 1 + s, with s the sum of the imaginary units, scales the trace form by 2^k; gororoba-math proves this
as `Tower.dot_add_mul_isum` (lean/GororobaMath/CayleyDickson/ImaginarySum.lean at fc9b2143e, sha256
1bb5be5c4b6940dc981879a46624075d2c93949560209cd33dcffe3268601612). Each sign character of the index group extends to
an automorphism e_p -> chi(p) e_p, which carries the all-ones vector to any other Walsh vector and keeps the norm.

- So the uniform state, and every state that Z gates make from it, passes a herald for L_a with the same probability
  as every basis state. Neither input family separates nullity 0 from nullity 16. The basis half is on record
  ([photonic checks](../a5-photonic-crosschecks/README.md), [shuffle
  null](../tess-tglc-star-model/cd-shuffle-null/README.md)); a search of docs/ for the Walsh half found none.
- Graph states do see it. Over all states with CZ phases the variance is 16 N too, checked for every operand e_i +-
  e_j of dimensions 16 and 32 over every graph (1,232 operands, 0 failures). The four-point averages match those of
  random signs, but a two-point average is 1 on pairs of basis states with at most one excitation each, so a proof for
  all dimensions needs S to miss those pairs, which is open. A device test of a two-term kernel that does not know the
  kernel can use such states. Z frames on |+> cannot show a kernel; a prepared kernel vector does, and needs the
  kernel in advance.
- Finite check: 0 of 248 Walsh vectors fail at dimensions 8 to 128. On a sign table with random signs all 248 fail, so
  the law is no property of every sign table. That check ran after the variance of zero was seen.

**For a two-term operand e_i + s e_j the spread over random signs reads the nullity: the variance is 16 N.** Write
L_a^T L_a = 2 I + S. Both terms are signed permutations, so S joins k to k XOR i XOR j with entry 0, 2 or -2, and S^2
is 4 on the aligned coordinates and 0 elsewhere. Each aligned pair gives eigenvalues 2 and -2, hence one kernel
vector. So trace(S^2) = 8 N. All 5,320 operands of dimensions 8 to 64 agree by exact rank, and those of dimensions 8
and 16 also by all sign vectors. The count of aligned pairs and trace(S^2) = 8 N are theorems of gororoba-math already
(`Tower.sum_sq_anticommEntry_eq_finrank`, lean/GororobaMath/CayleyDickson/AnticommutatorNullity.lean at fc9b2143e,
sha256 ef7afcab2ef5a072d1d7145c0aa758ac63bd434e235a71832d1cdfe9bbb7e8ad); the reading as a spread over inputs is the
addition.

- A4 failed: among the 16 four-term operands tried, equal variance goes with equal nullity (256, 768 and 1792 for 4, 8
  and 16). The factor 16 is lost there. Two operands outside those 16 break the pattern: e_1+e_2+e_3+e_10 in dimension
  16 has variance 128 with nullity 0, and e_1+e_10+e_20+e_31 in dimension 32 has 1024 with 12. Unequal weights break
  it too: e_1 + 2 e_10 has variance 256 with nullity 0. So the reading of the nullity is claimed for operands e_i +-
  e_j alone, and the hardware cases with four terms cannot use it.

## Result 2: TESS offset tracks scatter because bins correlate

| Field | rms of S/N about the common part | rms from single bins | Coherent share | Error |
|---|---:|---:|---:|---:|
| 2010 WD81, sector 19 | 5.38 | 2.53 | 0.78 | 0.08 |
| 2010 WD81, sector 59 | 13.54 | 5.66 | 0.83 | 0.02 |
| 2010 WD81, sector 73 | 4.66 | 2.05 | 0.81 | 0.04 |
| ED138, sector 39 | 4.10 | 1.98 | 0.77 | 0.07 |
| ED138, sector 66 | 5.39 | 2.30 | 0.82 | 0.03 |

- The share counts covariance over the 84 tracks, so an offset common to all bins of a track counts as fully as a
  short run of correlated bins. It says nothing about the distance in time; the one-day reading below does.
- B1 holds and B2 fails: the share is near 0.8 in all five fields. Sector 59 is larger in size because of ten bins
  (Result 4).
- A sign-flip null of any orthogonal family reads the third column, so it understates the scatter of these tracks by a
  factor of 2.1 to 2.4. The scores on record divide by the scatter of the offset tracks, which holds both parts, so
  none of them changes. The docstring of `walsh_hadamard_null_calibration` already limits it to independent bins.
- Pairs of bins at most one day apart, each bin with itself included, hold 0.89 to 1.19 of the full scatter. A null
  that permutes blocks of bins therefore needs blocks longer than a day, 8 bins. This reading was chosen after the
  shares were seen.
- On record before: a lag-one correlation of 0.60 per pixel, and a larger spread for slow tracks ([detection
  budget](../tess-tglc-star-model/detection-budget.md), [track scale](../tess-tglc-star-model/track-scale/RESULT.md)).
  New here: the share of it in forced photometry.
- hypothesis: the day is the time a track takes to cross the residual of one star. Falsifier: it does not shorten in
  proportion to the speed of the track.

## Result 3: a Belenos error is a mesh part and an output part

| Blocks of the mode-swap runs | Blocks, meshes | Error shared by meshes | Error redrawn by a mesh | Shared fraction |
|---|---:|---:|---:|---:|
| ideal share 1/2 | 14, 96 | 0.0017 | 0.0039 | 0.31 +- 0.11 |
| ideal share 0 or 1 | 16, 120 | 0.0005 | 0.0007 | 0.42 +- 0.13 |

C1 (at most 0.2) and C2 (at least 0.5) both fail, each by about one standard error. So a new mesh is no Pauli frame:
part of the error stays. For half blocks that part belongs to the output slot, and these jobs sent `mitigations: []`,
so their counts are raw.

| Half blocks | Shared by meshes of one slot | Of different slots | rms error |
|---|---:|---:|---:|
| counts as returned | 0.0028 +- 0.0007 | 0.0009 +- 0.0009 | 0.073 |
| each mode divided by its `t_out` | 0.0008 +- 0.0005 | 0.0007 +- 0.0008 | 0.058 |
| divided by `t_out` in reversed mode order | 0.0065 +- 0.0026 | -0.0006 +- 0.0013 | 0.096 |

- D1 and D2 hold on the pooled blocks, and the two readings of `t_out` disagree. For the 10 blocks under the later
  reading the shared part falls from 0.0023 to 0.0000; for the 4 blocks of the first job it falls from 0.0041 to
  0.0029 only, 28 percent. The pooled 70 percent describes neither. The fall in those 4 blocks is 0.0011 +- 0.0010, so
  it does not differ from none. The two groups also differ in blocks, jobs and shots, so the reading of `t_out` is not
  shown to be the cause. Over 28 pairs of block and layout, on six output slots, the raw error follows the part that
  the division takes off with slope 0.80 +- 0.15 and correlation 0.71.
- The spread over meshes within a slot stays (0.053 raw, 0.054 divided). New seeds average that part out, and more
  seeds never touch the other.
- Part E tests the division on 16 jobs of 2026-10-22 to 2026-10-24, for the share between modes 0 and 12. They rerun
  two fixed sets of 16 meshes, so they repeat in time and not over meshes. E2 holds: the rms error of the job means
  falls from 0.097 to 0.047. E1 fails: the slope on the predicted shift is 0.06, not near 1.
- The raw error stays between 0.0915 and 0.1042 in all 16 jobs, while the shift that `t_out` predicts moves between
  0.0254 and 0.0939. The error of this pair is steady and the calibration reading is not. The division has the right
  sign and adds the scatter of the reading.
- Part E reads one pair of modes and two mesh sets, so a fixed error of the chip or of the compiled circuits would
  look the same as a fixed efficiency. The contrast in time does not depend on that choice.
- hypothesis: a ratio of the two modes measured once from counts (1.48 is the mean of these jobs) corrects later jobs
  better than the `t_out` of the day. Falsifier: on jobs of another week the fixed ratio leaves a larger rms error
  than the division.
- The [per-seed claim](../quandela/noise-model/README.md) keeps its spread. The placement component that the
  [case](../../design/belenos-mode-swap-interleaved-case.md) leaves open may be this one. The comparison of packed and
  swapped layouts in that case has not been scored again with the division.
- Limits of part D: one day (2026-10-31) and two readings of `t_out`. The fourteen blocks share slots, so the errors
  are likely too small. In other jobs, of 2026-10-23, the plan record missed most of a change of the modes 16 to 23
  ([residuals](../hardware-residuals/tuna-quandela/REPORT.md)), so the division is as good as the calibration is
  fresh.

## Result 4: the offset bias of sector 59 sits in the ten bins after the orbit gap

Exploratory: a reader of this record found it in the retained arrays, and `gap_bins.py` replays it.

| Score arrays | Offset median, all bins | Without the ten bins after the gap | Without ten bins elsewhere, no overlap |
|---|---:|---:|---:|
| 2010 WD81, sector 59 | -12.71 | 0.85 | -13.91 to -12.17 |
| sector 59, four background samples a side | -13.11 | 0.80 | -15.15 to -13.05 |
| sector 19 | -0.56 | -0.42 | -1.05 to -0.19 |
| sector 73 | -0.97 | -1.11 | -1.26 to -0.47 |
| ED138, sector 39 | -1.37 | -1.44 | -1.71 to -0.66 |
| ED138, sector 66 | -0.71 | 0.34 | -1.27 to 0.21 |

- Only bins that hold data count, and a control window shares no bin with the ten after the gap. ED138 in sector 66
  ends at 0.34, just above its control range, and a window that overlaps the ten reaches 0.62, so nothing is read from
  it.
- The scatter of the sector 59 offset tracks falls from 12.33 to 3.40 with the same cut. The rule of four background
  samples ([its results](../tess-tglc-star-model/gls-gap-results.md)) keeps these bins: background lags run from 1.5
  to 5 days on each side, so they reach across the gap of 1.44 days and take the left side from before it.
- It agrees with the [annulus result](../tess-tglc-star-model/annulus-residual-results.md), where the Huber estimate,
  which holds down outlying bins, has a median of -0.25.
- The cut was chosen after the bins were seen, so no score of the object is quoted from it. A test needs a gap in a
  sector not yet read this way, with the cut fixed first. The cause (scattered light, pointing or background) is open.

## Where the likeness ends

- A Pauli frame acts on the state before the measurement, and k frames divide the variance of the redrawn error by k.
  A sign flip of TESS bins acts on numbers after it: it measures one part of the noise and lowers none.
- The nullity is a wanted signal off the diagonal, and coherent error an unwanted one. The same average that cleans an
  IBM contrast erases the A_5 kernel.
- No physical link joins the four: no shared parameter, clock or noise source was found.

## Replay

```sh
"$PYTHON" docs/evidence/sign-average-variance/sign_average.py --self-test
"$PYTHON" docs/evidence/sign-average-variance/sign_average.py --check
"$PYTHON" docs/evidence/sign-average-variance/seed_average.py --self-test
"$PYTHON" docs/evidence/sign-average-variance/seed_average.py --check
"$PYTHON" docs/evidence/sign-average-variance/output_efficiency.py --check
"$PYTHON" docs/evidence/sign-average-variance/other_days.py --check
"$PYTHON" docs/evidence/sign-average-variance/gap_bins.py --check
```
