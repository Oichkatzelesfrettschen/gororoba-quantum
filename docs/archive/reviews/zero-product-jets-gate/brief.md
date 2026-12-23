# Brief: on-demand gate for the zero-product jets record, one review-index row, one timing sentence (gororoba-quantum)

Read first: `AGENTS.md` and `ci/AGENTS.md` of this repository ("On-demand gates"). Work read-only: change no file
except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents.
You may run git and read files. Do not run `zero_product_jets.py --check` (five minutes on six workers); you may run
its `--self-test` if it stays under 5 minutes, in the checkout as it is.

Material: this worktree, branch `pool/review-index-jets-gate`, reviewed commit a single commit on `origin/main`
(read it with `git diff origin/main...HEAD`). Three files change: `ci/gates.json`,
`docs/archive/reviews/README.md`, `docs/evidence/a5-kernel-attachments/README.md`.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The new gate `core-a5-zero-product-jets` in `ci/gates.json` runs the command the record's README documents for
   `--check`, from the repository root, and replays `docs/evidence/a5-zero-product-jets/result.json`. Status:
   measured (one run: `check: bytes equal`, exit 0, 305 s wall on six workers). Support: `ci/gates.json`,
   `docs/evidence/a5-zero-product-jets/README.md` (the "Usage" block near line 249), the script's `main`.
   Falsifier: the script's `--check` reads another file or needs an argument; the entry breaks a rule of
   `ci/manifest.py`, `ci/run_gates.py` or a test under `tests/ci/`; a rule of `tests/test_cli_record_checks.py`
   requires this check to sit in a batched group instead of its own gate.
2. The fields `"workers": "all"` and `"seconds": 305.0` follow the convention of neighboring gates whose script
   maps through `parallel.ordered_map` (compare `core-a5-kernel-branching`). Status: hypothesis. Falsifier: a
   stated rule for `seconds` (which host, which worker count) that 305 s on six workers violates.
3. The added row of `docs/archive/reviews/README.md` describes `docs/archive/reviews/a5-kernel-branching/README.md`
   accurately: readers agy Neon low, opencode Savant, the Advisor, one hosted Codex round, PR 1383. Status:
   computed by reading the record. Falsifier: the record names other readers or another pull request.
4. In `docs/evidence/a5-kernel-attachments/README.md` the phrase "4 s on ten workers and 11 s on one" became
   "4 s on the default worker pool and 11 s on one worker". No retained file records the worker count of the 4 s
   run; `x_sign_transport.py` maps ten items through `parallel.ordered_map`, whose default pool is the CPU count.
   Status: computed by reading. Falsifier: a retained record that states the worker count; another sentence of
   the repository that repeats "ten workers" for this run and is left unchanged.
5. No tracked file binds the previous bytes of the two edited Markdown files by digest in this repository, so no
   ledger needs a refresh. Falsifier: `git grep` of the sha256 of either file at `origin/main` finds a tracked row.

## Questions to answer

- Defects: code, claims and records, with file:line.
- Does any other file need the new gate id (a research-state claim, the record's README, a test table)?
- Conjecture where nothing is posited: which other `--check` scripts of `docs/evidence/a5-zero-product-jets/`
  have no gate, and what each would cost.

Report ranked by consequence, every finding tied to a file:line or a command with its output, each marked proved,
computed, measured or hypothesis. Print it as your answer, under 120 lines.
