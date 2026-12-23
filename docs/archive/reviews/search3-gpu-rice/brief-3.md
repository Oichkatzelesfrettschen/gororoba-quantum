# Review of the resolved head: gororoba-quantum PR 1379 (search3 GPU medians, Triton partial sums, core prefetch)

You read the head after two readers' findings were fixed (commits 7b197ecff, 8f8929dbf, 8d6a1e533 on top of 6d55be650).
Files: docs/evidence/tess-tglc-star-model/blind_search_ccd.py, gororoba_quantum/tess/blind_search.py and the tests
tests/test_tess_blind_search.py, test_tess_blind_search_ccd.py, test_tess_search3_batched_modes.py,
test_tess_search3_prefetch.py; the census records under docs/evidence/tess-tglc-star-model/*narrow-census*.

## Claims (status asserted by the author; falsify each)
1. Every moved stage returns the sequential route's bytes: GPU window medians vs clean_cube (including numpy's
   masked-median path below 600 samples), Triton partial sums vs the loop route, threaded matched_filter vs one call.
2. window_clean() picks the GPU route only with a CUDA device and clean_cube otherwise, for V4, V4k* and stage 2.
3. Prefetch: core files are byte-identical to the sequential run; a repeated core is prepared and written once; the
   worker's CUDA work and the scoring thread are safe on the shared default stream because a preparation hands over
   host arrays only; a failed preparation raises when its core is taken and leaves no worker.
4. matched_filter's threads are bounded by parallel.workers(); the repository rule on parallel.py is met by that bound
   and the stated reason for threads over processes.
5. Each new or changed test fails without the behavior it guards; the equality tests compare bytes, not values.
6. Without torch the test files skip and do not error (packet no-torch.log); on the GPU host 66 pass (gpu-suite.log).
7. The census records state their predictions verbatim, their timing order honestly, and the committed scripts equal
   the scripts that ran up to formatting and strict=True on equal-length zips.

## How to read without a shell
Your sandbox allows reads anywhere in this tree and only these exact shell commands: pwd, ls, git status, git status
--short, git log --oneline -20, git diff origin/main...HEAD, git diff --stat origin/main...HEAD, git show --stat HEAD.
Everything else you would run has been run for you, and its output is in local/reviews/search3-gpu-rice/packet/:
- workspace-AGENTS.md: the workspace guide (outside this tree); read it first.
- diff.txt: `git diff origin/main...HEAD`; reconciliation.md: the first readers' findings and their dispositions.
- the test and measurement logs named below.
Treat a log as the author's measurement: you can check that the code it ran would produce it. When a claim needs a run
that is not in the packet, say which command would settle it rather than guessing its outcome. Change no file, start no
job, spawn no subagents. Report a private fact by category and location, never its value.

## Output
For each claim: holds or fails, with file:line and the concrete input that breaks it. Then each disposition in
reconciliation.md that you dispute, with the evidence. Then any other defect, most severe first. At most 1400 words.
