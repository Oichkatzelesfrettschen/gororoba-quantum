# Review record: free-fermion energy-teleportation chain reference

Pull request 1196. Local round: `codex` on gpt-daybreak-blue-latest at medium effort (reviewer) and `agy` on
gemini-4-neon-medium (red team), both reading commit d95a40492919207799906cacf2466c1d8a6b6673 on one brief; the
Advisor last. Fixes land in the ten commits a442e0b89 through 232efc854, and in f6b518b0c, which follows them. Raw reviewer output stays in the
session's ignored files.

## Reconciliation

| # | Finding | Raised by | Verdict | Evidence or fix | Advisor |
|---|---|---|---|---|---|
| 1 | Gate `core-record-check-09` lacks `replays`; the float record is unbound in `ci/runner_image_records.json` | codex, agy | survives | d448c049b: `replays` added, record bound with its producer line | confirmed |
| 2 | The record needs one BLAS thread and the gate does not enforce it | codex, agy | survives | a442e0b89, 5fb5a5469: the script pins the thread count through threadpoolctl (pinned in `ci/requirements-ci.txt`) and records it; `--check` matches with 32 threads exported | confirmed |
| 3 | `check_orientation` presumes the orientation LAPACK returns | agy | survives | 42097419a: the wrong orientation is forced from the parity of the returned pair | confirmed |
| 4 | "Shares no formula" overstates independence; `wrong_sign_rise` used the free-fermion angles | codex, agy | survives | 7224f08b8: dense optimum angles; component-by-component independence statement | confirmed |
| 5 | README: two bounds rounded down, a window's point count, "before the runs" | codex, agy | survives | 2e73c6dfd, 232efc854 | confirmed |
| 6 | `pairs_item` and `dense_item` loop serially over sites | codex | boundary | f3165838e: the pool item is the job; the Bob sites of one Alice share a ground state and its memoized Pfaffians, and a map nested in a pool worker runs on one slot (`gororoba_quantum/parallel.py`); `ci/AGENTS.md` ("parallel.py") applies to independent items | not settled by a comment alone; the rule text is cited here for the hosted round |
| 7 | The heading "[E][I]" slug differs between the link checker and GitHub | agy | survives | 3ff40170d: the checker keeps an undefined reference tag literal, with a planted-defect test; five links repointed | confirmed; the change is repository-wide |
| 8 | The cited gororoba-math commit moved | agy | survives | 40328ec68, f6b518b0c: the merge commit 40f94e60b of gororoba-math and the two unchanged digests | confirmed |

Both reviewers: the critical exponent 9/2 of E_B follows from E_B = A²/(2C) at small A and the 9/4 exponent of the
YY correlator; the reference adds amplitudes, boundary dependence of C_b, protocol angles and controls, and no
independent scaling mechanism. The README states the factor-two identity; the open-work list names what a hardware
run must measure beyond state preparation (the device's own YY and K_b, information excess against the
record-independent floor, reversed-feedback and no-communication arms).

Conjectures proposed and open: boundary enhancement of E_B (ratio 22.3 ordered, 3.30 critical, 1.17 paramagnet in
`record.json`); directed asymmetry E_B(a, b)/E_B(b, a) = C_a/C_b at small A; collapse of the critical curves under
the open-chain chord distance.

Limits: the record is byte-stable on the CPU dispatch path that wrote it (`ci/AGENTS.md`, runner-image records); a
forced Haswell-core run moved 447 fields.

## After the round

- The macOS runners link numpy to Apple Accelerate, which threadpoolctl cannot see, so the one-thread requirement of
  finding 2 rejected every pool item there. d3f8a39a9 bounds the libraries threadpoolctl lists, skips the two thread
  tests on an empty list, and rewrites the record in the runner image under the new script digest; the ledger is
  rebound. On macOS the bound therefore covers nothing, and `--check` compares the record's values at ten significant digits
  there, leaving the thread count and the last bits unchecked.
- Advisor, on d3f8a39a9: the record check leaves the environment block out of its comparison, so an empty library
  list on another platform would pass unbounded. The script now accepts an empty list on darwin alone
  (`blas_bound_holds`, with a planted-value test), and the record is rewritten and rebound again.
- The branch merges main at 0a89b7368; a third receipt revalidates the stop-report step that main closed against the
  same note.
- 75aa56ffd appends two plan-tracker receipts that bind the Casimir note's digest after its new section.
- These commits follow the head the two reviewers read.

## Hosted round

Codex reviewed 2bf9d2cd0 (round 1 of 1) and raised two findings; both threads carry a reply and are resolved.

| # | Finding | Verdict | Fix |
|---|---|---|---|
| H1 | `test_retained_record_validates_and_names_the_current_script` runs in the hosted lane and compares the record's script digest, which the root guide assigns to on-demand gates | survives | 59f99635b: the test carries `audit`; gate `core-record-check-09` compares the same digest through `--check` |
| H2 | `dense_summary` loops serially over the independent ordered pairs of each dense ground state (finding 6 of the local round, recorded there as a boundary) | survives | 2ddbef794: the eigensolves map first, the ordered pairs of all six (n, k) then map as one list with each item carrying its ground state, and `dense_reduce` takes the maxima and minima; the record rewritten in the runner image differs from its predecessor in the script digest alone |

The loop of `pairs_item` over the Bob sites of one Alice stays inside its pool item; the hosted round raised no
finding on it.

## Second local round

The standing pair (`codex` on gpt-daybreak-blue-latest at medium effort, `agy` on gemini-4-neon-medium) read
b70c7d3c6 on one brief covering the commits after d95a40492; the Advisor last. The agy run script reported a change
of the shared repository configuration during the run: another session's first push of an unrelated branch wrote its
upstream, and the tree under review stayed unchanged.

| # | Finding | Raised by | Verdict | Evidence or fix | Advisor |
|---|---|---|---|---|---|
| R1 | Both thread tests skip on an empty BLAS list on every platform, so an empty list on Linux skips where the bound fails | codex, agy | survives | 7bdb7aaa9: `visible_blas_or_skip` skips on darwin alone and fails elsewhere | confirmed |
| R2 | `test_pool_items_run_on_one_blas_thread` spies on `pair_row` alone; removing the bound from `dense_ground_item` leaves it green | agy, codex | survives | 7bdb7aaa9: a second spy reads the thread count inside `dense_ground` | confirmed; after its pass, the test run with the bound removed from `dense_ground_item` fails with "the dense eigensolve ran on BLAS threads [{3}]", and passes restored |
| R3 | The test calls the item functions in the calling process and exercises no spawned worker | codex | boundary | a spawned worker imports the module afresh, so a spy cannot follow it; `ordered_map` calls the same module-level functions, and gate `core-record-check-09` runs the pooled path end to end | confirmed as boundary |
| R4 | `dense_reduce` calls `ground_chain` outside `single_blas_thread` | agy | boundary | true as written; `dense_reduce` runs in the parent, which `main` holds inside `single_blas_thread` for `--out` and `--check`, so the record is bounded and only a direct call from a test runs it unbounded | confirmed as boundary |
| R5 | Line 5 named nine commits from d448c049b; `git rev-list --count d95a40492..232efc854` gives ten, from a442e0b89 | agy | survives | corrected above; f6b518b0c, cited by finding 8, follows the range (`git merge-base --is-ancestor f6b518b0c 232efc854` exits 1) and is named beside it | confirmed |
| R6 | "The byte comparison of `--check` alone decides" on macOS overstates it: `clean()` rounds every float to ten significant digits | codex | survives | 32ced7f10 restates the docstring of `single_blas_thread`; the sentence above is restated; the rewritten record differs in the script digest alone | confirmed |
| R7 | `dense_pair_item` rebuilds `ground_chain` and `Dense` for each of the 942 ordered pairs | agy, codex | boundary | cost only; on the workstation `dense_rows` and `dense_item` return equal values to the last bit on six N = 8 tasks (three couplings, full space and parity sectors), which shows the pool transport and ordering bit-neutral; both paths rebuild per pair, so the rebuild against a shared instance rests on single-thread determinism and on the rewrite at 2ddbef794 that changed the script digest alone, at ten significant digits | confirmed as boundary; evidence narrowed |
| R8 | A BLAS library loaded after the bound is entered would escape threadpoolctl (hypothesis) | agy | refuted | the script imports numpy and scipy (`scipy.linalg`, `scipy.optimize`) at module scope, lines 62 to 66, before any entry of `single_blas_thread`; the record's environment block lists both OpenBLAS instances | row requested by the Advisor; settled from the source after its pass |

Both reviewers confirmed the rest: the nine keys of `DENSE_DIFFERENCES` match `dense_pair_item`, every reduced
difference is an absolute value so 0.0 is its exact neutral element, `ordered_map` returns in submission order, the
script and record digests and the three plan receipts match the files at the head, and the audit mark keeps the
digest test out of the hosted lanes. The workstation run after the fixes: ruff format, ruff check and mypy exit 0;
the record rewritten in the runner image and its ledger check exit 0; `--check` and `--self-test` exit 0; 189
hosted-lane tests and 4 audit tests pass.

## Brief

# Brief: gororoba-quantum pull request 1196, the free-fermion energy-teleportation chain reference, its gate registration, and the updated Casimir and zero-point topic notes

Read first: the workspace AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of the workspace reference, then the gororoba-quantum worktree/AGENTS.md, the gororoba-quantum worktree/ci/AGENTS.md and the gororoba-quantum worktree/docs/README.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents and launch no other agent CLI. This host takes no jobs: run only reading commands (ls, cat, rg, git log, git diff, git show, command -v); run no python, pytest or build command. State any computation you would want as a command for the compute workstation instead of running it.

Material: the worktree the gororoba-quantum worktree at commit d95a40492 (branch qet-chain-free-fermion-reference); read the change with `git diff origin/main...HEAD`. Files: scripts/qet_chain_reference.py, tests/scripts/test_qet_chain_reference.py, docs/evidence/qet-chain-reference/ (prediction.md, prediction-addendum.md, README.md, record.json), tests/test_cli_self_tests.py, tests/test_cli_record_checks.py, ci/gates.json, docs/notes/topics/pais-claims-falsification.md, docs/notes/topics/casimir-wormhole-zpe-reconciliation.md, docs/notes/vacuum_field_run_opportunities.md, docs/README.md. Context: scripts/qet_two_qubit_reference.py, docs/state/research_state.json, and the cited Lean sources in the gororoba-math worktree at commit 25de4d576 (lean/GororobaMath/Relativity/CasimirPlate.lean, lean/GororobaMath/QuantumEnergy/TwoQubitTeleportation.lean).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The free-fermion computation in scripts/qet_chain_reference.py is correct for H = -h sum Z_n + 2k sum X_n X_{n+1} + c_N on an open chain: the Jordan-Wigner signs, the Majorana covariance, the Pfaffian evaluation of each Pauli string, the lowest-mode parity handling in the ordered phase, and the closed forms E_A = h <Z_a>, C_b = -<K_b>, A_ab = h <Y_a Y_b>, E_B = sqrt(C_b^2 + A_ab^2) - C_b. Status: computed (reported agreement with dense exact diagonalization to 7.7e-14 at N = 12 and 14, every ordered pair, three phases). Support: the script and record.json. Falsifier: a sign, index or boundary error that the N = 12, 14 comparison cannot see and that changes values at N = 64; a closed form that holds only for a subset of (a, b) (for example a < b, or bulk sites).
2. The dense path shares no formula with the free-fermion path, so their agreement is independent evidence. Falsifier: a shared helper, constant or convention through which one error passes both.
3. The controls can fail: each of the eleven source edits in the test file changes behavior the self-test detects, and none is equivalent to a no-op. Falsifier: a mutant the suite would pass, or a control whose assertion holds for any input.
4. The predictions were committed before the runs they test, and the README reports each deviation: the ordered XX sign, the failed window prediction at N = 256 (4.214 against [4.35, 4.65]), the confirmatory status of the gapped decay constants. Support: git log of docs/evidence/qet-chain-reference/. Falsifier: a prediction file changed after a result commit; a README sentence stronger than record.json supports; a claim of the 9/2 asymptote resting on values outside the record without saying so.
5. The fitted exponents and decay constants in the README equal what record.json holds, and the fit windows are stated. Falsifier: a number in the README absent from or different in the record.
6. The gate registration follows ci/AGENTS.md: the new rows in tests/test_cli_self_tests.py and tests/test_cli_record_checks.py and the gate core-record-check-09 in ci/gates.json, with time budgets that match the measured runtimes; the record is reproducible only with one BLAS thread, and the gate enforces or states that. Falsifier: a gate that passes without running the check; a budget or environment assumption the gate does not set.
7. The edits to pais-claims-falsification.md and vacuum_field_run_opportunities.md agree with docs/state/research_state.json (Kingston and IQM Garnet energy-teleportation claims: values, uncertainties, verdicts). Falsifier: a number, sign or verdict in the notes that the registry does not hold.
8. The new section "The amplitude ratio as a count" of casimir-wormhole-zpe-reconciliation.md states each item with its evidence class and no more: the two Lean identities restate the definition of the ratio; the species-bound reading is an inference on order-of-magnitude bounds; the Ford-Roman and Maldacena-Milekhin-Popov numbers are arithmetic on their cited equations (gr-qc/9510071 Eq. 51; 1807.04726 Eq. 2.3 and 5.31). Falsifier: an arithmetic error; a sentence that presents an inference as proved; a Lean citation (path, sha256, commit) that does not match the cited commit; a claim that a branch under review is on main.
9. The change follows the repository guide: no hardware submission path; seeds (none are used); CPU-bound loops through gororoba_quantum/parallel.py; no local absolute path, host name, account identifier or text from a private repository; documents mapped in docs/README.md. Falsifier: a file:line that breaks one.

## Questions to answer

- Defects in code, tests, records and notes, with file:line.
- Is the distance-decay result (E_B exponent equals twice the YY correlator exponent; approach to 9/2 at criticality) an elementary consequence of E_B ~ A^2/(2C) at small A? If so, what does the reference add beyond the correlator, and what would a hardware run on 16 or more qubits have to measure to test more than state preparation?
- Conjecture where nothing is posited: structure in E_B(a, b) the record suggests and no document states (boundary effects, asymmetry between a < b and a > b, dependence on site parity), each with its falsifier and cheapest test.

Report ranked by consequence, every finding tied to a file:line, a command with its output, or a record key, each marked proved, computed, measured or hypothesis. Print the report as your answer, under 150 lines.

