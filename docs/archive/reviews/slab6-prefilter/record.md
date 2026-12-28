# Review record: a finite prefilter model for a slab with an infeasible center

Subject: pull request 1461, `blind_s19_ccd3_cross_score.py`, `blind_s19_ccd3_prefilter_check.py`,
`blind_s19_ccd3_wide_member_count.py`, `blind_s19_ccd3_pattern_census.py`, their tests, one sentence of the member-count results, and "Slab 6 prefilter" of
[the census results](../../../evidence/tess-tglc-star-model/blind-s19-ccd3-wide-pattern-census-results.md). Tier T3 (over 300
changed lines, most of them two JSON outputs).

## Claims given to the readers

1. The model is finite in every slab with a finite member and unchanged where the center is feasible.
2. Zero radial velocity at an infeasible center loses the radial response alone, and the slack covers it.
3. No other path of the enumeration or the family build drops a slab or a point on a non-finite value without a message.
4. The check cannot pass for the wrong reason.
5. The new tests fail on the former scorer.
6. The numbers agree with the outputs, and each prediction is scored as written.
7. The statements left elsewhere in the two records stay true.

## Readers

| Reader | Head | Result |
|---|---|---|
| agy, gemini-4-neon-high | 7643b11c4 | claims 2 and 5 hold; four blocking and three minor findings |
| opencode auto-t3, opencode-go/deepseek-v4.1-flash, high effort | 19a286ded | claims 1 to 5 hold; one blocking and one minor finding |

The agy run exited 5: branch-tracking entries of the shared git config changed while it ran. Its report is complete.

## Findings

| Id | Reader | Finding | Disposition |
|---|---|---|---|
| F1 | agy | Generators that are not finite make every box test fail, so a slab reads as empty | survives: `require_finite_generators` raises in `lattice_for` and `Lattice`; the member count stops as well; tests added |
| F2 | agy | The check reports 0 dropped for a slab with admitted points and generators that are not finite | survives: such points count as lost and the check exits 1; test added |
| F3 | agy | The check reports 0 dropped for admitted points in a slab whose probes are all infeasible | survives for the check, as F2; the family build already logs such a slab and counts its test orbits as uncovered |
| F4 | agy | Three statements of the census record describe the former model in the present tense | survives: past tense |
| F5 | agy | A probe, and not the center alone, can cross the speed limit; the model then changes from NaN to finite | survives as wording: the comment speaks of probes; no wide slab has the case |
| F6 | agy | The family's miss count reads a NaN as no miss; `admit` and the strip tests read a NaN pixel as outside | survives for the miss count, now `~(pre <= radius)`; boundary for the others, whose documented rule it is |
| F7 | agy | "Keeps every admitted point" goes beyond 1,893 samples; 2.5 times 5.37e9 is 1.34e10 and not 1.33e10 | survives: both stated in the result; the prediction keeps its text |
| F8 | opencode | The count is 0.98 of the estimate, and the prediction's reasoning expected an excess or equality | survives: the result says that the count lies in the range and that the excess does not appear |
| F9 | opencode | The census's own refusal is unreachable, since the scorer raises first | survives: the record names both |

A sentence written for F8 said that the center plane carries the continuum's density. It was wrong, and so was its replacement (D1 below); the record now states the ratio alone.

## Advisor

Read 36785fe51 last among the local readers. It confirmed every disposition of F1 to F9, with the boundaries of F3 and F6, and
asked for these changes before the hosted round:

| Id | Finding | Outcome |
|---|---|---|
| A1 | The record gives admitted lattice points where a family build keeps the members tested in a later sector | survives: 7.3e8 members added as a derived estimate |
| A2 | The slab 0 sentence contradicts two earlier GPU readings, which are finite | survives: scoped to the CPU path, with both values cited |
| A3 | Other callers take the generators directly | the units of `blind_s19_ccd3_wide_fused_unit.py` all build a `Lattice`; the census stopped on the integer conversion of a NaN and now refuses by name |
| A4 | The width of the admitted region is an inference no reader saw | survives: marked at c63f1ec52, then removed (D1) |
| A5 | The pull-request body named the former test counts and omitted the generator guard | survives: body rewritten |
| A6 | The checks had been read on an earlier head | lint, spelling and types pass on 36785fe51 |

## Hosted round

Codex read c63f1ec52 once.

| Id | Finding | Outcome |
|---|---|---|
| C1 (P1) | The check runs its independent slabs one after another on the CPU, against the `parallel.py` rule of AGENTS.md | survives: `slab_rows` maps the slabs over the process pool on the CPU path and runs them in turn on a CUDA device; four workers write the retained output byte for byte in 548 s; test added |

## Delta read

agy gemini-4-neon-high read 36785fe51..aab67c0e4, which holds the changes after the Advisor and the hosted round. The run exited 5
on branch-tracking entries of the shared git config; its report is complete. Row order, the device path and the handling of a
failing worker hold.

| Id | Finding | Outcome |
|---|---|---|
| D1 (blocking) | The region-width sentence compares a ratio over one axis on slab 6 with a ratio over two axes on slabs 1 to 4 | survives: the sentence and its inference are removed; no result rested on them |
| D2 | This record misstated the inference mark and left two files out of its subject | survives: corrected |
| D3 | q = 5.6e-156 stands in prose alone, and the family build stops only on admitted points tested in a later sector | survives: both stated |
| D4 | The cached world and the lookup of a space by name suit one command-line run, not repeated calls in one process | boundary: the check is a command with the two built-in spaces |
| D5 | The scheduling test checks neither the task, `min_items` nor pickling, and the census refusal has no test | survives: both tested |
