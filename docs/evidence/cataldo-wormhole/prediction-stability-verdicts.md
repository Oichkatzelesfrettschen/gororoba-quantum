# Prediction: identity-stable verdicts of the Cataldo stability search

Written before the held-out run it tests. `scripts/cataldo_stability_verdicts.py` (sha256
`0e79fa24168031495e5288fc41b05c1d8c18787ba4f04c78cb2a68156356caa7`, committed with this file) reads the spectra of
the pinned search `scripts/cataldo_wormhole_stability.py` (sha256
`5677bc2ffe2608743f8a437c7cdb1c418c6af8811acc1e8014a986e3fa49375d`, unchanged). It writes
`docs/evidence/cataldo-wormhole/stability-verdicts.json`: verdict strings, the eigenvalues that decide them as
decimal strings, both controls, the collocation cross-check and the exact background checks. The shooting replay
stays outside.

## Rule

- **Verdict margin.** `classify()` transcribes the decision of the pinned `_search_row` from the coarse and fine
  spectrum of each map scale, and must return the pinned verdict.
  - Each of seven thresholds is multiplied and divided, alone, by 1.1: the convergence match, the complex-pair cut,
    the grid agreement, the pair match, the growth floor, the count cut and the ill-posed ratio.
  - The row is written only when every such run returns the nominal verdict.
- **Value strings.** A value is written at the most significant figures, up to four, at which its four
  discretizations round alike (half-even, from the exact binary value). It is written only when each lies farther
  than 1e-8, relative, from every rounding end at one to four figures.
- **Guards.** Either guard stops the script before it writes.

## Design runs (exploratory, before this record)

The rule was set on two numeric identities of one workstation: x86-64 Zen 4 (Ryzen 9 7945HX), CPython 3.14.7 with
every pin, NumPy 2.5.4, SciPy 1.18.1.

- The native OpenBLAS core (SkylakeX) and `OPENBLAS_CORETYPE=Haswell` wrote equal bytes, sha256
  `8fa49bae91270835ebb06eff8952d57ac60b6cab81fab0de5c2d7fadb8c6eac9`, in 11 s and 12 s.
- On the same two identities the pinned search's oscillatory candidate counts differ in the row `3:beta:-100`
  (0 and 4 natively, 2 and 2 on Haswell).
  - That row's verdict is decided before the counts are read.
  - The count that does decide a verdict, `3:stiff:4` at map scale 4, rests on two eigenvalues with
    `|Im(s^2)| = 7.7e-4`. That is 770 times the count cut of 1e-6 and inside the pair cut of 4e-3, so the guard
    holds it.

## Predictions for the held-out identity

The held-out identity is Intel SDE 10.13.1 `-hsw`, run in a podman container with an Ubuntu 24.04 userland (glibc
2.39), the same interpreter and virtual environment mounted, and `OPENBLAS_NUM_THREADS=1`.

| Id | Prediction | Counts against it |
|---|---|---|
| V1 | `--out` writes sha256 `8fa49bae91270835ebb06eff8952d57ac60b6cab81fab0de5c2d7fadb8c6eac9` | any other digest |
| V2 | neither guard stops the run, and every verdict equals the pinned search's on that identity | a stop by the margin, the edge or the transcription check |
| V3 | the run ends within 30 minutes on the pool | a longer run, which would move the gate's lane |
| V4 | `--self-test` passes on that identity | a refused or accepted mutant |

The digest of V1 records these verdicts:

- omega = 3: slope and isotropic growing (s^2 2.220 and 0.868, growth times 0.6712 and 1.073).
- omega = 1: slope and isotropic growing (growth times 0.8460 and 0.981).
- omega = -3/2: both closures ill-posed.
- The three Bronnikov comoving rows: none found.
- Probes:
  - `stiff:4`: unresolved, a candidate without a match.
  - `beta:100` and `beta:1000`: growing.
  - `stiff:3.2`: growing at s^2 0.0204.
  - `stiff:3.3`: none found.
  - `beta:-100`: unresolved, positive Re(s^2).
  - `stiff:10`: the matched pair s^2 = -1.658 ± 0.1767i, Re(s) = 0.0685.
- Controls: GGS growth time 0.8460 against the published 0.846; the Bronnikov stable cases have no growth, and the
  mutant grows at s^2 0.685.
