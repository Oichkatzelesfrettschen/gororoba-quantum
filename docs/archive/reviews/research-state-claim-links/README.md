# Review record: claim links for audited hardware and emulator records (pull request 1165)

The owner selected no command-line reviewer for this pull request and ruled that the IQM Garnet Grover-plane run and
the Quandela Belenos job-16 replay stay unclaimed (2026-12-03). The Advisor reviewed the whole diff at commit
`cbfca2f836d13c0f3502489528834963e841a52b`.

## Findings and resolution

| Finding | Verdict against the source | Resolution |
|---|---|---|
| The figures in the three claim statements are prose that `research_state.py --check` does not verify | Checked against the analysis records: chi-square 51,766.79 on 925 and 42,848.82 on 926 with z12 = -0.1507 rad (`pathion_null_rotation_scan_tuna_17_phase_refit.json`); ratios 1.38 and 0.69 over 10 arms and 1.32 and 0.59 over 12 arms (tvd over floor of the two QX analysis records); the four twin contrasts and zero misassigned selector shots (`qx_brackets`) | One wording defect: the four-parameter model replaces three of the five terms with a q12 z rotation and a flip term, not with the rotation alone. Fixed in `f5926b798e48db61e257cf430900c6e9a369264c` |
| The new Tuna-17 claim might duplicate `qi-tuna17-null-phase-scan-none-adequate` | Refuted: that claim covers the null phase scan of 2026-11-21 and cites other analysis records | No change |
| "No existing record answers a question that new shots were being considered for" was supported for the unclaimed records only | Confirmed | The note states its scope (the 60 listed acquisitions) and that cases that have not run were not examined. Fixed in `f5926b798e48db61e257cf430900c6e9a369264c` |
| The branch was ten commits behind `main` on a shared state file | Confirmed | `main` merged; `research_state.py --check` exits 0 (365 claims, 678 acquisitions) and the audit test passes on the merged head |
| Whether the evidence classes and gate names exist | Confirmed on `main`: both classes are in use and the five gates are in `ci/gates.json` | No change |

## Limits

Of the 29 linked acquisitions, 21 are Tuna-17 hardware batches under an exploratory reanalysis and 8 are hosted
emulator batches under preregistered controls. No claim of this change rests on a preregistered hardware decision.
