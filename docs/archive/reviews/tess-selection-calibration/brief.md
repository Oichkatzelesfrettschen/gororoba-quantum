# Review of TESS detection and selection

Test the numerical changes and retained evidence against base
380d1e4407ea6e589feb38e0f28481b7f3151bb6. Inspect selection.py,
blind_search.py, blind_search_ccd.py, blind_s19_ccd3_cross_score.py,
cutout_transfer.py, their tests, the background-box-size tables,
spatial-phase.md and the seed reservations. Challenge simultaneous
false alarms, training independence, ties, finite support, coverage,
projection agreement and shell ambiguity. Distinguish a conditional
simulation from a physical qualification. Give each defect a severity,
locator, counterexample, falsifier and repair. Check the diff and
recompute table counts where possible. Restrict readers to static
inspection. The acting review runs the tests separately.

The second pass checks the resolved revision, specifically the orbit
widths, sparse support, choice scaling, missing five-pixel inputs,
rounding, masked arrays and the new whole-detector table generator.
