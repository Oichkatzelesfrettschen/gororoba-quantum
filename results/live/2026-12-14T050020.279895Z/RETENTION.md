# Kingston rotated parity beats the computational word oracle

Job dcfnfut97ukc738u51og supports the [registered decision](../2026-12-14T042517.940281Z/CASE.md).
The device returns 57 circuits of 8,192 shots, or 466,944 circuit shots
and 3,678,208 four-bit observations, for 17 billed seconds.
The provider reports no calibration change during any circuit. A snapshot
cannot exclude transient drift. The shared
window precludes a reconstruction of temporal order across circuits.

## Primary measurement

Each placement supplies eight known binary problems. A deterministic
sign rule reads a rotated two-wire product. Its competitor chooses the
better label separately on each computational word using both observed
histograms. This gives the competitor the empirical optimum even when
noise leaks information into the computational basis.

| Placement | Minimum assignment | Minimum signed sum | Maximum absolute control | Minimum correct-count gain | Minimum prepared parity |
|---:|---:|---:|---:|---:|---:|
| 0 | 7799 | 7690 | 450 | 7304 | 7636 |
| 1 | 8076 | 7792 | 340 | 7517 | 7928 |
| 2 | 7907 | 7410 | 462 | 7032 | 7370 |
| 3 | 7954 | 7878 | 472 | 7549 | 7910 |
| 4 | 7820 | 7558 | 458 | 7260 | 7348 |
| 5 | 7784 | 7556 | 388 | 7223 | 7714 |
| 6 | 7108 | 6174 | 506 | 6139 | 6004 |
| 7 | 7984 | 7808 | 378 | 7108 | 7868 |

Divide gains by 16,384 and other columns by 8,192. Every assignment
clears 6,554. All 128 signed sums exceed 0.05 N. Every absolute control
stays below the observed cutoff 0.10 N. The largest upper absolute
bound is 506/8,192 + 0.05, below the hypothesis limit 0.15.
All 64 gains exceed 1,024. The narrowest comparison
uses the pair keyed by gt32_e1pie3_x4 on placement 6. The sign rule
scores 14,822 correct and the word oracle scores 8,683. After the
simultaneous allowance the lower gain is 5,115/16,384. Across all
comparisons the counts are 1,010,016 and 540,145 out of 1,048,576.
These totals describe the sample. The decision uses each pair separately.

The case bounds all primary comparisons simultaneously with a failure
probability below 0.043 before health selection. Conditional coverage
among passing jobs remains unknown. Independent shots allow
a population interpretation under stable laws. With serial dependence
the narrower target is the average conditional law in each acquired
sequence. The evidence covers this device window and these preparations.
The ideal eight-ray 9/16 optimum concerns a different label set and
measurement. The binary result establishes neither that implementation
nor an advantage over unrestricted classical computation.

## Factorization and context

The report stores signed common-mode totals in the order D(+i), D(−i).
The aligned fixed-state contrasts D(−i) and D(+i) are 4,595/65,536
and −393/65,536. The former is positive on all eight placements.
Its magnitude stays within 0.10. The difference 4,988/65,536 stays
within 0.20. The coefficient for positive imaginary phase times positive
factorization is −4,988/262,144. The direction agrees descriptively
with the [earlier observations](../../../docs/evidence/gram-phase-pairs/README.md).
The registered rule leaves both secondary questions open.

The aligned anchor gt32_e1pie3_x0 (b = −i, d = +1) gives 7,728
packed and 7,724 isolated on placement zero. The difference
4/8,192 has radius 0.10. Idle timing and assignment variation remain
possible. A single site cannot establish equivalence across the chip.

## Residual information in the controls

The registered tolerance allows small offsets. Every block has the
same observed control sign on all eight sites. Eleven of 128 absolute
control sums exceed 409.6, so their simultaneous intervals exclude zero.
The sites share shots. Sign agreement supplies a descriptive pattern,
without an independent-site significance calculation.

Two checks sharpen the distinction between tolerable error and zero
error. These are exploratory deductions from the same simultaneous
event. On placement 7 the pair keyed by gt32_e1pie3_x4 gives the word
oracle 8,936/16,384. Subtracting 3/80 leaves an accuracy above one half.
The corresponding lower bound on total variation is
2 × (8,936/16,384 − 3/80) − 1 = 0.0158203125. Some phase-label
information therefore survives in the computational records under
the case assumptions. Rotated parity still scores 16,044/16,384 there.

A fixed stochastic matrix M acting on ideal word probabilities must
send equal inputs p and q to equal outputs. The two computational
controls gt32_e1pie3_x0 and gt32_e1pe10_x5 have identical 16-bin
ideal laws. On placement 3 their mask-5 sums are +472 and −414.
The difference 886/8,192 exceeds the sum of radii 0.10. The YZ
controls gt32_e1pie26_x8 and gt32_e1pe10_x1 also share their ideal law
and give +422 and −462 on that placement. These contrasts challenge
a common classical readout map applied directly to ideal probabilities,
even allowing a different map per basis and placement. Changes before
readout, phase-sensitive measurement errors, circuit context and drift
remain candidates. The data leave their relative contributions open.

## Exploratory selector dependence

Placement 6 has the smallest minimum in four columns. Its selector
uses physical wire 58. Both endpoint calibration records predict
232 false ones and 112 false zeros at this exposure. The endpoint
preparations yield 818 and 266. The assignment contrast is therefore
8,192 − 818 − 266 = 7,108. The measured endpoint error average
1,084/16,384 exceeds the snapshot value 0.02099609375. Preparation
and concurrent operation can both contribute.

For prepared word j multiply its observed parity sum by the ideal
sign on mask 5. Split those 16 corrected sums by input bit 2.
On placement 6 the mean for selector one exceeds the mean for zero
by 10,228/65,536. The corresponding Walsh coefficient with zero
coded positive equals −10,228/131,072. The difference exceeds the
0.10 radius obtained by averaging the simultaneous preparation
bounds in each half and adding the two radii. This exploratory
contrast challenges a word-independent parity attenuation model.
All sixteen corrected parity sums still carry the intended sign.
A passing assignment screen thus coexists with state-dependent
response. A fresh experiment that crosses prepared selector value
with isolated and packed measurement on the same wires can test
whether packing changes the asymmetry. The present data leave
the causal mechanism open.

## Replay

Run from the repository root with the pinned interpreter.

```sh
case_dir=results/live/2026-12-14T042517.940281Z
run=results/live/2026-12-14T050020.279895Z
"$PYTHON" scripts/gram_retention_check.py "$case_dir" --report "$run"
```

The [report](retention.json) retains all scores, the 16-by-16 response
at each placement, diagnostics and source digests. The
[acquisition index](raw/dcfnfut97ukc738u51og/acquisition-index.json)
binds the 57 shot files and result metadata.
