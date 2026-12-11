# Brief: gororoba-quantum PR 1220, record cd-astro-nulling extension (six- and eight-term kernel-nuller operands)

Read first: the workspace `AGENTS.md`, then the sections "Comments, commits and pull-request
detail" and "Reviews and merges detail" of
the workspace reference (`workspace/reference.md` in gororoba-infrastructure), then AGENTS.md and
ci/AGENTS.md of the repository under review. Work read-only: change no file except your report; never commit, push,
stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git and read files. Run no
Python, pytest or build on this machine (the owner forbids batches here); reason from the code and the retained JSON,
and mark any figure you could not recompute as unverified.

Material: the repository root . on branch cd-astro-extension,
head 6702b5726. Read the change with `git diff origin/main...HEAD`: scripts/cd_astro_nulling_extension.py,
tests/test_cd_astro_nulling_extension.py, docs/evidence/cd-astro-nulling/{predictions-extension.md,
extension_result.json, README.md (section "Six- and eight-term extension" and the Evidence digest rows)},
ci/gates.json (core-record-check-11), tests/test_cli_record_checks.py, tests/test_cli_self_tests.py, docs/README.md.
The producer imports scripts/cd_astro_nulling.py (merged in PR 1211; read its sparse_counts, sparse_throughput,
operand_rows, operand_terms, canonical_item, larger_bounds, bounds_text).

## Claims under review (each a claim; justify or falsify it)

1. Family sizes: 27,776 six-index sets in 0..31 with XOR 0, and 620 cosets of three-dimensional subspaces of F_2^5
   (155 subspaces times 4 cosets each). Status: computed. Falsifier: a counting argument giving another number, or an
   enumeration in the code that misses or duplicates sets.
2. Conjugation weighting: classes(n) lists each conjugation class of phase patterns once with weight 1 (self-conjugate)
   or 2, so the weighted histograms total 4^(n-1) per set and the record's operand counts (28,442,624 and 10,158,080).
   Status: computed. Falsifier: a pattern whose conjugate class is counted twice or never, or a count (dark, kernel,
   live, throughput) that conjugation changes, which would make the weighting wrong.
3. Six-term result: no operand of the six-term family has a live kernel. Status: computed (exhaustive). Falsifier: a
   structural reason a six-term XOR-zero operand should carry a live kernel, or a code path by which live counts of 0 are
   produced spuriously (for example an early return in sparse_counts).
4. Eight-term result: maximum 8 live kernels (252 operands), 148,890 operands with a live kernel, best throughput 3/8
   exact (live 6) at index set {1, 2, 9, 10, 17, 18, 25, 26}. Status: computed. Falsifier: an error in how set_item or
   family() aggregates maxima, examples, upper bounds or the exact rational; check that ordering throughput by upper
   bound alone is sound when enclosures of different operands overlap.
5. Prediction handling: the predictions were committed (9691a113f) before the result commit (6702b5726); E1-E3 hold
   and E4 misses, and the README reports the miss with its scope. Falsifier: a prediction check in build_result whose
   expression does not match the prediction's wording, or README text that overstates the result or the novelty.
6. Comparison baseline: eight textbook four-input kernel-nullers give 24 live kernels and throughput 3/4 at N = 32
   (Martinache and Ireland 2018, A&A 619, A87; the four-term record's self-test checks 3 live and 3/4 on the textbook
   rows). Falsifier: a reason the per-input comparison is unfair or the wrong baseline (for example a better known
   design at N = 32, or a throughput definition that differs between the two).
7. Engineering: the record check is reproducible byte for byte (`--check` recomputes and compares bytes; the record
   embeds the sha256 of its sources), the gate group 11 entry and the test registries follow the conventions stated in
   tests/test_cli_record_checks.py and tests/test_cli_self_tests.py docstrings, and every independent item goes through
   parallel.ordered_map. Falsifier: a non-deterministic output (dict ordering, set iteration, float), a registry or
   gate inconsistency, or a serial loop over independent items.

## Also

- Name any structural statement the data suggests that no record states (for example why six-term XOR-zero sets
  carry no live kernel, or which subspace the best eight-term coset belongs to), with its falsifier and the cheapest
  test.
- Every finding cites a file and line, a command with its output, or a theorem name, and marks its class (proved,
  computed with the command, hypothesis).

## Report

Write your report as your final answer: a numbered list of findings, each with severity (blocker, major, minor, nit),
the claim number it bears on, the evidence and the fix; then the conjectures; then a one-line verdict per claim.
