# Joint fit with the covariance of the clean cube: prediction, written 2026-12-23T01:38:30Z, before any run of clean_covariance.py

Question (review finding on PR 1382): the injected cubes are scored with a covariance measured on the cube that holds the
bodies, the threshold comes from the clean cube. Does this flatter the joint fit?

Run: clean_covariance.py on the same twelve cores, bodies, mask, bank and code as tables/; only the covariance of the injected cubes
changes, to the clean one. Baseline: tables/ (star mask, one scale per core, bodies above the own reversed maximum, 288 per distance).

Expected: bodies in the covariance raise the noise along their own time pattern, so the present way costs the joint fit. With the clean
covariance the counts at 150, 250 and 400 au change by -2 to +15 each, and the returned flux at 400 au does not fall. The reversed maxima
and all V4 columns stay equal to tables/ to the last printed digit (control: the change touches nothing else).

Against: a count at any distance more than 5 percent below tables/. Then the present way flatters the joint fit, and the result must
report the clean-covariance counts in its place. A changed V4 column or reversed maximum voids the run.
