# Shooting replay of the Cataldo stiffness-10 pair

`shooting.json` is exploratory. The solver self-test checks its controls and leaves the full shooting record outside byte replay.

`shooting.json` is the `shooting` section of the record that `scripts/cataldo_wormhole_stability.py --out FILE`
writes after `validate()` passes, re-serialized with sorted keys and one-space indentation. It holds every root
(outer condition, outer radius, throat start), the refinement roots (halved step, match at l = 8 and 12, doubled
throat mesh, starts 1e-3 and 1e-4), the winding counts at two samplings, the match jumps and angular residuals of
the reconstructed mode, and the Chebyshev distances near the pair. The reconciliation note
(`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md`, finding 3 of the radial-stability section) reads it.
