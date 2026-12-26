# Fixed-track reads of the 7 by 7 peaks and their measurement record

Tier T3. The change adds `docs/evidence/tess-tglc-star-model/background-box-size/fixed_track_reads.py`, its tests, ten retained
tables with two summaries, prediction records 8 to 16 with two amendments to record 12, and the section "Fixed-track reads of the
peaks at 7 by 7" of RESULT.md. The engine and its default background are unchanged.

Readers, in order: Gemini 4 Neon at high effort on e3f047a92; OpenCode Iceman on the resolved head f2fb09602, on a brief that
carried the dispositions of the first reader (the paid seat of that order was closed, its weekly allowance spent, and the Iceman
row answered without an effort setting); the Advisor on 65809d99b with every finding and disposition. Each of the first two ran in
a detached worktree of the commit it read, and the worktree was unchanged after each run. Commits a390e805c (record 16), 65809d99b
and the commit that adds this record were read by the Advisor alone before the hosted round.

Claims the briefs put under review: every number of the new RESULT.md section equals a summary row or a retained cell;
`score --check` fails on any difference between the summaries and their recomputation; the flux-ratio band and its counts; the
paired reading of the box median with a central hole and its withdrawn first execution; the level table as exact for a mean and
its limits; the mask shares along a track; the weight-ratio reading as made after the data; record 12 as a test that can fail;
the process-pool rule; the absence of local paths, host names and private text.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | Gemini 4 Neon, high, on e3f047a92 | Record 12 omits the forward pass from its inputs, the radius that assigns a peak to a body, and the reversed maximum before and after the cut | Fixed in f2fb09602: "Amendment to record 12", committed before the run; record 12 stays as written |
| 2 | Gemini 4 Neon, high, on e3f047a92 | The forward-against-reversed line of record 12 passes when CCD 4 has no forward excess; no line tests whether the cut helps | Fixed in f2fb09602: an effectiveness line evaluable only when F exceeds R before the cut, and a depth line (at least 97 percent of the recovered injections kept; under 95 percent counts against) |
| 3 | Gemini 4 Neon, high, on e3f047a92 | A list of three peaks a core can miss the largest peak within the cut | Boundary for the method, refuted for the CCD 3 numbers: every unlisted peak lies under its core's smallest listed one, and the largest such bound (6.784 reversed, 6.541 forward) lies under both maxima within the cut. Summary rows largest_unlisted_bound_*; the amendment requires the bound on CCD 4 |
| 4 | Gemini 4 Neon, high, on e3f047a92 | Record 11 tests only the box of the stacked pixel, while the filter spans 11 by 11 | Fixed in f2fb09602: a new card read with its prediction first (record 13). Bins with a mask within 8 pixels carry 12.6 percent of the score at (1844, 805) and, not predicted, 65.7 percent at the reversed maximum |
| 5 | Gemini 4 Neon, high, on e3f047a92 | Record 11 takes the mask from the raw cube and misses pixels the temporal clean drops | Fixed in f2fb09602 (record 15): the residual masks 874 and 44 more pixels in two cores and the three shares are the same to four decimals |
| 6 | Gemini 4 Neon, high, on e3f047a92 | The weight at (1844, 805) is 0.0073 of its core's typical weight | Fixed in f2fb09602: summary rows weight_over_typical_*; RESULT.md states that no reversed peak (minimum 0.222) and no injection (0.667) samples such a place |
| 7 | Gemini 4 Neon, high, on e3f047a92 | The loss under the hole is a rise of the null spread, not an effect of places the search chose | Fixed in f2fb09602: sentence replaced; the cause is marked a hypothesis |
| 8 | Gemini 4 Neon, high, on e3f047a92 | Record 10 predicted a median and RESULT.md reports a mean; six numbers have no retained source; two counts leave the new peaks out silently; two ratios are ratios of medians | Fixed in f2fb09602: medians first, "not retained" marks, the sentence names the omission, new columns for the paired medians |
| 9 | Gemini 4 Neon, high, on e3f047a92 | Validation: the windows table is not keyed by core; the uniqueness key holds the score; two summaries validate nothing; docstring row count | Fixed in f2fb09602, each with a test |
| 10 | Gemini 4 Neon, high, on e3f047a92 | RESULT.md cites columns of two per-target tables that no summary row reads | Boundary: those sentences cite retained, linked tables; the summary holds the values the conclusions rest on |
| 11 | Gemini 4 Neon, high, on e3f047a92 | Eleven surviving single-line changes of the probe | Fixed in f2fb09602: tests strengthened; each of the eleven fails them |
| 12 | Gemini 4 Neon, high, on e3f047a92 | Over the 188 recovered injections the band is 0.765 to 1.121 and rejects 57 of 192 reversed peaks, 3 of 3 new, 0 of 4 bodies | Fixed in f2fb09602 as a reading after the data, fixed for CCD 4 in the amendment and not adopted on CCD 3 |
| 13 | Gemini 4 Neon, high, on e3f047a92 | The equal quotient of the level table is not an identity | Fixed in f2fb09602: RESULT.md says so and a test pins 0.8434 against 0.8622 |
| 14 | Gemini 4 Neon, high, on e3f047a92 | A simulation of the median moves hole against box by +0.5 to +1.4 percent | Boundary: the reader's simulation is not retained and no sentence uses it |
| 15 | Gemini 4 Neon, high, on e3f047a92 | Conjecture: the null's tracks miss the far shell, where most large reversed peaks lie | Fixed in f2fb09602 and a390e805c: 652 of 15,946 trial tracks against 123 of 192 listed reversed peaks (record 15), and the null spread by shell at four cores (record 16). A search under a null by shell is not run |
| 16 | Gemini 4 Neon, high, on e3f047a92 | Conjecture: peaks of large weight ratio mark structure fixed on the detector | Fixed in f2fb09602 as measured: 8 of 50 against 6 of 139 forward and 10 of 63 against 3 of 129 reversed peaks have a peak of the other pass within 6 pixels |
| 17 | Gemini 4 Neon, high, on e3f047a92 | Conjecture: the flux ratio rises with the core column, following the PSF | Measured part fixed in f2fb09602 (0.826 to 0.912); the attribution stays the reader's hypothesis. Not predicted: retention at 15 by 15 is 1.011 in column 0 against 0.75 to 0.85 elsewhere |
| 18 | Found while resolving row 4 | The engine's box median takes the lower middle value of an even count, which adds 0.031 to the 7 by 7 snr and 0.057 to the 5 by 5 one at the place and track of the reversed maximum | Record 14 and tables/middle-median.tsv in f2fb09602; the engine is not changed here |
| 19 | OpenCode Iceman, on f2fb09602 | "Three cores of each pass" does not say that the forward pass is the forward and new peaks together, bodies left out; by kind forward alone the count is 1 | Fixed in 65809d99b: the sentence names the definition |
| 20 | OpenCode Iceman, on f2fb09602 | The exact-test values 0.012 and 0.001 have no retained reproducer | Fixed in 65809d99b: exact_excess and the summary rows *_peak_exact_one_sided (0.0115, 0.0010), tested against 1/6 and 5/6 |
| 21 | OpenCode Iceman, on f2fb09602 | 23, 86 and 64 pixels are rounded | Fixed in 65809d99b: summary rows nearest_reversed_px_new_* (23.0, 85.6, 64.1) |
| 22 | OpenCode Iceman, on f2fb09602 | No check that the targets of the mask, own-track and median tables are targets of the fixed-track table | Fixed in 65809d99b: coherent() refuses a place the fixed-track table does not hold in that pass under that kind; tested on a changed copy |
| 23 | OpenCode Iceman, on f2fb09602 | The ratios assume positive, finite denominators | Fixed in 65809d99b, and not latent: the forward peak (1139, 1527) has negative flux at both sizes and read as inside the band on a ratio of 0.894. A target without positive flux at both sizes has no ratio and counts as outside; outside_band_forward 48 to 49, outside_recovered_band_forward 64 to 65, rho_median_forward 0.868 to 0.867; weights must be positive and finite |
| 24 | OpenCode Iceman, on f2fb09602 | The share of trial tracks is not the expected share of maxima; cheapest test a null by shell | Fixed in a390e805c (record 16) |
| 25 | OpenCode Iceman, on f2fb09602 | "Not a mover" is plausible, not forced; nothing enforces that a core's list holds its largest peaks | Fixed in 65809d99b and the commit of this record: "consistent with"; the exact tests are called nominal; RESULT.md states that the bound rests on the peak tables of the search; both passes must list the same cores |
| 26 | OpenCode Iceman, on f2fb09602 | `level` measures 96 ms as a whole process on a loaded host | Fixed in 65809d99b: level_cost uses the separable kernel, 2 ms for the table with the same twelve rows, all pinned by a test |
| 27 | OpenCode Iceman, on f2fb09602 | Test notes: a truncated pairing distance, a mean for the median of the core null spread, a spot-checked level table, columns outside the changed-input test | Fixed in 65809d99b, except columns that no summary row reads, which stay outside the check by design |
| 28 | OpenCode Iceman, on f2fb09602 | Test notes: the recovered band against the wrong band; the own-track box membership | Refuted: both single-line changes fail the tests |
| 29 | OpenCode Iceman, on f2fb09602 | A shell table of one arbitrary row would pass | Boundary: shell_summary reads the counts it is given; trial-shells.tsv is retained with all 14 distances and RESULT.md quotes them |
| 30 | OpenCode Iceman, on f2fb09602 | Questions: the weight ratio against the local gradient or star proximity; why column 0 keeps its amplitude at 15 by 15 | Open; RESULT.md states the column fact under Limits |
| 31 | Advisor, on 65809d99b | Record 16's "this alone removes none of the three new peaks" holds only within a shell; the search's rule is one threshold over all shells | Fixed in the commit of this record: the shell thresholds and the three peaks divided by the measured ratios, marked as arithmetic on four cores and not a search: shell 1 would set the threshold near 7.02 to 7.06, (105, 271) would read 6.75 and (1844, 805) 7.00, both under it, and (154, 137) 7.38 to 7.42 |
| 32 | Advisor, on 65809d99b | The amendment to record 12 judges the cut over all shells, which record 16 calls unfair, and predates the positive-flux rule; the cut against the shell is not tabulated | Fixed in the commit of this record: a second amendment, before the run, with R and F by shell, the ratio rule and a line on the nearer shells; summary rows above_weight_cut_fourth_shell_* and above_weight_cut_nearer_* (reversed 47 of 123 against 16 of 69; forward 29 of 111 against 18 of 75) |
| 33 | Advisor, on 65809d99b | The index row reads the 66 percent at the reversed maximum as an artifact though 64 percent of its bins carry it | Fixed in the commit of this record: the bin shares stand beside both score shares |
| 34 | Hosted Codex round, on db5ccea33 | Record 12 defines the weight ratio over the median of the pixelwise ratio, and the probe divides by the ratio of the core medians of the two weights | Fixed after the round: RESULT.md states the ratio of medians, and the second amendment to record 12 fixes that definition before the run; record 12 stays as written |
| 35 | Hosted Codex round, on db5ccea33 | RESULT.md calls the 0.031 a change of the threshold, while record 14 reads fixed tracks at nine targets and no search ran under the other median | Fixed after the round: the change is stated for the snr at the place and track of the reversed maximum, and the threshold change as not measured |

Checks on the head that adds this record: the pinned `ruff format`, `ruff check` and `mypy` on the two Python files, `pytest` on
`tests/test_tess_fixed_track_reads.py` and `tests/test_tess_background_box_size.py` (34 pass), `fixed_track_reads.py score tables
--check`, `background_box_size.py score tables --check`, `scripts/check_markdown_links.py` and `ci/check_us_spelling.py` each
exit 0. 96 single-line changes of the probe (21 of an earlier set of 28 that still match a line of it, and 75 written since) each
fail the new tests, in runs that read and write no compiled module: earlier runs reused the compiled probe between two changes
of equal length written within one second, hid one surviving change (a far peak at exactly the large-snr limit, now tested) and
reported another as surviving that fails.

Hosted Codex round on db5ccea33: two findings (rows 34 and 35), both fixed in the commit after it, which changes prose alone; lint,
types and spelling pass on db5ccea33.
