# Review record: disks fitted with the inclination held

| # | Finding of the first reader (agy, Neon high, on e1a55cca9) | Disposition |
| --- | --- | --- |
| 1 | The solver's flag misses fits that stop short of a wall; item M fails | Fixed in 1e0e6e892 and af0b56986: a bound counts within 1e-5 of the range, for the free fits too; M reads 13 and fails |
| 2 | The drawn fit weighs stars and gas unequally | Boundary: the README now claims no more than the counts; the noise area and the width are listed as assumptions |
| 3 | Extreme gas pixels, not the inclination, drive some disagreements | Fixed in af0b56986: two damped arms on all 40; four galaxies come in and two leave |
| 4 | A held inclination counts as a bound; a negative width passes; a wrong width passes the test | Fixed in 1e0e6e892, with a test that balances the misfit slope against the Gaussian term |
| 4b | The thick-disk formula raises outside its domain; two spare transforms a slope; the order of an internal argument | Boundary: raising is right for such a ratio, the spare slope costs time alone, and no other caller exists |
| 5 | Wording: "bounds that stay", "clean disks", the arm of item Q | Fixed in af0b56986 |
| 5b | Item Q accepts random angles | Fixed in af0b56986: the README says a random angle gives the same |
| 5c | A free fit can stop in a local minimum | Boundary: stated in the README with its count |

| # | Finding of the second reader (opencode, deepseek-v4.1-flash high, on af0b56986) | Disposition |
| --- | --- | --- |
| 1 | L and M turn on the threshold of a bound: 9 of 15 or 10 of 16, and 7, 8 or 13 | Fixed: the README and the record give the count at six thresholds and both sets; L stays on its registered 15 |
| 2 | The solver's flag takes xtol, 1e-6, not 1e-10 | Fixed in 669fadd67, checked in SciPy trf.py line 408; the prediction carries a correction |
| 3 | The threshold was set after the held fits were read | Fixed: the README calls item M a recount |
| 4 | The refusals of a negative width and of a damped drawn fit are untested | Fixed in 669fadd67 |
| 4b | The constants of the arms are untested | Boundary: they are stated assumptions, and the record prints with them |
| 5 | "Extreme pixels decide" is a hypothesis while the 10 km/s and the loss act together | Fixed in 669fadd67: each alone, 31 and 32 of 40; the README states the margin of one galaxy |
| 5b | The prediction's reading of item S contradicts four gained galaxies | Fixed: corrected in the second addendum |
| 6 | The drawn arm changes two things at once | Fixed: the README says so |
| 7 | "About a third of the run" for the spare slope is unmeasured | Accepted: the reader's own estimate is 15 percent of the slope work |
| 8 | A fresh sample would test more | Boundary: listed as a limit |

## Rulings of the last reader (the Advisor, on the head after the second reader)

Every disposition above stands except where a row here changes it.

| Finding | Ruling |
| --- | --- |
| Item M (first reader 1, second reader 1 to 3) | The disposition was incomplete: M fails at 1e-5, chosen after the read, and holds at 1e-6. The README now says that it turns on the threshold |
| The noise area reads the pixel along one axis | Refuted: the first reader measured 0.500000 arcsec on all 40 maps |
| A test fits a smeared model to an unsmeared disk | Boundary: the test checks the balance of the Gaussian term, which holds for any misfit |
| Item P tries 10 degrees one way, on disks used before | Boundary: the README limits it to the geometry |
| Item Q names no lower bound among what counts against it | Accepted: a random angle passes Q, and the README says so |
| A drawn value outside 5 to 85 degrees cannot start | Boundary: the solver refuses it, and the 40 values lie between 35 and 65 degrees |
| The bound count is tested on two of its parameters | Fixed: the turnover radius has three cases |
| A free fit can stop in a local minimum | Reworded: at least one free fit |
