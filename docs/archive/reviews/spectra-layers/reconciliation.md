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
