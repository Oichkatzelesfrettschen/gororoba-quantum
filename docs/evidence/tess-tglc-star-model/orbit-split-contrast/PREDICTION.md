# Prediction record: the orbit contrast of a blind-search peak as a veto

Written 2026-12-27T12:08Z, before the per-orbit columns of the peak lists named below are read. Seen beforehand: the four
forward rows of the camera 3 CCD 2 admission table (orbit scores 7.35 and 6.68 at the largest), the admission
tables of camera 1, and the retained result on camera 1 CCD 3 that the six-segment rule passes 59 of 64 reversed
core maxima ([blind-s19-ccd3-candidate-vetting-results.md](../blind-s19-ccd3-candidate-vetting-results.md)).

## Question

A published search keeps a detection whose flux agrees across time segments. Does a split of the sector in time
separate a faint source from a peak of the reversed pass here, and does it decide the forward peak at column 213,
row 1966 of camera 3 CCD 2?

## Derivation

The search sums a per-bin score u with weight W along a track. With S_k and W_k the sums over the bins of TESS
orbit k, the engine prints the orbit scores o_k = S_k / sqrt(kappa W_k), the weight share s = W_1 / (W_1 + W_2)
and the robust score r = (S_1 + S_2) / sqrt(kappa (W_1 + W_2)), so that

    r = sqrt(s) o_1 + sqrt(1 - s) o_2.

The orthogonal combination is the orbit contrast

    c = sqrt(1 - s) o_1 - sqrt(s) o_2.

A source of constant flux a adds a W_k to S_k, hence a sqrt(W_k / kappa) to o_k, and nothing to c. For Gaussian
bins r is the sufficient statistic of a, and c is a unit normal variable independent of r, with or without a
source. Choosing a peak by its score conditions on r alone. Under these two assumptions (Gaussian bins, constant
flux) a split of the track in time holds no information about whether a peak is a source: c has the same law for an
injected source, for a noise maximum and for a real body, and so has every finer split, whose contrasts are
orthogonal to r in the same way. The split gains power only where an assumption fails: a peak fed by a few bins (a
stellar residual crossed once, a transient) has a wide c, and so has a variable source.

## Inputs

Peak lists of the 15 by 15 search (V4 background) of three CCDs of sector 19: camera 1 CCD 3, camera 1 CCD 4 and
camera 3 CCD 2; forward, reversed and faint-injection (grid7) passes, rows of statistic `snr` with a value of 5.5
or more. `orbit_contrast.py extract` writes those rows to `tables/peaks-NAME.tsv`: every reversed and forward
row, and for each injection the largest grid7 row within 2 px of its place. `orbit_contrast.py table` computes
`tables/contrast.tsv` from the retained rows alone. The script takes no random input.

## Predictions

- Control that can fail: the identity r = sqrt(s) o_1 + sqrt(1 - s) o_2 holds to 0.002 on every row. A row that
  breaks it means the columns are misread, and nothing below is scored.
- C1 (0.75). On each CCD the contrast of the reversed peaks has a mean within 0.2 of zero and a standard deviation
  between 0.85 and 1.15.
- C2 (0.7). The same holds for the reversed peaks at trial distances of 77.8 au and more, with the band 0.80 to
  1.20. A standard deviation of 1.3 or more counts against, and says that the far tail of the null is fed by few
  bins; a cut on |c| is then a veto with power.
- C3 (0.7). On each CCD the contrast of the injection peaks has a mean within 0.25 of zero and a standard deviation
  between 0.85 and 1.20.
- C4 (0.8). The two-sample Kolmogorov-Smirnov test between the reversed and the injection contrasts gives p above
  0.05 on each CCD. A p under 0.01 counts against, and gives the split a use.
- C5 (0.8). The cut |c| at most 2.5 keeps 97 percent or more of the injection peaks and removes 4 percent or fewer
  of the reversed peaks on each CCD, and the largest reversed peak of each CCD passes it, so the threshold R does
  not move.
- C6 (0.9). The four forward peaks above R on camera 3 CCD 2 have |c| at most 2.5, and the peak at (213, 1966) has
  |c| under 1.5 (0.85). The split then decides none of them.

## What the record cannot show

- Six segments. The lists hold two orbits. The derivation covers any split, and the six-segment rule was read on
  camera 1 CCD 3 before; a six-segment contrast on these lists needs the cubes on the card.
- A source that varies, or noise that is far from Gaussian in single bins; the Huber score clips both.
- Whether the forward peak at (213, 1966) is a body. If the predictions hold, a time split of this sector cannot
  say, and the peak needs other data or a statistic that is not a time split.

## Amendment: the injection pass of camera 1 CCD 4

Written 2026-12-27T12:09Z, after `extract` wrote the rows of camera 1 CCD 3 and stopped at CCD 4, and before any contrast or
any row of a table is read. The retained 15 by 15 lists of camera 1 CCD 4 hold the forward and reversed passes and
no injection pass. CCD 4 is therefore read at 15 by 15 for its reversed and forward peaks (C1, C2, and the reversed
half of C5), and its injection lines (C3, C4 and the injection half of C5) are read on the retained 7 by 7 lists
of the same CCD, as a second table row set named `cam1-ccd4-b7`, where C1 and C2 are read as well. The bands and
the cut stay as written. `extract` now writes no injection row for a folder without a grid7 pass, and `table`
omits an empty set.
