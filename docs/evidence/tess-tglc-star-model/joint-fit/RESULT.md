# Joint fit of a slow body and a constant per pixel: result on twelve fresh cores

Sector 19, camera 1, CCD 3; cores 0,1 0,4 1,3 1,6 2,0 2,5 3,3 4,2 4,6 5,1 6,4 7,6; bank 110 to 440 au; star mask on both
scores; bodies above the own reversed maximum of the core, 24 per core and distance, moving at up to 0.6 of the escape
speed.

| Distance, flux | V4 | joint fit | ratio | predicted |
|---|---|---|---|---|
| 150 au, 0.6 e/s | 140 of 288 | 201 of 288 | 1.44 | 0.85 to 1.25: failed, higher |
| 250 au, 0.8 e/s | 112 | 200 | 1.79 | at least 1.15: held |
| 400 au, 1.2 e/s | 43 | 200 | 4.65 | at least 1.8: held |

- Reversed maximum, joint over V4, median over cores: 1.113 with the mask (predicted 0.95 to 1.12, held), 1.246 without
  it (larger, held).
- Flux read at the rounded track at 400 au: joint fit 0.569 (0.50 to 0.75, held), V4 0.314 (0.25 to 0.40, held).
- Neither line against the claims is met: the ratio at 400 au is above 1.3, the mask lowers the median ratio, and the
  joint fit recovers more bodies with the mask (201 200 200) than without it (167 169 173).
- Part of V4's loss at 400 au is its single null scale: with one scale per trial track V4 recovers 109 118 88 and the joint
  fit 186 195 197, a ratio of 2.2 at 400 au. The joint fit carries the length of the track in its own norm and gains nothing
  from that scale.

The joint fit serves as a second statistic beside V4 at 110 to 440 au, with its own reversed pass and the star mask.

## Open: one threshold for the whole detector

Against the largest reversed maximum of all twelve cores the joint fit recovers 50 62 85 and V4 44 29 11. Core 0,1 sets
that threshold: its reversed maximum is 9.04, higher than without the mask (8.30), since the mask changes the local null.

Observation after the run, not predicted: in seven of the twelve cores (0,1 0,4 2,0 2,5 4,2 4,6 5,1) the largest forward and
the largest reversed peak lie within 15 columns and 7 rows of each other; two places drawn at random in a core do so with
probability 0.007. A body leaves at most a tenth of its bins on a reversed track, so a peak with a reversed twin is a fixed
source of the detector or the sky that the catalogs lack. Two rules follow, both untested: drop a forward peak with a
reversed twin, and zero the pixels whose own series has excess power under G, which needs no catalog.

## Limits

- One field and one CCD; fluxes were chosen so that V4 recovers about half of the bodies at 150 and 250 au.
- 201 of 288 is a count against one reversed maximum per core, not a false-alarm rate.
- The forward maxima of the clean cube exceed the reversed ones on ten of twelve cores. None was vetted, and none is
  claimed as a body.

## Replay

    python joint_fit.py mask BINNED STAGE2 VSX_TSV GAIA_TSV mask-stars.tsv
    python joint_fit.py run BINNED STAGE2 mask-stars.tsv tables 0,1 0,4 1,3 1,6 2,0 2,5 3,3 4,2 4,6 5,1 6,4 7,6
    python joint_fit.py score tables
