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
| The 64 initial t-pieces inside variation run serially | codex (major) | Refuted: variation is the item function of an ordered_map over (s, C) boxes, which keeps every worker busy; a pool inside a worker would nest process pools and contend for the same cores |
| Merge commit 178781b3b has no component: mechanism subject | codex (minor) | Boundary: it is git's merge of main into the branch, made to take the merged plan and README changes before the review head was fixed; authored commits follow the form |

## Run 4 and the folded records

- Run 4 on the fixed domain: majorant record byte-identical to run 3; tail bounds move in the eleventh significant
  digit at most; every bound has refinement_complete true; capped boxes 10791 at l_out = 400 left, as before.
- Two records join the branch for the same round: robin-start-term.md (the solver's Robin start against the
  Liouville-Green data, predictions in 651387a29 before the runs in 7b87f4d0e) and whittaker-tail-comparison.md
  (design and exploratory run, predictions in ad3722289 before the run in 51d40f50c). Both were checked for
  predictions-before-results commit order before the merge into this branch.
