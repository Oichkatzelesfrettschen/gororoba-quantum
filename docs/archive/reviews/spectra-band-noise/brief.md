# Brief: red noise over the whole band, fitted before or together with a sinusoid (gororoba-quantum, branch spectra/band-noise)

Read first: WORKSPACE/AGENTS.md, then AGENTS.md of the worktree you start in. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Run code with "$PYTHON", environment GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=2. Do not use the graphics card. Scratch goes to a directory you make with mktemp -d.

Material: the git worktree you start in; `git diff origin/main...HEAD`. Code: gororoba_quantum/spectra/band_noise.py, tests/gororoba_quantum/test_spectra_band_noise.py, docs/evidence/spectra-band-noise/. Data, read-only: the EPTA release at EPTA and NANOGrav at NANOGRAV.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. `BandNoise.scan`, `log_likelihood`, `sizes` and `joint` compute what their docstrings say. Falsifier: a dense computation over the arrivals that differs beyond rounding.
2. `joint` is twice the gain in log-likelihood of sinusoid and law over law alone, each at its maximum over the grid of laws. Falsifier: a law that the grid misses by more than 0.4 in log-likelihood on one of the 24 pulsars, or a case where the coarse grid makes a name.
3. Under one bar for both orders (controls.py, PREDICTIONS-controls.md) the joint fit names 3 to 6 points more of the signals at random periods and 25 to 32 points more of the strong ones over 1,000 days. Falsifier: another difference between the two orders that can carry the gain, or a fault in both_orders() or bars().
4. Noise with a bend passes the bar in 30 to 44 percent of draws, and the rate follows the precision of the pulsar. Falsifier: a fault in shaped(), or a bar that a real search would set otherwise and that removes the excess.
5. K1 to K5 and C1 to C4 were fixed before the run. Falsifier: git history, or a pilot on test data that the predictions do not state.
6. The two open peaks of NANOGrav are neither confirmed nor shown to be noise. Falsifier: a reading of open-peaks.json and the joint record that decides one of them.
7. README.md states only what the records hold, and no sentence says more than its number.

## Questions to answer

- Defects with file:line, in code, tests and text. Which test passes for the wrong reason, and which prediction could hardly fail?
- What is the smallest change of the noise model that keeps the power at long periods and holds the bar under bent noise? Test it if you can.
- Does fit() still stop short of the best law anywhere on the 48 data sets?
- Which statement here is weakest?

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 100 lines. Stop each shell job you left in the background, then end with a last line `VERDICT: proceed` or `VERDICT: fix first`.
