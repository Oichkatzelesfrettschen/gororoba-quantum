# Brief: gororoba-quantum PR 1059, pathion_gram_moment (head fb0a44751)

Read first: AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of gororoba-infrastructure/workspace/reference.md, then AGENTS.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host runs no builds, Lean, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command and the output that would confirm or refute the claim, and the orchestrator runs it on the compute host.

Material: worktree . on branch pathion-gram-moment; `git diff origin/main...HEAD` there (the run directories under results/live are large; read record.json, CASE.md and collect.json selectively). Files: gororoba_quantum/pathion_gram_moment.py, tests/gororoba_quantum/test_pathion_gram_moment.py, gororoba_quantum/experiments.py and live_run.py (registration), docs/evidence/qrng_seeds/allocations.json (two runtime rows), results/live/PATHION_KERNEL_MAP_FINDINGS.md (new section), results/live/2026-11-28T230656.807321Z/CASE.md (the approved case), the binding dry run 2026-11-28T231045.476264Z and the run 2026-11-28T231158.410069Z (job dc5lvouq4uuc73aagfr0, ibm_kingston).

Role: red-teamer. Try to break each claim: construct counterexamples, find hidden assumptions, and attack the controls; a claim you cannot break is reported as such with what you tried.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The 2 x 2 block M = D_i + t X D_j of the coset pair {x, x XOR m} is the restriction of L_(e_i + t e_j) to that pair, and N = number of blocks with det M = 0. Status: computed (test against cd_core.left_mult_matrix_exact; counts 8, 12, 4, 0). Falsifier: a block or count that disagrees, or an orientation error in M.
2. The circuit (Bell pair on data and reference, selector-LCU of B = M/2 with W = diag(U_0, U_1), then of B^T with W^T, measure all) gives P(both selectors 0) = tr((B^T B)^2)/2, 1/2 aligned and 1/4 misaligned; the one-selector circuit gives 1/2 always. Status: computed (statevector against closed form). Falsifier: a qubit-ordering or adjoint error, or a case where W^T does not encode B^T.
3. Full depolarization of the two selectors gives P(00) = 1/4, so misaligned blocks are a fixed-point null and the integer count above 3/8 needs no visibility. Status: argued in the module docstring. Falsifier: a realistic channel (amplitude damping, readout asymmetry) that moves the null and the bound on how far.
4. The run followed the approval rules: case written before submit with predictions, approval quoted, binding dry run and submit through approved_run.sh, seeds from QRNG indices with ledger rows, the module bytes that ran (sha256 4b58d6c3) are the first commit. Status: documented. Falsifier: a rule of AGENTS.md ("QPU time and calibration", "Seeds", "Records") the run or the PR breaks.
5. Every preregistered rule held (counts exact pooled and on 14 of 14 replicas; null 0.2505 [0.2464, 0.2547]; signal 0.4745; first moment 0.492; no void replica). Status: measured. Falsifier: a recomputation from collect.json that differs, or an interval computed wrongly.

## Questions to answer

- Is the integer count a stronger nullity estimator than the retained coset-block contrast method of the same findings file, and what does this run add beyond it?
- The retention bookkeeping is incomplete (retain_run.sh blocked by job dc56efeq4uuc73a9r0i0 of branch a5-242-orientation-run). Is anything in the PR wrong because of that, beyond the missing acquisition row?
- Conjecture where nothing is posited: higher moments, mixed polarized blocks, or larger cosets as next observables, each with a falsifier and cheapest test.
- Defects with file:line.

Report ranked by consequence, each item tied to a file:line, a command with expected output, or a measured value, marked proved, computed, measured or hypothesis. Print it as your answer, under 200 lines.
