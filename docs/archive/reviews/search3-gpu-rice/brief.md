# Adversarial review brief: search3 GPU and threading speed-ups (gororoba-quantum PR 1379)

Read first: the workspace AGENTS.md, then the repository AGENTS.md in this worktree.
Working directory and only target: the repository root (branch tess/search3-gpu-rice, head 6d55be650, base origin/main).
Diff to review: `git diff origin/main...HEAD` over six files: docs/evidence/tess-tglc-star-model/blind_search_ccd.py, gororoba_quantum/tess/blind_search.py, tests/test_tess_blind_search.py, tests/test_tess_blind_search_ccd.py, tests/test_tess_search3_batched_modes.py, tests/test_tess_search3_prefetch.py. `git log origin/main..HEAD --no-merges` gives the eight commit messages.

Rules: change no file, start no job, run no GPU code and no test (the host's GPU is shared), spawn no subagents. Use read-only commands only (ls, cat, rg, git log, git diff, git show). Report each finding with file:line, the claim it breaks, and the input that breaks it.

## Claims to attack (status: each is a claim; support; falsifier)

1. Bit equality. Each moved stage (GPU V4 window medians, the Triton partial sums, the threaded matched filter, the shared core preparation for forward/cdP/cdsP, and --prefetch) produces outputs equal in every bit to the sequential CPU route. Support: tests named in the commit messages. Falsifier: a path where an input (NaN pixels, a short cube, an odd window, a mask edge, a dtype change, float accumulation order) gives different output, or a test whose comparison can pass when the outputs differ (tolerance, wrong array compared, a skip that hides a failure).
2. Thread and GPU safety. The matched-filter pool and the prefetch worker share no mutable state with the scoring thread; one prepared core is held at a time; exceptions in the worker reach the caller; no thread or pool outlives search_cores. Falsifier: a shared buffer, an unjoined thread, a swallowed exception, an unbounded queue, CUDA work issued from two threads without a stream or synchronization guard.
3. Mode batching. A comma-joined MODE writes each mode's folder exactly as a single-mode run does, and the shuffles of cdP and cdsP do not alter the shared images used by later modes. Falsifier: an in-place shuffle of a shared array, a mode-order dependence, an RNG stream that depends on which modes run together.
4. local_peaks early stop. Stopping at the limit returns the same first 200 peaks as a full scan. Falsifier: an ordering in which the full scan would rank a later candidate above an earlier one.
5. Tests fail without the change. Each new test fails on a plausible defect (the handshake for prefetch, the planted footprint flip for matched_filter). Falsifier: a test that passes on a broken implementation.
6. Defaults. Without --prefetch and with a single MODE, behavior and output equal origin/main. Falsifier: a changed default, a changed CLI parse, a changed file name.

## Output
A list of findings, most severe first, each with file:line, claim number, mechanism, and the breaking input; then a list of claims you checked and found holding, with the lines that hold them.
