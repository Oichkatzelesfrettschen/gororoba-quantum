# Reconciliation: adversarial reads of the CCD 4 program

Five readers attacked the results, the questions and the next plan on 2026-12-27: agy (`gemini-4-neon-high`), grok (4.7), vibe (Mistral 5 Flash), and two free opencode models (Iceman, Nemotron 3.5 Lightning). None broke the reality of the body. Every finding was checked against the source or by a run.

| Finding | Reader | Disposition |
|---|---|---|
| The 60 resonance orbits come from a narrow sample; most miss Pan-STARRS1 | agy, grok, Iceman | accepted. The one-season sample with the repaired sampler, run wide, keeps the resonance in 125 of 200 orbits, so one season does not settle it. The orbit of eight seasons keeps it in 200 of 200. Runs of 100 million years and draws beyond the fit's Gaussian errors are not made |
| Tail probabilities of 1e-8 to 1e-20 cannot rest on 46 to 80 null cells | agy, grok | accepted. The rank bounds are 1 in 47 to 1 in 81 a test. The two ZTF discovery records now give them and call the fitted tail an extrapolation; the far peak's 0.11 and 0.06 lie inside the range its null cells cover |
| The half-chain test cannot see a poor tail | grok | accepted: the repaired one-season run showed it. The new orbit comes from a least-squares fit to measured places, with one season left out at a time |
| The point-source width compares a stamp with its own filter | grok, Iceman | confirmed: 55 to 61 percent of null cells pass the 25 percent limit ([width-of-noise.txt](../../../evidence/tess-tglc-star-model/blind-s19-ccd4/astrometry/width-of-noise.txt)). The width is no evidence for the body; its width of 2.26 against the far peak loses little, since that peak fails on S |
| The far peak's expected brightness rests on a flux read on a wrong track | agy | small by measurement: 1.058e-6 on the true orbit against 1.147e-6 on the search's track in the same cube, 0.09 mag. The peak would be expected brighter by that much, which the test covers |
| The far peak's test leaves 45 to 72 au, a gap in rate and r 22.2 unsearched | agy | boundary: the result names the search box and its faint end; a wider search is open work |
| Injected bodies change neighboring null cells | agy | boundary: the bars come from stacks without injections, so the verdicts do not use the changed cells |
| Null cells lack a weight floor and overlap in Pan-STARRS1 | agy | boundary: the home cells exceed the largest null cells 3.6 and 4.9 times |
| A place from injected bodies hides errors that real sources carry | agy, vibe | accepted: a known body was read by the same code (0.14 by 0.12 arcsec), and the fit carries a floor of 0.10 arcsec |
| Measure 2021 to 2025 from a start that Pan-STARRS1 also allows; read g and r apart | agy | done, as an addition to the record before any map; both tests fail as written and are reported |
| The catalog check leaves out short arcs under 20 au and 55,682 unread lines | agy | checked: of 216,797 objects of one opposition or a short arc, none within 3 degrees of the body on its last night moves like it (within 1.5 arcsec an hour). 45 entries without a semimajor axis are left out. All 55,682 lines carry the code of a spacecraft's own place and hold no observation of a body ([unread_lines.txt](../../../evidence/tess-tglc-star-model/blind-s19-ccd4/identity/unread_lines.txt)) |
| The Pan-STARRS1 color error is too small | grok | the text already gives the change of 0.26 on leaving out a night beside the error of 0.23; the larger is now named as the error |
| The place is circular, since it is an offset from the orbit under test | vibe | refuted: the peak is read in two dimensions within 10 arcsec, it moved 2.2 arcsec from the track by 2025, and the orbit fitted to the places finds the body in Pan-STARRS1 and TESS, which the fit did not use |
| The track's error grows to 360 or 4,300 arcsec | vibe | refuted: it reads a 12 percent wider error as a 12 percent change of the semimajor axis |
| Differential refraction | vibe | supported in part: g lies 0.23 +- 0.12 arcsec west of r. The r images alone give the same orbit within its error |
| Drift within a season | vibe, agy | open in part: the halves of the body's seasons agree within 1.6 standard errors; those of the control differ by 2.0, its second half 0.46 arcsec west and the halves of 2024 differ by 0.32 arcsec |
| Reference image holding the body; proper motion of its stars | vibe | boundary: neither is measured; the proper motions are near 0.03 arcsec over seven years |
| Choosing the largest value near the place biases it | vibe | checked: bodies planted at random places within 8 arcsec are read the same way, with mean misses of at most 0.03 arcsec |
| The star image is wider than the assumed Gaussian | vibe | boundary for places; known and corrected for brightness in Pan-STARRS1 |
| A floor from real Gaia stars | agy | not run: a difference image holds no steady star. 2018 PO175 stands in for it |
| Tracklets whose observations share one time are skipped | agy | boundary: they carry no motion to compare |
| ZTF brightness is not calibrated on stars | Iceman | open work; the ZTF magnitudes rest on the archive's zero points and on injected bodies |
| The nulls of the discovery and the seasons are not rerun with night weights | Iceman | open work: the body alone was read that way (S 10.56 of 12.56) |
| The old fit leaves the planets out | Nemotron | fixed: both fits of eight seasons carry them |
| No completeness curve | Nemotron | open work |
| The null maxima of single seasons say more than a tail probability | Iceman | accepted: the five new seasons are reported that way |
| Pan-STARRS1 numbers disagree; no half-step resonance run exists | Nemotron | refuted: the numbers belong to 2018 PO175, and the half-step run is in the repository |

## Read of the astrometry and its orbit (agy, `gemini-4-neon-high`, head a7857b03c)

The reader found the order of the commits, the seven verdicts, the second fitter and the blindness to Pan-STARRS1 sound, and ran the second fit from three starting distances. The run ended with exit 5 for worktrees of other branches made and removed meanwhile; the reviewed tree did not change.

| Finding | Disposition |
|---|---|
| 1. The TESS flux ratio compares two background cubes | fixed: 0.09 mag within one cube |
| 2. No evidence for the 55,682 unread lines | fixed: script and output retained; the claim holds |
| 3. No script repeats the resonance run | fixed: resonance_of_sample.py |
| 4. A season's stack is fitted at one time | accepted: stated with the reader's estimate |
| 5. TESS is no test at a distance in time | fixed in the text |
| 6. The floor is a choice, and five seasons alone leave the range of G-5 | checked by a run and stated |
| 7. Rounding, one error for two axes, planted bodies of 2018 to 2020 not retained | the text states the last two; the values differ by 0.01 |
| 8. The width in the CCD 3 record lacks its caveat | fixed |

## Hosted Codex round (head 9ec0aa09e)

| Finding | Disposition |
|---|---|
| A cell without coverage is read at a pixel outside it | fixed: such a cell stops the run, with a test. Every retained cell was covered |
| The scan of the Pan-STARRS1 placements runs one after another | fixed: one call an image reads all placements, and the orbits go through `parallel.ordered_map`, with the same output |
| read_cells.py needs the table it calls optional | fixed: without it the other tests are printed |

## Read of the single nights (agy `gemini-4-neon-high`, and the free Go models Iceman and Beam, head 4381d951f)

| Finding | Reader | Disposition |
|---|---|---|
| The motion test on BTJD 2906.84 carries nothing once its choice is allowed for (p = 0.54) | agy; Iceman and Beam in part | accepted. The nights chosen by span and motion replace it, 136 after a later correction: 21.94 along, 9.23 to 11.80 held still |
| A motion test on all long nights would have low power | Iceman, Beam | refuted by that run |
| Two errors cancel in chi-square: outliers in the 80-cell spread, and excess scatter on nights of three or more images | agy | half survives. A robust spread leaves S and chi-square nearly as they were (39.1, 579.5); the excess on nights of three or more images stays at 1.22 and is open |
| The floor at 1 lowers chi-square | all three | accepted and measured: 563.5 with it, 579.5 with the robust spread and no floor |
| Errors of the Pan-STARRS1 nights rest on one planted body | all three | accepted and stated; the verdict stands with errors from all bodies |
| The search held still covers a circle, not the path, and leaves the map at outer Pan-STARRS1 cells | agy | accepted for the single nights, whose weight is withdrawn; the long nights read fixed places and do no search |
| The tail at 5 is some 560 times a Gaussian's | all three | accepted and stated |
| Color 0.92 +- 0.20 from nights of one filter | agy | superseded: all nights give 0.67 +- 0.07, 1.2 standard errors away |
| The night sum adds g and r without a color term | Iceman | refuted: the code scales g by 0.65, which the measured 0.67 supports |
| S is read in sample | all three | bounded: six fitted numbers against S squared of 1,545 |
| Two scripts select a night's images differently | agy | accepted: 32 nights differ by up to 0.44 in S; no verdict depends on it |
| N-5 leans on known season sums | agy | accepted: it passes without 2019 as well (1 night, median 1.37 by the reader's count) |

## Read of the 2005 images, the all-image orbit and the human-made test (agy `gemini-4-neon-high`, head a24ec3eda)

| Finding | Disposition |
|---|---|
| The orbit's error leaves out drifts within a season, and alternate images cannot show them | accepted. The revised fit has eight place errors and splits by band, half season and survey: 39.3872 +- 0.0015 au, was 0.0011 |
| One flux for all surveys, and a bar on S where S squared counts | accepted. A flux for each survey; the rise of 38 in S squared is stated |
| Pan-STARRS1 nights share one spread | bounded: errors 1.4 times larger give 39.3879 +- 0.0016 |
| Calling the extra scatter chance is wrong, and the argument on the shared reference fails for tails | first half accepted: 19 nights beyond 2 errors against 7. Second half refuted by measurement: the null cells' tails are normal on those nights and the excess does not depend on motion |
| The SDSS place is 2.7 errors off on the short axis; the noise at the edge is unmeasured | the offset is stated with its chance of 6 percent; the edge is measured, spread 0.97 and 1.03 |
| The fixed source lies at the edge of the search; bodies are planted after clipping | accepted. Masked, r and g give 8.07; clipped after planting, the power stays 96 percent |
| The fit at a held distance misses minima inside 1 au and folds the Earth into the Sun | accepted. The Earth is its own body, 37 starts a distance; the exclusion stands |
| The Pan-STARRS1 night MJD 56624 is chosen like BTJD 2906.84 | accepted, withdrawn |
| The held-still sums use linear interpolation and count masked nights | accepted: cubic, a middle image, 136 nights; the sums move by 0.05 |
| The limit of 20 percent on variability depends on the errors | accepted, both cases stated |
| The search disc multiplies the false alarms | accepted, stated |

## Read of the whole program (paid Go model GLM 5.4, head c196a69a5)

| Finding | Disposition |
|---|---|
| 1. A brightness change of 22 percent is not supported as the cause of the extra scatter | accepted and withdrawn. Fluxes of all 1,316 images are now kept. The excess is a correlation within nights that 5 of 80 empty places match |
| 2. The orbit's error reports the prior of 0.10 arcsec, and would be 0.0056 au at 0.50 | refuted by measurement. The images favor 0.05 arcsec. With a shift for every season, as idea I5 asks, 0.50 gives 0.0019 au, and the full chain of the revised fit gives 0.0017 at 0.50 |
| 2. The SDSS prediction missed at 0.8 percent, not 6 | refuted: that count leaves out the measured peak's own error of 0.14 arcsec. With it the chance is 7 percent |
| 3. The null count of N-2 averages over the wrong axis | refuted: the prediction counts nights for each null cell, as the body's nights are counted. 4 readings over 80 cells are 0.05 |
| 4. The tail factor compares with a Gaussian of unit width | accepted, both stated |
| 5. The Pan-STARRS1 flux is not low once calibrated on stars | accepted: 1.29 +- 0.16 against 1.36 +- 0.03. The open gap closes |
| 6. The SDSS null places may see less of the image | refuted: 50 of 51 see at least 0.8 of the body's share. That the test is blind for this study alone is already stated |
| 7. No satellite, probe or debris can be the body | agrees. The motion line is a second argument and the distance line carries it. The script needs Python 3.14, which is the pinned one |
| 8. The null tails were counted after division by their own spread | accepted as a flaw of the argument. By the whole map's spread 4.9 percent lie beyond 2, standard deviation 1.04, so the tails stay normal |
| 9. The motion test cannot be recomputed from what is kept | accepted: long-nights.tsv holds the sums of all 136 nights and gives the four values again; night-spreads.tsv holds both spreads of all 571 nights |
| 10. The spread of 80 cells is a fair noise estimate | agrees |

## Advisor (head b49309d72)

| Finding | Disposition |
|---|---|
| The new records came from another branch's faster code | fixed: this branch's own code gives every file again, byte for byte |
| The refutation at 0.50 arcsec rests on an approximation | fixed: the full chain gives 0.0017 au there (revised-fit-wide.txt) |
| The 136 nights of the motion test were still not kept | fixed: long-nights.tsv holds all 136, night-spreads.tsv both spreads |

## Hosted Codex round (head 09144da31)

| Finding | Disposition |
|---|---|
| The cases of the orbit fit run one after another | fixed: they go through `parallel.ordered_map`, with the random numbers drawn beforehand in the same order |
| An orbit that pushes an image off its stamp drops that image, which can lower the cost | fixed: such an orbit is refused, with a test. All six files of fits and orbits stay byte for byte the same, so no kept orbit had done it |

## Read of the fixes (agy `gemini-4-neon-low`, head acf4b3360)

| Finding | Disposition |
|---|---|
| The curvature of place_errors.py could cross the refusal without a word | fixed: it stops with an error there. The run passes and its output is unchanged |
| Order of the random draws, chain start, other callers, the test on the old code | no defect found |
