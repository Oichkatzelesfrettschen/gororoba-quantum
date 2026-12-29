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
| Ten mutations of the solver pass its tests | survives: tests against a numerical integration, the Horizons tracks, two formerly missed pairs, a second scatter and `reach` |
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
| Displaced reads and the pairing of errors can be broken without a failing test | survives: both commands run in tests with stand-ins for the card, and the retained sets are compared with the code |
| A residual summed over 64 injections is given as one of a cell | survives: the largest cell residual is 3.3 of 16; the reader's 2.8 is the largest shortfall alone |
| Half recovery on CCD 4 lies just outside the injected range | survives: stated |
| A reviewer's grid is cited without its script | survives: the sentence is removed |
| Table tests recompute with the function they test | boundary: they guard the retained file; the functions have tests of their own |
