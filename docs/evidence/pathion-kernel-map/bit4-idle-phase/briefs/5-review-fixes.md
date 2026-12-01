# Brief: apply the local review of PR 1126 (bit-4 idle-phase producer)

Branch bit4-idle-phase-producer, worktree ~/worktrees/gororoba-quantum/bit4-idle-phase-producer (build host), pushed to origin; PR 1126 is open as a draft. Producer:
docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py, with README.md and the records wires.json, extend.json
and oos.json. Two local reviews are in docs/local/briefs/review-1126-codex.md and
docs/local/briefs/review-1126-opencode/opencode-go%2Fglm-5.3.md; read both whole first.

## Changes to make (each is a finding of those reviews)
1. A second on-demand gate in ci/gates.json, `core-bit4-idle-phase-self-test`, that runs `--self-test` (codex 1).
2. Fit starts: map the complete (region, model, start) fit jobs through parallel.ordered_map and reduce in order per region
   and model; no serial loop over independent starts remains (codex 2, glm F2). If the Gauss-Hermite node sum stays a
   reduction inside one pool item, state why in the README in one sentence. Otherwise map its nodes too.
3. Convergence: retain for every selected fit the least_squares status, nfev, optimality and success. A selected fit that ends on
   the evaluation limit is not accepted silently: raise max_nfev, or record it and name the count in the README (codex 3).
4. M2 start basis: add deterministic per-edge starts (each edge alone at +-s for a few s up to about 1 rad, plus alternating
   signs), so the fit-parity clause is tested against a denser deterministic grid (codex 3, glm C2). Report whether parity
   changes on any region.
5. Full retained parity: `--check` (or `--self-test`, whichever the reviews' wording supports, preferably `--check`) compares
   every mapped table value of wires.json, extend.json and oos.json against the retained
   docs/archive/reviews/a5-242-redesign/noise-sweep/out_*/result.json within 5.0e-7 and raises on any miss (glm F3). The new
   M2 and M3 fields have no retained counterpart, so they are excluded by name.
6. A bound-corner control in `--self-test`: a synthetic M1 truth beyond the +-100 kHz bound, so the fit rests at the bound,
   with a stated pass rule (glm C1).
7. README: 152 wire rows (not 150) (F1); parameter counts M1 12, M2 6, M3 17 including visibility (codex 5); the reproduction
   claim narrowed to the mapped fields (codex 4); the XX sentence worded as a post hoc cross-compile hypothesis with the
   numbers 0.0038 +- 0.0214, M1 -0.0026, M2 -0.1674 (codex, beyond the evidence). Any verdict that the new runs change is updated
   with the new numbers.
8. docs/README.md map row for the new directory, beside its pathion-kernel-map siblings (glm F5); gate "seconds" set to the
   measured wall time at the default worker count, not CPU time (glm F4).

## Constraints (owner rules)
- Compute (--out, --check, --self-test) runs on ALIENWARE only ("No jobs on the build host"). The ALIENWARE worktree
  ~/worktrees/gororoba-quantum/bit4-idle-phase-producer exists: bring it to the branch head first, run there with
  GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 and ~/venvs/gq-max/bin/python, then commit the records from the build-host
  worktree after copying them back (or push from ALIENWARE and pull). Lint, type, link, seed and pytest checks may run on
  the build host.
- No provider job or API read, no random seed, no force-push, no commit to main, no PR comments. Delete scratch with trash-put.
- Before each push: `sh ci/pr_checks.sh lint` and `types`, `python3 ci/seed_provenance.py --check`,
  `python3 -m pytest -q tests/ci/test_runner_image_records.py`, `python3 scripts/check_markdown_links.py` (staged files).
- Spawn no subagents. Budget: two hours and three approaches; then a stop report.

## Report (final message, under 350 words)
First line STATUS: done | blocked. Commits; --self-test and --check results on ALIENWARE with wall times; the convergence counts;
whether the denser M2 grid changes fit parity or twin loss (with the new counts); every README number that changed; checks run.
