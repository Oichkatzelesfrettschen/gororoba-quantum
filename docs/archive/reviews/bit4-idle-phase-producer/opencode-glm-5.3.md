The workspace guide is unreachable (`external_directory`); I proceed with the checkout's own guides and the diff.

The shell call with `-C` was denied; I retry with the workdir parameter.

`git diff` runs; `git log` and `git status` are denied by the harness. I work with the diff and direct file reads.

Shell execution is restricted to `git diff`; every check below is therefore static (read/grep), and I mark each claim accordingly. Gathering the material now.

The full diff is saved to a file; I read it from the top to capture the small-file changes.

The saved diff file sits outside my readable roots; I reconstruct the small-file changes by grepping the touched files for the new references.

The gate entry (`core-bit4-idle-phase-replay`, ci/gates.json:7648-7660) replays the three records with `--check` at 2450 s, `workers: all`. Now I read the producer and the retained records it claims to reproduce.

The producer's three modes, `ordered_map` use, float-free guard (`render` requires `not holds_float`) and retained-value controls are all in place. Now I verify the README verdict numbers against `oos.json`.

No seed or random call exists in the producer. Reading `oos.json`'s summary block now.

The summary block matches the README's verdict tables exactly (fit parity 4/8 on regions 3,4,6,7; twin loss 7/8 on regions 0-6; M2 XX mean -0.1674 against hardware +0.0038). Now I spot-check the per-region tables and the structural XX claim.

Region 0 and region 1 blocks match the README tables digit for digit, and `M2.g16_under_xx` equals M2's no-DD fit-unit G16 exactly (the structural XX claim). Now I confirm the self-test's retained-value targets exist in the archived sweep records.

The retained values match the new records to the stated rounding (cz phase -0.850904/-1.101377 vs -0.8509035867765269/-1.1013772602697476; wire-4 ZZ 0.08727443914774438 vs the +0.0873 control). Now the retained `out_wires` and `out_oos` targets.

The retained `out_oos` fit residuals match the new record within the stated 5.0e-7 (region 0: 0.1144351611 vs "0.114435"; region 1: 0.6964675 vs "0.696468"). Checking its tail for the win counts the README says were compared.

The retained `out_oos` per-unit rss, theta, near-degenerate counts and fit residuals match the new record at every value sampled. Two counting checks now: the README says "150 table rows" for wires and "178" for extend — the spec code suggests 152.

`extend.json` holds exactly 178 table rows as the README states; `wires.json` holds 152 (rows every 7 lines from 1758 to 2815). The README says 150 — I check the retained `out_wires` table's own row count to see which side miscounts.

The retained `out_wires` table also opens with two zero rows per DD arm, so both tables hold 152 rows — the README's "150 table rows" miscounts its own record. Now the last code checks: `ordered_map`'s contract and the map-row convention for the new evidence directory.

All 18 roots match the README's Mode-2 root values. One last availability check for a conjecture: does the retained XX-arm run directory hold its own `isa.qpy` (which would close the cross-compile comparison)?

The XX-arm run retains its own `isa.qpy` — the cross-compile caveat is closable from the tree. Final float-free scan of the three new records:

All checks I can run statically are complete. Here is the report.

# Review: PR 1126 — bit-4 idle-phase producer and the CZ-phase competitor

**Scope and limits.** The harness denied `git log`, `git status`, `git show`, `rg` and `python3` (only `git diff*` executed), so no producer run, self-test or gate replay was possible. Every verdict below is from static reading of code, the three new records and the retained `out_*` records; recomputation claims are the author's, confirmed at sampled cells, and each names the command that would settle it. The workspace guide was unreachable (`external_directory`).

## Claim verdicts

**Claim 1 — computed, confirmed with three defects.**
- Modes: `--out/--check/--self-test` all present (`bit4_idle_phase.py:1653-1673`); `--check` byte-compares rebuilt records. Proved.
- No seed: no `seed`/`random` symbol in the producer (grep returns comments only); the XX-arm compile seeds 266/268/270 live in README prose only, so the seed ledger is untouched. Proved.
- Float-free: `render` requires `not holds_float` (`:1420-1422`); no bare decimal exists in the three JSONs (grep). Proved.
- parallel.py: every top-level loop goes through `ordered_map` (`:504-505, 832, 835, 847, 1392-1393, 1630`); two inner serial loops remain — see F2.
- Retained parity: enforced at 12 values at 1e-9 (`:1599-1623`; `out_retained` zz/100 replica 0 = 0.08727443914774438 vs the +0.0873 control; `out_extend` G/cz_phase -0.8509035867765269/-1.1013772602697476 vs extend.json "−0.850904"/"−1.101377", both < 5e-7; `out_wires` detw wire1/3/4 = −0.217100/−0.190943/−0.003707). Beyond those 12, the parity is a scratch comparison the tree does not regenerate — see F3. `out_oos` is never read by the producer. Computed (author), sampled cells all confirmed.

**Claim 2 — computed, record-faithful.** The fit is one function for both models (`run_models :1196-1199` → `fit_model :1121-1141`; identical solver, tolerances, `max_nfev=200`, start-list structure `:1075-1098`, V bounded [0,1] `:1109-1110`; M0's V closed-form clipped `:1070-1072`). Per-block bound/scale differences (±100 kHz vs ±π rad; x_scale 20 vs 0.05) follow the parameter blocks and are disclosed (README.md:52, 255-257), with the ±0.25 rad rerun answering the bound asymmetry. Every verdict number follows from oos.json: fit parity 4/8 on regions [3,4,6,7] (oos.json:3972-3980), twin loss 7/8 on [0..6] (:4154-4165), `holds: false` (:4093-4097), M2 XX mean −0.1674 vs hardware +0.0038 (:4329-4337), wins and g16-against-hardware tables equal cell for cell. Regions 0 and 1 verified row by row (twins: M1 0.274 vs M2 2.300; fit R2 0.970 vs 0.709; region-1 gap 0.279536 → README 0.280). M2's XX G16 equals its no-DD G16 exactly (region 0: −0.390249 at oos.json:167 and :202), structural: cp rides after each CZ (`:967-968`). Proved against the record.

**Claim 3 — computed.** Every control ends in a `require` that raises (`:1477-1479, 1493, 1511-1512, 1550, 1555, 1598, 1623, 1640-1647`), and the code thresholds match the README control table cell for cell. The known-bad inputs are genuine: per-unit perturbed ideal (wins ≤ 4 of 32, `:1645-1647`), wrong-model twin ratio > 1e3 (`:1640-1644`), retained scratch values at 1e-9. The gate replays the records: `ci/gates.json:7648-7660` lists all three JSONs under `replays` with the `--check` command, satisfying the ci/AGENTS.md replay-declaration rule, and the float-free form satisfies the accompanying pr test. Mutant probes: sign-flipped G16 → caught by the retained-value controls; bit-order flip in `confuse` → caught by the fixed-vector checks (`:1532-1542`); a `Prog`-only window-cut error → caught by the independent-builders control (`:1556-1598`). One blind spot survives — see C1.

## Findings, ranked by consequence

- **F1 (SLOPPY, proved).** README.md:104 says "all 150 table rows"; `wires.json` holds **152** table rows (labels at lines 1758-2815, 7 lines per row, opening with two zero rows per DD arm), and the retained `out_wires` table likewise opens with two zero rows per arm (`out_wires/result.json:1148, 1196`). The extend count 178 is exact. The parity substance is untouched; the count as printed is not derivable from either record.
- **F2 (SLOPPY, proved).** README.md:22 "Every loop over independent items goes through `ordered_map`" is false in two places: the 121-node Gauss-Hermite quadrature sums independent Aer runs serially inside each pool item (`:416-417`), and `fit_model` loops the 10 independent starts serially (`:1126-1141`). AGENTS.md:47-49 rejects serial loops over independent items — claim 1's own falsifier. Defense: the outer item count (672 wires specs) saturates the allocation, and both inner loops could run through the order-preserving pool (`parallel.py:231-238`) with parent-side in-order reduction without changing a byte. Letter violated, purpose met; either name the exception in the README or move the loops.
- **F3 (SLOPPY, proved).** The full retained-record parity (README.md:99-114) is enforced nowhere: 12 values at 1e-9 in `--self-test`, and `out_oos` (M1/M0 residuals, near-degenerate counts, win counts) is never read. I confirmed every sampled cell (region 0/1 fit_rss within 4.7e-7 of `out_oos`'s 0.11443516111751109 / 0.6964675254861254; per-unit rss, `n_near_degenerate: 4`, near_spread, theta and g16 exact at printed precision), but a future drift sparing the 12 enforced values passes every tree check. Settling check: a `--check`-side comparison of the `out_wires`/`out_extend`/`out_oos` tables within 5.0e-7.
- **F4 (COSMETIC, proved).** `ci/gates.json:7653` sets `"seconds": 2450` against the README's measured 231 s (32 threads) and 361 s (GOROROBA_WORKERS=6) (README.md:20, 298). As the estimate `--max-seconds` filters by, a 10x overestimate drops the gate from filtered selections on hosts where it fits; as a weak-host bound it is defensible. Author's call.
- **F5 (COSMETIC, proved).** No map row for `evidence/pathion-kernel-map/bit4-idle-phase/` in docs/README.md — every sibling has one (docs/README.md:517-522); the only inbound link is the archived noise-sweep README:137. The repo rule ("map row **or** inbound link") is satisfied by its letter; the subtree convention argues for a row.

## Beyond the evidence, and the check that settles each

1. **Full retained parity** (F3) — settled by an automated table comparison in the gate.
2. **Optimizer-robustness of the parity refutation.** The refuted clause rests on a local optimizer from 10 fixed starts; the README's margin analysis (parity reaches 5 only at margin 0.20, README.md:266-267) is robust to the margin, not to the optimizer, and the README discloses this (README.md:290-293). Settled by a denser M2 start grid on the four gap-carrying regions.
3. **The XX-arm contradiction crosses compiles** (disclosed, README.md:279-297). The tree holds the XX arm's own compile (`results/live/2026-11-30T014017.250890Z/isa.qpy` with sha256 sidecar), so a within-compile M2 prediction on that compile is feasible and closes the caveat — zero QPU, local simulation only.

## Conjectures, each with its falsifier and cheapest test

- **C1 (hypothesis).** A fit procedure that mishandles *active bounds* passes every known-good control and still corrupts the real fits: the synthetic truths are interior (max 25 kHz vs the 100 kHz bound, 0.08 rad vs a real M2 phase of 0.607317 rad at oos.json:470), while real M1 fits sit at the bound in 7 of 8 regions (oos.json:3966) — the regime that carries the twin-loss verdict is never exercised by a control. Falsifier: a known-good truth placed at/over the bound that the fitter fails to recover at the corner. Cheapest test: one extra `control_region` case with `theta_k_true` scaled past 100 kHz, expecting the fit to rest at the bound and still recover held-out predictions.
- **C2 (hypothesis).** M2's parity refutation is optimizer-robust. Falsifier: a denser start list finds an M2 fit within 0.05 R2 of M1 on any of regions 0, 1, 2, 5. Cheapest test: `region_job` on those four regions with `starts_c` extended to s ≈ 1.0 rad plus per-edge alternations (~1 min per region at 32 threads).
- **C3 (hypothesis, supported by the record).** The XX-arm contradiction is structural, not an artifact of the compile crossing. Falsifier: M2's frozen parameters on the XX arm's own compile predict a mean G16 near 0 (the crossing, not the phase, made the contradiction). Cheapest test: the producer extension named in item 3 above.
- **C4 (observation).** Region 1's poor fit under every model (README.md:294) coexists with V0 exactly 0.0000 (oos.json:328) — the ideal contrast is orthogonal to hardware there, so no phase model can anchor it. The record already carries the observation; no test is owed.

## Steelman and verdict

The core is sound. The records are seed-free, pinned to input bytes, float-free with a fail-closed guard, replayed byte-for-byte by a declared gate, and the README's tables are faithful to them at every cell I checked; the refuted prediction is reported honestly with its surviving half and its post hoc reading labeled as such. The single most important fix is F3: the parity with the retained sweep records — the PR's headline claim — is enforced at 12 of roughly 330 rows; an automated comparison of the `out_wires`/`out_extend`/`out_oos` tables inside the gate would make the claim self-verifying. F1's count and F2's two inner loops are one-line corrections; C1's bound-corner control is the one addition that would close the last mutant gap in the self-test. Trust beyond what is shown requires executing the named commands, which this review environment denied.
