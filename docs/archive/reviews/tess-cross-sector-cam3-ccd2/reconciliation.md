# Review reconciliation: the cross-sector read of the camera 3 CCD 2 peak

Tier T3. The brief is the one the third reader received, with paths made repository-relative; it carries the
dispositions of the first two readers. No sector 20 pixel was requested before these reads ended.

## First reader: agy, Neon high, on `293e0ccf9`

| # | Finding | Disposition |
|---|---|---|
| 1 | `inject` lays all 16 injections inside a patch of 2 by 4 px, so the power count is one event | Fixed: `inject1` injects one track per copy of the cube at 16 displaced places. |
| 2 | The random-track null of the 9 by 7 search window takes most of its weight from four corner pixels and contains the source | Fixed: the read is a forced read of the bundle, ranked among the same statistic at every integer offset up to 24 px. |
| 3 | The outcomes overlap and say nothing for a missing score | Fixed: four ordered outcomes, the first that applies, with `outcome` as their code. |
| 4 | `fetch_tile` rebinds the requested size to the archive byte count, which changes tile metadata for the first candidate | Fixed in `525962871`, with a test that fails before. |
| 5 | The shifted searches at 20 rows share the matched filter's footprint with the unshifted one | Fixed: the `shifted` command is removed; the offsets of the forced read stand outside an exclusion. |
| 6 | The record says every offset is bound where `bound` shows that some offset is | Fixed: the record gives both intervals. |
| 7 | An option written without a value is ignored | Fixed: the command line rejects it; no tracked invocation uses one. |

## Second reader: opencode, DeepSeek high (free seat), on `4ffaa80f7`

| # | Finding | Disposition |
|---|---|---|
| 1 | No outcome for a rank that is not finite | Fixed: `outcome` is total, and such a read is unread. |
| 2 | The exclusion follows the members' midpoints and not the pixels they stack | Fixed: the largest spread of the stacked pixels in one bin. |
| 3 | The saved family holds members without a neighbor within 1 px | Boundary: the tool records the count that meets the rule, and the record states that a gap lowers power and leaves the rank. |
| 4 | `inject1` measures 16 member tracks at 16 places, not the family | Fixed in the text: the rates are an upper estimate for a body elsewhere in the family. |
| 5 | Exchangeability of the places is assumed; the normalization pools over a box wider than the cutout | Fixed in the text: the rank is a screen and not a calibrated false-alarm probability; the ring table reports the scores by distance. |
| 6 | A midpoint on the border scores differently in the two code paths | Fixed: `interior`; a border midpoint has no score. |
| 7 | The footprint comes from 625 grid points at daily times and is stated as exact | Fixed in the text: the grid samples the family, and the result states the members with a track on every bin. |

## Third reader: opencode, DeepSeek high (paid seat), on `e5568d97f`

| # | Finding | Disposition |
|---|---|---|
| 1 | The one request of 126 by 77 px exceeds the module's stated 84 px, and a short return passes | Fixed: the service documents a limit of 10,000 px of area, and a cutout of 70 by 142 px was served in one request on 2026-12-25; the tool checks the area and refuses a returned cutout of another size. |
| 2 | The exclusion leaves out the kernel's reach, and the reversed pass uses the forward spread | Fixed: 2 px for the kernel (response 8e-7 at 6 px), and the spread of the trials of the pass read. |
| 3 | The record names sectors 25, 26 and 40 from a census that no tracked file holds | Fixed: further sectors come from a census run then. |
| 4 | The record promises a refinement and reports that the code lacks | Fixed: the text describes the one lattice pass, and `forced` writes the members with a track on every bin and the count of trials. |
| 5 | The rehearsal numbers follow from no tracked file | Fixed: `blind_s19_cross_standin.py` and the tables under `blind-s19-cam3-ccd2/sector20-rehearsal/`. |
| 6 | `bundle_best` drops a midpoint outside the frame at the places where an offset brings it back | Fixed, with a test. |
| - | The two-sided bands of the power prediction fail on a better result; the noise prediction is nearly certain; the reversed pass has no uninjected count | Fixed: one-sided bounds, the stated weight of the noise prediction, and reversed ranks of the 16 uninjected places. |

## Hosted round: Codex, on `e1b767837`

| # | Finding | Disposition |
|---|---|---|
| 1 | `forced` accepts a control table of fewer than 16 places, or one with a rank that is not finite, as the full calibration | Fixed in `a3a554066`: `plain_controls` requires every place once with a finite rank in both directions, and an incomplete table leaves the read unread. |
| 2 | The bound scan loops serially over 441 offsets | Fixed in `a3a554066`: one array call (124 ms for the 21 by 21 grid over 2,001 distances), with the same printed intervals. |

No outside reader read `a3a554066`.

## Advisor

Read `b5441fba7` and `949d85ee5`. Verdicts acted on:

| # | Verdict | Action |
|---|---|---|
| 1 | No request before the code at head has run on the card | The rehearsal ran at each later head. |
| 2 | Rehearse on a bundle shaped like sector 20; restate the power prediction if 0.40 e/s recovers under 12 of 16 | It recovers 10 and 8 of 16; the prediction is restated. |
| 3 | The claim that the read takes no random draw is false | Fixed: the normalization uses the engine's fixed seed, and the record names it. |
| 4 | The first candidate's equality was shown on one path only | `trial` on the first candidate prints the same lines at this head as on main, apart from elapsed times. |
| 5 | The stand-in of 675 members has 664 trials, so the trial count has not saturated | A stand-in of 8,575 members (6,836 trials) recovers 13 and 10 of 16 at 0.50 and 0.40 e/s, no fewer than the 675-member bundle on the same window; the prediction stands. |
| 6 | The source of the 84 px statement was not traced | 84 px is the tile size of earlier fetches; no larger request was refused in any retained log. A status 400 on the one request reads as unread and leaves the request spent. |
| 7 | The own-place score of 3.78 was measured by earlier code | Rerun at head as `anchor-row135`: 3.776, p 0.002 among 2,040 places. |

Open: the exchangeability of the family's place with the other places of one cutout is a hypothesis; the dense
family of the real read has more distinct trials than any stand-in.
