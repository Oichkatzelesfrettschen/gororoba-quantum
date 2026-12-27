# Adversarial review, second pass: a test seed moved into the seed ledger

You are an adversarial reviewer. Read to break the change below. Edit no tracked file, fetch nothing from the
network, start no provider job, spawn no subagent, read no credential file. Use at most 4 CPU threads and no CUDA.
Report a numbered list; each finding names the claim, the evidence (file and line, a command you ran), a verdict
(survives, refuted, unproven) and what to do instead. End with `findings N`.

Worktree: WORKTREE (gororoba-quantum, detached at the head of the change). The change is
`git diff origin/main...HEAD`: `tests/scripts/test_repeated_ones.py` (one line),
`docs/evidence/qrng_seeds/allocations.json` (one row) and a new file
`docs/evidence/anu_qrng/draw-2026-12-27T032845Z.json`. Interpreter: "$PYTHON"; export
`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`. Rules: `AGENTS.md` ("Seeds") and `ci/seed_provenance.py`.

Claims:
1. On origin/main the tests `tests/ci/test_seed_provenance.py::test_tree_seeds_are_accounted` and shard 0 of
   `test_code_seeds_are_accounted` fail because of the literal `default_rng(7)` in the test file, and pass on
   this head. Refuted by: another unaccounted literal that still fails either test, or a failure the change adds.
2. The new value 8332 is index 0 of the new draw, the draw file has the shape the ledger's other draws have, and no
   other row takes that (record, index). Refuted by: a mismatch, a duplicate, or a row in the wrong section.
3. The changed test asserts the same property with any seed (jackknife replicates against a direct
   recomputation, rtol 1e-10), so the seed swap weakens nothing. Refuted by: a seed for which the assertion is
   vacuous or fails (try several), or a dependence on the value 7 elsewhere in the file or record.
4. The inline comment and the allocation row follow the pattern of the existing rows named `default_rng`.

## First pass (one reader), with dispositions

- Claims 1 to 3 survived: the two seed tests pass on this head, the draw file and its allocation row check out against
  `ci/seed_provenance.py`, and the assertion of the changed test holds for eight seeds tried.
- Claim 4 was narrowed: the allocation row matches the 27 existing rows named `default_rng`; the inline comment follows
  the form `# index N of RECORD` that other seed constants use, and two older `default_rng` sites use another wording.
  No change was made.

Read for what the first pass did not: whether the pull-request workflow (`.github/workflows/pr.yml`, `ci/pr_checks.sh`)
could have caught the unaccounted literal within its two-minute limit, and the cheapest check that would; whether any
other test file on origin/main holds an unaccounted seed that a different shard or section hides; and whether a test
ought to take its seed from a named constant instead of a literal under the repository's rules.
