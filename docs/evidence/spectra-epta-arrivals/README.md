# The EPTA release read by PINT

**[epta.py](../../../gororoba_quantum/spectra/epta.py) returns the published timing of the second EPTA release (Zenodo [8300645](https://zenodo.org/records/8300645), CC-BY-4.0).** On `DR2new` the arrivals of all 25 pulsars are the published number, the scatter of the residuals lies within 10 percent of the published one in 24, mostly within half a percent, and the parameters move by 0.03 published errors in the median. With the noise files of the release the chi-square is near 1 for each degree of freedom in 23. The release reaches 24 years where the NANOGrav files reach 16, so it can test what those leave open.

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

The signs are measured: with `-padd` in the opposite sense 20 of 24 pulsars have receivers hundreds of microseconds off. An unknown command stops the reader.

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
| F3 | chi-square 0.8 to 1.2 in 9 of 10 | 23 of 25 | yes |
| F4 | parameters move at most 1 error in the median | 0.03 | yes |

E2 and E4 rested on a wrong reading. The published `TRES` and parameters belong to a fit of the timing parameters alone, with the errors of the files; the noise files were fitted in a later step. The numbers of E1 to E4 are of the present reader, which rejoins the split arrivals of J1738+0333; before that change E3 gave 23, E2 5 and E4 2.02, with the same verdicts.

- **Left over.** In `DR2full` seven pulsars differ from the published number of arrivals by 1 to 21. J1909-3744 and J1713+0747 differ most and miss its scatter by 28 and 11 percent; the cause is not known. Use `DR2new` where the span allows.
- **J1600-3053** has 1.06 microseconds against 0.87 published in `DR2new`, the one pulsar outside F2. Its noise file holds strong dispersion and scattering noise. `hypothesis:` its published fit includes part of that.
- **Noise.** The files give a factor and an added error for each receiver group, and power laws for red, dispersion and scattering noise at 9 to 151 frequencies, set for each pulsar. NANOGrav files stop at 30.

## J1022+1001: the two open periods are no steady signals

**Neither the 196 days nor the 30.9 days that NANOGrav shows in this pulsar is in ten years of other telescopes.** [Predictions](PREDICTIONS-j1022.md), fixed in `e1c2fddce` before any scan; [script](scan_j1022.py), [record](j1022.json).

| Near | NANOGrav, 5.6 years | `DR2new`, 10.1 years | A steady signal of that size would give | `DR2full`, 24.5 years |
|---|---|---|---|---|
| 196.2 days | 1.99 microseconds, statistic 16.6 | 0.25 microseconds, 2.9 | 453 | 4.3, where 66 is expected |
| 30.9 days | 2.37 microseconds, 21.7 | 0.11 microseconds, 4.0 | 1,912 | 9.5, where 2,019 is expected |

The least statistic that 1 percent of the noise reaches is 21.4 and 21.2.

| Id | Found | Holds |
|---|---|---|
| G1, 196 days under the least statistic in `DR2new` | 2.9 | yes |
| G2, 30.9 days the same | 4.0 | yes |
| G3, 4.26 microseconds at 300 days named rightly in 95 percent | 200 of 200 phases in both versions; NANOGrav missed it twice | yes |
| G4, no name for the published residuals of `DR2new` | none; the highest peak, 20.7 at 34.5 days, is reached by 1.2 percent of the noise | yes, closely |

- **What this excludes.** A sinusoid that keeps its amplitude. Power that fades or that one receiver or band adds stays possible; `hypothesis:` solar wind, since the pulsar lies 0.06 degrees from the ecliptic. The two records overlap in time, so the power belongs to the NANOGrav arrivals or to what their model leaves in them.
- **One noise model each.** The thresholds come from the noise files of the release, whose dispersion noise in this pulsar reaches 100 frequencies. That noise can take part of a true signal, and the expected statistics include this loss.

## Replay

```sh
"$PYTHON" reproduce.py --score DR2new.json
"$PYTHON" scan_j1022.py --score j1022.json
"$PYTHON" reproduce.py RELEASE --version DR2new --out DR2new.json     # RELEASE/DR2new and RELEASE/noisefiles; about a minute on 3 cores
"$PYTHON" scan_j1022.py RELEASE --out j1022.json                      # half a minute
```
