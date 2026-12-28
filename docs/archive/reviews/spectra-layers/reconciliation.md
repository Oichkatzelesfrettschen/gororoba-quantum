# Review of the spectrum analyzer and the signed velocity-field control

Readers: agy `gemini-4-neon-medium` and `opencode-go/beam-contributor`, both on head a981fde57, each without the other's
report.

| Finding | Raised by | Disposition |
|---|---|---|
| Commit order: thresholds came before the held-out answers | both | agree |
| A comment beside the threshold changed after the held-out run | beam | boundary: the comment corrected a count; the value is unchanged |
| Simulated noise says nothing about real empty sky | both | accepted and measured: 13 of 200 sky fibers get a class, where simulated noise gave 0 of 200 |
| Redshift errors are too small because each template has its own velocity offset | agy | confirmed on 63 fresh spectra: 7.0 to 1.4 errors for stars, 2.5 to 0.8 for galaxies |
| They are too small because pixel noise is correlated | beam | refuted as the main cause by the same check; it may hold for the part that remains |
| The widening factor is too large for wide beams | agy | confirmed: the full noise covariance needs 81 to 97 percent of it on ten disks; stated |
| The factor should drop the share of kept pixels | beam | refuted: with 30 percent of pixels masked, the covariance gives less than the present factor, and the change makes it larger |
| Two disks have collapsed errors | agy | confirmed: 4 and 3 times too small; stated |
| Star and gas agreement says nothing about the absolute sign | both | accepted; stated |
| Many galaxy fits stop at a bound | agy | confirmed: 17 of 40, of which 11 agree, against 21 of the other 23; stated |
| Four starting angles where the prediction names eight | agy | accepted; stated |
| "The fit's center is sound" and "needs the same factor" claim too much | both | both sentences replaced |
| Next record type: radio lines | agy | taken over as the next step; X-ray counts, reflectance and pulsar timing need records of their own |

## T3 readers on head 92432b1aa

agy `gemini-4-neon-high` and `opencode-go/deepseek-v4.1-flash` at high effort, each without the other's report.

| Finding | Raised by | Disposition |
|---|---|---|
| The collapsed errors come from the solver's steps, on five disks, and the floor explains none but disk 1 | agy, in part deepseek | accepted: the explanation above was wrong. The fit uses fixed steps; the bands of the rerun were written first and hold |
| Convergence of the galaxy fits was never recorded, and the bound count has no stated rule | both | fixed: all converged; 15 stop at a bound by the solver's own flag |
| Control windows of the line layer take in listed lines through their side bands | agy | fixed, with a test |
| Control windows overlap | deepseek | boundary: stated in the code; the rate is a rank among correlated windows |
| The continuum error is far too large beside noisy sky pixels | agy | fixed, with a test |
| Masked pixels leak into neighbors when the medium is converted | agy | fixed, with a test; SDSS files are in vacuum, so no result used it |
| A few good pixels at one end give a singular fit | agy | fixed: 100 good pixels are needed, with a test |
| Records hold NaN, which is no JSON | agy | fixed: null; every other value is unchanged |
| The calibration count has no retained record | deepseek | fixed: calibration.json, reproduced; the script stops if code and calibration differ |
| One fresh star has no usable pixel and was not named | deepseek | fixed |
| 0.67 needs an independent reference, and the same-pixel check cannot bound correlated noise | agy | accepted; stated |
| An air grid is not excluded for the quasar templates | deepseek | accepted; stated |
| Offsets of templates with two spectra are weak: one template misses by 6.3 errors | deepseek | boundary: the README gives the range of counts, and the analyzer applies no offset |
| The factor holds for scattered masks alone | agy | accepted; stated |
| The selection script was committed after its list | deepseek | boundary: the list and the predictions came before the files; the rule is in the list itself |
| Real repeat exposures, low-signal spectra, and a fixed inclination were never tried | agy | open: next checks of the program |
| Warning flags remove good pixels: a star with `zwarning = 0` loses all of them | agy, as suspicion | confirmed on the files: 40 of the 290 fresh spectra keep fewer than 2,500 pixels; stated, and open as a next step, since it changes the threshold's calibration |
| Thresholds of 48, 68 and 175 by the rule on empty fibers; one threshold a class | agy | the values are stated; thresholds a class are open with the mask |
| Correlated noise alone raises the threshold to 30 to 68 | agy | stated as the reader's simulation |
| The strongest sky answer is a real source | agy | stated with both redshifts, 0.119 and 0.115 |
| Pixel counts of the sky fibers are in no record | both | fixed: fresh-checks.json holds them |
| Test E keeps the template fixed | agy | stated |
| The sky rule changed after the prediction | agy | stated in predictions.md; no file had been fetched |
| Four starts where the prediction names eight | deepseek | the protocol is amended in PREDICTION.md |
| The draw of the disks has no row in the seed ledger | deepseek | fixed: an owned row |
| The covariance check of ten disks is not retained | deepseek | stated as such |
| The widening uses the nominal share of kept pixels | agy | boundary: with 14,400 pixels a disk's share differs from it by about 0.004 |

## Read of the last repairs (agy `gemini-helium-medium`, commit aa2dd7d92)

| Finding | Disposition |
|---|---|
| The test of the control windows passes without its fix, since the strong line outranks the leaking window | fixed: a weak line beside a strong one; the test fails when the guard is set back to two half-widths |
| 51 of 380 files and the flag's name are in no record | fixed: 40 of 290 from fresh-checks.json; the flag's name is marked as not retained |
| At the 85-degree bound the slopes for the systemic and the rotation speed keep rounding spikes | boundary: a step ten times larger moves the angle's error by 0.3 percent there, and by under 0.01 percent on three of the five disks that once collapsed |
| Resampling keeps weight within 0.001 of a pixel beside a masked one; the continuum error is low across a masked gap of 150 pixels | open: raised without a check on real files; both belong with the mask |
| MIN_PIXELS counts pixels, not one stretch | agree: that is the stated rule |

## Hosted Codex round on head 8e4c2b153

| Finding | Disposition |
|---|---|
| The four starts of a disk fit run one after another | fixed: they go through parallel.py, which stays serial inside a worker; four disks give the retained numbers bit for bit |
| A shifted spectrum carries interpolated weights, not the variance of the interpolated flux | fixed, with a test at half a pixel; test E's median error moves from 1.29 to 1.39 km/s, and every other number of held_out.json stays |
| Small errors of the wavelength step add up past the check | fixed: the whole grid is compared, with a test |
| Past the last good pixel the continuum repeats that pixel and understates its error | fixed: the median takes good pixels alone, with a test; this also settles the masked gap named above |

The first fix of the resampling also settles the 0.001 margin beside a masked pixel, named above.

## Read of those repairs (agy `gemini-helium-medium`, head b55059b43)

| Finding | Disposition |
|---|---|
| Two pixels can sit 0.1 pixel off their counted distance, since each is compared with the first alone | fixed: the whole spread of the drift stays within 0.05 pixel, with a test |
| A record of one pixel shifts to no weight with a warning | fixed: such a record is refused, with a test |
| An even window is widened by one | fixed: refused |
| The median's error is too small by 138 times where a tenth of the pixels have 10,000 times less noise | boundary: the formula holds for many pixels of like noise, 0.97 to 1.02 in the reader's test |
| Values within 1e-6 of an end count as inside | agree: that is the rounding of a round trip |
| Disk fits and new tests | confirmed by the reader's own runs |

## Advisor ruling on head 3f9919c41

Ready for the merge question after three checks, each now run:

| Check | Result |
|---|---|
| The 290 fresh files under the final grid rule | read without refusal; fresh-checks.json is identical |
| Zero shifts that no longer return exactly 0 | 9 of 20, by at most 3e-10 km/s; the README says so |
| Digests that bind an older version of a file of this branch | none |

The tree changes reported during the agy reads are configuration entries of other worktrees in the shared repository.
