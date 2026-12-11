# Review record: one IBM Open Plan account runs every case (gororoba-quantum PRs 1238, 1240 and 1243)

- **Tier.** T3 under `workspace/review_tier.py`: the change alters a rule's meaning and spend routing.
- **Readers.** `codex` (gpt-6.2-sol, high, read-only, no MCP servers or apps) and `agy` (gemini-4-neon-high) on one
  brief per round, then the Advisor. The owner chose the pair alone when offered further readers.
- **Heads.** Six local rounds ran on PR 1238 from a1b1ce44 (the first head of closed PR 1237) to 51ad25521; `codex`
  read through c569a1f9d and only `agy` read 51ad25521. PR 1240 carries the same content on its fifteen paths in three
  commits, each passing `scripts/plan_tracker.py check`, plus `tests/scripts/test_n21_runner_account_guard.py`, which
  no local reader read. The hosted Codex round on d7bcfb324 completed with no findings, pr.yml passed 10 of 10, the
  owner chose to merge on the consult, and the merge landed as 709eef226.
- **Placement.** The review rule puts this record in the repository before the merge; PR 1240 merged without it, and
  the record lands afterward.

## Findings

| Round | Head | Reader | Finding | Outcome |
|---|---|---|---|---|
| 1 | a1b1ce44 | both | `account-access.md`, `machine-capabilities.md` and the notes index still directed the second account (blocker) | Fixed in 78cf8fc3a |
| 1 | a1b1ce44 | both | `qpu_cases.py` wrote the second-account selector into every measurement-sequence case (blocker) | Fixed in 78cf8fc3a |
| 1 | a1b1ce44 | both | `n21_dose_run.sh` exported the second-account selector for submission | Fixed in 78cf8fc3a: `--submit` exits 2 |
| 1 | a1b1ce44 | codex | the guide and PR body stated the account's status (blocker) | Fixed in 78cf8fc3a |
| 1 | a1b1ce44 | both | 5.4 and 5.6 paraphrase punctuation, the parallel-invocation sentence, the default scope | Fixed in 78cf8fc3a |
| 1 | a1b1ce44 | codex | the readout plan's pilot step stays `doing` for a pilot that ran | Residual: its action and the plan's next action state the run; the step closes when the experiment revalidates its earlier receipts |
| 2 | 78cf8fc3a | codex | the readout dry-run command and the detuning envelope fallback named the second account (blocker) | Fixed in 8b85cd923 |
| 2 | 78cf8fc3a | agy | an added plan receipt failed `core-plan-tracker` on two unrelated stale steps (blocker) | Fixed in 8b85cd923: the receipt is withdrawn, and the step text changes through `plan_tracker.py` |
| 2 | 78cf8fc3a | both | SDK resolution order, the per-selector lock, inventory wording, the PR-body paraphrase | Fixed in 8b85cd923 |
| 2 | 78cf8fc3a | codex | a commit message and a runner comment describe the former layout | Boundary: `gororoba_quantum/ibm_account.py` keeps its named-account sample, since retained records pin its bytes; the runner comment is reworded |
| 3 | 8b85cd923 | codex | the primorial `hardware-case` step pointed at a case naming the second selector (blocker) | Fixed in e6d35fcbd and 05a330ce4 |
| 3 | 8b85cd923 | codex | a nonempty `QISKIT_IBM_TOKEN` outranks the saved default (blocker) | Fixed in e6d35fcbd: both runners refuse it |
| 3 | 8b85cd923 | both | the SDK fallback chain and the nonempty-token rule | Fixed in e6d35fcbd |
| 4 | e6d35fcbd | codex | the measurement-sequence `successor-case` step went stale after the ibm_fez run (blocker) | Fixed in 05a330ce4 |
| 4 | e6d35fcbd | codex | the primorial edit dropped the stage-1 decision rule | Fixed in 05a330ce4 |
| 4 | e6d35fcbd | codex | the guards assume the Open Plan account is the store's marked default | Residual, stated in the PR 1240 body |
| 5 | 05a330ce4 | codex | the readout design linked the historical admission route as live | Fixed in c569a1f9d |
| 6 | c569a1f9d | both | the Heron idle-readout design kept an open approval step for a case that ran; dose texts implied approval alone lifts the refusal | Fixed in 51ad25521, which `agy` read and confirmed |
| Final | 51ad25521 | Advisor | 78cf8fc3a failed the plan-tracker gate alone; no regression test held the runner refusals; the pin classification was unstated | Answered at d7bcfb324: replayed as PR 1240; the guard test passes 9 of 9 and fails 7 of 9 against the earlier runners, with both controls passing on both; the PR 1240 body classifies the two pinned files as commit-bound evidence |

Two `agy` runs, on 78cf8fc3a and 05a330ce4, exited 5 when the checkout's `.git` changed during the run (branch cleanup
and a new commit); each
report was complete, and the tree check, not the reader, saw the change.

## Residuals

- The guard test's two control cases rewrote the first plan log of each runner in the ignored `docs/local/` of the
  checkout running pytest; PR 1243 removes that (below).
- `scripts/n21_detuning_sign.py --preflight` and `scripts/n21_dose_decisions.py --preflight` bind no instance digest.

## PR 1243: the guard test runs from a temporary git root

- **Tier.** T3 under `workspace/review_tier.py`: the change edits subprocess-launch lines. The owner chose the pair
  alone when offered further readers.
- **Readers.** `codex` (gpt-6.2-sol, high) and `agy` (gemini-4-neon-high) read 8b3a13f06 on one brief with four claims;
  1bead1c07 and 9b2bd8959 carry their fixes, which no local reader read. `agy` exited 5 because 1bead1c07 moved HEAD
  during its run; its report was complete and named the move. The Advisor read 9b2bd8959.
- **Measured at 9b2bd8959.** `python3 -B -m pytest -q -p no:cacheprovider tests/scripts/test_n21_runner_account_guard.py`:
  9 passed, also with `GIT_DIR` and `GIT_INDEX_FILE` set to nonexistent paths, and `docs/local/` holds no plan log
  afterward. The same file against the runners of 709eef226^1 (before PR 1240): the seven refusal cases fail and both
  controls pass. Main's earlier test in the same worktree wrote three plan logs into `docs/local/`.

| Head | Reader | Finding | Outcome |
|---|---|---|---|
| 8b3a13f06 | codex (blocker), agy | the fixture's git calls inherited `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE`, so they could reach the real checkout | Fixed in 1bead1c07: git runs with every `GIT_*` variable removed |
| 8b3a13f06 | codex, agy | host git configuration (signing, hooks, `init.templateDir`, `core.excludesfile`) could fail or hang the fixture commit, which had no timeout | Fixed in 1bead1c07 (system and global configuration off, no signing, `--no-verify`, a 30 s timeout) and 9b2bd8959 (empty template, fsmonitor off) |
| 8b3a13f06 | codex, agy | the refusal cases accepted any exit 2, so a usage or missing-root exit could stand in for the guard | Fixed in 1bead1c07: each case asserts its refusal message and an absent temporary `docs/local` |
| 8b3a13f06 | codex, agy | the claim that the test leaves the checkout unchanged covers plan logs only; pytest without `-B` writes bytecode | Narrowed to plan logs; the gate runs pytest with `-B` |
| 8b3a13f06 | agy | unused `noqa` codes, a sort used only for a truth test | Fixed in 9b2bd8959 |
