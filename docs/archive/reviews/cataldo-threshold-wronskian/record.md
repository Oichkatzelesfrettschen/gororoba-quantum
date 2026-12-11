# Review record: the zero-energy Wronskian enclosure of C* (gororoba-quantum PR 1225)

- **Tier.** T3 under `workspace/review_tier.py`: hard numerics, and over 300 lines.
- **Readers.** `codex` (gpt-6.2-sol, high, read-only, no MCP servers or apps) and `agy` (gemini-4-neon-high) read
  19de2cf9d on one brief with six claims and their falsifiers. The owner chose the pair alone for this round on
  2026-12-10.

## Verdicts

Both readers confirm:
- claim 1: the throat exponents -1/4 and 5/4, the Liouville factor and rho^2 Q -> 5/16 for every C and s;
- claim 4: W' = 0 and det Phi = 1 for the exact bridge basis, with the adjugate formulas valid;
- claim 5: the winding argument on the disk of radius 1/20, where mu^2 = 6 + (C - 4)^2 / 64 keeps a positive real
  part.

Both reject parts of claims 2, 3 and 6 as stated. Neither finds a retained value that moves the enclosed zero.

## Findings

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | both | Tails formed in binary64: q^(N+1) underflows to zero at the admitted N_MAX = 4000, and R^j and q rounded to the nearest double | tail, scaled_max and the infinity tail form every bound in ball arithmetic from exact q, r and R; the self-test checks a positive bound at order 4000 |
| 2 | both | poly_centered summed the radius in round-to-nearest | The sum runs in ball arithmetic with an exact arc radius rounded up; circle_max divides the upper and lower endpoints in balls |
| 3 | codex | The JSON paired double midpoints with ball radii, which need not enclose the value | The record keeps outward double endpoints for every ball; pack and unpack carry balls between processes exactly |
| 4 | both | The decimal 3.27702239954 sits 3.2e-12 below the bracket, and four upper bounds were rounded down | The reading quotes the rational endpoints and 3.2770223995436 +- 4.4e-13; the rounded radii of the first table round up |
| 5 | both | The reading rule printed the Coulomb term as s^2 (4/3) / (9 rho) | Corrected to 4 s^2 / (9 rho), listed under "Edits after the predictions" |
| 6 | both | A link to the unmerged Riccati record broke the link gate | The link becomes a name with its pull request |
| 7 | both | Arcs, endpoints and controls ran serially, contrary to the repository rule on independent items | They run through parallel.py |
| 8 | both | The junctions cannot see an error in the equation itself (a mutation V_r + eps rho^2 / D passes them) | Boundary: the controls test truncation and tails by design. The docstring states that scope, and potential() now checks D and the leading coefficient of N exactly |
| 9 | both | The continuity claim at kappa -> 0 ("holds for mu > 1") lacked a proof | Replaced by codex's real-side bound, checked here: for lambda = s^2 >= 0, abs(L_lambda(R) - L_0(R)) <= lambda int_R^inf A u_0^2 by comparison and the Lagrange identity. The far side is stated open |
| 10 | agy | V_r > 0 for rho > 0 and C > -74/3, so the energy identity excludes poles of the matching function at every match radius | Survives; numerator_positive_above checks it exactly and the record carries it for item 1 |
| 11 | both | A real exclusion on [16/5, 13/4] and [33/10, 10] would make the zero unique on [16/5, 10] | Done as Z4, prediction first: 204 balls, depth at most 10 |
| 12 | agy | series_div unused, inverse_series uncached, development narrative in the record, infinity_series without an s = 0 guard, "centre" | Removed, cached, rewritten, guarded, renamed |
| 13 | codex | The solver offset was read as the Runge-Kutta error | The reading states it bounds the solver's total error without separating its sources |
| 14 | both | Commit bodies of c1d22aff2 and 698a8c869 exceed 72 columns | Boundary: rewriting pushed history needs a force push; later commits wrap at 72 |
| 15 | agy | The s = 0 equation is a general Heun equation with four regular singular points, so C* is likely a Heun connection eigenvalue without a closed form | Lead, outside this record; the PSLQ test at a narrower bracket is the falsifier |

## Corrected replay

The predictions Z1' to Z3' and Z4 were committed in 462911d82 before the replay of f33226d3f on an aarch64 cloud host: the bracket
is unchanged, the winding is 1 over 116 arcs with least arc margin 2.07, every junction passes, and Z4 passes. A
second run wrote identical bytes.

## Confirmation

One `agy` pass (gemini-4-neon-medium) read `git diff 19de2cf9d..b53804ec9` on a six-claim brief. It confirms the
outward rounding of the tails, centered forms and record, the exact transfer of balls between processes, the
positivity of N above C = -74/3, the cover of [16/5, 10] by the exclusion and the disk, and the real-side continuity
argument. Its findings and their outcomes, all in 8d3d8d107 and 66269cc3c:
- the quoted C* = 3.2770223995436 +- 4.4e-13 missed 3.6e-14 of the bracket's upper end: it reads
  3.27702239954364 +- 4.4e-13;
- the bracket floats and the solver offset were rounded to nearest: they serialize outward;
- three thresholds and a sign check used binary64: they round up or use ball containment;
- the parse dropped a C^3 term silently: it requires N quadratic in C;
- the continuity sentence needed uniformity in C and the edits note missed the status line: both are added.

The replay of 8d3d8d107 keeps every verdict, and a second run wrote identical bytes (sha256 6f39142f).

## Additions after the confirmation

- 14aa8f873 describes the replay host by its kind in place of its name.
- b86f9a949 adds [even-count-stop-report.md](../../../evidence/cataldo-stability-continuation/even-count-stop-report.md),
  the stop report of item 1 (the error-bounded even-mode count): the pole exclusion settled here, the three
  obstructions, two reader cost estimates and the timed arc pilot that decides between them. It changes no number of
  this record.
- 709526112 and the commit after it add the predictions and results of an obstruction probe to the stop report; P2
  fails its prediction and refutes the first version of obstruction 1. No reader has read b86f9a949 or these commits;
  the Advisor reads them last.
- 62180a5e6 rewords the cost paragraph from the clock, and the merge 2e0354f72 of main (after PR 1224 landed) links
  the stop report to the merged Riccati record and probe in place of naming the pull request. d95b3fbe1 adds the plan receipt of step
  even-branch-count-and-identity in docs/state/plans/casimir-like-wormholes.json (items 1, 2 and 5) and labels the
  2.75 host factor as host plus nice-19 contention; 84f3a761b binds the receipt to the labeled stop report; the commit
  after it, on the Advisor's read, names each receipt number beside its radius, lists the failed predictions Q1', Q1'',
  Q3'' and P2, and sets the receipt revision to d95b3fbe1, where every digest holds. `plan_tracker.py check --base
  origin/main docs/state/plans` passes and flags the stop report when its old digest is restored. The Advisor read
  every commit through 84f3a761b last; the hosted Codex round reads the head.

## Hosted round

The hosted Codex round on 5896f82a1 posted one finding: the bisection in `bracket()` evaluated its 512-arc Cauchy
bounds in the parent, serially. A per-arc map would carry each ball between processes, and the measured round trip of
a radius through its mantissa and exponent rounds it up by one unit in the last place, which would move the record's
bytes. The fix maps the bisection instead: each round evaluates the signs at every dyadic point of a subtree through
parallel.py (depth from the worker count) and takes the bisection steps they decide. A stub check of sign functions with
40 random targets and worker counts 1 to 8 gives the bracket and round count of one-point bisection in all 240 cases,
and an undecided sign on the path still stops the run. On the aarch64 host with four workers the full run writes
threshold-wronskian.json byte for byte (sha256 6f39142f) in 64 s, against 147 s before.
