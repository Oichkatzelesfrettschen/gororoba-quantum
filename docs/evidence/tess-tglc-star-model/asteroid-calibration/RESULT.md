# Catalogued asteroids of sector 19 camera 1 CCD 3 as a calibration set

Exploratory; the tables are post hoc ([PREDICTIONS.md](PREDICTIONS.md), prediction A2). 4,157 catalogued asteroids, V 17 to
22 by the sb_ident list and 25 to 60 arcsec an hour, are scored on their JPL Horizons tracks seen from TESS, on the binned cube
before (raw) and after (star) star subtraction, with the V4 background and 48 offset places a body. Every number is
measured on retained images of one CCD and one sector.

## Result

- The flux scale fitted on even rows is 0.760 raw and 0.756 star-subtracted: the measured flux over 10^(0.4 (20.44 -
  V + 0.75)) e/s, V the Horizons magnitude.
- Star-subtracted, 0.89 of the bodies stand above z 4. Half of the bodies stand above z 5 to V 21.63 star-subtracted and
  21.28 raw.
- The mean ln z ratio of star-subtracted over raw has a standard error of 0.70 percent over 2,844 bodies with the
  bodies of one 256-pixel core left out together, and 0.78 percent over 1,841 bodies beyond V 20 (the `z`, predicted `z`
  and `core` columns of the TSV).
- Of 4,211 requested bodies, all with tracks, 4,157 are scored and 54 are dropped by the coverage rule: 36 with 60 bins
  or fewer on the images in either set, 18 more with fewer than 30 of 48 offset places of more than 60 bins. The two
  bodies below V 17 are among the 4,157 scored; they enter the rows "all" and Table 5 and no magnitude bin.

The score clips each bin at 3 frame scales, and the frame scale is 1.4826 median |F / sqrt(W)| over the offset places
of all bodies. The search's own score images (`tess.blind_search.score_images`) clip at 1.345 about a centered scale of
the whole frame, so z and the completeness below describe the forced score, not the threshold of the search.

## Records and commands

- [asteroid-scores.tsv](asteroid-scores.tsv): one row a body, ordered by V (sha256
  `c9c59aac59c98c2450d2fe2f0b8f407e35a7c6082b2bdc39601ffa3df7afcc0e`).
- [asteroid_scores.py](asteroid_scores.py) writes it and the tables; [fetch_tracks.py](fetch_tracks.py) asks JPL
  Horizons; [forced_track.py](../../../../gororoba_quantum/tess/forced_track.py) holds the flux, score, null and paired
  change ([tests](../../../../tests/test_tess_forced_track.py)).

`fetch_tracks.py` rebuilds the Horizons cache, which is not tracked: it asks one answer a body at most once a second
for the 4,211 bodies of the retained sb_ident list and skips answers already cached. A later Horizons solution can move
a track and a magnitude.

```sh
python3 fetch_tracks.py --workdir WORK --cache CACHE
python3 asteroid_scores.py extract --workdir WORK --raw RAW/flux.npy --cache CACHE --extract extract.npz
python3 asteroid_scores.py tables --workdir WORK --cache CACHE --extract extract.npz --out OUT --posthoc
```

`WORK` is the CCD 3 search work directory (`binned/`, `stage2/mosaic.npy`) and `RAW` the binned cube before star
subtraction; neither is tracked. The retained run reads cubes of sha256
`0a00d5401c4f26d712be865caec4302bdf6f20661fe928092fc90d8ae86cc98d` (raw) and
`7a8aae2f20957febce5bc5ab14ccb37df930fd79c2e9b63908d7bda8d722039f` (star-subtracted), and writes an `extract.npz` of
630 MB, sha256 `70e3d9cc0de1efa2fe18dd0433f31299dd3e1e0533f6d56c685a5eace7a42767`. `tables` reproduces the table file
byte for byte from it. The extraction takes 21 minutes on an RTX 4070 Ti.

The tables below are the output of `tables --posthoc`. Their rows are recomputable from the TSV as each note states;
a note that names `extract.npz` marks numbers the TSV does not hold. Bins use V before the TSV rounds it to three
decimals, so a recount from the TSV can move one or two bodies across a bin edge (V 19.5 to 20.5 and 21.5 to 22.5).

Source of the next line: `extract.npz`.

Bodies requested 4211, with tracks 4211, scored in both image sets 4157; skipped {}; dropped by the coverage rule 54 (36 with 60 bins or fewer on the images, 18 more with fewer than 30 of 48 offset places of more than 60 bins). Scored with V outside 17 to 23, in the rows 'all' and in no magnitude bin: 2. Capped: raw 520, star 854.

Post hoc (prediction A2): the flux ratios are less the offset-place flux of the same track.

## Offset-place flux over expectation, median (subtracted below)

Source: `extract.npz`; the TSV holds the flux ratios after this subtraction, not the subtracted values.

| V | bodies | raw | star |
|---|---|---|---|
| 17.0-17.5 | 28 | 0.0025 | 0.0002 |
| 17.5-18.0 | 57 | 0.0038 | 0.0001 |
| 18.0-18.5 | 96 | 0.0064 | 0.0001 |
| 18.5-19.0 | 161 | 0.0099 | 0.0002 |
| 19.0-19.5 | 260 | 0.0144 | 0.0004 |
| 19.5-20.0 | 399 | 0.0231 | -0.0002 |
| 20.0-20.5 | 533 | 0.0347 | -0.0014 |
| 20.5-21.0 | 714 | 0.0564 | -0.0008 |
| 21.0-21.5 | 964 | 0.0891 | 0.0009 |
| 21.5-22.0 | 936 | 0.1473 | -0.0005 |
| 22.0-22.5 | 7 | 0.2471 | -0.0361 |
| all | 4157 | 0.0522 | -0.0000 |

## Table 1. Flux over expectation, median (16 to 84 percent)

Source: columns `*_flux_ratio_median` and `*_flux_ratio_weighted`; the offset-place column
comes from `extract.npz`, and the scales and scatters below the table from the even values of `row`.

| V | bodies | raw, median of bins | star, median of bins | raw, weighted | star, weighted | star, offset places |
|---|---|---|---|---|---|---|
| 17.0-17.5 | 28 | 0.861 (0.773 to 0.934) | 0.856 (0.772 to 0.942) | 0.860 (0.768 to 0.937) | 0.853 (0.779 to 0.953) | 0.000 (-0.003 to 0.003) |
| 17.5-18.0 | 57 | 0.863 (0.774 to 0.936) | 0.855 (0.784 to 0.943) | 0.861 (0.784 to 0.938) | 0.861 (0.787 to 0.956) | 0.000 (-0.005 to 0.005) |
| 18.0-18.5 | 96 | 0.863 (0.788 to 0.928) | 0.867 (0.795 to 0.927) | 0.859 (0.788 to 0.931) | 0.862 (0.796 to 0.938) | 0.000 (-0.007 to 0.007) |
| 18.5-19.0 | 161 | 0.823 (0.729 to 0.924) | 0.833 (0.732 to 0.922) | 0.832 (0.722 to 0.923) | 0.830 (0.727 to 0.921) | 0.000 (-0.012 to 0.012) |
| 19.0-19.5 | 260 | 0.784 (0.698 to 0.877) | 0.790 (0.701 to 0.868) | 0.783 (0.700 to 0.873) | 0.788 (0.693 to 0.866) | 0.000 (-0.018 to 0.018) |
| 19.5-20.0 | 399 | 0.782 (0.681 to 0.874) | 0.774 (0.683 to 0.854) | 0.782 (0.682 to 0.876) | 0.771 (0.673 to 0.857) | 0.000 (-0.028 to 0.028) |
| 20.0-20.5 | 533 | 0.762 (0.642 to 0.869) | 0.755 (0.657 to 0.850) | 0.763 (0.651 to 0.880) | 0.750 (0.640 to 0.868) | 0.000 (-0.045 to 0.046) |
| 20.5-21.0 | 714 | 0.753 (0.601 to 0.905) | 0.745 (0.616 to 0.856) | 0.756 (0.600 to 0.901) | 0.744 (0.609 to 0.877) | 0.000 (-0.071 to 0.070) |
| 21.0-21.5 | 964 | 0.730 (0.530 to 0.933) | 0.723 (0.570 to 0.865) | 0.738 (0.525 to 0.932) | 0.717 (0.540 to 0.893) | 0.000 (-0.111 to 0.111) |
| 21.5-22.0 | 936 | 0.719 (0.355 to 1.007) | 0.706 (0.448 to 0.940) | 0.734 (0.353 to 1.008) | 0.708 (0.410 to 0.956) | 0.000 (-0.166 to 0.171) |
| 22.0-22.5 | 7 | 0.863 (0.019 to 1.017) | 0.752 (0.634 to 0.903) | 0.636 (0.376 to 1.148) | 0.966 (0.648 to 1.049) | 0.000 (-0.284 to 0.266) |
| all | 4157 | 0.767 (0.575 to 0.916) | 0.755 (0.604 to 0.879) | 0.766 (0.578 to 0.920) | 0.755 (0.585 to 0.898) | 0.000 (-0.077 to 0.077) |

Scale fitted on even rows (median of bins): raw 0.7604, star 0.7564. Robust sd of ln flux ratio, even rows V under 20: raw 0.127, star 0.116.

## Table 2. Score z, median (16 to 84 percent), and offset-place null

Source: columns `*_z`, `*_null_mean`, `*_null_sd`.

| V | bodies | raw z | star z | raw null mean / sd | star null mean / sd |
|---|---|---|---|---|---|
| 17.0-17.5 | 28 | 30.779 (21.165 to 34.867) | 28.146 (23.299 to 33.095) | 0.87 / 1.07 | 0.09 / 1.20 |
| 17.5-18.0 | 57 | 28.453 (23.294 to 36.569) | 28.857 (23.844 to 33.472) | 0.72 / 1.07 | 0.15 / 1.14 |
| 18.0-18.5 | 96 | 27.989 (21.838 to 34.909) | 27.968 (22.343 to 33.045) | 0.85 / 1.11 | 0.16 / 1.17 |
| 18.5-19.0 | 161 | 27.214 (20.730 to 32.250) | 28.391 (21.489 to 31.717) | 0.82 / 1.09 | 0.10 / 1.15 |
| 19.0-19.5 | 260 | 23.366 (18.305 to 28.664) | 26.488 (20.418 to 31.257) | 0.79 / 1.10 | 0.12 / 1.17 |
| 19.5-20.0 | 399 | 18.633 (14.221 to 23.622) | 23.310 (18.366 to 28.607) | 0.77 / 1.08 | 0.09 / 1.16 |
| 20.0-20.5 | 533 | 12.773 (8.941 to 16.974) | 17.640 (12.563 to 21.932) | 0.78 / 1.09 | 0.10 / 1.16 |
| 20.5-21.0 | 714 | 8.156 (5.602 to 11.096) | 11.213 (7.851 to 15.027) | 0.79 / 1.10 | 0.10 / 1.17 |
| 21.0-21.5 | 964 | 5.084 (3.320 to 7.056) | 7.063 (4.930 to 9.649) | 0.82 / 1.11 | 0.12 / 1.17 |
| 21.5-22.0 | 936 | 3.288 (1.675 to 4.792) | 4.569 (2.630 to 6.434) | 0.84 / 1.11 | 0.13 / 1.16 |
| 22.0-22.5 | 7 | 2.092 (0.456 to 2.678) | 3.570 (2.430 to 4.629) | 0.71 / 1.07 | 0.08 / 1.07 |

## Table 3. Completeness: share of bodies above z

Source: columns `*_z`.

| V | bodies | raw z>5 | raw z>4 | raw z>3 | star z>5 | star z>4 | star z>3 |
|---|---|---|---|---|---|---|---|
| 17.0-17.5 | 28 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 17.5-18.0 | 57 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 18.0-18.5 | 96 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 18.5-19.0 | 161 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 19.0-19.5 | 260 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 19.5-20.0 | 399 | 0.997 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 20.0-20.5 | 533 | 0.989 | 0.998 | 1.000 | 1.000 | 1.000 | 1.000 |
| 20.5-21.0 | 714 | 0.902 | 0.958 | 0.979 | 0.985 | 0.994 | 0.999 |
| 21.0-21.5 | 964 | 0.521 | 0.720 | 0.877 | 0.822 | 0.911 | 0.959 |
| 21.5-22.0 | 936 | 0.128 | 0.321 | 0.576 | 0.402 | 0.624 | 0.803 |
| 22.0-22.5 | 7 | 0.000 | 0.000 | 0.143 | 0.000 | 0.286 | 0.571 |

Magnitude where the share crosses one half (bins of 20 bodies or more, linear between bin centers): raw z>5: 21.28; raw z>4: 21.53; raw z>3: not crossed inside the table; star z>5: 21.63; star z>4: not crossed inside the table; star z>3: not crossed inside the table

## Table 4. Pull on odd rows, z observed - z predicted

Source: odd rows of `*_z` minus `*_z_predicted`, uncapped bodies (`*_capped` 0); the column after flux scatter needs
`extract.npz`.

| V | bodies | raw median z predicted | raw mean | raw sd | raw sd after flux scatter | star median z predicted | star mean | star sd | star sd after flux scatter |
|---|---|---|---|---|---|---|---|---|---|
| 19.5-20.0 | 193/73 | 19.35 | -0.04 | 1.79 | 0.91 | 22.21 | -1.39 | 1.71 | 1.05 |
| 20.0-20.5 | 267/262 | 13.03 | 0.00 | 1.68 | 0.94 | 17.99 | -0.42 | 1.87 | 1.00 |
| 20.5-21.0 | 357/357 | 8.22 | 0.00 | 1.44 | 0.99 | 11.76 | -0.32 | 1.70 | 1.03 |
| 21.0-21.5 | 482/482 | 5.37 | -0.40 | 1.51 | 1.23 | 7.63 | -0.69 | 1.83 | 1.37 |
| 21.5-22.0 | 468/468 | 3.54 | -0.34 | 1.45 | 1.31 | 5.02 | -0.69 | 1.81 | 1.52 |
| 22.0-22.5 | 3/3 | 2.16 | -0.38 | 2.14 | 2.07 | 3.22 | 0.53 | 1.06 | 0.99 |
| all | 1814/1646 | 6.53 | -0.22 | 1.56 | 1.15 | 8.42 | -0.60 | 1.81 | 1.30 |

## Table 5. Paired precision, star over raw

Source: columns `*_z`, `*_score` and `*_null_mean` of the bodies with `*_z_predicted` over 5 in both sets; the core
jackknife below it adds the column `core`, the 256-pixel core of the body's middle place.

| set | bodies | left out, z at or under 0 | mean ln ratio | SE | sd per body | ln ratio of sums | jackknife SE |
|---|---|---|---|---|---|---|---|
| all, z predicted over 5; z | 2844 | 15 | +0.2359 | 0.0043 | 0.228 | +0.1859 | 0.0045 |
| all, z predicted over 5; score - null mean | 2844 | 15 | +0.3033 | 0.0032 | 0.170 | +0.2501 | 0.0031 |
| V over 20; z | 1841 | 15 | +0.3017 | 0.0051 | 0.217 | +0.2975 | 0.0045 |
| V over 20; score - null mean | 1841 | 15 | +0.3719 | 0.0036 | 0.156 | +0.3626 | 0.0026 |
| V 20 and under; z | 1003 | 0 | +0.1151 | 0.0062 | 0.195 | +0.0980 | 0.0061 |
| V 20 and under; score - null mean | 1003 | 0 | +0.1773 | 0.0036 | 0.114 | +0.1622 | 0.0033 |
| uncapped; z | 1990 | 15 | +0.2982 | 0.0048 | 0.215 | +0.2914 | 0.0043 |
| uncapped; score - null mean | 1990 | 15 | +0.3689 | 0.0034 | 0.151 | +0.3584 | 0.0024 |
| uncapped, V over 20; z | 1830 | 15 | +0.3020 | 0.0051 | 0.217 | +0.2980 | 0.0045 |
| uncapped, V over 20; score - null mean | 1830 | 15 | +0.3724 | 0.0036 | 0.156 | +0.3637 | 0.0026 |

Core jackknife of Table 5 (bodies of one 256-pixel core left out together):

| set | cores | SE of mean ln ratio | SE of ln ratio of sums |
|---|---|---|---|
| all, z predicted over 5; z | 64 | 0.0070 | 0.0062 |
| all, z predicted over 5; score - null mean | 64 | 0.0053 | 0.0048 |
| V over 20; z | 64 | 0.0078 | 0.0071 |
| V over 20; score - null mean | 64 | 0.0055 | 0.0050 |
| V 20 and under; z | 64 | 0.0073 | 0.0067 |
| V 20 and under; score - null mean | 64 | 0.0053 | 0.0047 |
| uncapped; z | 64 | 0.0076 | 0.0070 |
| uncapped; score - null mean | 64 | 0.0052 | 0.0046 |
| uncapped, V over 20; z | 64 | 0.0078 | 0.0071 |
| uncapped, V over 20; score - null mean | 64 | 0.0055 | 0.0049 |

## Findings

1. Raw and star-subtracted flux ratios agree within 0.013 in every half-magnitude bin from V 19.5 to 22, and both fall
   with magnitude, from 0.86 at V 17 to 18 to 0.71 at V 21.5 to 22 (Table 1). The star model is therefore not the cause
   of the fall. The cause is not measured.
2. The raw track places carry background flux: 0.02 to 0.03 of the expectation about V 20 and 0.15 at V 21.5 to 22
   (first table). The flux ratios of prediction A1 keep it and overstate the faint raw flux (0.86 against 0.72 at V
   21.5 to 22).
3. The pull of the uncapped bodies has a raw mean of 0.00 at V 20 to 21 and -0.34 to -0.40 at V 21 to 22, and a
   star-subtracted mean of -0.32 to -0.42 and -0.69. The sd after flux scatter is 0.91 to 1.05 at V 19.5 to 21 and 1.23
   to 1.52 at V 21 to 22 (Table 4). Hypothesis: one flux scale for all magnitudes overpredicts faint bodies, by about
   -0.2 of the raw and -0.35 of the star mean on an estimate from the ratios; neither the rest of the offset nor the
   faint-end sd is explained. The star mean of -1.39 at V 19.5 to 20 rests on the 73 uncapped bodies among the odd rows
   of that bin, a selection on the measured bins that lowers it.
4. The z 4 and z 3 shares of the star-subtracted set stay above one half through the last bin of 20 bodies or more (V
   21.5 to 22); the sample ends there because the body list is cut at V 22 (Table 3).
5. With bodies of one core left out together, a shift of two standard errors of the paired ln z ratio is 1.4 percent
   over all bodies and 1.6 percent beyond V 20. Errors that count bodies as independent are too small by a factor of
   1.5 to 1.6 (Table 5).

## Limits

- One CCD and one sector: an error common to them is in none of these figures.
- The paired error is measured on the raw against star-subtracted change (ln z shifts by 0.24, spread 0.23 a body). The
  spread of a smaller change is not measured.
- The bodies move 25 to 60 arcsec an hour and leave a pixel within the background window, so they do not test how
  much of a slow body the background removes.
- The fall of the flux scale at the faint end and the offset of the pull are unexplained.
- Capped bodies (520 raw, 854 star-subtracted) hold more than half of their bins at the clip, so their z does not
  follow their flux.
