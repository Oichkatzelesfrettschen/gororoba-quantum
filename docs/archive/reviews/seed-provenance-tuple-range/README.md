# Review of the seed-provenance tuple(range()) fix

Pull request 1124 (issue 1115): `ci/seed_provenance.py` reads `tuple(range(...))` and `list(range(...))` seed
assignments with integer literal arguments, and the 56 values of seven producers become reproduction rows (owner
decision of 2026-12-01). The owner selected no local reviewer; the Advisor reviewed last.

## Advisor verdict

The Advisor found the change consistent and asked for: evidence per producer that its rows reproduce retained
records (five are named by gates; `affine_residual_challenger.py` by none, stated in the body); a count of seed forms
still outside the scan (a starred `(*range(22), 0, 1)` in `scripts/qd_belenos_mesh.py` and a run-time list in
`scripts/box_kite_qx_sweep.py`, besides the loops); this record; no `Closes:` trailer, since issue 1115 stays
open for the loops.
