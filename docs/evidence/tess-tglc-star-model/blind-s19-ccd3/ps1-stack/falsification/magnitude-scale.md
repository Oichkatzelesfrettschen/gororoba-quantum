# Magnitude scale of po175_ps1_stack.py: decision

Seed 16219 for every random place. Threads at most 2. Nothing outside this directory was written.

## Decision
The printed g, i, z magnitudes include the assumed color. The printed g - r is not 0.65 too small; 1.79 is wrong. This holds for the current code and for 7bf322aa6.

## 1. Estimator (derived)
Source of true magnitude m_f: counts F = 10^(-0.4 (m_f - zp)), pixels F P with P of unit sum. Code scale k = 10^(-0.4 (22.5 + c_f - zp)).
top = k sum(F P P / s^2), weight = k^2 sum(P^2 / s^2), so top/weight = F/k = 10^(-0.4 (m_f - c_f - 22.5)).
The ratio alone is the r-equivalent magnitude m_f - c_f. The report prints 22.5 + c_f - 2.5 log10(ratio) = m_f.

## 2 and 3. Injection (injection.txt, run.py, inj.py)
Sources added to warp pixels before exposure_maps (its own bodies argument is not used), 48 null cells, module's report loop executed from its source. Noise-free = (top_inj - top_0)/weight.
The untouched run reproduces 23.37, 22.23, 21.95, 21.58 (old code 23.40, 22.32, 22.03, 21.62).

Printed minus true, median; truth g 22.0, r 21.2, i 21.0, z 20.9 (true g - r 0.80, assumed 0.65)

| run | g | r | i | z | g - r |
|---|---|---|---|---|---|
| current, Gaussian | +0.050 | +0.050 | +0.060 | +0.050 | -0.010 |
| current, Gaussian, noise-free | +0.037 | +0.057 | +0.072 | +0.047 | -0.020 |
| current, Moffat beta 3 | +0.340 | +0.330 | +0.330 | +0.320 | +0.010 |
| 7bf322aa6, Gaussian | +0.095 | +0.070 | +0.070 | +0.060 | +0.030 |
| 7bf322aa6, Moffat | +0.415 | +0.360 | +0.350 | +0.345 | +0.055 |

Gaussian of 0.8 and 1.2 times the width (all filters together): g -0.165 / +0.260, r -0.050 / +0.250, g - r -0.12 / +0.01.

## Real stars (stars.txt): a measurement the brief did not ask for
Module Gaussian against a 3 arcsec aperture on point sources of each exposure's own field, body-weighted: g +0.23, r +0.14, i +0.13, z +0.18 (pair medians +0.09, +0.07, +0.10, +0.19).
c_g - c_r is +0.02 (pair medians) to +0.09 (weighted); the few stars seen in both g and r give -0.2 (n = 3). Pooled this way the size is not settled; section 5 applies it exposure by exposure.
Printed magnitudes are probably faint by 0.1 to 0.2 in absolute terms. Warp and stack star magnitudes agree within about 0.1 per exposure (epochs.txt), which tests transparency, not the absolute FPA.ZP of a filter.

## 4. The body's g (step4.txt, nights.txt, chi.txt, epochs.txt)
- 12 g exposures give maps; 10 hold data at the body (the two of MJD 55507 hold none). Four of them carry 74 percent of sum(top). Without the best 1, 2, 3: g 23.50, 23.67, 23.90 (S 5.3, 4.2, 3.2).
- Leave one exposure out: g - r 1.00 to 1.28 (jackknife 0.31). Leave one night out: 0.90 to 1.41 (jackknife 0.42). Leaving out r exposures: 1.08 to 1.19.
- Null places, g alone: 0.22 mag (48 cells), 0.24 (4800 places, 68 percent -0.21 +0.26). Printed 0.17. r: 0.10. g - r: 0.24 to 0.26.
- Injection of the body at 240 null places with the position searched: g - r median error -0.04, 68 percent -0.26 +0.28. No sizeable selection bias.
- g night to night: chi2 above that of 98.8 percent of null places (p 0.012; r 0.20, i 0.30, z 0.063).
- MJD 56302 and 56326 (3 exposures): S 0.35, flux 0.09 +- 0.36 of the g mean; their star zero points are 0.05 to 0.1 mag off the stack, too little to explain it. Section 5: they are the widest-seeing g exposures. There is no r near those dates.
- Post hoc, not a replacement value: the two lunations holding both g and r give g - r 0.79 +- 0.23 (2011 Oct 0.69 +- 0.29, 2013 Nov 0.94 +- 0.37). Without the two nights, all r: 0.72.

## 5. Per-exposure seeing (seeing.txt, seeing.py): the module's one width per filter does not hold
Measured FWHM on stars runs from 0.84 to 1.68 arcsec. The three g exposures of MJD 56302 and 56326 are the worst (1.41, 1.68, 1.68 against 1.31 assumed; loss c +0.32, +0.58, +0.58; 2, 3, 6 stars), so they are over-weighted.
Flux of exposure i taken as q_i = 10^(-0.4 c_i) of the true one: flux = sum(t q) / sum(w q^2).

| c_i from | g | r | i | z | g - r | g night chi2 p | g leave-one-night-out g - r | jackknife |
|---|---|---|---|---|---|---|---|---|
| none (module) | 23.372 | 22.226 | 21.947 | 21.578 | 1.146 | 0.012 | 0.90 to 1.41 | 0.42 |
| own stars | 23.064 | 22.104 | 21.804 | 21.394 | 0.960 | 0.110 | 0.82 to 1.16 | 0.28 |
| own, shrunk to filter pool (n/(n+3)) | 23.154 | 22.123 | 21.816 | 21.388 | 1.030 | 0.043 | 0.84 to 1.26 | 0.34 |

The night excess of g is largely, not wholly, a seeing effect. z 56200 and r 56582, also low in step 4, are among the wide exposures; their remaining deficit was not tested separately. The track was good 11 days before the dead g nights (i on MJD 56291 reads 1.27 +- 0.22 of its mean).

The c_i come from stars alone, not from the body's flux. Preferred row: own stars (their scatter on the three wide g exposures is 0.01 to 0.04 mag); the shrunk row is the conservative bound.
Expected size of the module's color bias, from injection with each exposure's measured width (seeing.py, noise-free): g - r +0.04 (Gaussian), +0.05 (Moffat). That is all that a body of constant brightness should show.
The measured shift on the real data is larger (-0.19, shrunk -0.12) because the reweighting also turns down three g exposures that read near zero, lower than their seeing alone predicts. So most of the shift is how this body's noisy (or variable) exposures fall, not a bias of fixed size.
Tables: per-exposure.tsv, injection.tsv.

## Corrected value
g - r = 1.0 (0.96 to 1.03 by the choice of c_i), noise error +-0.24 (null places, same weighting: see seeing.txt), +-0.3 with the g night-to-night scatter.
The module's own definition gives 1.146 (the table's 1.14 is the difference of rounded magnitudes); per-exposure widths move this data set by -0.12 to -0.19 (expected bias only -0.05, the rest is reweighting), from 2 to 17 stars per exposure and a 3 arcsec aperture.
The test cannot separate 1.0 from 0.67 (ZTF list) or 1.14 (it agrees with the ZTF stack's 1.0).

## Survives
- Reader "includes it": the scale, and 1.14 as what the code computes. Not 1.14 as the best value of the color.
- Reader "leaves it out": only that top/weight by itself is free of the color. Not the conclusion; 1.79 is wrong.
- Not tested: absolute zero point per filter, color terms. "12 or 13" g exposures: both code versions hold 12, 10 with weight at the body; 13 is not reproduced.
