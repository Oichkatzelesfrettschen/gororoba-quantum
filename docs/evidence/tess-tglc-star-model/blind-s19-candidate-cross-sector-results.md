# Results: the stage 3 candidate in TESS sectors 59 and 73

The candidate is neither confirmed nor excluded. The sector 59 search recovers 11 of 16 injections at 0.72 e/s against
the 12 that X-1 requires, so by the record's own rule the result is a bound only
([PREDICTIONS-blind-s19-candidate-cross-sector.md](PREDICTIONS-blind-s19-candidate-cross-sector.md)). X-2 is not
violated, but as registered it could fail on one peak at most: a 1,000-track null floors a single-track p-value at
1/1001, so a peak with two or more sector 73 members cannot reach p73 at or below 0.001, and the sector 73 follow-up
brings 4 of 16 injected tracks at 0.72 e/s to that floor. The smallest single-track p-value observed is 0.040, so no
null size would change the outcome.

## Runs

- Data: [blind_s19_cross_data.py](blind_s19_cross_data.py) at 10fbe8c8f fetched the TESScut cutouts and built the dense
  family: 1,938,422 members, each holding the 1 px neighbour rule (the build reported 57 failing; they are a search
  artifact, see "Neighbour rule correction"), 1,290,942 reach the sector 73 CCD 4 cutout and 558,391 the CCD 3 cutout. The probe's covering test of 3,000 orbits drawn from the family's envelope
  gives a nearest-member distance within 1 px for 58 percent, within 2 px for 99.7 percent, and at most 2.49 px (median
  0.92 px), so the trial set samples the family at about the kernel width.
- Search: [blind_s19_cross_search.py](blind_s19_cross_search.py) at 7ac78a766 on the compute workstation's GPU.
  Two defects surfaced on real data and were fixed before the sector 59 pass: three float64 copies of 1.9 million
  tracks overran 24 GB (the trials now merge int16 shift rows in member chunks, equal bit for bit to the old loop on the
  tests), and the cutout grid kept the orbit gap as all-NaN 3 h bins, so the orbit split fell after the first bin (the
  loader now drops those bins; the regression test fails before the fix and passes after). Dropping them also sets the
  coverage requirement (`MIN_COVERAGE` times the bin count) on the populated bins alone and makes the bins on either
  side of the gap neighbours in the temporal-mode fit; in sector 19 the trial count fell from 139,856 to 113,690 and
  the reversed maximum rose from 2.72 to 3.27.
- Inputs and outputs: [cross-sector/](blind-s19-candidate/cross-sector/) holds each directory's peaks, thresholds,
  injections, follow-ups, seeds, origin and provenance; [large-files.sha256](blind-s19-candidate/cross-sector/large-files.sha256)
  pins the cubes, times and family files that stay on the workstation.
- Follow-up counting: two sector 59 members of peak 2 match one sector 73 member, which the first pass counted twice;
  the follow-up now counts each sector 73 track once (14 distinct members, p73 0.951 instead of 1.0; the rerun at
  cb0a2b823 changes only those two columns and drops the repeated row).
- Frame check: the sector 19 member at 33 au with zero offsets maps to 0.096 px of its expected cutout pixel at bin 100,
  and the propagator and WCS agree with an independent solve_ivp and astropy path to 3.2e-5 px
  ([check.json](blind-s19-candidate/cross-sector/check.json)).
- Seeds: the sector 73 random-track nulls take indices 1 (73-1-4, value 39523) and 10 (73-1-3, value 45280),
  passed as `qrng:docs/evidence/anu_qrng/draw-2026-12-21T032937Z.json#1` and `#10`; `inject73` reuses each index
  on purpose, since its power is measured against the follow-up's own null tracks (the same seed and usable members
  give the same draws), of
  [draw-2026-12-21T032937Z.json](../anu_qrng/draw-2026-12-21T032937Z.json); index 0 seeds the CCD 3 null and indices 2
  to 9 the fast-mover permutations. The empirical random-path normalization of the search keeps stage 3's seed, as the
  record's method names it part of the detector.

## Sector 19 check (exploratory)

The same search on the sector 19 cutout puts the candidate at forward rank 1 at (117, 1901): normalized score 3.98,
orbit halves 2.21 and 2.36, against a reversed maximum of 3.27 over the same window (113,690 trials, 213 s). The run
before the empty-bin fix gave 3.64 with orbit 1 at 0 ([prior-uniform-bins](blind-s19-candidate/cross-sector/19-1-4/prior-uniform-bins/)).
The score sits below stage 3's 7.08. Hypothesis: the family's midpoints span only a few pixels in sector 19, so the
window centres on the candidate and its flux enters the random-path null and the reversed tracks; the
Gaussian kernel and the cutout background differ from stage 3's ePSF and mosaic as well. In sector 59 the midpoints
span columns 1290 to 1634, where the candidate's sector 19 flux plays no part.

## Sector 59 search

212,656 distinct trials over the dilated midpoints, 224 s. R59, the largest reversed score over the same trials and
pixels, is 5.0046.

| Rank | Score | Column, row | Orbit 1, orbit 2 | Reversed rank, score |
|---|---|---|---|---|
| 1 | 5.2624 | 1364, 1573 | 3.29, 2.00 | 1, 5.0046 |
| 2 | 5.1408 | 1569, 1560 | 2.84, 2.44 | 2, 4.9931 |
| 3 | 5.0639 | 1518, 1532 | 3.27, 2.03 | 3, 4.9269 |
| 4 | 5.0157 | 1305, 1583 | 2.41, 2.22 | 4, 4.9012 |

Four forward peaks clear R59 by at most 0.26.

## Forward and reversed tails

The forward score exceeds the reversed score at every one of the 50 ranks in
[peaks-forward.tsv](blind-s19-candidate/cross-sector/59-1-4/peaks-forward.tsv) and
[peaks-reverse.tsv](blind-s19-candidate/cross-sector/59-1-4/peaks-reverse.tsv), by a median of 0.137, close to the
margin of the four peaks above R59. The reversed peaks draw on the sector's first orbit: their orbit-half scores differ
by a median of 0.82 toward the half that holds the original orbit 1, against 0.15 for the forward peaks. Hypothesis:
time reversal is not an exchangeable null in this cutout, through structure confined to orbit 1 (scattered light is
the usual source), so R59 sits low and the four peaks above it are what that shift alone produces. A frame-permutation
null, as the fast-mover record uses, or one paired forward and reversed pass that keeps every trial's score per pixel,
separates a shifted null from a forward population.

The full-CCD searches show no such shift. Under
[PREDICTIONS-forward-reverse-asymmetry.md](PREDICTIONS-forward-reverse-asymmetry.md), committed before the values were
read, the forward per-core maximum exceeds the reversed one in 36 of 64 cores of CCD 4 stage 3 (median difference
0.049, two-sided sign-test p 0.38) and in 27 of 64 cores of CCD 3 V2k30 (median -0.043, p 0.26): A-1 and A-2 hold, so
stage 3's R3 carries no general reversal bias and the candidate's margin over it keeps its meaning. The excess is
specific to the family search of the sector 59 cutout, and a difference in trial count does not produce it: the forward
and reversed passes search 212,656 and 212,648 distinct trials over the same 16,586 pixels
([trials.txt](blind-s19-candidate/cross-sector/59-1-4/trials.txt), `blind_s19_cross_search.py trials`).

## X-1: power

| Flux (e/s) | Recovered above R59 | Predicted |
|---|---|---|
| 0.72 | 11 of 16 | at least 12 of 16 |
| 0.36 | 1 of 16 | 2 to 12 of 16 |

X-1 fails at both fluxes, at 0.72 e/s by one injection. The 16 injections sit on evenly spaced members across the
family, all in one copy of the cube with its random-path null recomputed there, and the five misses at 0.72 e/s score
4.20 to 4.81. The simultaneous injections can lower recovery through the null and the 5 x 5 pixel search patch can
raise it; injections one at a time measure both effects.

## X-2: the sector 73 follow-up

For each peak above R59, the members whose sector 59 track passes within 1 px of the peak's track give their sector 73
tracks; the forced score along each is ranked against 1,000 random family-shaped tracks in the same cube. Where no member
passes within 1 px, the probe scores the single nearest member, a fallback outside the registered rule.

| Peak | Sector 73 CCD 4 | Sector 73 CCD 3 |
|---|---|---|
| 1 | no member on the cutout | no member on the cutout |
| 2 | 14 members, smallest single p 0.068, p73 0.951 | no member on the cutout |
| 3 | fallback member, p 0.040 | no member on the cutout |
| 4 | no member on the cutout | fallback member, p 0.206 |

Only peak 2 meets the registered rule, and its 14 members put its p73 floor at 14/1001 = 0.014, so X-2 could not fail
on it; peak 1, the strongest, has no sector 73 coverage; peaks 3 and 4 rest on fallback members, and on CCD 3, where
992 of the 1,000 null tracks are finite, the floor is 1/993, above 0.001. X-2 is not violated, and the data carry
more than the verdict: no member track of any peak reaches a single-track p below 0.040.

Follow-up power, measured after the first pass with `inject73` (16 evenly spaced members per flux, one copy of each
cube, the follow-up's own null;
[73-1-4](blind-s19-candidate/cross-sector/73-1-4/injections73-0.72-index1.tsv),
[73-1-3](blind-s19-candidate/cross-sector/73-1-3/injections73-0.72-index10.tsv) and their 0.36 e/s files):

| Flux (e/s) | 73-1-4: above every null track | p at or below 0.01 | 73-1-3: above every null track | p at or below 0.01 |
|---|---|---|---|---|
| 0.72 | 4 of 16 | 8 of 16 | 2 of 16 | 5 of 16 |
| 0.36 | 0 of 16 | 0 of 16 | 2 of 16 | 3 of 16 |
| 0 | 0 of 16 | 0 of 16 | 0 of 16 | 1 of 16 |

With no injection the same 32 tracks give one p at or below 0.01, near the 0.32 a uniform null expects
([73-1-4](blind-s19-candidate/cross-sector/73-1-4/injections73-0-index1.tsv),
[73-1-3](blind-s19-candidate/cross-sector/73-1-3/injections73-0-index10.tsv)). The two 73-1-3 members that reach the
floor at both fluxes, 249544 and 265908, score p 0.34 and 0.21 without injection, so the injected flux, not a source
already on those tracks, carries their floor hits. That one uninjected hit, member 549036 on 73-1-3 at p 0.009, also
counts in the 73-1-3 "p at or below 0.01" column at 0.36 and 0.72 e/s (p 0.005 and 0.004 there), so those counts hold
one pre-existing hit. A body at 0.72 e/s reaches the registered standard on one sector 73 track a quarter of the time on CCD 4 and never on
CCD 3; at the candidate's 0.5 to 0.65 e/s the follow-up confirms less often still. The sector 73 cutouts therefore test
the candidate weakly whatever the sector 59 step finds.

## Bound

Between 0.36 and 0.72 e/s the sector 59 recovery rises from 1 of 16 to 11 of 16; a straight line through the two
points crosses one half near 0.61 e/s (two points, an interval rather than a fit; 11 of 16 alone spans about 0.41 to
0.89 at 95 percent). Stage 3's grid injections put the candidate at about 0.5 to 0.65 e/s, where the line gives a
sector 59 recovery of about 0.3 to 0.57, before the Eddington correction (WD81's matched-copy flux runs 1.57 times its
photometric flux) lowers it further. The observed event is that sector 59 produced peaks above R59 and sector 73
confirmed none. A real body would pass both steps with probability at most about 0.57 x 0.25 = 0.14 (the sector 59
recovery at 0.65 e/s times the CCD 4 follow-up power at 0.72 e/s, both upper ends), so the outcome multiplies the odds
that the candidate is real by at least about 0.86 (inference from two sector 59 injection points and one sector 73
power point). The test barely moves the candidate's odds.

## What would decide

- A joint stack: summing each member's normalized score over sectors 59 and 73 along its own tracks, with one trial
  factor for the family, gains up to about the square root of two in signal to noise over the sequential threshold and
  follow-up, which spends sector 73 on three peaks only.
- More sectors: a tess-point census of the family after sector 73 names the later sectors that hold it on silicon.
- A calibrated sector 59 null: the frame-permutation or paired test of the tails above, before any threshold built on
  time reversal is reused here.
- Injections one at a time into sector 59 settle whether X-1 fails by one injection or by more.

## Neighbour rule correction

The build's check reported 57 of 1,938,422 members without a neighbour within 1 px (the `failing` entries of the
`provenance.json` files here, kept as written). Each of the 57 has its companion within 0.762 to 0.777 px at every bin
the member's mask covers ([failing-members-masked-gaps.tsv](blind-s19-candidate/cross-sector/failing-members-masked-gaps.tsv)),
so the rule holds for all members: measured on the workstation from the stored pixels and from raw tracks recomputed
for the 210,475 members whose companion has a bin stored as NaN, the largest companion gap is 0.897 px.

The check searched a k-d tree over four anchor bins per cutout without the mask. The 57 are corner members of the
parameter cube (distance 31.50 to 31.57 au, radial fraction -0.996 to -0.981 of the bound, east offset +0.44 to +0.50
step, read from family.npz on the workstation; the table holds the gaps alone) that lie 494 to 504 px off the sector 73
CCD 3 cutout at its first bin; there the companion gap is 1.001 to 1.045 px, past the
1.0 px search radius, so the search returned no candidate. `neighbour_ok` now tests the companion first on the member's
masked bins and searches only for the members that test leaves open
(tests/test_tess_blind_s19_cross_data.py: the partner tests fail on the old check, which lacks the argument, and the
search-alone test records the old behavior). The stored family is unchanged; a rebuild would rewrite the provenance
counts.
