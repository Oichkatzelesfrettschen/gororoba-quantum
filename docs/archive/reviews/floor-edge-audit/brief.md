# Adversarial read: floor-edge audit (gororoba-quantum PR 1338)

Read the workspace guide first: AGENTS.md at the workspace root (two directories above this repository), then this repository's AGENTS.md. Change no file, start no job or cloud resource, spawn no subagent. Use only ls, cat, rg, git log, git diff, git show, python3 for read-only arithmetic on the retained files.

Target: `git diff origin/main...HEAD` in this worktree (branch tess/floor-edge-audit): docs/evidence/tess-tglc-star-model/PREDICTIONS-floor-edge-audit.md, floor_edge_audit.py, floor-edge-audit/counts.tsv, floor-edge-audit-results.md, and one README paragraph. Inputs it reads: blind-s19-ccd3/{V4,V2k30,V4k3,V4k10}/{peaks-shells-forward,peaks-shells-reverse}.tsv.gz and thresholds.tsv; blind-s19-ccd3/known-bodies.tsv; blind-s19-ccd-stage3/{peaks-forward,peaks-reverse}.tsv.gz and admit-summary.txt; blind-s19-ccd/known-bodies.tsv; shell_of_distance in blind_search_ccd.py.

## Claims, each with its falsifier

1. The prediction record was committed (062dd2d40) before any count; the results commit (b20a632ae) changes no rule of the record. Falsifier: a rule in the script or the results that differs from the record (band, exclusion radius, statistic, Z formula, truncation handling, CCD 4 shell mapping).
2. The script implements the record: snr rows only; band R_s - 1; exclusion within 5 px of a catalogued body's t0 pixel; F, V per shell; Z = E_1/sigma_1 - mean of E_s/sigma_s over shells 2 to 4. Falsifier: a line of floor_edge_audit.py that computes something else (for example the truncation counters, the CCD 4 shell index offset, or the known-bodies columns being a different frame from the peaks' column and row).
3. counts.tsv follows from the inputs and the results table follows from counts.tsv. Falsifier: a recomputed count or Z that differs.
4. The truncation check is valid: a table truncates when a core's lowest retained snr peak lies at or above the band floor, and none does. Falsifier: a per-core row cap or sort that makes the minimum the wrong test, or a core whose retained list ends above the band.
5. The verdicts P1-1 to P1-3 and the "Reading" section claim no more than the counts support, and the Limits name what the test cannot see. Falsifier: a sentence that overstates, or a blind spot (for example a body's peaks landing in shell 2 rather than shell 1, or the reversed passes not being a valid control for shell 1) that neither the record nor the results names.

Report findings most severe first, each with file:line, evidence class (computed, documented, hypothesis) and the falsifier it meets. Write the report as your reply.
