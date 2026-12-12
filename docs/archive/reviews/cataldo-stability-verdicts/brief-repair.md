# Brief: repair pass on the identity-stable Cataldo stability record (gororoba-quantum, branch cataldo-stability-verdict-record)

Read first: the workspace guide (`AGENTS.md` at the workspace root), then AGENTS.md and ci/AGENTS.md.

Work read-only. Change no file except your report. Never commit, push, stash, submit to a provider or start a cloud resource, and spawn no subagents. This host takes no computation: run only `ls`, `cat`, `rg`, `sed -n`, `git log`, `git diff`, `git show`, `wc` and `command -v`. Run no Python, no test and no build. State a computation as a request with its exact command and expected cost. Hand algebra is welcome.

## Material

- Worktree the worktree, head 7738228192b97b581faf6341dc795e714e27f1ec. The repair is `git diff f7be55137..HEAD`; the first round's reports and their dispositions are docs/local/reviews/cataldo-stability-verdicts/codex.md, docs/local/reviews/cataldo-stability-verdicts/agy.md and docs/local/reviews/cataldo-stability-verdicts/reconciliation.md.
- Pinned reference, unchanged: scripts/cataldo_wormhole_stability.py.
- Measured on the compute workstation:
  - At a08aa0f61: native, `OPENBLAS_CORETYPE=Haswell`, Intel SDE `-hsw` under Ubuntu 26.04 (glibc 2.43) and under Ubuntu 24.04 (glibc 2.39) all wrote sha256 952feea694cfbce944ffcb2e5351978a703cae12e90e0f9dcbda4786b4472470.
  - The runner image passes `--check`.
  - `ci/run_gates.py` passes both gates.
  - At the head: 16 unit tests pass, tests/ci 231 pass, and the links resolve.
- The prediction docs/evidence/cataldo-wormhole/prediction-stability-verdicts-revision.md entered at a08aa0f61, before the held-out runs.

## Claims (status, support, falsifier)

1. **Each disposition marked fixed is fixed.** Falsifier: a finding whose counterexample still passes at the head.
2. **The 3^8 grid with the deciding eigenvalue fixed closes the combined-threshold and moved-eigenvalue classes.** Falsifier: a spectrum where every combination agrees, yet an identity-sized move changes the written bytes.
   - Name the thresholds that remain outside the grid: the factor 10 * MARGIN in the Bronnikov floor check; the 2.0 pair factor; `nearest()`.
3. **rounded() returns the exact interval of values that round to its text.** Check this at a power of ten, for negative values, at count 1 (where text can be 1E+1), and when the first quantize lands exactly on a half-even tie.
4. **pinned_bronnikov reproduces cws._bronnikov_item's reading from the same spectra.** Falsifier: a field it computes differently, such as the grid of the wide scale or the [:3] slice.
5. **The record's new fields stay identity-stable.** Falsifier: a field that holds a float-derived value without the figure guard.

Report: a verdict per claim with file:line, the smallest fix for each failure, and other defects by severity.
