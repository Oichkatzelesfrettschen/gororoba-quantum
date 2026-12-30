# Brief: neighbour rule of the cross-sector orbit family (PR 1331)

Read first: ~/Projects/gororoba-workspace/AGENTS.md, then ~/Projects/gororoba-workspace/gororoba-quantum/AGENTS.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, rg, and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 for checks of at most 5 minutes in a scratch directory outside every repository. Your working directory is the worktree of branch tess/s19-cross-neighbour-partner of gororoba-quantum.

Material: `git diff origin/main...HEAD` (head 827e8ed1a). Files, under docs/evidence/tess-tglc-star-model/: blind_s19_cross_data.py (neighbour_ok, worst_gap, anchor_features, build_family), blind-s19-candidate-cross-sector-results.md (section "Neighbour rule correction" and the "Runs" bullet), blind-s19-candidate/cross-sector/failing-members-masked-gaps.tsv (the 57 members' masked companion gaps), and blind-s19-candidate/cross-sector/*/provenance.json (the build's recorded "failing": 57, left as written). Test: tests/test_tess_blind_s19_cross_data.py. The family files themselves (family.npz, about 1.9 million members) stay on another host and are not available.

## Claims under review (each is a claim; justify or falsify it)

1. neighbour_ok with partner set returns True exactly for members whose partner lies within NEIGHBOUR_PX on every bin of the member's own mask, or that the anchor search then finds another member within NEIGHBOUR_PX on every masked bin. Status: claimed, unit-tested. Falsifier: an index error in the chunked partner test or in the remainder search (own, rest, other), a member marked True without a masked-bin check, or a mask read from the wrong member.
2. build_family's partner array maps member i to its companion i + half and back, matching how the companion block is stacked. Status: claimed. Falsifier: an off-by-one in half, or a companion block whose order differs from the members it shadows.
3. The 57 members the build reported failing are a search artifact: the old check queried a k-d tree over four unmasked anchor bins, and those members sit about 494 px off the sector 73 CCD 3 cutout at its first bin, where the companion gap is 1.001 to 1.045 px; on masked bins the gap is 0.762 to 0.777 px. Status: measured on the workstation (not reproducible here without family.npz). Falsifier: a statement in the record that failing-members-masked-gaps.tsv does not support, or a mechanism that the old code (git show origin/main:docs/evidence/tess-tglc-star-model/blind_s19_cross_data.py) does not have.
4. The tests fail on the old neighbour_ok and pass on the new one. Status: claimed. Falsifier: a test that passes against origin/main's neighbour_ok (it lacks the partner argument; check the first test alone, which calls without partner).
5. The record leaves provenance.json as written and says so; "The stored family is unchanged" is true because the fix changes only the check, not the members. Status: wording. Falsifier: a code path through which the new check would change family.npz content or member order.

## Questions to answer

- Any defect that would mark a member True wrongly, or False when a partner exists.
- Does any sentence of the results section overstate what the TSV shows?
- Conjecture where nothing is posited: is the 1 px neighbour rule on masked bins the right density criterion for the trial set, given that the record's covering test gives 58 percent within 1 px; with its falsifier.

## Report

Write the report as your final answer. List findings most severe first; each cites file and line or a command with its output, and marks its class (computed, measured, hypothesis). Keep it under 1,000 words.
