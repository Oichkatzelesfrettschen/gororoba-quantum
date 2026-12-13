# The Wigner logarithm for the full exterior equation

## Prediction and controls

The [truncated-tail extraction](kappa2-log-extraction.md) discriminates
between two quadratic coefficients. The full rational equation supplies
an independent test. Expand the potential from [impedance.py](impedance.py)
at infinity and solve the exponent recurrence before and after a translation
that cancels the inverse cube. Both routes predict the numerator 3 for
the squared inverse-cube term and a total exponent correction between
0.513 and 0.515 on the neutral bracket. A mismatch, a failed enclosure
or acceptance of the competing numerator 1 + 2μ² refutes the check.
Run `python3 wigner_exponent.py --check` from this directory.
The analytic transfer predicts the relative coefficient −γ/3 for
the physical width divided by the running power of frequency.
