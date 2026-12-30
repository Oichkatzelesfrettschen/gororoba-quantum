# Review brief: TESS search limits inventory (gororoba-quantum branch tess/search-limits-inventory)

Read the workspace AGENTS.md and the repository AGENTS.md first. You change no file, start no job, provider run, network request or cloud resource, and spawn no subagent. Report findings most severe first, each with file:line, the evidence class (computed, documented, or hypothesis:) and a falsifier.

Material, in this worktree: `git diff origin/main...HEAD`, chiefly docs/evidence/tess-tglc-star-model/search-limits-inventory.md and docs/evidence/tess-tglc-star-model/search-limits/known_bodies_by_limit.py with the TSV files beside it. The search code the inventory cites lives in docs/evidence/tess-tglc-star-model/ (blind_search_ccd.py, blind_s19_candidate_family.py, blind_s19_cross_data.py and their neighbors).

Claims, each with its falsifier:
1. Each of the 23 limit rows (L01 to L23) cites a code line that sets the stated value. Falsifier: a cited line that does not hold the value, or a value set elsewhere that overrides it.
2. `known_bodies_by_limit.py census` runs offline from committed files and reproduces the five TSV files byte for byte (you may run: cd docs/evidence/tess-tglc-star-model/search-limits && python3 -W error known_bodies_by_limit.py census, then git status). Falsifier: a changed TSV or a network call in that path.
3. The counts in the inventory's census section (11,791 on science pixels; 27 inside the trial grid, 4 recovered; 10,054 hidden by the straight-track model; 1,710 by the 30 au floor) equal the counts in known-bodies-by-limit-counts.tsv and known-bodies-by-limit.tsv. Falsifier: a recount from the TSV that differs.
4. The attribution order (track model tested before the floor) assigns each body to exactly one limit. Falsifier: a body counted under two limits or none.
5. The class rules (Hildas, Kuiper, scattered, detached) follow published conventions or are labeled as rules of the record. Falsifier: an unlabeled rule that contradicts a standard definition by semi-major axis, eccentricity or perihelion.
6. The proposed goal's phases P1 to P7 each name an acceptance check and a falsifier that a run can decide, and grid-cost.tsv carries every cost figure the phase table quotes (7.9, 2549, 4.0, 17.9, 1.02, 35.6 times; 126,349 and 15,930 lattice points). Falsifier: a quoted figure absent from or different in grid-cost.tsv.
7. The sky-to-pixel map is a quadratic fit labeled as an inference, and a body near a science-area edge can flip its on-science flag. Falsifier: a count in the census that depends on such a flip by more than the stated open-item scale.
