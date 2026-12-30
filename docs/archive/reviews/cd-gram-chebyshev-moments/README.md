# Review record: Gram-moment record of sparse Cayley-Dickson operands (gororoba-quantum PR 1388)

Tier T3 from `workspace/review_tier.py`: 9 files, 3,578 changed lines (the draw and the result file carry most) and
a path under `ci/`. The pair read head 34d6bc250 on one [brief](brief.md); the fixes landed as f7f900f3c, ff6394646,
efd12b388 and the commit that adds this record. The second seat of the pair was vacant: both Savant routes of opencode answered
`provider.no-route: Model unavailable` at 2026-12-23T04:24Z and `opencode models` listed no row, so the first
fallback, agy on Sonnet high, read the same head and brief. The owner chose no further reader at the T3 offer. Raw
reports stay in ignored files.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| agy | gemini-4-neon-low | 34d6bc250 | report, 4 defects, three conjectures; tree unchanged |
| opencode | opencode-go/subq-savant-1.4-free#high, then opencode/subq-savant-1.4-free#high | - | not run: model unavailable on both routes |
| agy (fallback for the vacant seat) | claude-sonnet-5-5-high | 34d6bc250 | report, 6 defects, three conjectures, five items of remaining work; tree unchanged |
| Advisor | advisor tool | efd12b388 with this table | see "Advisor" |
| Codex (hosted) | one round | 3b7ad3791 | clean: no findings, receipt comment of 2026-12-23T06:44Z |

Both readers reran `--check`, `--self-test` and the tests and confirmed claims 1 to 4, 8 and 9 of the brief with
computations of their own. agy: a proof of the root bracket, the contraction against dense traces on two supports at J = 2 and 3 (draw
indices 800 to 808), the pair closed form on twelve pairs at n = 6 to 8 (indices 809 to 832), the cursor replay and
the commit order. Sonnet: the root bracket on 43,551 polynomials,
the contraction at J up to 6 on ten cases, the pair identity on 4,660 pairs at n = 3 to 6. Claims 5 to 7 (the README
against the record, the consequence, validate) drew the findings below.

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy 1 | README gave lambda / m at most 4.3; the m = 28 support has 4.317 to 4.319 | Fixed in f7f900f3c: the range reads 3.2 to 4.4 |
| 2 | agy 2, Sonnet D1, D3 | validate accepted hand-edited records (18 of 19 mutations): a changed degree or ratio, cut ranks, peak states, the n = 7 defect count, a support index, the count of values read | Fixed in f7f900f3c for the derived fields: validate replays the draw and compares every support and both counts, recomputes each ratio bracket and cut-rule mark, pins the n = 7 count and bounds each peak by 2J + 1. Of 22 mutations run against the new validate, 14 are rejected. Boundary for the 8 accepted, each a value only the computation decides: a squarefree or fourth-power mark, a moment, a pair peak below its bound, a dense trace, an aligned-pair count, a witness norm. The test recomputes the n = 5 and 6 spectrum entries and one truncation entry, and `--check`, which the gate runs, recomputes the record and compares bytes |
| 3 | agy 3, Sonnet D3 | "the joint state never exceeds 2J + 1 at any n" was read at five levels and J <= 3 only | Fixed in f7f900f3c: the README and the docstring of word_sum carry the proof both readers gave (the flags of a factor record agreement of u, below the current bit, with one of the 2J indices along the cycle of the word) |
| 4 | agy 4 | the tolerance test is strict and the moment rounds toward minus infinity, neither stated | Fixed in f7f900f3c: the docstring of truncation_degree states both |
| 5 | Sonnet D2 | "2.49 to 2.81" mixed the lower ends of the brackets with one upper end | Fixed in f7f900f3c: the sentence names the lower ends 2.49 to 2.80 and the step of 2 in J |
| 6 | Sonnet D3 | the conjunct degree == 2^(n-2) of the G3 verdict is a tautology for a fourth power | Fixed in f7f900f3c: removed from the verdict; validate keeps it as a structural check |
| 7 | Sonnet D4 | the consequence named a rank condition on the defect operators that no statement of the record supports | Fixed in f7f900f3c: the condition is attributed to the outside analysis and marked untested |
| 8 | Sonnet D5 | the producer brackets the largest root by exact bisection where predictions.md named an arb enclosure | Fixed in f7f900f3c: the README states the replacement |
| 9 | Sonnet D5 | the exploratory runs used a literal numpy seed | Boundary: those runs are quoted in predictions.md as exploratory and none of their numbers enters the record; no committed code holds the literal |
| 10 | Sonnet D6 | three loops above 100 ms stay serial: the pair loop of defect_item at n = 7 (0.46 s), the word loop of contraction at J = 3 (0.12 to 0.26 s), the closure of group_item at n = 4 (0.37 s). agy read the rule as satisfied by the top-level maps | Fixed in the commit that adds this record for the first two: the pairs map over their first index and the words over their first letter through `parallel.ordered_map`, which keeps a nested map in its worker's slot; the record's bytes are unchanged. Boundary for the closure of group_item: each frontier depends on the set the previous one built, so its items are not independent |
| 11 | Sonnet, claim 1 | bounds_roots assumes a real-rooted input and does not test it | Boundary: every input is the characteristic polynomial of a symmetric matrix or its radical; the docstring of bounds_roots reads "For a real-rooted polynomial with positive leading coefficient" |
| 12 | Sonnet, claims 5 and 6 | "the sixth" support is the fourth listed; "linear in n" holds at fixed J | Fixed in f7f900f3c: "the remaining one", "at fixed J" |
| 13 | Sonnet, remaining work 1 and 5 | the README should state the word count at the measured J and the structured supports where the route gains nothing | Fixed in f7f900f3c and the commit that adds this record: 10^73.8 and 10^311.7 words; the level above which m^(2J) words are fewer than the dense dimension 2^n (n = 245 and 1,036, a comparison this session added); the witnesses, with lambda = m^2 at each level n = 4 to 7 |

ff6394646 regenerates the record for the revised producer (only its digest changes), and efd12b388 names n = 8 as the
level of the lambda / m range in the consequence, after an exploratory run found lambda / m rising with n. Of the 13
rows, 9 are fixed, 2 are fixed in part with a named boundary (2 and 10) and 2 are boundaries (9 and 11).

## Conjectures from the readers

- Peak joint state at most 2J + 1 (both): proved, finding 3. Sonnet read 1,888 random words with J <= 7 and n <= 64,
  596 of them at the bound.
- Drift of J m^2 / (k lambda) from 2.5 to 2.8 (both): Sonnet measured means 2.51 to 2.69 on 16 fresh supports with a
  rise that saturates near 2.7 for m >= 56 and a step-of-2 effect at J = 16 to 18. Open: the ratio is not a function
  of k lambda / m^2 alone.
- Non-generic supports at n = 6 (both): Sonnet measured non-squarefree rates 0.20 at n = 5 (24 of 120), 0.040 at
  n = 6 (48 of 1,200) and 0 of 40 at n = 7, so two of six is a 2 percent event; no mechanism found. Open.
- Remaining work (Sonnet): the contraction at J = 4 to 6 and n up to 256, lambda by Lanczos at n = 12 to 24, and
  stochastic Chebyshev moments at n = 20. Open; none enters this record.

## Advisor

The Advisor read head efd12b388 with the table above. It confirmed dispositions 1, 3 to 9 and 12 against the source
and the 2J + 1 proof, and overturned none. It asked for four checks, each carried out in the commit that adds this
record:

- 2: "Fixed" was wider than the check. The 22-mutation run and the named boundary are the result.
- 10: the rule's exception needs a loop under 100 ms, which these exceed. The two loops over independent items now
  run through the pool.
- 11: the docstring sentence is quoted in the row.
- 13: the witnesses have lambda = m^2 at every level 4 to 7, where the README named n = 7 alone, and the threshold
  now names its comparison.

It also asked that statement 3 call six of six at n = 7 a sample (a 1,300-support exploratory run measured a
non-squarefree rate near 4.5 percent there), which the README now does.

The Advisor then read 3b7ad3791 after the hosted round: the pooled loops are sound (the record's bytes reproduce and
a nested map stays serial in its worker), and the sentence on agy's own computations, which first credited it with a
root-bracket run on 16 supports, was corrected against its report in the commit after that head. The thresholds 245
and 1,036 carry a J measured at n = 8 to larger n, a residual the README's hypothesis label covers.
