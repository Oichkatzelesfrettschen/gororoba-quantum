# Review: four-qubit Grover depth-law cases on IBM Kingston and IQM Garnet

Tier T3 (`workspace/review_tier.py --high-risk`: 37,765 changed lines, `ci/gates.json`, `gororoba_quantum/live_run.py`,
spend). First pass on head `bd6577b5d`, one brief, two readers that saw neither each other's findings:

- `agy` on `gemini-4-neon-low` (`workspace/agy-review.sh`), exit 0, 7,125-byte report.
- opencode `opencode-go/subq-savant-1.4-free#high` (`workspace/opencode-redteam.sh --visibility public`), exit 0, cost 0.
  Its shell admitted only `ls` and `pwd`, so it read files and traced code by hand.

Input class public (this repository at the reviewed head); no secret or private document reached a reader. Fixes landed
in `1bb268479`.

## Dispositions

| Reader | Finding | Disposition |
|---|---|---|
| agy 1a, opencode F7 | Garnet CASE.md omits that the circuits carry their answer and give no speedup | Fixed in 1bb268479 |
| agy 1b, opencode F4 | Garnet CASE.md states model f +0.014 against prediction.json 0.0177 | Fixed in 1bb268479 |
| agy 1c | Garnet CASE.md says 32 stars; prediction.json scores 36 | Fixed in 1bb268479 (32 was the count on the self-test's older calibration) |
| agy 1d, opencode F5 | IBM case_meta.json states model f 0.0002 against record -0.0021 | Fixed in 1bb268479 |
| agy 2, opencode F9 | the live_run guard leaves `--pin-layout`, `--replica-floor`, `--seeds`, `--min-remaining-seconds` unpinned, and no test drives it | Boundary: none of them changes the 20 PUBs, the 26,624 shots or the repetition delay that set the charge; the binding dry run of `scripts/approved_run.sh` compares the argv the owner approves |
| opencode F1 | the committed member order is not what `order()` produces | Refuted: `test_committed_circuits_are_the_kingston_members_in_order` passes and `check` rebuilds every byte under ci-py3.14.7 and under `iqm-pin`; the hand trace is in error |
| opencode F2 | the IBM se pools three heterogeneous placements as one binomial | Boundary, documented in 1bb268479: the estimand is the pooled frequency of the three fixed placements, and the binomial variance of a sum over placements with different p is at most the pooled-p value, so the se is conservative for it; it makes no claim over a population of placements |
| opencode F3 | the null is the model, while the question names the geometric law | Fixed in 1bb268479: the question names the model, and `analyze` reports `z_geometric = f / se` beside the verdict, deciding nothing |
| opencode F6 | the IBM counting angle is described as the noiseless-law value | Fixed in 1bb268479: the angle is the noiseless-law fit to the model's noisy frequencies |
| opencode F8 | readout is an uncorrected confounder of f; the module's "opposite signs" holds only for the asymmetric part | Fixed in 1bb268479 for the wording (module docstring, IBM rule 2, Garnet question); Boundary for the correction: the model carries calibrated readout, the 0.90 void floor bounds drift, and the readout pair reports it |
| opencode F10 | the order could read past index 40, the Garnet seed; docs say indices 2 to 11 | Fixed in 1bb268479: `ORDER_END = 40` bounds the slice, and the docs say nine values from index 2 |
| opencode F11 | `star_score` lets a transpiler error abort the build | Fixed in 1bb268479: it catches `QiskitError` and records the star as skipped |
| opencode F12 | `pooled` accepts one copy | Refuted: `garnet_followup_analysis.read_job` requires every arm of the prediction in the run (line 131) |
| opencode F13 | the planned kept fraction 0.84 differs from the reader constant 0.856 | Boundary, documented in 1bb268479: the lower fraction makes the planned se conservative |
| opencode F14 | the schedule and excess price terms are not separately identified | Boundary, documented in 1bb268479: only the 13.0 us per circuit-shot sum is used and claimed |

Fifteen rows, each merging the findings both readers made on one point: nine fixed (F8 with a boundary on its
correction), two refuted, four boundaries. agy confirmed claims 1 to 6 with the commands it ran (21 tests passed).

## Second pass: grok

`grok-4.7` at high effort, chosen by the owner, on the resolved head `c7672afd4`. A first run saw a sandboxed export
without history or the pinned interpreter; a second ran on the host in a full worktree, passed the 21 tests, and rebuilt
every case byte with `check`. Both runs' findings, merged:

| Finding | Disposition |
|---|---|
| The question in `cases.json`, the rule text in `prediction.json` and the falsifier in `case_meta.json` name the geometric law, while `analyze` decides against the model's f | Fixed in 2af1c0cab (question) and fdaf7e7c2 (rule, falsifier): all three name the calibrated incoherent model |
| A linear drift shifts every pooled frequency by one constant and that shift moves f, against "unchanged" in the Garnet case | Fixed in 2af1c0cab: both cases state it (0.01 in every frequency moves f by about 0.007) |
| The IBM rule sets model n = 2 x 32,768; the record's frequencies are counts over 26,624 on three placements | Fixed in fdaf7e7c2, and in the commit that adds this text the rule counts the R placements of the run-day record (R = 3 here); the Garnet -0.122 sits near 23 combined SE |
| The guard leaves `--seeds` and `--seed-transpiler` free (115 and 117 CZ under two other seeds against 113), and gate 3 of `scripts/preflight_check.py` does not require one seed | Fixed: `grover4_depth.exposure_holds` pins both, and a test changes each of its 13 flags and requires a refusal; the first pass's citation of gate 3 is withdrawn |
| Order indices 2 to 10 of the draw hold no ledger row | Fixed in 2af1c0cab: nine reserved rows in `allocations.json` |
| IBM design text and rule 1 claim more than the test ("opposite signs", "the geometric law stands", "by construction") | Fixed in 2af1c0cab and fdaf7e7c2 |
| `z_geometric` reads +2.83 on the model, printed as +2.9 | Fixed in 2af1c0cab: +2.8 |

Seven findings, seven fixed. Both runs kept F1 and F12 refuted by a machine trace of the draw and by `read_job`, and a
4,000-trial Monte Carlo on the three placements put the empirical spread of f within 2 % of the binomial standard error
(F2).

## Last local reader: the Advisor

Read at `fdaf7e7c2`. Its findings on this branch: the guard fix held no test and covered one of two seeds; the IBM rule fixed
the placement count that the run day sets; the Garnet `iqm-pin` replay predated the last rebuild; the test lane and the
contract suites had not run on the final head; no pinned digest had been ruled out; the hardware-probe rules went uncited.
The commit that adds this text fixes the first two and cites the rules. The bytes of the five changed files on the base
appear in no file of gororoba-quantum or gororoba-open. The pull-request body states the replay and the lanes on the
final head.

## Hosted Codex round

One round on `0db733079`, requested on the owner's word while the allowance read as unknown.

| Finding | Disposition |
|---|---|
| The twenty native compiles of a build run serially | Fixed in the commit that adds this row: `build_from` maps them through `parallel.ordered_map` in member order, and the case bytes are unchanged |
| The price comparison with a retained job runs in the pull-request lane | Fixed there too: it is marked `audit`, which `core-615` runs, and a synthetic test covers the price terms |
| The ideal-law check keeps `np.allclose`'s relative tolerance of 1e-5 against the stated 1e-9 | Fixed there too: `same_law` sets it to zero, and a normalized shift of 1e-6 is refused |

## Open conjectures (no claim rests on them)

- Common-mode versus device cause (both readers): equal f on Kingston and Garnet points to the logical circuit; a bend on
  one chip only points to that chip. Test: the two planned runs.
- Low-signal estimator bias (opencode C3): Garnet's lambda_1 is 0.64 against Kingston's 0.84, so a Garnet-only bend could
  be estimator bias at low signal. Test: subsample the Kingston counts to Garnet's n and p, free.
- Compile versus device (opencode C4): simulate each device's calibration on the other's native circuits. Test: two Aer
  runs on the retained calibrations, free.
