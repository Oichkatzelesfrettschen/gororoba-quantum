# Review briefs: the sector 20 read of the camera 3 CCD 2 peak

Two briefs, with paths made repository-relative. The first reader read the results record as first pushed; the
second read the head that resolved the first reader's findings.

## First brief: Adversarial review brief: results record of one registered forced read (TESS, sector 20)

You are a hostile, careful reader. Read the target to break it. Edit no tracked file, start no network request,
provider job or cloud resource, spawn no subagent, open no credential file, and do not use the graphics card.
You may run Python on the CPU, git, and the repository's tests. Report findings ranked by consequence, each with
the file and line or the command and its output behind it, and mark each as computed, read in source, or inferred.

## Target

Repository worktree (detached at the reviewed commit): .
The change is the last commit: `git -C . show --stat HEAD`. It adds

- docs/evidence/tess-tglc-star-model/blind-s19-cam3-ccd2-cross-sector-results.md (the results record)
- docs/evidence/tess-tglc-star-model/blind-s19-cam3-ccd2/cross-sector/ (tables of the read, check.json,
  large-files.sha256)
- one sentence in docs/evidence/tess-tglc-star-model/README.md

The registered method is docs/evidence/tess-tglc-star-model/PREDICTIONS-blind-s19-cam3-ccd2-cross-sector.md, the
scorer docs/evidence/tess-tglc-star-model/blind_s19_cross_search.py (`forced`, `inject1`, `outcome`,
`plain_controls`, `bundle_exclusion`), the data tool blind_s19_cross_data.py beside it. The untracked inputs of
the read (cube.npy, time.npy, family.npz, and the same tables) are readable at
the pinned cutout directory ; a Python that has numpy is the repository Python (start it with
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096).

## Claims, each with its support and what would refute it

1. Every number of the results record equals the tracked tables. Support: forced.tsv, injections1-*.tsv,
   forced-places.tsv, forced-members.txt, provenance.json, check.json. Refuted by one number that differs.
2. The prediction record on main was fixed before the request: the merge commit of the record precedes the request
   time in provenance.json and the fetch. Refuted by a commit date or a file time that shows otherwise, or by a
   difference between the registered statistic, null or outcome rule and what the code at HEAD~1 computes.
3. Z-1 and Z-2 hold as registered and the outcome "not seen" follows from `outcome`. Refuted by a reading of the
   record under which either prediction fails or another outcome applies first.
4. The likelihood factors (1.4, 2.6, 4.0 registered; 2.0, 3.0, 6.1 exploratory) follow from the tables, and the
   exploratory ones are labeled as chosen after the result. Refuted by arithmetic or by an unlabeled post hoc
   choice elsewhere in the record.
5. The ring table follows from forced-places.tsv, and the text's reading of it (an excess near the center in both
   directions is no sign of a body; the rank overstates the peak's standing) is sound. Refuted by a recomputation
   that differs, or by a mechanism under which the center excess hides or mimics a source.
6. The cutout's pixels allow the read: the family's tracks and every offset up to 24 px with the 3 by 3 patch and
   the kernel lie inside the 126 by 77 cutout although the service placed the corner one column from the request.
   Refuted by a member, bin and offset that leaves the frame or loses bins unevenly between the center and the
   far places.
7. The section "Differences from the rehearsal" states the direction of each difference correctly (84 members and
   83 sequences against 675 and 8,575; lower uninjected median). Refuted by the rehearsal tables under
   blind-s19-cam3-ccd2/sector20-rehearsal/.
8. The record's closing statement claims no more than the evidence: no evidence favors a body, and the read does
   not exclude one at 0.26 e/s. Refuted by a sentence that claims exclusion or detection beyond the tables.

## Questions to answer after the findings

- Which sentence of the record is weakest, and what measurement would make it decidable?
- Is there a reading of these tables under which a body at 0.26 e/s is more likely after the read than before?
- What is missing: a control not run, a number without a table, a caveat a cold reader needs?
- Is the 16 px exclusion consistent with `bundle_exclusion` on family.npz (recompute it on the CPU)?


## Second brief: Second read: the sector 20 results record after the first reader's findings

Read the workspace guide first, then this brief. You are the second outside reader.
You read commit 08f3cb22a of the public repository gororoba-quantum, checked out (detached) at
.. Edit no tracked file, create no branch, start no provider job or download, open no credential file, spawn no
subagent. You may run Python and the tests. Report findings ranked by consequence, each with the file and line, the
evidence class (read in source, computed, inferred) and the measurement that would decide it.

### What changed since the first reader (commit f5dd2f0c1)

Diff: `git diff f5dd2f0c1 08f3cb22a`. Three commits' worth of change:

1. `docs/evidence/tess-tglc-star-model/blind-s19-cam3-ccd2-cross-sector-results.md` rewritten after the first reader.
2. `docs/evidence/tess-tglc-star-model/blind_s19_cross_search.py`: `inject1 DIR FLUX N --own` injects each member
   track at the family's own place (0, 0) on the pixels as they are and writes `injections1-own-FLUX.tsv`;
   `inject_places(count, own)`; one test in `tests/test_tess_blind_s19_cross_search.py`.
3. Four tables `blind-s19-cam3-ccd2/cross-sector/20-3-4/injections1-own-{0.13,0.2,0.26,0.4}.tsv`.
4. A separate repair: `docs/evidence/tess-tglc-star-model/blind-s19-ccd4/nights/human_made.py` imports
   `parallel` by the name the other gate sources use, `docs/evidence/live-run-cost/aer_width_sweep.py` types its
   options table, and `tests/ci/test_sources_gate_partition.py` gains
   `test_no_gate_source_imports_a_package_module_under_a_second_name`.

The registered record `PREDICTIONS-blind-s19-cam3-ccd2-cross-sector.md` is unchanged and was merged before the one
data request. The untracked inputs of the read (cube.npy, time.npy, family.npz, origin.json) are at
the pinned cutout directory and are pinned by `blind-s19-cam3-ccd2/cross-sector/large-files.sha256`.

### The first reader's findings and their dispositions

1. Exploratory odds factors (2.0, 3.0, 6.1) used a one-sided tail ratio that favors "no body" at any interior rank:
   survives. The factors are removed. The registered factors (1.4, 2.6, 4.0) stay, with binomial intervals.
2. The record's hypothesis for the excess near the family's place (edges, bins with data) is refuted; a saturated
   column and bright stars in the rows below the family's cause the differences, and the seven registered places
   with dy >= 8 recover 1, 3, 3 of 7 against 4, 7, 9 of 9: survives. The record now carries a table by offset rows
   and the cause. The reader's CPU replay (170 bins at every pixel) is cited as the reader's, not rerun.
   The reader's own-place injection (16 of 16 at 0.26 e/s) was rerun on the card through the tracked option and
   extended to 0.13, 0.20 and 0.40 e/s (1, 8, 16, 16 of 16).
3. Ring 99th percentiles used a step quantile: survives. All ring cells now use linear interpolation.
4. Provenance: no request time in provenance.json, the one-attempt download was a wrapper, the neighbor rule covers
   sector 20 bins only: survives, all three sentences corrected.
5. "3.5 to 3.7" rounding and unnamed stand-ins: survives, now "3.6 to 3.7 on the two stand-ins with the family's
   sector 19 tracks and 2.2 to 2.7 on the three shaped like sector 20".
6. README dropped "12 of 16 for the tracks injected": survives, restored.
7. One rank differs by 1/1577 when recomputed from the rounded table: boundary (serialization rounding).

### Claims to attack

A. Every number in the rewritten results record follows from a tracked table or is marked as coming from an
   untracked pinned file or from the first reader. Falsifier: a number that neither a table nor the pinned files give.
B. `--own` changes nothing in the registered path: without the flag the tables are byte-identical to the tracked
   ones. Falsifier: `inject1 DIR 0.26 16` on the pinned inputs writes a table that differs from the tracked
   `injections1-0.26.tsv` (a card is needed; a CPU path that reproduces forced-places.tsv is acceptable evidence).
C. The own-place section claims no more than it measured: counts conditional on the place's realized score of 2.34,
   exact member tracks, exploratory and chosen after the result. Falsifier: a sentence that reads as a power, a
   detection limit for bodies between members, or a registered exclusion.
D. The sentence "A body of 0.26 e/s on a member track would have left the place at 3.2 to 4.1 ... the place scores
   2.34" is a fair reading. Attack it: injections add to pixels that already hold whatever is there; if a body of
   flux f were present, the measured 2.34 already includes it. Is the comparison (noise + f gives at least 3.17 for
   all 16 tracks, observed 2.34) valid, or does it need the noise-only score at this place, which is unknown? State
   what the 16 of 16 does and does not exclude, and what control would close it (for example subtracting an injected
   track, or injecting negative flux, or own-place injections at the 120 neighboring places).
E. "The family's score of 2.34 is the median of its 121 nearest places (2.37)" and "A source that moves with the
   family raises the forward pass alone, so the excess is no sign of a body." Falsifier: a mechanism by which a real
   moving body raises both time directions over a 5 px neighborhood.
F. The closing section "State of the peak" claims no more than the tables carry. Falsifier: a phrase that reads the
   exploratory check as the registered outcome, or that says a body is ruled out.
G. The gate repair is correct and the new test fails for the defect it names. Falsifier: a gate source that imports a
   package module under two names and passes the test, or a false positive on a legitimate import.

### Four questions

1. Which sentence of the rewritten record is weakest, and what measurement decides it?
2. Does the own-place check add information beyond the registered read, or does conditioning on the realized score
   make it circular? Give the strongest form of each side.
3. What is still missing: a control, a number without a table, a caveat a cold reader needs?
4. Is the next step the record names (the star-model read of the whole sector 20 CCD, about 39 GB of download)
   justified by these tables, or does a cheaper read on the existing cutout (bright pixels masked, star model on the
   cutout alone) decide more per byte? State what each could and could not show.
