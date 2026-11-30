# Brief: Iso induced slice map over Q(i) (gororoba-quantum PR 1102, head 8ae6ae664)

Read first: WORKSPACE/AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of WORKSPACE/gororoba-infrastructure/workspace/reference.md, then WORKTREE/AGENTS.md. Work read-only: change no file (your report is captured from your output); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, Singular and the interpreter as `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 -B`, each computation under 5 minutes, scratch only under /tmp/review-scratch-$USER outside every repository. No random sampling is needed.

Role: red-teamer. Try to break the claims: find an input, control, record or reading under which a stated result holds for the wrong reason, a control passes vacuously, or a count/number in prose disagrees with a record. Prefer one decisive counterexample over many style notes.

Material: worktree WORKTREE, branch a5-iso-induced-slice-map at 8ae6ae664; read the change with `git diff origin/main...HEAD`. Key files: docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/ (iso_induced_slice_map.py, README.md, predictions.md, transport.json, induced-im.json, induced-ip.json, *.sing, *.log, sha256.txt), its parent module ../w8-induced-slice-map/w8_induced_slice_map.py (ledger A5-724), ledger row A5-727 in docs/evidence/a5-exceptional-fibers/ledger.tsv, docs/notes/topics/a5-exceptional-fiber-status.md (T1 and the 2026-11-30 results), tests/test_a5_iso_induced_slice_map.py, ci/gates.json entries core-a5-iso-induced-slice-map-*, and docs/archive/reviews/iso-induced-slice-map/README.md (an earlier Advisor round and its fixes).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The 17 selected header-frame Pfaffians of Iso -> N- and Iso -> N+, restricted to the weight slice, are constant combinations of the 17 weight-slice generators modulo J + m I over Q(i), with an invertible 17 x 17 matrix G. Status: computed (Singular 4.4.1). Support: map-*-qi.log, induced-*.json. Falsifier: nonzero header_outside_span or lift_residual, a non-constant entry, a singular matrix.
2. The substitution G carries the 68 weight-slice quadrics to an ideal equal to the retained header ideal in both directions at (32009,10754), (32029,9115), (32057,8059) on both cells. Status: computed. Support: check-*.log. Falsifier: a nonzero remainder; a check that would also pass for a wrong map.
3. The canonical iso-nm and iso-np headers share J and their generators satisfy G_nm[j] = c_j G_np[j], c_j = -1 for j = 6..15 (1-based? check the indexing against transport.json "header_signs" and quadric_lift.py NEGATED); the 32009 and 32029 header relation files carry the iso-np convention and the 32057 file the iso-nm convention. Status: computed (header_signs) plus provenance reading (witnesses.jsonl header-pair rows; the 32057 receipt). Falsifier: a convention assignment reversed for any file, or c differing between primes.
4. Controls fail as stated: the other root of -1 leaves (53, 43) nonzero remainders and the other sign convention (53, 61) on every cell; identity, perturbed and swapped controls are nonzero in every log. Status: computed. Falsifier: a control whose failure does not test what it names (e.g. fails for an unrelated reason).
5. G_ip = diag(r) G_im diag(c) for one sign vector r (transport.json), so the N+ checks add no ideal-level test: three independent header files, not six. Status: computed. Falsifier: a reading under which the N+ checks are not implied by the N- ones, or the 32009/32029 files not independent.
6. --verify rereads every file without Singular; --self-test rejects ten tampered copies and admits two. Status: computed. Falsifier: a tamper of a retained file that --verify accepts.
7. That G is the induced map (not merely some equivalence of the two ideals) rests on the prose deduction of A5-598, stated as open in T1. Status: inference. Falsifier: a prose statement in the change that claims more.

## Questions to answer

- Defects in code, claims and records, with file:line, including counts in prose that disagree with records.
- Is there a vacuous or circular step (e.g. the header file feeding both sides of a comparison)?
- Conjecture where nothing is posited: structure in the sign vectors r and c; each with falsifier and cheapest test.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.