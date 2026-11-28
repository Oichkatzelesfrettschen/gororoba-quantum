# Review of the annihilator geometry program note

The owner chose no local reviewer (question of 2026-11-28); the Advisor ran last before the hosted round.

## Advisor (before the hosted round)

| Item | Disposition |
|---|---|
| The bridge sentence hid that the dimension follows the source plane | Fixed in `36a1954d4`: 14 for bridges leaving planes 0 and 1, 8 for planes 2 to 5 (`ann_geom-output.json`) |
| The note conflicted with main in `docs/README.md` | Fixed in `8a8bda2e1`: main merged, both map rows kept |
| Follow-up computations would land on this branch without a hosted round | Boundary: the session handoff names a successor branch, `annihilator-geometry-computations`, and its own pull request |

## Hosted Codex round (head `36a1954d4`)

| Thread | Disposition |
|---|---|
| Six reflections cannot pairwise anticommute (`docs/design/annihilator-geometry-program.md:77`) | Fixed in the commit after `36a1954d4`: the generators are E_1, E_2, E_3 from planes 0, 2, 4, one per orthogonal pair, as `ann_geom.py` built them; each complement gives -E_k, and n.E is indexed by those three |
