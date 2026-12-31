# One score from peak height and blur width

The T3 brief challenges nine claims before the unread sector 86 maps are opened: the source of the weight and the cutoffs, the fairness of the comparison, the verdict rule, the block
bootstrap, the places and the known bodies, the reading of bare and planted maps, the width as an artifact, the guards and the predictions. The three passes and the ruling that follow end before the first new map is read. The fourth pass reads the result.

## First independent pass

Gemini Neon high reads 7e487b51d and reruns the fit, permutations and drifts. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| Sources near 3 px raise the control maps of the map rule | Fixed in 20f5e8959. Sources lie within 2 px. |
| Narrow sources overstate the gain | Partly fixed in 20f5e8959: score and verdict rest on a star-like source. **Open limit:** it reads the same median width as the Gaussian, 0.85 px, so the loss of the gain at 0.1 px more stays possible for real bodies. The record states it. |
| Blocks narrower than the reach of a place | Fixed in 20f5e8959. Every side is 240 px, and the outermost of three shapes counts. |
| A frozen cutoff hides a real gain under a drift of the heights | Fixed in 20f5e8959. The verdict uses matched cutoffs, and the frozen one is a statement of its own. |
| Paths of nearer bodies approximated | Fixed in 20f5e8959. JPL paths through the sector replace the scaling. |
| Bare maps counted twice at equal height; free fluxes, bands, seeds and directory; a width that is not finite; size of the strip | Fixed in 20f5e8959. |
| Unstated choices of the fit; width and spread at fixed height; the wording on white noise; no link from docs/README.md | Fixed in 20f5e8959. |
| Widths stop at 0.60 px; a linear filter may do as well | Boundary. The width is that of the earlier record, and a second score adds a choice. |

## Second independent pass

DeepSeek V4.1 Flash high reads 20f5e8959. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| The record calls the fitted stars recovered, and the code takes all found ones | Fixed in 28e310335, in the record. The score stays. |
| The gain ends at 0.1 px of added width; the star profile has no record | Fixed in 28e310335: the counts stand in the record, and star-profile.json holds 55 stars. |
| Blocks of whole columns and rows split at coordinate zero | Confirmed and fixed in 28e310335, with a test. |
| A crash leaves no mark, the fit can overwrite, missing places and failed Gaussians go uncounted | Fixed in 28e310335. |
| Height floor, pairing, width ceiling and noise flux unstated | Fixed in 28e310335. |
| A ratio of zero to zero reads as infinite | Fixed in 28e310335. |

## Third independent pass

Mistral 5 Flash at max reads d0b7922c9 on a brief of three claims. Three earlier runs on the full brief ended without a report. Two claims hold. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| The place lists can be written anew once a band is open | Fixed in 6bbd50372. The command refuses, and the judgment compares each list with the digest of its opening. |
| The seeds are constants of the code | Fixed in 6bbd50372. A test holds them to the registered ones. |

## Advisor ruling

The Advisor reads dc835414a with the first two passes. Ruling: the design stands, and the new bands wait for these items.

| Item | Disposition and evidence |
|---|---|
| Run the path of the new bands on a fabricated strip | Done. It showed that infinite ratios stop the writing of the verdict; fixed in d0b7922c9. |
| Compare the two hosts | Done. The rehearsal is equal byte for byte. |
| A verdict withheld for failures spends the maps | Fixed in d0b7922c9. A failed place counts against the joint score. |
| A rule for a crash; few column and row blocks | Stated in d0b7922c9. |
| Relabel the narrow sources as an open limit | Done in d0b7922c9 and above. |

## Fourth independent pass, on the result

DeepSeek V4.1 Flash high reads 70710ea25 and counts the false passes again from the tables with its own code: 224, 314 and 134 matched, 300 and 113 frozen, all equal to the record. The change of the script
after the read touches nothing that the verdict computes. Its worktree remains clean. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1, the white-noise sources are fainter, so the page may not conclude that the sky makes the difference | Premise confirmed (median height 3.45 against 3.66), alternative not supported. In four bins of height, for the same Gaussians, the chance is 0.21 to 0.25 on the sky and 0.45 to 0.60 on white noise (`descriptive.json`). The page states both, and the wrong comment of the script is corrected. |
| 2, the answer is too strong on the width of real sources, and 2018 PO175 fails by height alone too | Fixed. The answer calls the gain one for planted stars, says that the added width keeps the height, and says that the map rule passes 2018 PO175 where the joint score does not. |
| 3, the short test misses flags, seeds and one height | Fixed. It compares every field but the ends of the intervals, and derives the conditions from the retained ends. |
| 4, the end 0.4949 is printed as 0.50 | Fixed. |
| 5, the check does not recompute every number of the page | Fixed. The page names the four records. |
| 6, the exact track, the fixed narrow profile, structure fixed on the sky and a linear filter are not named | Fixed. Track and profile are the same in the white-noise run and give no gain there; the other two are named as open. |

## Advisor ruling on the result

The Advisor reads c0c4b9236 with the fourth pass. Ruling: the verdict and the eleven prediction verdicts stand, and six items precede the hosted round.

| Item | Disposition and evidence |
|---|---|
| Did a merge change the code that the reading imports? | No. Between 6bbd50372 and the head the script itself is the only changed Python file of the evidence directory and the package; every other one is new. |
| The bins compare stars on the sky with Gaussians on white noise | Fixed. Both sides hold 0.80 px Gaussians, and the white-noise boxes pass through the same reading. |
| The median heights have no record | Fixed. They stand in `descriptive.json`. |
| Tables made after the verdict are exploratory; "refuted" is too strong; the use of a rule is a decision | Fixed in the page and above. |
| Run the full check of the seed sums, change the retained flags against the short test, lint with the pinned tools | Done. 0 rows unread; 8 of 8 changed records are caught and the unchanged one passes; lint and types pass. |
| The text of the pull request and this record | Done. |

## Hosted Codex round

Codex reads fbba10a4c and posts two findings.

| Finding | Disposition and evidence |
|---|---|
| The strip is scanned for finite pixels before the mark is written | Confirmed and fixed. The mark comes first, with a test that it stands when the strip fails to load. Each band was opened once, and the scan returns only which bins hold a pixel, so the read is unaffected; the page states it. |
| The bootstrap replicates run serially | Confirmed and fixed. The draws are made first and mapped through parallel.py; verdict.json comes out byte for byte the same. |
