# Prediction record: growth times of the omega = 3 closures as a retained record

Written 2026-12-11T09:20Z, before `scripts/cataldo_growth_times.py` exists. The record it will write,
`growth-times.json` beside this file, holds the e-folding time of the growing even radial mode of the omega = 3
throat under the slope and the isotropic closure, in units of `r0/c`, as decimal strings.

## Inputs

- `_search_item(("3", closure))` of `scripts/cataldo_wormhole_stability.py` (sha256
  `60722349f94198a25146eb4d3216ec7480649d4d11f323bfb1498f58135d037b`) at its own `GRID_N = (600, 1200)` and
  `GRID_SCALES = (2.0, 4.0)`, closures `slope` and `isotropic`.
- Each closure yields four values of `1/sqrt(Re s^2)`: the top eigenvalue of the coarse and of the fine grid at each
  map scale.
- The eight isotropic roots of `docs/evidence/cataldo-stability-shooting/shooting.json` (sha256
  `afbb0fc901bb7fd85d017e7558ac9602ac921d28176e4be2e77b2eede00b92da`), found by shooting, a method that shares no
  discretization with the search.

## Baseline and what was already seen

The table of the [reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md) gives 0.6712 and
1.0731 `r0/c`. Three runs on one numeric identity (x86-64 Zen 4, OpenBLAS core SkylakeX) were read before this
record and count as exploration: the full run of 11 December 2026 (0.671203 and 1.073070), and two timing runs of
one search row at 09:12Z and 09:17Z, which printed `Re s^2` of the four discretizations as 2.2197053, 2.2196907,
2.2197520 and 2.2197025 (slope) and 0.8684475, 0.8684483, 0.8684673 and 0.8684531 (isotropic), and 17 s of CPU for
both rows.

## Predictions

| # | Statement | Status when written |
|---|---|---|
| G1 | the slope growth time lies in (0.67115, 0.67125) and is written "0.6712" | the interval stands in the [omega-factor review record](../../archive/reviews/cataldo-engineering-budget-omega-factors/README.md), committed at 08:54Z, before the timing runs |
| G2 | all four discretization values of each closure round to one string at four decimals, "0.6712" and "1.0731"; the isotropic interval is (1.07305, 1.07315) | chosen after the exploration above, so one identity confirms nothing |
| G3 | the record has the same bytes natively on Zen 4, with the OpenBLAS core set to Haswell, and under Intel SDE `-hsw` | unseen for this record; an earlier comparison of the full search across these identities moved converged eigenvalues by at most 5.8e-11 relative, against a margin of 7.6e-6 to the nearest rounding boundary |
| G4 | each of the eight shooting roots gives `1/Re(s)` that rounds to the isotropic string | the budget record holds them at "1.0731" in five significant digits; unseen at four decimals |
| G5 | at seven decimals the four values of each closure disagree and the script refuses to write; the isotropic values offered as the slope row are refused | follows from the printed values |

## What would count against it

- G3 fails when either other identity writes another string or verdict, or stops on a rounding boundary. The record
  then is bound to a numeric identity, stays out of the tree, and waits for the identity-stable record of the full
  search.
- G2 fails when a coarse-grid value rounds elsewhere; the record would then state the fine-grid values alone and say
  so.
- G4 fails when a shooting root rounds to another string; the two methods would then disagree in the fourth decimal.
- arm64 has no route here: the pull-request lanes deselect replays of retained records, so its numeric identity
  stays untested and the README says so.
