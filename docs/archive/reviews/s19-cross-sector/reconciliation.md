# Review reconciliation: the stage 3 candidate in sectors 59 and 73 (pull requests 1323 and 1324)

The brief is [brief.md](brief.md). Both readers read heads ec4ae0081 (1323) and 0e65c6d44 (1324): agy on
gemini-4-neon-low and opencode on muse-ember-1.1-free (high variant). Muse's sandbox refused shell and git, so its claims
5, 6 and the fast-mover half of 7 rest on agy alone.

| Finding | Source | Disposition |
|---|---|---|
| The CLI takes its null seed as a draw file and index, which `ci/seed_provenance.py --check` rejects | Advisor | Fixed in b658637ea: the seed goes through `qrng_seeds.add_seed_argument` as `qrng:<draw>#<index>`; the check passes. |
| p73 at or below 0.001 is unreachable for a peak with two or more sector 73 members (floor k/1001) and for CCD 3 (floor 1/993 with 992 finite null tracks) | agy 1, Muse 1 | Survives as a defect of the registered design. The verdict stands, since the smallest single-track p is 0.040 and no null size brings it under 0.001; the results record now states the floors and that X-2 could fail on one peak at most. |
| Peak 2 counts member 663672 twice in the Bonferroni factor | agy 2, Muse 7b | Fixed in cb0a2b823 (`sector73_members`, with a test that fails before); peak 2 has 14 members and p73 0.951. |
| Peaks 3 and 4 use a nearest-member fallback the prediction does not admit | Muse 2 | Survives; the record labels both as fallbacks outside the registered rule. |
| "X-2 holds" reads as a passed test where peak 1 had no coverage | Muse 3 | Survives; the verdict paragraph and the X-2 section are rewritten. |
| Sixteen simultaneous injections with the null recomputed on the same cube, and the 5 x 5 search patch, bias recovery in opposite directions; X-1 fails by one injection | Muse 4 | Survives as residual risk; the record names injections one at a time as the check. |
| Two binomial points make the bound an interval | Muse 5 | Survives; the record adds the 95 percent span of 11 of 16. |
| Dropping empty bins also changes the coverage count and makes bins across the gap neighbours | agy 3, Muse 6 | Survives; the record states both effects and the sector 19 trial and threshold change. The brief's claim 3 overstated it. |
| `rank_p_value` of a NaN score prints the floor | Muse 7a | Fixed in cb0a2b823 (NaN in, NaN out, with a test). |
| The 0.096 px frame check has no retained counterpart | Muse 7c | Survives and fixed: the value comes from the family probe's `check` run (`frame_check.distance_px` 0.0958), now retained as `blind-s19-candidate/cross-sector/check.json` and cited beside the sentence. |
| Claim 5, the refactor in ec4ae0081 changes no follow-up output | agy (code reading) | Confirmed by measurement: the follow-up rerun with the refactored scorer (exit 0, file rewritten at 06:32Z) was byte-identical to the first pass. |
| Claims 1, 4, 6, 7: numbers match their TSVs, bound arithmetic, margins and seed indices | agy, Muse | No findings. |

## Conjectures

- Forward and reversed tails (Muse): the forward score exceeds the reversed one at all 50 ranks of sector 59, median
  0.137, and the reversed peaks lean on the original orbit 1 (agy's orbit asymmetry, measured as a median orbit
  difference of 0.82 against 0.15). Recorded as a hypothesis in the results record, with a frame-permutation or paired
  pass as the test.
- A masked sector 19 rerun (agy) separates null contamination from kernel and background differences in the 3.98
  sector 19 score; open.
- Sector 73 follow-up power (Muse): measured with `inject73`; at 0.72 e/s 4 of 16 tracks reach the floor on CCD 4 and
  2 of 16 on CCD 3.

## Advisor round

- Time reversal: a paired sign test over the 64 cores, predicted before reading
  (`PREDICTIONS-forward-reverse-asymmetry.md`), finds no reversal bias in CCD 4 stage 3 (36 of 64) or CCD 3 V2k30 (27
  of 64); the sector 59 tail excess is local to the cutout search.
- The bound now combines both steps: a real body passes them with probability at most about 0.14, so the odds factor is
  at least about 0.86.
- Measured on the compute workstation after the round: the follow-up rerun with the fixed count gives 14 members and
  p73 0.951, as derived; `trials` counts 212,656 forward and 212,648 reversed trials, so trial count does not explain the
  sector 59 excess; the flux-0 controls of `inject73` give 1 of 32 tracks at p at or below 0.01, and the two CCD 3
  members that reach the floor at both fluxes score p 0.34 and 0.21 without injection.

## Validation

- `python3 -m pytest tests/test_tess_blind_s19_cross_search.py`: 21 passed; the two new tests fail on ec4ae0081.
- `ruff format`, `ruff check`, `mypy` through `ci/pinned_tool.py`: pass.
- The family rebuild on the compute workstation is byte-identical in all four cutout directories.
