# Prediction: headroom guard of the stability verdicts producer on held-out numeric identities

Written before the held-out runs, at the commit that adds it beside the revised producer
`scripts/cataldo_stability_verdicts.py`. The earlier predictions,
[prediction-stability-verdicts.md](prediction-stability-verdicts.md) and
[prediction-stability-verdicts-revision.md](prediction-stability-verdicts-revision.md), keep their bytes and outcomes.

## What changed and why

The repair-pass review of the revised producer found classes that the threshold grid cannot see.

- **Eigenvalue ties.** The nearest-eigenvalue choice, the order of the fastest growing values and the order of the
  fastest complex candidates compare eigenvalues with each other, so no threshold moves them.
- **Breakpoints between sampled levels.** A decision can change between the three sampled levels of a threshold.
- **Large complex values.** A relative move of 1e-10 on an eigenvalue of modulus 4000 moves its real part by 4e-7,
  across the growth floor.

The revision adds `headroom()`. Every quantity the decision reads must lie outside its threshold's band [t/1.1, 1.1 t],
widened by the move that a relative eigenvalue drift of DRIFT = 1e-9 causes. Every ordering the decision reads must
be separated by more than that drift. The measured drift between identities is at most 5.8e-11.

The dense eigensolver returns exact real values or exact conjugate pairs, so a real value leaves the real axis only
by colliding with a neighbor. A first design checked collisions for every converged real value. On every growing
and none row it flagged the cluster of rounding-level values near zero (|s^2| about 1e-9). The design runs below are
exploratory.

The cluster near zero is left to the measured identities and the count cut's margin, because a non-normal operator
can split it by more than a linear drift. Collisions are checked for real values whose modulus exceeds the count cut.

The revision also restores raw checks the review named:

- the ghost-scalar equivalence on raw growth times;
- the collocation agreement and the written bounds in `validate`;
- the background status string;
- finite spectra at every entry, and the convergence threshold of each map scale under its own key.

## Design runs (exploratory)

On the compute workstation's CachyOS distribution (Zen 4; CPython 3.14.7, NumPy 2.5.4, SciPy 1.18.1):

- `headroom()` over the sixteen search and probe rows and the four Bronnikov cases reports nothing;
- native and `OPENBLAS_CORETYPE=Haswell` runs write sha256
  `4d968411a0b53bdc00bcbbaf1e6b619510af6bb1b8a971448c515f05b002e8f9` in 13 s;
- that record differs from sha256 `952feea6...` by the rule field `"drift": "1e-09"` alone;
- the self-test passes, and passes under `-O`.

## Predictions

| Id | Run | Predicted result | Counts against |
|---|---|---|---|
| H1 | Intel SDE 10.13.1 `-hsw -follow_subprocess`, podman, Ubuntu 26.04 (glibc 2.43), `--out` and `--self-test` | sha256 `4d968411...`; self-test PASS | other bytes, or any refusal |
| H2 | the same under Ubuntu 24.04 (glibc 2.39) | sha256 `4d968411...`; self-test PASS | other bytes, or any refusal |
| H3 | `ci/runner_image.sh` with `--check` against the retained record | PASS | a byte mismatch or a refusal |
| H4 | each of H1 to H3 | no headroom, margin or figure refusal | a refusal that names a row |

`OPENBLAS_NUM_THREADS=1`. The interpreter, virtual environment and checkout are those of the design runs, mounted
read-only into each container.
