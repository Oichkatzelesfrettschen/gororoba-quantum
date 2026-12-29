# Reconciliation: the two-sector linker, the efficiency fit, the score split and the read between members

## First reader (agy, Gemini Neon high, on `5763d6966`)

| Finding | Disposition |
|---|---|
| `link` walks to refused orbits and returns none where an allowed one lies under the level; the 0.909 of sector 20 is its fault | survives, found by a separate grid search of the author at the same time: the search is rewritten, every count run again (0.970), and compared with a denser search on 2,499 pairs; the first counts are kept |
| None of the 38 bodies lies on a detector in sector 20 | survives: recomputed with the pointing model (28, 0, 17 and 24 of 38) and stated under Limits |
| The score split mixes two normalizations of the S/N; one bin makes the difference in sector 104 | survives: recomputed (0.620 for the signal, 0.948 without the bin); the split takes one flux unit and the passage is rewritten |
| Two false lists on one patch of sky understate chance links; lists repeat pixels | survives: a second set moves the list on by the bodies' median motion and holds one entry a pixel; it gives 3.4e-4 and 7.4e-4, against 2.6e-4 and 4.0e-4 |
| The V magnitude belongs to a measured flux and is applied to an injected one; the throughput of 0.76 is unmentioned | survives: the V scale is dropped and the throughput stated |
| Eight injections of column 85 have no segment | survives as a limit: they stay in the counts, as the prediction fixed the 256, and the record says so |
| Ten mutations of the solver pass its tests | survives: tests against a numerical integration, the Horizons tracks, two formerly missed pairs, a second scatter and `reach`. Replayed on the last reviewer's word, five of the ten still passed; with tighter bounds on the Horizons motions, a straight track and a fast body all ten fail |
| Errors come from bright bodies on whole pixels, ignore the turn of the detector, and depend on the pairing of errors | survives: pairings 1 and 37 are run (0.974 in both), the rest is under Limits |
| Orbits beyond 1,000 au, poles and orbits far inside 15 au | boundary: stated in the module and the record |
| A cited integration of 24 orbits is not in the tree | survives: replaced by a test |

## Second reader (`opencode-go/deepseek-v4.1-flash`, high, on `35b9f3402`)

| Finding | Disposition |
|---|---|
| "At most 1 in 2,500" leaves out the 1 in 1,300 of the displaced list, and the scatter is not beside the share | survives: both are in the opening paragraph |
| "Usable" is oversold for a field that sector 20 sees | survives: the opening says what the verdict covers; the rule of the record itself stands |
| The loss at 0.56 is laid to errors of place, which are zero in 254 of 255 rows; the numbers have no retained command | survives: it is the unknown place within a pixel; `parts` retains the numbers |
| The hypothesis that the limits fix the radial speed is untested | survives: without the limits the share rises from 0.636 to 0.673 only and half of the fits run to the bound on speed, so the arc hardly measures it; the hypothesis is withdrawn for that statement |
| The read between members is stated for families looser than the stand-ins | survives: the opening and the reading name the 0.13 px and the real family |
| Displaced reads and the pairing of errors can be broken without a failing test | survives: both commands run in tests with stand-ins for the card, the retained sets are compared with the code in name and size, and a test reads the error of the second sector at each pairing |
| A residual summed over 64 injections is given as one of a cell | survives: the largest cell residual is 3.3 of 16; the reader's 2.8 is the largest shortfall alone |
| Half recovery on CCD 4 lies just outside the injected range | survives: stated |
| A reviewer's grid is cited without its script | survives: the sentence is removed |
| Table tests recompute with the function they test | boundary: they guard the retained file; the functions have tests of their own |

## Last reviewer (the Advisor, from a fresh session with a packet, on `8291bac19`): proceed after fixes

No disposition is reversed.

| Finding | Disposition |
|---|---|
| The score passage quotes only the kind of score in which Huber wins without the bin | survives: 0.931 in flux and the fall of the scatter part to 0.982 are stated, with the published ratios of sectors 39 and 66 |
| "Judged against a denser search, not against the predictions" is not the order of events | survives: the record gives the order (a plain grid on every eleventh sector 20 pair, the counts, the denser search), says that SL-1 was in view and that the range of inward speeds grew, and gives the reason SL-1 is safe: a pair links only on an allowed orbit found, so a fault can only lower a count |
| By the same reason the chance counts are lower bounds; "far above the level" is more than the table shows | survives: both stated |
| 33 of 44,308 is close to the bound of SL-3 | survives: stated |
| "Do not come from an unfair rank" is wider than BM-3; "the formula" is not given | survives: narrowed, and the formula is given |
| Detector counts, latitudes and the largest cell residual have no command | survives: the residual is a column of the table; the others are labeled as computed apart |
| The solver has no second route in the tree | survives: `grid` finds none of the 289 unlinked sector 20 pairs, none of 934 false pairs without a link, and all 317 sampled pairs with one |
| The status of `check` is missing | survives: it returned the retained text on `35b9f3402`; the head since adds commands and an option that is off, and gives the same sets and the same links on a sample |
| The mutations were not replayed | survives: see the first table |
| The records do not support sector 20 as a target for linking | survives: it goes into the question on the next download |

## Hosted round (Codex, on `6d6294566`)

| Finding | Disposition |
|---|---|
| A displaced place without a rank counts as one that is not low | survives: `report` refuses a table with a value that is not finite, with a test; the retained tables hold none |
| The score split fits its tracks one after another | survives: the four runs go through `parallel.ordered_map`; the table is the same |
