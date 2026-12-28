# Review brief: cd-gram-gadget-search (public repository gororoba-quantum)

The checkout you start in is branch cd/gram-gadget-search; compare it against origin/main. Work read-only: change no
tracked file, commit nothing, push nothing, and write scratch files outside the repository. Read the repository's AGENTS.md
first. Run code where it settles a question, using python3 with OPENBLAS_NUM_THREADS=1 and GOROROBA_WORKERS=2. Skip --out
and --check of the producer, which take about 8 minutes; --self-test (13 s) and the test file (6 s) are quick. Spawn no
subagents.

Files: docs/evidence/cd-gram-gadget-search/{predictions.md,predictions-addendum.md,README.md,result.json},
scripts/cd_gram_gadget_search.py, tests/scripts/test_cd_gram_gadget_search.py, two entries of ci/gates.json, one row of
ci/test_seconds.tsv, and one bullet in docs/evidence/cd-gram-moment-levels/README.md.

Try to falsify each claim. For each, say what you ran or read, and what you found.

1. pauli_form(n, i, j) equals S_ij / 2 in the basis X^x Z^z, with X^x e_u = e_(u xor x) and Z^z diagonal
   (-1)^popcount(z & u). Falsifier: one pair whose dense form differs from L_i^T L_j + L_j^T L_i built from cd_core.cd_sign.
2. bracket() computes ab - ba for products of i^p X^x Z^z; check the phase rule X^x Z^z X^y Z^w = (-1)^popcount(z & y) X^(x
   xor y) Z^(z xor w) and the i^2 = -1 fold. closure() returns a basis of the generated real Lie algebra. Falsifier: one
   generator set where the dimension differs from a float closure, or a known algebra it misses (K1 tests su(2), so(2k) for
   k = 2 to 5, su(4), su(8), and an anticommutator mutant).
3. rank() can only overestimate the rank. The README's argument turns dimension and rank into su(2), su(2) + su(2) and g2:
   is every step sound, including compactness and "perfect implies semisimple"? Falsifier: another compact semisimple
   algebra of dimension 6 or 14 with rank at most 2.
4. shape() accepts exactly the induced paths and induced cycles of at least 3 units, and coset_item checks every edge's
   Walsh size. The enumeration over subsets of one block of 16 units is complete, because every Walsh-size-2 pair lies in one
   block (G1). Falsifier: a gadget that spans two blocks, a missed subset, or a non-induced subgraph counted.
5. The G2 failure has the cause predictions-addendum.md recorded before the producer. Check that the addendum's commit
   precedes the producer's, and that test_the_path_deficit_is_the_paths_with_an_interior_least_unit tests that cause.
6. The README's reading against so(2^n_log): n_log >= 3 is closed by 14 < 28; n_log = 2 stays undecided because matchgates
   also give so(4). Look for an overreach in either direction, and in the title, the first paragraph, the PR wording and
   the moment-levels bullet. The exploratory irreducible decomposition is labeled exploratory; is any sentence about it
   stronger than a single float computation at n = 4 supports?
7. The predictions were fixed before the data, and the README reports them as written. Compare predictions.md with
   verdicts() item by item, including the G4 threshold of dimension 15.
8. Every number in the README follows from result.json.

Also ask whether the result, the g2 cycles above all, is a known fact about sedenion or octonion derivations under another
name, and name the source if you can open one.

Report findings by severity, each with file and line, the evidence, and the smallest fix. Then list the claims you could not
falsify and how you tested them.

End the report with one last line: `VERDICT: proceed` or `VERDICT: fix first`.
