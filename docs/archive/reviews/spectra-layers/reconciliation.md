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
