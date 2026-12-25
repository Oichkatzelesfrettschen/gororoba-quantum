# Brief: gororoba-quantum, label order of the point tables and the graph of two-term zero products

Read first: ~/Projects/gororoba-workspace/AGENTS.md, then AGENTS.md of the worktree you start in. Work read-only: edit, commit and push nothing; spawn no subagents; read no credential file and nothing under ~/chatgpt-backup. Run code freely in a scratch directory outside every repository, each run under 5 minutes, one thread. Print the report.

Material: the worktree you start in, branch archive-note/zero-divisor-graph-counts, one commit on origin/main (`git show HEAD`): docs/notes/topics/chatgpt-archive-verified-results.md (the bullet on basis labels and the last subsection), scripts/chatgpt_archive_lattice_checks.py and its test. The product is gororoba_quantum/cd_core.py. The tables are in ~/Projects/gororoba-workspace/gororoba-open (data/csv/cayley_dickson/*_lattice_mapping.csv; curated/01_theory_frameworks/Reverse_Mapping__Pathions_to_421_E__Lattice.csv).

## Claims (each is a claim, not a fact; justify or falsify it)

1. The label rule (bits 0, ..., d-3, d-1, d-2 of the row, from the outermost pair inward) gives every label of the five files, and the digests LABEL_SHA256 are those of the files. Falsifier: a row of a file with another path.
2. Statement 1: (a, b) ~ (c, d) exactly when e_a, e_c, e_b do not associate, at every dimension, and E(2h) = (h-2)(h-4)(h+6)/4. Attack each of the three sign identities, the one-to-one correspondence between ordered edges and ordered non-associating triples, and the use of the census. Falsifier: a cell at any dimension, or a step that fails for some indices.
3. Statement 2: the exchange of c and d keeps an edge and reverses its type; the corollaries on edge types and on a quarter of the triangles. Falsifier: a triangle orbit that is smaller than 8, or a count.
4. Statement 3: e(2h, S) = 4 e(h, S) for S < h. Attack the reduction of the three lifted triples and the dependent case. Falsifier: a cell at dimension 128 or 256, or a gap in the proof.
5. The share of edges for struts 9 to 15 is 1 - (3/8) h^2 / ((h-2)(h-4)) from h = 16 on, with limit 5/8, and struts 1 to 8 and powers of two keep every edge.
6. The survey note open_gororoba_survey_deep_notes.md states the total E(D) as checked at five dimensions and unproved, and no other file of this repository proves it. Falsifier: a path and line.
7. The controls of the script and test can fail. Falsifier: a mutation of a rule or sign that both still accept.

## Questions

- Is one of the three statements in the literature the repository's notes summarize (docs/notes/papers, docs/notes)? Name file and line.
- Defects of wording, reference, tag ([T] proved here, [E] computed by the script) or American spelling, with file:line.

Report ranked by consequence, every item tied to file:line or a command with output, marked proved, computed or hypothesis, under 100 lines. Last line: `VERDICT: proceed` or `VERDICT: fix first`.
