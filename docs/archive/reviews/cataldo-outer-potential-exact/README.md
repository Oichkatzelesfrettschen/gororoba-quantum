# Review: exact outer potential and the Olver-Langer outer-tail bound (gororoba-quantum PR 1203)

Record under review: docs/evidence/cataldo-stability-continuation/outer-potential-exact.md, with
outer_potential_exact.py, outer_tail_olver.py and their two JSON records. Predictions P1 to P5 were committed in b0e1b619e
before the runs.

## Advisor before the runs

- Rigor of the enclosure: outward-rounded box unions, sums kept in balls, an upward margin on every float endpoint,
  t_out rounded up, a flag for boxes at the quadrature cap. Applied in c301b1571.
- Run order and incremental writes, so a timeout keeps the finished bounds. Applied in c91506234.
- Disclosure of both smoke peeks, the calibration-sentence correction and the removed tightness check. Applied in the
  Results.
- The pinned predecessors keep their bytes; superseding text lives in the new record.

## Local pair on head fd370abea (codex daybreak-blue medium, agy Neon medium, one brief)

Both confirmed:
- R1: the pre-run text is unchanged since b0e1b619e.
- R3: the complex-ray Volterra argument, the branch choice, the ball sums, the capped-box treatment and the edge
  coverage away from the domain endpoints hold. agy checked F'(1/t)/t^2 against the integrand symbolically.
- R5: the self-test ratios match the calibration correction.
- R6: the scope statements hold. The C = 10 root lies inside the rectangle and the near-threshold rows left of it. The
  pinned predecessors are unmodified.

| Finding | Reviewer | Disposition |
|---|---|---|
| float(16/5) rounds up, so the C boxes and the majorant omit a 1.8e-16 sliver at C = 16/5 | codex (blocking), agy | Fixed in 95d893644: domain endpoints come from outward floats of the exact rationals (outward, c_bounds); rerun 4 |
| DELTA = 7e-4 lies below 7/10000, so the left-edge boxes bound a line just left of the registered edge | codex (blocking) | Fixed in 95d893644: the left edge spans [DELTA_LO, DELTA_HI], which contains 7/10000; rerun 4 |
| t_hi = 1.0 / rho0 rounds down at rho0 = 390 | agy | Fixed in 95d893644: t_hi = up(arb(1) / rho0) |
| exp(V) - 1 computed in float round-to-nearest | agy | Fixed in 95d893644: Arb exp, rounded up |
| Published upper bounds round downward (14.3585 against 14.3585005, 10.46 against 10.4618, 0.0496 against 0.049605) | codex (blocking), agy | Fixed: every published upper bound is rounded up, from the run 4 records (section "Corrections after review (run 4)") |
| The 64 initial t-pieces inside variation run serially | codex (major) | Boundary: the 64 pieces of one box do run serially, by choice. variation is the item function of an ordered_map over (s, C) boxes, which holds thousands of items per round and keeps every worker busy; a pool inside a worker would nest process pools and contend for the same cores. agy confirmed the scheduling |
| Merge commit 178781b3b has no component: mechanism subject | codex (minor) | Boundary: it is git's merge of main into the branch, made to take the merged plan and README changes before the review head was fixed; authored commits follow the form. The same holds for d807ad9a1, the merge of the Robin-start and Whittaker branches |

## Run 4 and the folded records (history; run 5 supersedes the run 4 figures)

- Run 4 on the fixed domain: majorant record byte-identical to run 3; tail bounds move in the eleventh significant
  digit at most; every bound has refinement_complete true; capped boxes 10791 at l_out = 400 left, as before.
- Two records join the branch for the same round: robin-start-term.md (the solver's Robin start against the
  Liouville-Green data, predictions in 651387a29 before the runs in 7b87f4d0e) and whittaker-tail-comparison.md
  (design and exploratory run, predictions in ad3722289 before the run in 51d40f50c). Both were checked for
  predictions-before-results commit order before the merge into this branch.

## Second local round on head ab19f5f0c (codex gpt-6.2-sol high, agy gemini-4-neon-high, one brief)

| Finding | Reviewer | Disposition |
|---|---|---|
| The complex-midpoint split of a left-edge s box halves the real bracket [DELTA_LO, DELTA_HI], so points of the exact edge (7/10000 + 7.5e-6 i) fall outside both halves; every left-edge maximizer of run 4 sat at Re s = DELTA_HI | codex (blocking), agy R1 (blocking) | Fixed in 94dd36d01: split_s cuts the longer side and keeps the other interval; a self-test fails on the old split (4 of 4 test points dropped) and passes on the new one; run 5 (25cc759ba) |
| The Robin script repeats the split and consumed run 3's Olver record | codex (blocking), agy R4 (major) | Fixed in 94dd36d01 (oto.split_s); Robin JSONs regenerated in run 5 against the run 5 Olver record |
| R_upper = T + eta as a float sum rounds inward (5.06e-21 at the 2000 top edge) | codex, agy R2 (blocking) | Fixed in 94dd36d01: ope.up(arb(T) + arb(eta)) |
| Re D > 0 is claimed but not certified | agy R5 (minor) | Fixed in 85d211517: ball-arithmetic guard |
| Robin tables and prose round inward; the percentage scale uses sqrt(f) where the solver roots separate by D; exact coefficients against the solver's numerical tables | codex (major), agy R3 (major) | Fixed in 68d233df5: every table cell and prose bound regenerated from the run 5 JSONs and rounded up; a "Scope of the enclosure" subsection states that the margin holds for the exact equation and that enclosing the solver-table error is open; 2 q abs(sqrt f) named the Liouville-Green separation scale beside the solver roots' 2 q abs(D); prediction R1 at l_out = 400 moves from fail to pass (3.780 inside [3.49, 4.2]), disclosed; the third round traced the move to the Re D > 0 guard of 85d211517: agy reports that Re D straddles 0 on the run 2 maximizer box, so the guard returns inf and forces its subdivision, and that removing the guard reproduces 4.4889467 (agy's probe, not retained; the box counts 988004 and 1912671 are in the records) |
| Whittaker: reference integration and quadrature not labeled as estimates; (1 + h) missing from the derivative majorant; complex kernel near the turning region; anchor conditional on the open monotone-modulus condition; Wronskian divisor; pre-run text edited after the run; 8e-5 stated unconditionally | codex (major), agy R7 (minor) | Fixed in 40483f483: estimates labeled, pre-run wording restored (both prediction sections now equal their committed text), conditional statements marked, corrections to protected sections in Disclosures; the (1 + h) omission refuted for Consequences 2, which carried exp(M / (2 rho_out)), and fixed where it was missing |
| Corrections section: sliver size 1e-16 misstated for Re s (about 7e-21); unchanged-argmax claim false under the split defect; printed run-4 digits rounded down | codex (minor), agy R6 (minor) | Fixed: section rewritten for runs 4 and 5 with exact sizes and the run 5 comparison |
| The 2026-12-09 plan receipt prints 14.3585, 0.0496 and 10.46 | codex (minor) | Boundary: receipts are append-only provenance; the run 5 receipt supersedes it and says so |

## Third local round on head fe5baa1d0 (codex gpt-6.2-sol high, agy gemini-4-neon-high, one brief)

Both confirm: split_s tiles the exact contour on all three edges; the run 5 records match the code; every left-edge
maximizer spans [DELTA_LO, DELTA_HI]; all refinement flags are true; the four prediction sections match their commits;
the receipt digests match.

| Finding | Reviewer | Disposition |
|---|---|---|
| The brief's claim that the halves' balls contain the parent's _sbox ball fails by the parent's padding (2 - 2^-32 i) | codex (major) | Fixed in 6235d23d7 and 53bf237fc: the invariant is on exact rectangles; split_s states it and the self-test checks that the halves keep the parent corners and meet; agy confirms every exact point stays enclosed |
| Whittaker LG cells printed below their records; lg_eps from nearest-rounded expm1 | codex (major) | Fixed in 4f5bea6df (rounded up; disclosed) |
| Receipt: R called a share of the separation scale (it is relative to the decay rate q abs(f^(1/2)), 4.7 percent of the separation); V_K estimates tied to the monotone-modulus condition | codex (minor), agy F3 (major) | Fixed in the receipt of e9afc4fbd, superseded by the final receipt |
| R1 flip attributed to the split; it comes from the Re D > 0 guard | agy F4 (minor) | Fixed above and in 4f5bea6df, labeled as agy's unretained probe |
| Run-5 citations in the corrections section rounded down; "about 3e-11" misses 2.6e-10 at 10000 | codex (minor), agy F1 (minor) | Fixed in 4a63e6db1: three relative rises printed, every citation rounded up |
| Whittaker disclosure cites run-4 digits; 0.0036 conditional figure; E10 apportioning; Im s <= 1e-2 excludes 1.004e-2 | codex (minor), agy F2, F5 | Fixed in 4f5bea6df and 85cc7eb3c |

The third-round edits to the Robin and Whittaker records came from a Sonnet agent; the parent checked them: the four
prediction sections are byte-identical to their prediction commits, and the agent's three unrequested edits (52.5
percent printed as "52 percent or more", 7.4e-3 to 7.5e-3 in Whittaker Disclosures (b), the wording of "0.0394 of
that") each move a figure to its record or round it up. E5 printed 2088 where the six-node ratio is 2089.29; it now
reads 2089.

## Advisor after the third round

| Finding | Disposition |
|---|---|
| The evidence README still names the solver's Robin start | Fixed: it names the exact equation |
| Agent commits accepted on its report | Fixed: prediction sections byte-compared, unrequested edits dispositioned above |
| R1 flip attribution stated as fact while the Robin record labels it a probe | Fixed: labeled as agy's unretained probe |
| Lint and self-tests predate the ruff reformat | Fixed: rerun at the final head (PR body) |
| The receipt binds a script changed after run 5 | Fixed: the corrections section states the diff touches only the docstring and self_test |
| Corner junctions of the three edges | Checked: left edge ends at 3.0000000000000004 >= S_IM = 3; top ends at S_RE = 2 exactly |
| PR body stale | Fixed: rewritten from the final records |
| Review record text stale; third-round rows cite no commits | Fixed: index row, run 4 heading, commits cited |
| Receipt written before the README edits | Fixed: one receipt after the last README edit |
| T3 offer of further readers | Asked through the question tool on 2026-12-10; the owner chose the pair alone |
