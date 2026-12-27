# Adversarial review: gororoba-quantum pull request 1501 (tier T3)

Read first: the repository's own AGENTS.md (this is a detached worktree of the reviewed head).

You are in a detached git worktree of the reviewed head. You may run git, python3, pytest and the repository's own checks (set PYTHON to a python3 with numpy, scipy and pytest; GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096). Edit no tracked file (mutation tests go in a copy outside the tree), start no provider job, fetch nothing, spawn no subagent, open no credential file. Report findings only.

## Target

git diff origin/main...HEAD (22 commits, head 5f93148f2): "tess: record 12 of the box-size study on CCD 4". All under docs/evidence/tess-tglc-star-model/background-box-size/ (PREDICTION.md, RESULT.md, background_box_size.py, fixed_track_reads.py, fixed_track_stack.py, tables-ccd4/, tables/threshold-law.tsv, tables/fixed-track-nearest-injection.tsv) and tests/test_tess_background_box_size.py, tests/test_tess_fixed_track_reads.py, tests/test_tess_fixed_track_stack.py.

Background a reader needs: a blind shift-and-stack search of one TESS CCD lists peaks of a score over trial tracks; the same search on time-reversed tracks gives the null, and its largest peak R is the threshold. 256 faint injected tracks measure depth: an injection is recovered when its peak exceeds the threshold. "Box" is the side of a spatial median filter subtracted before the search (15, 9 or 7 pixels). PREDICTION.md holds numbered records, each with predicted lines, lines that count against, and a reading rule; RESULT.md reads them.

## Claims, each with its support and what would refute it

1. Every number of the RESULT.md sections "A second CCD: the cut, two sizes and the threshold law (records 12, 18 and 19)", "Three sizes on the second CCD (record 17)" and the last bullet of "Which size" follows from the retained tables of tables-ccd4/ and tables/. Refute: a cell or sentence a table contradicts (recompute the sums 226, 237, 255 and 221, 260, 252; the percent changes of R; the counts by factor; the law table).
2. Each predicted line of records 12, 17, 18 and 19 in PREDICTION.md is read in RESULT.md as written: held, failed or counts against, with no line dropped and no threshold moved after the data. Refute: a line of a record that RESULT.md omits, softens or reads against a different number; a failed line reported as held.
3. The records are honest about order. Record 19 says which sizes were blind (its amendment and correction); RESULT.md says T was chosen after the data of CCD 3. Refute: a sentence claiming a prediction for a value that the commit history shows was already known (git log --format='%h %cI %s' gives commit times; compare with the times in the record headings).
4. background_box_size.py law is correct: a Gumbel maximum-likelihood fit (location, scale) of the 64 core maxima; the largest of 64 has location + scale ln 64; T = that minus scale ln ln 2; mean = that plus 0.5772 scale; standard deviation scale pi / sqrt(6). Refute: a formula error, a fit that fails to converge on a retained table, or a mutation of gumbel_fit or threshold_law that the tests leave green (try five of your own in a copy).
5. The reading rule of record 17 is applied correctly: the size with the largest sum of recovered counts over the two CCDs at its own thresholds, a larger box within 11 of it preferred; and the rule of record 5 for CCD 4 alone (largest count, a larger box within 8 preferred). Refute: a misapplied rule.
6. The statistical statements are sound: "with one reversed pass a CCD without a source shows a forward maximum above the reversed maximum half the time"; "R is one draw whose spread moves the recovered count by 13 to 21 of 256"; "a peak chosen for being the largest at one size falls at the others by selection alone". Refute: an inference the tables or elementary probability do not carry.
7. Tests hold the retained tables to their recomputation and fail on a changed cell: tests/test_tess_background_box_size.py (the three sizes of the second CCD, the law of both CCDs), tests/test_tess_fixed_track_reads.py (record 12, setting peaks, two-size on CCD 4). Refute: a retained file of tables-ccd4/ that no test reads, or a changed cell that leaves the tests green (try three).
8. fixed_track_stack.py refuses a target without exactly one trial track, without coverage, or whose robust score differs from the search's. Refute: an input that passes with a wrong or missing track.
9. No local path, host name, private fact, session or agent wording, or work-ledger id appears in the added lines; text is American English without emoji; source comments state constraints only. One known blemish: commit e70512a0f wrote an error string in place of a time into a heading of PREDICTION.md, corrected at 8d5e1820c; confirm the head text is clean.
10. The candidate at (1629, 1859) is described without overclaim: at chance level, unconfirmed. Refute: a sentence that implies a detection.

## Attack order

Each sentence of the three RESULT.md sections against the table that should carry it; each control for a way it passes for the wrong reason; each record line for its reading; the law's arithmetic; the tests for mutations they miss.

## Output

A list of findings, each with file, line, the defect, a concrete failing scenario or the command that shows it, and severity (blocking, should-fix, nit). Then one line: findings N. A claim you could not check is listed as "not checked" with the reason.
