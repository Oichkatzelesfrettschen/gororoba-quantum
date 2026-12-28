# Review record: sky thresholds, repeat errors and three record types

First reader: agy, Neon high, on cb5361d64. Each finding was tested against the source.

## Optical analyzer

| No. | Finding | Disposition |
|---|---|---|
| Claim 1, defect 3 | Flagged fibers set thresholds; "first table" | Fixed in `845289fa7`; pixels keep their weight, the fiber leaves the calibration |
| Claim 2 | Shared sky position | Fixed in `9b65bf1d7`; first test reads 2 of 999 without it |
| Claim 2 | Fibers of a plate not independent | Boundary: stated in README |
| Claim 3 | Errors confirmed | No change; under new thresholds 133 of 197 star pairs lie within one error |
| Claim 6 | Replay confirmed | Both evaluations rerun, files identical |
| 5 | Capability table; 210 pixels | Fixed in `845289fa7`; 191.5 now written by the script (`4a048f9b9`) |
| 6a | 15 of 29 bits | Fixed in `4a048f9b9`: all 26 named bits |
| 6a | Bits 8 and 9 | Boundary: absent from the 380 files, untested |
| 6b | Quasar tails | Fixed in `845289fa7` |
| 6e | Missing objects | Fixed in `9b65bf1d7` (`file-facts.tsv`); 13 files name none, position decides |
| Audit | 2.2 against 2.25 | Boundary: recorded prediction keeps its bytes |
| Test: mask bits | Bit 7, bits 29 to 31 | Refuted for bit 7: the old test already pinned it as kept. High bits added in `845289fa7`; bit-7 mutant fails |
| Test: offset sign | Low redshift only | Fixed in `845289fa7`; additive mutant fails |
| Test: replay | Reads tables only | Fixed in `845289fa7` on a synthetic file; reversed-flux mutant fails. Boundary: real files stay outside git |
| Test: noise draws | Star only, no floor | Fixed in `845289fa7`; floor mutant fails in all three classes |

## Radio, counts and reflectance records

| # | Finding | Disposition |
| --- | --- | --- |
| Claim 4 | Radio record: two code or script bugs | Fixed in 0d829102a |
| Claim 5 | Counts accept negative models | Fixed in b45f46420 |
| Defect 1 | Negative model clamped and accepted | Fixed in b45f46420; 146 of 457 reproduced, now refused |
| Defect 2 | Planted velocity shifted, miss blamed on noise | Fixed in 0d829102a; offset -5.35 km/s reproduced |
| 2a README line | Miss attributed to noise alone | Fixed in 0d829102a and f132d5cdd |
| Defect 4 | Edge-channel error matrix | Fixed in 0d829102a |
| Defect 6c | Energy-ratio wording | Fixed in b45f46420 and f132d5cdd; E1 stays failed |
| Defect 6d | Analog flux error ignored | Fixed in b45f46420 |
| Defect 6d | Negative continuum accepted | Fixed in b45f46420 |
| Test | Convention test accepts the planting bug | Fixed in 0d829102a |
| Test | Only barycentric and LSRK frames tested; relativistic untested | Fixed in 0d829102a |
| Test | Only an interior channel masked | Fixed in 0d829102a |
| Test | White-noise control omitted | Fixed in 0d829102a |
| Test | Width bias untested | Boundary: no prediction bounds it (radio README) |
| Test | Correlation past 8 lags | Boundary: median factor 3.18 against true 3.46 (radio README) |
| Test | Catalog test asserts HIPASS only | Fixed in 0d829102a |
| Test | Cash checked on one draw | Fixed in b45f46420 |
| Test | xfail hides energy-error degradation | Fixed in b45f46420: pull-width test; xfail kept |
| Test | Negative model passes coverage; no line-energy defect | Fixed in b45f46420 (refusal test, C4) |
| Test | R2 and R3 never test the band fit | Fixed in b45f46420 (R4, R5) |

## Second reader

opencode, deepseek-v4.1-flash at high effort, on the head that answers the first reader. Its verdict was to fix first.

| Finding | Disposition |
| --- | --- |
| 299 of 300 fresh low-signal spectra lie on plates read before | Confirmed and stated in the README; items S to U test new spectra and objects, not new plates |
| Positions between fresh files, and between fresh spectra and earlier sky, are unchecked | Fixed: the test now covers both, and none coincide |
| The first fresh row matches itself in that test | Refuted: that line shows that the match can fire |
| 0 of 1,100 on 36 plates bounds the rate weakly | Boundary: the README says so |
| The recorded prediction says 1,077 fibers | Boundary: it is an estimate made before the rows were chosen, and keeps its bytes |
| The flag count leaves out 200 development sky fibers | Fixed |
| A negative object flux error is accepted | Fixed, with a refusal test |
| Two sky-residual bits do drop a pixel | Boundary: they are bits of the record's sky group, as the README's rule states |
| Several tests accept some wrong code | Boundary: the retained tables are replayed against the same code, and those listed are single-case tests; no wrong result was shown |
| Repeat pairs measure repeatability and not absolute accuracy | Boundary: the README says so |
