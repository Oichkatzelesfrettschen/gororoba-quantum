# Brief: findings row A5-757 cites its Lean proof and a prior source

Read first: the workspace AGENTS.md and the repository AGENTS.md. Work read-only: change no file, start no job, spawn no subagent. Run no Python and no build; git and text reads only.

Material: the worktree the reviewed worktree (branch cd-lift-frames/lean-citation), `git diff origin/main...HEAD`: docs/evidence/a5-exceptional-fibers/ledger.tsv row A5-757 and docs/evidence/cd-lift-frames/README.md. The Lean source is gororoba-math:lean/GororobaMath/CayleyDickson/NewestLiftStationary.lean; the reading note is docs/notes/0905.2987.md.

## Claims under review (each is a claim; justify or falsify it)

1. The cited path, commit ce5e6a3178ddac2b64861639a858e32cf5298789 and sha256 762979e3b3bebf3af6f6819e842c1c4d13152b27d0a543bb35363f81df103eed name one file. Falsifier: git show COMMIT:PATH | sha256sum in gororoba-math prints another digest.
2. Perp.ratio_lift, lift_stationary and lift_saddle state what the README says they state, hypotheses and level range included. Falsifier: a hypothesis or conclusion in the source that the text omits or alters.
3. The text names every part of row A5-757 that the module leaves out. Falsifier: a part of the claim that no theorem states and the text does not list.
4. Corollary 6.5 of arXiv 0905.2987v1 gives the stated spectrum of the doubled element, and the sum of squared eigenvalues is 4R(x) - 8. Falsifier: another multiplicity in the note or the transcription, or a different sum.
5. Every other file of the repository that states the proof status of A5-757 agrees with this change. Falsifier: a file that says otherwise.

## Questions
- Which sentence could a reader misread as a claim about cd_core at every level?
- Name defects with file:line. Rank the report by consequence, tie every claim to a file:line or a command with its output, and print it as your answer in under 120 lines.
