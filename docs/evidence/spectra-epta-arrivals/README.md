# The EPTA release read by PINT

**[epta.py](../../../gororoba_quantum/spectra/epta.py) returns the published timing of the second EPTA release (Zenodo [8300645](https://zenodo.org/records/8300645), CC-BY-4.0).** On `DR2new` the arrivals of all 25 pulsars are the published number, the scatter of the residuals lies within 10 percent of the published one in 24, mostly within half a percent, and the parameters move by 0.03 published errors in the median. With the noise files of the release the chi-square for each degree of freedom is between 0.8 and 1.2 in all 25. The release reaches 24 years where the NANOGrav files reach 16, so it can test what those leave open.

## What PINT lacks

The release is written for TEMPO2. PINT converts its models from TCB to TDB, which earlier notes took for the obstacle. What fails is the reading of the arrival files:

| In the files | Meaning | Without it |
|---|---|---|
| `C../data/...`, or a space before `C` | comment, though the mark touches the name | commented arrivals count; an error for the space |
| `TIME +0.001` | every later arrival shifts by the sum so far | 1 millisecond off in Westerbork files, up to 60 seconds elsewhere |
| `end` | the file stops here | arrivals that later data replaced count twice |
| `-padd 0.44` | turns added to the phase | whole receivers off by up to half a turn |
| `-addsat -1` | seconds added | single arrivals off by a second |
| a line of flags alone | no arrival | an error |

The signs are measured: with `-padd` in the opposite sense 20 of 24 pulsars have receivers hundreds of microseconds off. A line that is neither an arrival nor one of these commands stops the reader, and so does a name in a noise file that it does not read.

## Result

Limits and the order of events are in [PREDICTIONS.md](PREDICTIONS.md); the first part was committed before any fit, the second was written before the run and committed after it.

| Id | Limit | Found | Holds |
|---|---|---|---|
| E1, `DR2full` | 25 load, arrivals within 1 percent | 25, at most 0.83 percent off | yes |
| E2 | scatter with the noise fitted near `TRES` in 22, and J1022+1001 | 6; J1022+1001 at 0.835 | **no** |
| E3 | chi-square 0.8 to 1.2 in 22 | 24 | yes |
| E4 | parameters move at most 1 error in the median | 1.73 | **no** |
| F1, `DR2new` | 25 load, arrivals within 1 percent | 25, all equal | yes |
| F2 | scatter of the timing fit alone near `TRES` in 8 of 10, and J1022+1001 | 24 of 25; J1022+1001 at 1.001 | yes |
| F3 | chi-square 0.8 to 1.2 in 9 of 10 | 25 of 25 | yes |
| F4 | parameters move at most 1 error in the median | 0.03 | yes |

E2 and E4 rested on a wrong reading. The published `TRES` and parameters belong to a fit of the timing parameters alone, with the errors of the files; the noise files were fitted in a later step. The numbers of E1 to E4 are of the present reader, which rejoins the split arrivals of J1738+0333; before that change E3 gave 23, E2 5 and E4 2.02, with the same verdicts.

**A reviewer found noise that the first reader left out.** `DR2new` names its red noise `rn` and its scattering noise `cn_4.0_gp`, `DR2full` says `red_noise`, and J1713+0747 has a dip that decays after day 57510. All were passed over without a word, in 8 pulsars. F3 was 23 of 25 then. With them read it is 25 of 25, and the two pulsars that had missed the limit move from 1.204 and 1.202 to 1.012 and 1.005. The sense of the dip is measured: 0.997 for each degree of freedom, 1.029 without it and 1.113 with the opposite sign.

- **Left over.** In `DR2full` six pulsars differ from the published number of arrivals by 1 to 21. J1909-3744 and J1713+0747 differ most and miss its scatter by 28 and 11 percent; the cause is not known. The 7 surplus arrivals of J1024-0719 lie after the `FINISH` of its parameter file, the first by 15 seconds. Use `DR2new` where the span allows.
- **J1600-3053** has 1.06 microseconds against 0.87 published in `DR2new`, the one pulsar outside F2. `hypothesis:` its published fit includes part of its strong dispersion and scattering noise.
- **Noise.** The files give a factor and an added error for each receiver group, and power laws for red, dispersion and scattering noise at 9 to 151 frequencies, set for each pulsar. NANOGrav files stop at 30.

## J1022+1001: the two open periods are no steady signals

**Neither the 196 days nor the 30.9 days that NANOGrav shows in this pulsar is in the arrivals of other telescopes, over ten years or in the same years.** [Predictions](PREDICTIONS-j1022.md), fixed in `e1c2fddce` before any scan; [script](scan_j1022.py), [record](j1022.json).

| Near | NANOGrav, 5.6 years | `DR2new`, 10.1 years: found, and what a steady signal of that size would give | `DR2new` in the years of NANOGrav | `DR2full`, 24.5 years |
|---|---|---|---|---|
| 196.2 days | 1.99 microseconds, statistic 16.6 | 3.1, not 451 | 5.4, not 250 | 4.3, not 66 |
| 30.9 days | 2.37 microseconds, 21.7 | 4.1, not 1,906 | 4.6, not 997 | 9.5, not 2,019 |

The least statistic that 1 percent of the noise reaches is 21.0 and 21.2. The column for the years of NANOGrav was added after the predictions, on the advice of a reader. All numbers are in the record.

| Id | Found | Holds |
|---|---|---|
| G1, 196 days under the least statistic in `DR2new` | 3.1 | yes |
| G2, 30.9 days the same | 4.1 | yes |
| G3, 4.26 microseconds at 300 days named rightly in 95 percent | 200 of 200 phases in both versions; NANOGrav missed it twice | yes |
| G4, no name for the published residuals of `DR2new` | none; the highest peak, 20.7 at 34.5 days, is reached by 1.1 percent of the noise | yes, closely |

- **What this excludes.** A sinusoid that keeps its amplitude, and one that is there only in the years of NANOGrav. The power then belongs to the NANOGrav arrivals or to what their model leaves in them. `hypothesis:` solar wind, since the pulsar lies 0.06 degrees from the ecliptic: the NANOGrav file sets its density to zero and fits the dispersion of each epoch, and the EPTA file fits 9.7 per cubic centimeter.
- **The noise could hide a signal, and does not here.** The release fitted its noise to these same residuals, and red noise can swell to take a slow sinusoid. Three readers planted the 196-day signal and fitted the noise again. The statistic fell from some 450 to between 33 and 50, where refitted noise alone reaches 22 in 1 percent of the draws, and the slope of the red noise went to 0, where the published slope is 2.9. At 30.9 days, beyond the frequencies of the noise, it stayed at 1,253 in one refit, with dispersion and error scale freed as well, and at 1,946 in another. These numbers are the readers'; a repeat with the red noise alone fitted again has [a record](../spectra-band-noise/README.md#j10221001-a-refit-with-a-record).
- **G3 could hardly fail:** the planted signal has an expected statistic of 1,700 and 290 against a threshold of 21.

## Replay

```sh
"$PYTHON" reproduce.py --score DR2new.json
"$PYTHON" scan_j1022.py --score j1022.json
"$PYTHON" reproduce.py RELEASE --version DR2new --out DR2new.json     # RELEASE/DR2new and RELEASE/noisefiles; about a minute on 3 cores
"$PYTHON" scan_j1022.py RELEASE --nanograv NANOGRAV --out j1022.json                      # half a minute
```

The last digits are not fixed by the inputs: across runs with one and four threads, in one process and in several, the numbers move by at most 6 parts in a million, and every verdict stays. `hypothesis:` the place of an array in memory changes the rounding of a nearly degenerate fit.
