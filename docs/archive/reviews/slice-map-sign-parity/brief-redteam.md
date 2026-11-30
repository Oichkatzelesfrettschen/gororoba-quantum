# Brief: sign-parity law of the four induced slice maps (gororoba-quantum PR 1110, head ee69b0d1c)

Read first: WORKSPACE/AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of WORKSPACE/gororoba-infrastructure/workspace/reference.md, then WORKTREE/AGENTS.md. Work read-only: change no file (your report is captured from your output); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, Singular and the interpreter as `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 -B`, each computation under 5 minutes, scratch only under /tmp/review-scratch-$USER outside every repository. No random sampling is needed.

Role: red-teamer. Try to break the claims: find an input, control, record or reading under which a stated result holds for the wrong reason, a control passes vacuously, or a count/number in prose disagrees with a record. Prefer one decisive counterexample over many style notes.

Material: worktree WORKTREE, branch a5-slice-map-sign-parity; read the change with `git diff origin/main...HEAD`. Key files: docs/evidence/a5-exceptional-fibers/working/runs/slice-map-sign-parity/ (predictions.md, slice_map_sign_parity.py, result.json, README.md), the four input records docs/evidence/a5-exceptional-fibers/working/runs/{e8,x,w8,iso}-induced-slice-map/induced-*.json with their READMEs, ledger row A5-732 in docs/evidence/a5-exceptional-fibers/ledger.tsv, the status-note results row, ci/gates.json entries core-a5-slice-map-sign-parity*.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. Rows of each lift G index weight-slice generators and columns header generators; generator k is the principal 4-Pfaffian of itertools.combinations(range(1, 10), 4)[selected - 1]. Status: reading of the producers. Falsifier: a producer that orders rows or columns otherwise.
2. On all four fibers G+ and G- share their support and G+[i,j]/G-[i,j] = p_{1,3,7}(weight i) p_{1,2,3}(header j), p_S(q) = (-1)^|q cap S|. Status: computed (exact SymPy). Falsifier: one entry that disagrees.
3. Every entry of G- is real or imaginary, and conj(G-)/G- = p_{1,3,7}(weight i) p_{4,5,8,9}(header j) on all four fibers; {4,8,9} holds on Iso only. {4,5,8,9} was found after the run. Status: computed, post hoc. Falsifier: an entry that disagrees.
4. The 32 set pairs common to all four fibers are one law under unused coordinates and complements (|q| = 4). Status: inference from the listed pairs. Falsifier: two common pairs not related by those equivalences.
5. The self-test controls fail for the reasons they name. Status: computed. Falsifier: a control that fails for another reason or a tamper the check accepts.
6. The status "proved" is right for a statement about the four computed lifts. Status: judgment. Falsifier: a ledger convention that reserves "proved" otherwise.

## Questions to answer

- Defects in code, claims and records, with file:line; prose counts that disagree with result.json.
- The mechanism: does a diagonal frame congruence between the N- and N+ Schur frames (A5-013 involution) force the transport law? Cheapest test.
- Conjecture where nothing is posited: what fixes {1,2,3}, {1,3,7}, {4,5,8,9} in the slice coordinates s1..s9?

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.