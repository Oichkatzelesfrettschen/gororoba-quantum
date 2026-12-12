# Prediction: completed guards of the stability verdicts producer on held-out numeric identities

Written before the held-out runs, at the commit that adds it beside the producer
`scripts/cataldo_stability_verdicts.py` with its completed guards. The earlier predictions,
[prediction-stability-verdicts.md](prediction-stability-verdicts.md),
[prediction-stability-verdicts-revision.md](prediction-stability-verdicts-revision.md) and
[prediction-stability-verdicts-headroom.md](prediction-stability-verdicts-headroom.md), keep their bytes and outcomes.

## What changed and why

Two further readers of the headroom revision, grok and opencode on muse-ember, each found comparisons that
`headroom()` missed. Each gave a hand-built spectrum on which the grid and the headroom check pass while a move
inside the declared drift changes the decision or a written string.

- **The coarse top of the second map scale.** The positive-growth test reads the largest real part of all four
  spectra; `headroom()` compared only the coarse top of map scale 2.0 and the fine tops with the floor.
- **Orderings shielded by unconverged values.** `classify()` orders the converged growing values and the converged
  complex candidates. `headroom()` ordered the top two of the unfiltered fine grid and matched its first five
  candidates, so a faster unconverged value hid the converged order from the check.
- **Written values whose move exceeds the edge guard.** A written value moves by DRIFT times an eigenvalue's
  modulus, not its own size: the imaginary part 0.1767 and Re(s) 0.0685 of the stiffness 10 pair sit at about 0.94
  of the 1e-8 edge, and the collocation distance 0.1777 can move by about twice it.

The producer now:

- checks the largest real part of each of the four spectra against the floor band, widened by the move of every
  value that can become that top;
- checks orderings and pair matches over the loose set of each scale, the fine-grid values that converge at some
  threshold of the band under some identity, which holds every converged set the decision can read; adjacent
  growing values and adjacent candidates must be separated by more than the drift, and a chain of such gaps keeps
  any two apart;
- passes each written value a bound on its move to `figures()`, which refuses a value closer than that bound to a
  rounding end;
- reads the GGS tops from the spectrum of `cws._control_item`, recomputed by the same helper (the self-test
  requires equal values), so their move is bounded the same way;
- centers the convergence band of each map scale on its own threshold key.

The new checks can only refuse. A row they accept writes what the headroom revision wrote.

## Design runs (exploratory)

On the compute workstation's CachyOS distribution (Zen 4; CPython 3.14.7, NumPy 2.5.4, SciPy 1.18.1):

- native and `OPENBLAS_CORETYPE=Haswell` runs write sha256
  `4d968411a0b53bdc00bcbbaf1e6b619510af6bb1b8a971448c515f05b002e8f9`, byte-equal to the retained record;
- the 24 unit tests pass, among them the three reader spectra, each refused;
- the self-test passes, and passes under `-O`.

## Predictions

| Id | Run | Predicted result | Counts against |
|---|---|---|---|
| D1 | Intel SDE 10.13.1 `-hsw -follow_subprocess`, podman, Ubuntu 26.04 (glibc 2.43), `--out` and `--self-test` | sha256 `4d968411...`; self-test PASS | other bytes, or any refusal |
| D2 | the same under Ubuntu 24.04 (glibc 2.39) | sha256 `4d968411...`; self-test PASS | other bytes, or any refusal |
| D3 | `ci/runner_image.sh` with `--check` against the retained record | PASS | a byte mismatch or a refusal |
| D4 | each of D1 to D3 | no headroom, margin, figure or drift refusal | a refusal that names a row |

`OPENBLAS_NUM_THREADS=1`. The interpreter, virtual environment and checkout are those of the design runs, mounted
read-only into each container.
