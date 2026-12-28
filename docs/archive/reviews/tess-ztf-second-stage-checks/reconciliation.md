# Reconciliation: checks 2 to 5 of the ZTF second stage

## First reader (agy, Gemini Neon high, on `619f1a19e`)

Each finding was recomputed from the tracked tables before it changed anything.

| Finding | Disposition |
|---|---|
| A pool standardized with its own cells passes noise too often | survives: exact rates for normal cells are in `checks.txt` (0.45 and 0.11 against 0.05); the design leaves each cell out |
| The standard error assumed normal cells | survives: it now takes the cells' own skew and kurtosis, 1.7 to 1.8 percent at 80 cells |
| The 6 to 7 percent range for 80 cells came from overlapping blocks | survives: withdrawn |
| The predictor reads 1.1 mag deep at the far orbits, where 166 of 264 images share a night | survives: a night weighs as six images at most, from the measured spread; the predictions were revised before a depth was computed |
| The first place of CCD 4 was already stacked and read as noise | survives: stated, and used as a second control |
| Cutout bytes counted the forward track alone against quadrants of both | survives: both senses counted; one size costs more than quadrants at both stacked places; prediction D-3 withdrawn |
| The family was cut at 60 au for places just below it | survives: 27 families rebuilt with a range relative to the trial distance |
| The control at 36.3 au need not give the image count of a path at 39 au | survives: 98 images against 99; the control is restated |
| The cutout left out the tilt of the quadrants | survives: 3.4 degrees added |
| Two places of CCD 4 are sidelobes of 2003 VS2 | survives: named in the results; the rule, fixed before the count, stays |
| The control field keeps more cells on 2007 XV50 | survives: tracks rebuilt, seven cells dropped; the distances rise to 0.128 and 0.137 |
| `truncated` read every statistic and passed over a missing pair | survives: fixed, with a test |
| Lines of the design that the results overtook; `size` asked for a work directory | survives: fixed |
| The reversed pair of check 2 took 0.05 / 3 | boundary: 0.148 lies below the 0.05 value, 0.213, as well |
| A TESS-side flag for fixed sources is not computed | boundary: the design asks it of the stack's own prediction record |

The run's exit status was 5: other sessions added worktrees and branches to the shared repository while it ran. The
reviewed worktree itself was unchanged.

## Second reader (`opencode-go/deepseek-v4.1-flash`, high, on `7af73ce60`)

| Finding | Disposition |
|---|---|
| D-1 follows from tracked tables, so it predicts nothing | survives: named a control on the archive's answer |
| D-1 misstates the distance behind the far table | refuted: 264 is the count of the tracked table's images that hold the path at 77.812 au, recomputed so; the table was built at 78.0 |
| The bar 10.2 is not the highest of the four stacks | survives: 10.4, before a depth was computed |
| The cap was per filter, the stack's weighting per night | survives: both filters together, with a test |
| 7.7 and 6.1 sd come from an unretained simulation | survives: 7.7 and the 0.05 mag are withdrawn; 6.1 is labeled where the bar uses it |
| The seven dropped cells have no tracked derivation | survives: `control` stage and `control-cells.tsv`; the exclusion reads that table |
| Images near a quadrant's edge count in full | boundary: the four stacks were held against the predictor with the same rule; stated in the record |
| Stale sentences in the README, the design and the results | survives: fixed |
| Check 4's figures could pass for a measurement | survives: labeled a sensitivity |

## Advisor seat, first try (on `e6590fbd2`)

A fresh session called the Advisor, which timed out without a ruling. The session's own reading, recomputed here:

| Finding | Disposition |
|---|---|
| The byte table priced the CCD 3 body at the median displacement | survives: both rows recomputed at their own displacements and dates; one size costs more than quadrants, by date saves 11 and 26 percent |
| The stack divides a night by its spread for two fields alone | survives: noted in the predictions |
| D-2 states no basis for 95 | survives: the margin is stated; the number stays |
| D-1 fails on a set of images and the code compared none | survives: `control_sets` |
| The cap is untested between 8 and 165 images a night | survives: stated |

## Advisor seat, second try (on `1418a0deb`)

A copy of the working session with its whole conversation started without the tool, so no ruling exists. Its own reading:

| Finding | Disposition |
|---|---|
| The record promises the count at 10.2 and the code gives none | survives: `depth` prints it |
| The CCD 3 body has 217 arcsec in one table and 285 in another | survives: two reference distances, stated |
| A disposition above still said that one size saves nothing | survives: corrected |

## Last reviewer: the Advisor on Fable 5.2 (on `17bbcfa7d`)

A fresh session read a packet of the whole working session with the findings and called the Advisor. It confirmed
every disposition but one, and ruled "proceed after fixes".

| Finding | Disposition |
|---|---|
| The refuted row on the far table rests on a scratch count | survives: `depth` rehearsed on that table gives 221 r and 43 g, none alone on either side |
| "Restores 0.05" is not computed | survives: worded as an argument |
| Two of the 119 places were known to be in reach | survives: stated; D-2 rests on 117 |
| An image count may have been read from a new table before the first revision | refuted: the scratch script read the tracked table; the one attempt on a new table failed for want of the file |
| The bars behind 10.4 have no tracked derivation | survives: four lines of `checks.txt`; 6.1 stays unretained and says so |
| `depth` could not be rehearsed, and a partial `box` rewrote a tracked table | survives: both fixed, rehearsal run |
| `depth` printed less than the record promises | survives: filter split, three rules, exit 1 on a difference |
| The forward deficit went without comment | survives: stated as an anomaly with one hypothesis |
| The cap is one of several laws that fit | survives: stated; the calling session's caution on "errs shallow" is followed |
| Two small biases of the byte table | survives: stated as limits |
| A long line; unread checks; an incomplete record | survives: fixed |

## Read state

No outside reader but the Advisor and the hosted round read the commits after `7af73ce60`, and none read the commit
that resolves the hosted round.

## Hosted round (Codex, on `f5d237d68`)

| Finding | Disposition |
|---|---|
| A test replayed every retained table, and the nightly run would repeat it | survives: the replay is the on-demand gate `core-tess-ztf-second-stage` |
| The depth of each place ran in a serial loop | survives: `parallel.ordered_map` for it and for the control's 81 tracks; identical output |
