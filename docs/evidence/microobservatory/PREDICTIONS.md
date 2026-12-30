# HAT-P-32 b window contrasts

Exploration covers the header, shifts, centroid peaks and prior knowledge of
the event. The [EXOTIC](https://pypi.org/project/exotic/) example gives the
starting positions and a midpoint near 05 UTC on 2017-12-20. Use the ZIP
of EXOTIC_sampledata tag 1.0.0, SHA256
4e4f8747dbfedbebaa6dcb81a8009202e8941d0f20e6e972ea12f9fb01c22152.
Use (424,286), (465,183), (512,263) as approximate zero-based column,row seeds.
Use the 4095 upper code locally. Fit a line through the before and after
means of log flux ratios. Compare 04:00 to 06:00 UTC against before 03:00
and from 07:00 UTC, by exposure midpoint. Half-open intervals exclude the
right endpoint. Keep the shoulders out of the contrast.

Predict a positive dimming against each comparison and a smaller absolute
comparison contrast than either target contrast. Reject the joint prediction
if any condition fails. Require at least ten usable frames per window.
These are descriptive checks on a known example, without a significance claim.
The baseline aperture lacks a saturation gate. A clipped core must fail even
when a clipped field star elsewhere leaves the measurement unchanged. Common
multiplicative throughput must cancel. A 1% target loss must return 1% while
a comparison change must move the comparison diagnostic. Run
`$PYTHON -m unittest discover -s tests -p test_microobservatory.py` with
`PYTHONPATH=gororoba_quantum` and replay the archive as in the analysis.
