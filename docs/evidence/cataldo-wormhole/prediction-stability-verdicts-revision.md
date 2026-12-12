# Prediction: revised stability verdicts producer on held-out numeric identities

Written before the held-out runs, at the commit that adds it beside the revised producer
`scripts/cataldo_stability_verdicts.py`. The first producer's prediction,
[prediction-stability-verdicts.md](prediction-stability-verdicts.md), keeps its bytes and its outcome.

## What changed and why

The local review of the first producer found four defects that its own held-out run could not show:

- `classify()` searched every complex candidate, where the pinned `_search_row` matches the four fastest of each
  map scale (`TOP_PAIRS`).
- The margin perturbed one threshold at a time and compared verdict labels alone. The revision splits the
  convergence match by map scale and runs every one of the 3^8 = 6561 combinations of the eight thresholds at their
  nominal value or that value multiplied or divided by 1.1. It requires the nominal verdict and the same deciding
  eigenvalue at each combination.
- `figures()` took the decimal exponent of the unrounded value, so 1 - 1e-10 and 1 + 1e-10 wrote "1.0000" and
  "1.000". The revision quantizes with the exponent of the rounded value and guards the lopsided rounding interval
  at a power of ten.
- Pinned checks were dropped or relaxed. They are restored as raw checks before rounding:
  - the GGS spread across four grids, below 1e-4;
  - the collocation agreement with the isotropic omega = 3 eigenvalue, below 1e-4;
  - the absence of oscillatory candidates on every search row that is not ill-posed, at every combination;
  - the symbolic GGS master equation;
  - the full Bronnikov case list.

## Design runs (exploratory)

Two runs on the compute workstation's CachyOS distribution (Zen 4; CPython 3.14.7, NumPy 2.5.4, SciPy 1.18.1, numpy
dispatch to X86_V4) wrote sha256 `952feea694cfbce944ffcb2e5351978a703cae12e90e0f9dcbda4786b4472470` in 12 s:

- native, OpenBLAS core SkylakeX;
- `OPENBLAS_CORETYPE=Haswell`.

Every verdict and value string equals the first record's. The self-test passes, and passes under `-O`.

## Predictions

| Id | Run | Predicted result | Counts against |
|---|---|---|---|
| R1 | Intel SDE 10.13.1 `-hsw -follow_subprocess`, podman, Ubuntu 26.04 userland (glibc 2.43), `--out` and `--self-test` | sha256 `952feea6…`; self-test PASS | other bytes, or a guard refusal |
| R2 | the same under an Ubuntu 24.04 userland (glibc 2.39), the userland the first prediction named | sha256 `952feea6…`; self-test PASS | other bytes, or a guard refusal |
| R3 | `ci/runner_image.sh` with `--check` against the retained record | PASS | a byte mismatch or a refusal |
| R4 | each of R1 to R3 | finishes without a margin or figure refusal | a refusal that names a row |

The interpreter, virtual environment and checkout are those of the design runs, mounted read-only into each
container. `OPENBLAS_NUM_THREADS=1`.
