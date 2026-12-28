# Detector and sky calibration review

Review dd782589b against e3a9be444 at T3 for numerical inference and
a diff over 300 lines. Read the [measurements](../../../evidence/tess-tglc-star-model/detector-controls/RESULT.md),
predictions, manifests, drivers and JSON in the same directory. Compare
the [controls](../../../../gororoba_quantum/tess/detector_controls.py)
and [tests](../../../../tests/test_tess_detector_controls.py) with the
claims they support.

Try to break the common sign enumeration, simultaneous catalog screen,
exposure order, spatial exclusions, orbit perturbations, line direction
and holdouts. Compare medians and selection counts against the records.
Separate a defective comparison from the limits of the data. For each
finding give the source location, smallest counterexample and remedy.
Use read-only inspection of public material. Check the station split
and what reverses under a side exchange on the second pass.

The first public packet has SHA-256
`e5ae4e54a16ffcc8d7be01ff4b0c1e88601d789bba5e0a28b40138bddd290fad`.
The second has SHA-256
`51da626ac468e616e79f7ac86adeab0eae2078e6fd628f57ad9e2cbf6b203b6e`.
