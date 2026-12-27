# Results: the whole 3 sigma region of (2015 AB309) in ZTF frames holds one track above the controls, the known hit

Record: [PREDICTIONS-ab309-ztf-region.md](PREDICTIONS-ab309-ztf-region.md). Code: [ab309_ztf_region.py](ab309_ztf_region.py) with
[ab309_ztf_family.py](ab309_ztf_family.py) (orbit and family) and [ab309_ztf_route.py](ab309_ztf_route.py) (images and scores). Read rules:
[ab309-ztf-region/rules.md](ab309-ztf-region/rules.md) (sha256 abc1f4a0257450d4706ce22a6a03cffd9fa9f6386ded6993619690c035bcf407), fixed
before the read. The region was read once, from 2026-12-26T20:58:14Z to 21:11:24Z (no retained file carries the end time).

## Finding

The largest statistic of the 922,317 family tracks over the whole domain |z| <= 3 of the orbit covariance is 16.64, on family member 543008, the
known-hit track (miss 0 arcsec). It stands above bar 1 (5.046, the control translates) and bar 2 (5.397, the night permutations) and passes every
vetting line. With the samples within 6 arcsec of that track dropped, no track of the family stands above bar 1; the largest value left is 4.90.

No other track of the family stands above the controls, where injected sources of r 21.62, 22.30 and 23.12 are recovered at 0.99 and of r 23.62 at
0.46 above the masked pass's bar 1 (5.102), which is 0.50 above the read's bar 1 (5.046). The read does not show that no other source exists outside |z| <= 3 (posterior share 0.83 as a 6-ball, 0.94 over the four
directions that move a track), fainter than about r 23.1, or on motions off the orbit domain.

The earlier read was conditioned on the clones of the cataloged orbit. This read removes the competing explanation that another source of equal or
greater brightness elsewhere in the 3 sigma region is the body: none stands above 5.05 where a source of r 22.30 scores a median 15.4. The
identification of the hit with (2015 AB309) still rests on position, motion and brightness in one survey; an independent frame set (the four INT
frames of 2018-11-05, the 2016 HSC frames) is the remaining test.

## Values of the read

The control translates are k = +-1 to +-14, in two halves that alternate along the list of nonzero k. The "odd" half, which sets bar 1, is
k = -13, -11, -9, -7, -5, -3, -1, 2, 4, 6, 8, 10, 12, 14; the "even" half is k = -14, -12, -10, -8, -6, -4, -2, 1, 3, 5, 7, 9, 11, 13.

| Quantity | Value | Rule or prediction | Outcome |
|---|---|---|---|
| bar 1, largest of the 14 odd control translates | 5.046 | 5.102 in the masked pass; a change over 0.5 is stated | within 0.06 |
| bar 2, largest of 200 whole-night permutations, known source's samples dropped | 5.397 (median 4.505) | 5.0 to 7.0 | held |
| family maximum | 16.64 on member 543008 | within 3 arcsec of 543008 (probability 0.97), 16.0 to 17.6 | held |
| places away from the known hit above both bars | 0, none above bar 1 either | 0 with probability 0.85 | held |
| largest value left after the veto | 4.90 | | under bar 1 |
| share of tracks with 0.8 of the weight after the star mask and the clip (`covered_share`) | 0.997 | | |
| control translates, all 28 | 4.12 to 5.09 | | only the known hit stands above that range |

The known hit on 203 frames: 16.00 without its two largest frames; 16.24 without its largest night (20191008); halves by date 12.95 and 10.60;
g alone 8.39, r alone 14.46; 92 of 101 nights positive; share of the weighted sum from samples with under 3 references 0.036; no Gaia DR3 star of
G < 19.5 within 2 arcsec in the five largest frames. Every value is in [read-region.json](ab309-ztf-region/read-region.json).

## Mechanism

- **Family.** z is a six-vector of normal deviates of the JPL covariance. The 3 sigma ellipse per frame (from `work/ellipse.npy`, which `family` rebuilds and this directory does not retain) has semi-major axis 505 to 983 arcsec,
  semi-minor axis 5.0 to 7.6 arcsec and its axis 23 to 33 degrees from east. A lattice of covering radius 0.65 arcsec in the four leading track
  modes gives 922,317 tracks; all of 16,384 domain orbits lie within 0.654 arcsec of a member. Places come from a cubic polynomial in z fitted to
  integrated orbits (largest held-out error 0.0025 arcsec, [surrogate.json](ab309-ztf-region/surrogate.json)). Clone 15909 of the earlier read lies 0.23 arcsec from a member and its track 1305
  0.53 arcsec. The basis of the lattice is [lattice-basis.json](ab309-ztf-region/lattice-basis.json).
- **Frames.** 221 exposures, each the union of the earlier cutout and new rectangles: 3,739 rectangles (1,303,954,560 bytes) and 31 Gaia DR3 cones
  (8,755,446 bytes) from IRSA, 1,312,710,006 bytes against a cap of 2,200,000,000, no failed request and no login, at 0.48 s a request with two in flight (no retained file carries this timing).
  [manifest.json](ab309-ztf-region/manifest.json) holds URL, bytes and sha256 of each; [earlier-cutouts.tsv](ab309-ztf-region/earlier-cutouts.tsv)
  those of the 221 reused files. CCD gaps take 0.026 of the planned area. Counting finite pixels before any mask (`region_coverage` of the masked
  pass), the share of tracks with 0.8 of the weight is 1.00 in every tenth of the strip; the read's 0.997 counts the samples left after the star
  mask and the clip.
- **Statistic.** The grid is rotated 24.6 degrees to the strip (2,035 by 1,207 px of 1.012 arcsec). Registration against Gaia has median 0.070
  arcsec over 2,509 tiles (99th percentile 0.254, largest 0.47). The reference rule, matched filter, 5 sigma clip and coverage rule are those of
  the earlier conditioned read.
- **Bars.** 28 translates of the whole family across the strip (k x 32 arcsec, k = +-1 to +-14) are the controls; the odd 14 set bar 1 (level 1
  in 15). Bar 2 is the largest of 200 whole-night permutations at zero offset with the samples near the known-hit track dropped.

## Controls before the read

Every run in this section kept the region outside the earlier blank box masked.

- **Threshold.** Bar 1 of the masked pass is 5.102 ([clean.json](ab309-ztf-region/clean.json)); two of the 14 even translates exceed it (5.27 and
  5.13), as that level allows. Whole-night permutations on translates -7 and +7 reach 6.44 and 5.49 (medians 4.55 and 4.53).
- **Positive control.** Of the 33,727 family tracks inside the box already read, member 543008 is the largest at 16.61 (earlier: 16.40 on the
  orbit-fit family, 17.11 on the best clone). Track 1305 itself gives 16.14 and clone 15909 itself 16.64. Track 1305 has 15.63 without its two largest frames,
  15.88 without its largest night, halves 12.7 and 10.2, g 8.2, r 14.0 and 93 of 101 nights positive. 951 of the 33,727 tracks leave the
  extent of the earlier family while staying in the earlier blank box ([box-count.json](ab309-ztf-region/box-count.json)).
- **Known asteroids** (own score, this route and earlier): 109135 23.7 and 22.3; 488966 17.3 and 17.6; 589064 10.4 and 14.0; 344039 18.4 and
  21.7; 291101 14.6 and 15.0; 252438 8.8 and 8.8 (the earlier values are the unclipped scores of ztf/known2.json,
  listed with its digest in inputs.tsv). Five of six stand above every offset of their own frames; 291101 does not. Flux over catalog
  value is 0.38 to 0.74. The earlier cutouts gave 2 references
  at the places of 589064 and 344039 and all tiles give 3 to 7 ([refs.json](ab309-ztf-region/refs.json)); that unsubtracted static light raised
  the earlier values is an inference, since no frame was differenced both ways.
- **Injections** (real per-frame profile, hosts on odd translates, 96 a level, [inject.json](ab309-ztf-region/inject.json)):

| r | above 5.102 | above 6.44 | maximum, 10, 50, 90 percent | by fifth along the strip, above 5.102 |
|---|---|---|---|---|
| 21.62 | 0.99 | 0.99 | 27.3, 28.7, 30.0 | 1.00 1.00 1.00 1.00 0.94 |
| 22.30 | 0.99 | 0.99 | 14.1, 15.4, 16.8 | 1.00 1.00 1.00 1.00 0.94 |
| 23.12 | 0.99 | 0.85 | 6.4, 7.3, 8.6 | 1.00 1.00 1.00 1.00 0.94 |
| 23.62 | 0.46 | 0.04 | 3.8, 5.1, 6.1 | 0.50 0.30 0.65 0.50 0.33 |

- **Recovery under a higher bar 2.** Recovery above 7.0, 8.0 and 9.0 is 0.99 at r 21.62 and 22.30; 0.66, 0.20 and 0.05 at r 23.12; and 0.00 at
  r 23.62.

- **Analysis rehearsal.** On two control translates with injected sources the veto analysis lists every host above the threshold once (26 of 28
  and 25 of 27) and no place off a host; one r 23.62 host a translate fails a vetting line ([rehearsal.json](ab309-ztf-region/rehearsal.json)).
  The whole read then ran once with the mask on and translate +7 standing for the region: threshold 5.102, 15.05 on the injected r 22.30 source,
  night null 5.49, both r 23.12 sources listed (8.80 and 5.85), peak memory 7.46 GB
  ([rehearsal-w3.json](ab309-ztf-region/rehearsal-w3.json)).

## Predictions

| Prediction | Outcome |
|---|---|
| new download 0.9 to 1.35 GB | 1.31: held |
| family 0.5 to 1.5 million, miss under 0.85 arcsec | 922,317, 0.654: held |
| point-mirrored member within 1.0 arcsec | median 4.6: failed |
| threshold 5.9 (5.2 to 7.0) | 5.102: failed, below |
| 24 to 28 translates admitted, at most 2 even ones above | 28 and 2: held |
| known hit 16.9 (16.0 to 17.8) | 16.61: held |
| registration under 0.3 arcsec, coverage 0.9 or more | 0.07 and 1.00: held |
| night-null maxima 5.0 to threshold + 1.5 | 6.44 and 5.49: held |
| four asteroids within 10 percent | 109135 and 488966 held; 589064 and 344039 failed |
| exact tracks 16.4 and 17.1, each within 0.8 | 16.14 and 16.64: held |
| recovery 1.00, 0.98, 0.7, 0.2 | 0.99, 0.99, 0.99 (failed, above the range), 0.46 |
| second rehearsal: hosts listed once, no place off a host | held |
| 2 references earlier, 3 or more with all tiles | held |
| read rehearsal: threshold, two faint sources listed, null near 5.49, under 8 GB | held, except one faint value 5.85 against 6 to 10 |
| the read | held |

The first injected pass is void: consecutive hosts shared a translate 5 arcsec apart. The record states its cause and the rerun. The place listing
changed after its first rehearsal (rules.md states why), before any value of the region.

## Replay

`replay DATA OUT --arm-region --check` rebuilds the family from the orbit covariance, repeats the masked controls and the read from the fetched
cutouts, and compares at 0.001 the read with [read-region.json](ab309-ztf-region/read-region.json) and the masked controls with `threshold` and
`positive_control` of [clean.json](ab309-ztf-region/clean.json). It compares the family places at 0.001 px when `DATA/work/family-rel.npy` is present.
It refuses without `--arm-region`, which [rules.md](ab309-ztf-region/rules.md) requires for the region. `replay` rewrites family-check.json and surrogate.json and compares neither. No command of the check produces the other fields of clean.json,
or box-count.json, earlier-cutouts.tsv, exact.json, inject.json, manifest.json, plan-summary.json, refs.json, rehearsal.json,
rehearsal-w3.json, route.json and work-arrays.tsv; the retained copies of these and of family-check.json and surrogate.json are not compared. DATA and its sibling directories hold inputs that this repository does not track;
[inputs.tsv](ab309-ztf-region/inputs.tsv) and [work-arrays.tsv](ab309-ztf-region/work-arrays.tsv) give their digests.
Two environments were measured, both Python 3.14.10 with scipy 1.18.1 and two threads. Under the environment of the read
(numpy 2.5.5 built with gcc 16.2 on the reference BLAS and LAPACK 3.12.0) the family is bit-identical to the one the read used
(family-rel.npy sha256 f229b6ec4a80273ab3381b994ad9d728115cb7e37a8a2f24dc3fca59d423da5c) and `plan` writes the retained plan.json. Under
the second (the numpy 2.5.4 wheel, built with gcc 14.2 on OpenBLAS 0.3.34 with AVX2 kernels), 4,112,252 of the family's 407,664,114 stored
values (1.0 percent) differ, by at most 6.1e-5 px, and 69 tile centers of plan.json differ in their last digit (1.4e-14 degrees). Which of
the three differences between the builds carries it is not separated. The difference starts in the Jacobian of the orbit map (1.6e-10) and in
the terms of the least-squares surrogate (1.2e-6 px); the surrogate's own held-out error is 0.0025 arcsec, so the comparison allows 0.001 px.
Under the second environment `replay --arm-region --check` reports the read reproduced, and `inject` and `rehearse` write files that agree
with inject.json and rehearsal.json within 0.001 in every number (265 and 445 numbers differ beyond that, by a few parts in 10^7). The masked controls reproduce 5.1017; the read reproduces bar 1 5.0460,
the maximum 16.6385 on member 543008, bar 2 5.3972 with median 4.5047, a largest value of 4.9027 after the veto and no listed place. The run took
27 minutes of wall time at nice 10 with two threads and peaked at 9.3 GB resident, under a numba-equipped Python 3.14 (numpy 2.5.5, numba 0.68.1).

## Limits

- Level 1 in 15 for the region; bar 2 has no calibrated level. Odd and even translates share sky and reference pixels.
- The level assumes that the region and the 14 odd translates are exchangeable, which the data do not fully give: translate 0 covers 0.997 of
  the tracks and the odd translates down to 0.949, and neighboring translates share background boxes and reference stacks.
- Recovery quantiles are over the hosts with a finite score (one or two hosts a level have none).
- At r 21.62, 22.30 and 23.12 the fifth at the positive end of the strip recovers 0.94, so the r 23.1 statement holds at 0.99 overall and 0.94 in
  that fifth.
- The night permutations reuse the registered null-track seed of the CCD 3 search because the retained read and its rules fix that value; a
  new search takes a fresh draw.
- Recovery hosts are family members. A real track lies up to 0.65 arcsec from the nearest member: the member 0.53 arcsec from track 1305 scores
  14.96 against 16.14 on the track. Recovery at r 22.30 is unaffected; at r 23.62 and for the 50 percent depth the table is an upper bound.
- Outside |z| <= 3, motions off the orbit domain and sources fainter than about r 23.1 are not tested.
- Recovery is measured beside the region, not inside it. The injection run keeps the region mask on and places its hosts on control translates,
  while the read runs unmasked at translate 0, so the two conditions differ in mask state as well as in translate. An injection inside the unmasked
  region is the missing control.
- Injected sources use the stacked star profile; lightcurve and color (g - r 0.7 assumed) are not varied.
- Tracks are geocentric (up to 0.24 arcsec of parallax, a value no retained file derives).
- The design constant of the family is its lattice basis, chosen by covering cost among fixed rotations; no bar, threshold or recovery depends on
  it beyond the measured covering radius.

## Not run

Point-mirrored controls (a mirrored member lies a median 4.6 arcsec from a family member and samples largely the same pixels, so they read the
region and could only raise bar 1); the JPL identification check of listed places (no place is listed); a second reader of the read code before the
read; a per-frame differencing test of asteroids 589064 and 344039.

Rerun of inject and rehearse through this code: run on the fetched cutouts at the commit before the wording of the two numpy builds, under the second
environment of the Replay section; every number of their output lies within 0.001 of [inject.json](ab309-ztf-region/inject.json) and
[rehearsal.json](ab309-ztf-region/rehearsal.json), which stay the retained copies of the first run.

## Retained files

[ab309-ztf-region/](ab309-ztf-region/) holds the read, the controls, injections and rehearsals, the manifests (the fetched bytes are not kept here),
the surrogate error, the lattice basis, the rules and [SHA256SUMS](ab309-ztf-region/SHA256SUMS). The rules name the files of the run that read the region by their
digests; this code is a port of them.
