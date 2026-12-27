# Prediction record: the whole 3 sigma region of (2015 AB309) on ZTF

The entries below were written and UTC-stamped before their outputs were read, and filed here after the read of the region. Code:
[ab309_ztf_region.py](ab309_ztf_region.py). Results: [ab309-ztf-region-results.md](ab309-ztf-region-results.md). Read rules:
[ab309-ztf-region/rules.md](ab309-ztf-region/rules.md).

Every run that tests a claim has a UTC-stamped entry written before its output is read.

## 2026-12-26T17:39:22Z Exploratory, read before this file existed: orbit geometry only (geom.py, no pixel)
Integrated places of the nominal orbit and of z = +-1 along each axis at the 221 frame times: 3 sigma semi-major 505 to 983 arcsec, semi-minor 5.0 to 7.6 arcsec, axis 23 to 33 degrees from east, half-box up to 893 east by 456 north. Singular directions of the track set, largest arcsec per unit z: 327.8, 2.49, 1.58, 0.456, 0.058, 0.005. Second-order term along z axis 6: 2.30 arcsec at |z| = 1, so members are integrated orbits, not linear tracks.

## 2026-12-26T17:39:22Z Definitions fixed before any pixel of this search (no prediction)
- Domain: |z| <= 3 in the JPL covariance (6-ball, linear root). It covers the 3 sigma sky ellipse at every frame. Posterior share: chi-square(6) <= 9 is 0.83; only four directions move a track by over 0.2 arcsec, and chi-square(4) <= 9 is 0.94.
- Family: a deterministic lattice in the four leading singular coordinates, members integrated, every domain orbit within 0.7 arcsec of a member at every frame (checked on random domain orbits).

## 2026-12-26T18:04:30Z W0: byte total and request plan (before any request of this search)
Sizes of the files on disk: 221 cutouts, 561,493,440 bytes, 4 bytes per pixel of 1.012 arcsec plus about 26 kB of header. Plan (plan.py, metadata and orbits only): cutouts of 221 exposures reused for 0.38 of the needed area (strip half-length of each epoch plus 40 arcsec, cross half-width 480 arcsec); 3,739 new rectangles, upper estimate 1,315,367,739 bytes; 0.026 of the needed area lies on no quadrant of its exposure (CCD gaps).
Predicted: new download, Gaia included, 0.9 to 1.35 GB (under the 2.2 GB cap); 1 to 6 hours at two requests in flight. Counts against: over 1.4 GB, or a projected duration over 24 hours (stop).

## 2026-12-26T18:18:26Z W0(c,d): family, control threshold, known hit, injections (no pixel of the region or of a control has been formed)
Seen: the plan and the fetch rate (0.87 s a request on the first 10 files); the lattice plan (about 440,000 cells of the domain volume at lattice radius 0.65; the written family is larger by its boundary members, count not yet read).
Family check (8,192 random interior and 8,192 surface domain orbits, integrated): share within 0.7 arcsec of a member 0.99 or more, largest miss 0.85 or less. Counts against: share under 0.99, or a miss over 1.0. Family size 0.5 to 1.5 million. Clone 15909 and Lr track 1305 each lie within 0.7 arcsec of a member. A point-mirrored member lies within 1.0 arcsec of a member (the domain is symmetric, so mirrored motions give no independent control).
Controls: the whole family translated across the strip by k x 32 arcsec, k = +-1..14; alternate translates form the halves; the odd half (14) sets the threshold as its largest family maximum (level 1 in 15). The earlier family of 10,160 tracks gave 4.81. Predicted threshold 5.9 (5.2 to 7.0); admitted translates 24 to 28 of 28; even-half maxima: at most 2 of 14 above the odd threshold.
Known hit through the wide route (family tracks inside the box already read at every frame, region outside the box masked): 16.9 (16.0 to 17.8), from 16.40 (Lr track 1305) and 17.11 (clone 15909). Counts against: under 16.0 or over 18.
Known asteroids of the earlier run (six): largest offset and own scores within 10 percent of the earlier values for 109135, 488966, 589064 and 344039 (22.3, 17.6, 14.0, 21.7 without clip).
Injections (real per-frame profile, raw pixels, hosts on the odd translates at evenly spaced along-strip places, 96 a level), recovery above the threshold: r 21.62 1.00 (0.95 to 1); r 22.30 0.98 (0.9 to 1); r 23.12 0.7 (0.4 to 0.95); r 23.62 0.2 (0.0 to 0.5). Median recovered maximum at r 22.30: 15 (12 to 18). Recovery at r 22.30 in the outer fifths of the strip is no lower than 0.85. Counts against: recovery at r 22.30 under 0.5.

## 2026-12-26T18:51:05Z Outcomes of the orbit-only and fetch predictions, and the clean pass (before w2.py clean is run)
Outcomes: family 922,317 tracks (0.5 to 1.5 million: held); 16,384 random domain orbits all within 0.654 arcsec of a member (held); clone 15909 at 0.23 and Lr track 1305 at 0.53 arcsec (held); point-mirrored member within 1.0 arcsec: failed (median 4.6, largest 42 arcsec, from the second-order term, which keeps its sign under z to -z). A mirrored copy differs from the family by tens of arcsec along the strip ends and by under 1.0 near the middle; it samples largely the same pixels and is not counted as a further control. New download 1,303,954,560 bytes, 3,739 rectangles and 31 Gaia cones (0.9 to 1.35 GB: held).
Grid: rotated 24.6 degrees, 2,035 x 1,207 px of 1.012 arcsec; 33,727 family tracks stay inside the box already read at every frame. The accumulator agrees with route.sample_at and route.score to 4e-7 on 500 synthetic tracks.
Predicted for the clean pass: registration median under 0.3 arcsec (counts against: over 0.6); coverage of the region (share of tracks with 0.8 of the weight, from finite pixels) 0.9 or more, with the outer tenths not under 0.7; night-null maxima on two control translates between 5.0 and the odd-half threshold plus 1.5.

## 2026-12-26T19:30:44Z Outcomes of the clean pass, and predictions before the injected pass and the exact-track check are read
Outcomes (clean.json): registration median 0.070 arcsec (held); region coverage 1.00 in every tenth (held); threshold 5.102 on 14 odd translates (predicted 5.2 to 7.0: failed, below the range); 28 of 28 translates admitted (held); even translates above the odd threshold: 2 (held); known hit 16.61 (16.0 to 17.8: held); night-null maxima 6.44 and 5.49 (held). Known asteroids: 109135 23.7 and 488966 17.3 (within 10 percent); 589064 10.4 against 14.0 and 344039 18.4 against 21.7 (failed; 344039 has 5 frames here against 2).
Exploratory (geometry): all six asteroids lie 89 arcsec or more from the masked region, so the mask is not the cause.
Predicted for the exact-track check (the earlier Lr track 1305 and clone 15909, both inside the box already read and both read before, sampled through the wide route): 16.4 and 17.1, each within 0.8; counts against: a difference over 1.5 (the wide route would not be the earlier method).

## 2026-12-26T19:30:45Z W3, written before any value of the region
Predicted: the family maximum lies within 3 arcsec (largest miss over frames) of the known-hit track, probability 0.97, at 16.6 (16.0 to 17.6); the night-null maximum at zero offset 5.5 to 9 (the known source sits in the permuted tracks); places away from the known hit above both bars after the veto: 0 with probability 0.85, 1 with 0.12, 2 or more with 0.03. Counts against: two or more places, or one above the threshold by 2 or more (the control threshold would be miscalibrated, or the region holds a second source that the orbit prior did not require).

## 2026-12-26T19:56:00Z First injected pass: void, cause and rerun
The first pass put four consecutive hosts (about 5 arcsec apart along the strip) on the same translate (closest pair 0.0 arcsec in its log), so a faint host takes signal from a bright neighbor: the 10, 50, 90 percent points at r 22.30 read 15, 17, 27. Its numbers are void (files inject-first-*). Its recoveries were seen: 0.97, 0.97, 0.97 (0.95 above both bars), 0.66 (0.36). Change: translate by host index, so same-translate neighbors are 68 arcsec apart along the strip; a run stops if the closest pair is under 20 arcsec. The written predictions stand unchanged. The exact-track check moves into this pass (hosts lie 32 arcsec or more from the region).

## 2026-12-26T20:09:20Z Outcomes of the injected pass, and predictions for the second rehearsal and the reference count
Outcomes (inject.json, exact.json): recovery 0.99 at r 21.62 (held), 0.99 at 22.30 (held), 0.99 at 23.12 (predicted 0.4 to 0.95: failed, above), 0.46 at 23.62 (held); median maximum at 22.30 15.4 (held); outer fifths 0.94 or more (held). Lr track 1305 16.14 against 16.40 and clone 15909 16.64 against 17.11 (held). Seen in the rehearsal of the first analysis form: with one source set aside, two places 10 to 11 arcsec from a bright injected host stand above the threshold and pass vetting. The analysis now drops the samples near every listed place before it takes the next.
Predicted for the second rehearsal (two control translates): every host above the threshold is listed once (within 3 arcsec), except the faintest few (at most 3 a translate short); places more than 3 arcsec from every host: 0 (at most 1 a translate, under threshold + 1). Counts against: two or more such places on one translate.
Predicted for the reference count (hypothesis: the earlier cutouts left the two asteroids' places with under 3 references, so static light stayed in and raised their flux): fewer than 3 references with the earlier cutouts and 3 or more with all tiles on frames 204 and 205. Counts against: 3 or more with the earlier cutouts.

## 2026-12-26T20:35:04Z Outcomes of the second rehearsal and the reference count
Rehearsal (rehearsal.json): translate -7 lists 26 of the 26 hosts above the threshold (of 28), translate 8 lists 25 of 25 (of 27); places off every host: 0 on both (held). One faint host (r 23.62) a translate is listed and fails a vetting line. Largest value left after the list: 4.60 and 5.05, under 5.102.
Reference count (refs.json): 2 references with the earlier cutouts on every frame of 589064 and 344039 (0 on one), 3 to 7 with all tiles (held). Under 3 references the route subtracts no static sky, so the earlier scores and fluxes of these two asteroids carried unsubtracted light. That this accounts for the whole difference is an inference; no frame was differenced both ways.

## 2026-12-26T20:41:47Z Count of positive-control tracks, change of bar 2, and predictions for the W3 rehearsal (before it runs)
Geometry (box-count.json): 32,776 of the 33,727 positive-control tracks stay inside the per-frame extent of the earlier Lr family; 951 leave it while staying inside the earlier blank box. Member 543008 is inside.
Bar 2 changes before any value of the region: the night permutations drop the samples within 6 arcsec of the named track, so the known source does not set the bar it must pass. This replaces the range 5.5 to 9 written at W3 above by 5.0 to 7.0.
Rehearsal (w3.py --rehearse: mask on, translate +7 for the region, one injected r 22.30 and two r 23.12): threshold 5.102 within 0.05 (odd translates carry no injection); maximum on the r 22.30 source, 13 to 18; night-null maximum within 0.6 of the clean 5.49; both r 23.12 sources listed as places (values 6 to 10) and no other place above threshold + 0.2 (translate +7 has one control peak at 5.128); peak memory under 8 GB. Counts against: a threshold off by more than 0.05, a source not listed, memory over 8 GB.

## 2026-12-26T20:56:20Z Outcome of the W3 rehearsal
Threshold 5.1018 (held); r 22.30 source 15.05 (held); night-null maximum 5.489 (held); r 23.12 sources listed at 8.80 (held) and 5.85 (predicted 6 to 10: under); one further entry 5.13, under threshold + 0.2 (held); peak memory 7.46 GB (held).

## 2026-12-26T20:58:14Z Prediction adopted for the read

The entry of 2026-12-26T19:30:45Z, with bar 2 as amended at 20:41:47Z, is adopted: the family maximum lies within 3 arcsec of track 543008 with probability 0.97, at 16.0 to 17.6; places away from the known hit above both bars after the veto: 0 with probability 0.85, 1 with 0.12, 2 or more with 0.03. Counts against: two or more places, or one above the threshold by 2 or more.
