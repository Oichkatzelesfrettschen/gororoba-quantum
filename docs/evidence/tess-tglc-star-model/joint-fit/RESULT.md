# Joint fit of a slow body and a constant per pixel: result on twelve fresh cores

Sector 19, camera 1, CCD 3; cores 0,1 0,4 1,3 1,6 2,0 2,5 3,3 4,2 4,6 5,1 6,4 7,6; bank 110 to 440 au; star mask on both
scores; bodies above the own reversed maximum of the core, 24 per core and distance, moving at up to 0.6 of the escape
speed.

| Distance, flux | V4 | joint fit | ratio | predicted |
|---|---|---|---|---|
| 150 au, 0.6 e/s | 141 of 288 | 200 of 288 | 1.42 | 0.85 to 1.25: failed, higher |
| 250 au, 0.8 e/s | 109 | 199 | 1.83 | at least 1.15: held |
| 400 au, 1.2 e/s | 43 | 198 | 4.60 | at least 1.8: held |

- Reversed maximum, joint over V4, median over cores: 1.122 with the mask (predicted 0.95 to 1.12: failed by 0.002), 1.248
  without it (larger, held).
- Flux read at the rounded track at 400 au: joint fit 0.569 (0.50 to 0.75, held), V4 0.314 (0.25 to 0.40, held). These ranges
  are the second draft, changed after a check on core 3,6 and before the record was committed.
- Neither line against the claims is met: the ratio at 400 au is above 1.3, the mask lowers the median ratio, and the
  joint fit recovers more bodies with the mask (200 199 198) than without it (167 169 173).
- Part of V4's loss at 400 au is its single null scale: with one scale per trial track V4 recovers 109 118 88 and the joint
  fit 188 195 195, a ratio of 2.2 at 400 au. The joint fit carries the length of the track in its own norm and gains nothing
  from that scale.

The joint fit serves as a second statistic beside V4 at 110 to 440 au, with the star mask and,
until the excess described next is explained, the larger of its forward and reversed maxima on clean data as threshold.

## Open: forward maxima above reversed ones

Not predicted, computed after the counts: in the clean cube the forward maximum of the joint fit exceeds the reversed one by
0.48 on average (standard error 0.18, 10 of 12 cores, sign-flip test 0.02 from
the scorer), in all five cores without a twin as well. V4
shows -0.14 (0.22). The reversed maximum is therefore too low a threshold for the joint fit. Against the larger of the two
clean maxima of a core the counts at 150, 250 and 400 au are 174 177 175 for the joint fit and 130 92 32 for V4: the lead over V4
stays, and the joint fit's own counts fall by 11 to 13 percent. The scoring treats both passes alike: a
track s on the images scores s'Gu / sqrt(s'Gs), and the reversed track on the reversed images with the reversed G gives the same number. The
two banks have the same number of tracks and norms that agree within 1 percent at the 10th, 50th and 90th percentile on all
twelve cores, and no track in common ([compare_banks.py](compare_banks.py), [banks.tsv](banks.tsv)): read along the time of the data, the
forward tracks move 30 to 32 pixels toward lower columns and the reversed ones as far toward higher columns. So the excess is either chance (the comparison was picked after the maxima were
seen, and fresh cores have to confirm it) or a property of the data that depends on the direction of motion. Two hypotheses are open for the
second case: light that moves with the parallax, from real bodies or scattered light, and the slow drift of the star images
over the sector. The cheapest test compares the track of each forward maximum with the measured drift of unsaturated stars near it.

## Covariance measured with the bodies in the cube

The covariance of an injected cube holds the injected bodies, and the threshold comes from the clean cube. A run with the clean
covariance for both ([prediction](PREDICTION-clean-covariance.md), [tables](tables-clean-covariance/)) gives 202 200 203
bodies in place of 200 199 198 (predicted -2 to +15 each, held); all V4 cells and all maxima are unchanged to the last digit, as the
control asks. The figures above are therefore slightly low, not flattered: a body in the covariance costs its own score.

## Correction after the first run

In the first run the joint fit kept the tracks that V4 dropped for too little coverage, and a missing null sample counted as
zero in V4's local scale. Review found this. Both scores now drop the same tracks and measure the null on covered starts,
and all twelve cores were run again; the figures above are from that run. The first run gave 140 112 43 for V4 and 201 200 200 for
the joint fit, with a median ratio of reversed maxima of 1.113, which held. No prediction or threshold was changed.

## Open: one threshold for the whole detector

Against the largest reversed maximum of all twelve cores the joint fit recovers 50 61 85 and V4 43 27 10. Core 0,1 sets
that threshold: its reversed maximum is 9.03, higher than without the mask (8.30), since the mask changes the local null.

Observation after the run, not predicted: in seven of the twelve cores (0,1 0,4 2,0 2,5 4,2 4,6 5,1) the largest forward and
the largest reversed peak lie within 15 columns and 7 rows of each other. A body leaves at most a tenth of its bins on a
reversed track, so such a twin points to a fixed source. The box was chosen after the pairs were seen; five of the seven lie on
the same row, at most 6 columns apart. No chance is given for that pattern, since it was read from the pairs themselves.

[vet_maxima.py](vet_maxima.py) compares the 24 maxima with the light curves of their pixels and with the listed variable stars
([maxima-vetted.tsv](maxima-vetted.tsv)):

- 9 of the 14 twin peaks and 1 of the 10 others have, within 3 pixels, a pixel whose own series is so variable that fewer
  than 3 percent of the starts of the core match it. The nine are the twins of cores 0,1 0,4 2,5 4,2 and 5,1, less one
  peak of 0,4; they are the five twins on one row. Cores 2,0 and 4,6 show neither a variable pixel nor a listed star, and their twins stay unexplained.
- Core 0,1: the variable pixel lies 0.7 pixels from the dwarf nova CSS 100317:041637+292806. It rises to about 10 times the noise
  of a bin for about a week and falls back (column course of the table), the shape of an outburst.
- Core 5,1: the variable pixel lies 1.7 and 2.7 pixels from the rotational variable Gaia DR3 158391732384087040, near enough for
  that star and no proof of it.
- Cores 0,4 2,5 and 4,2: the variable pixel lies 3.7 pixels or more from the nearest listed variable, so its source has no name here.

The star mask drops the pixels within 2 pixels of the first two stars, so what remains there is light beyond it. Two rules
follow, both untested: drop a forward peak with a reversed twin, and zero the pixels whose own series has excess power
under G, which needs no star list.

## Limits

- One field and one CCD; fluxes were chosen so that V4 recovers about half of the bodies at 150 and 250 au.
- 200 of 288 is a count against one reversed maximum per core, not a false-alarm rate, and that maximum is too low (above).
- The forward maxima of the clean cube exceed the reversed ones on ten of twelve cores. None is claimed as a body.
- The norm sums G over the whole-pixel track, as the stack does. It leaves out two small effects: the score clips each bin
  at 4 times the noise while the covariance comes from the unclipped images, and G drops the time patterns whose variance is
  below a thousandth of the median. The null mean and scale measured on the same core correct both on
  average.

## Replay

    python joint_fit.py mask BINNED STAGE2 VSX_TSV GAIA_TSV mask-stars.tsv
    python joint_fit.py run BINNED STAGE2 mask-stars.tsv tables 0,1 0,4 1,3 1,6 2,0 2,5 3,3 4,2 4,6 5,1 6,4 7,6
    python joint_fit.py score tables
    python clean_covariance.py run BINNED STAGE2 mask-stars.tsv tables-clean-covariance 0,1 0,4 1,3 1,6 2,0 2,5 3,3 4,2 4,6 5,1 6,4 7,6
    python joint_fit.py score tables-clean-covariance
    python compare_banks.py BINNED STAGE2 banks.tsv 0,1 0,4 1,3 1,6 2,0 2,5 3,3 4,2 4,6 5,1 6,4 7,6
    python vet_maxima.py BINNED STAGE2 VSX_TSV GAIA_TSV tables maxima-vetted.tsv
