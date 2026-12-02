I'll start by reading the required files and the git state in parallel.

The shell call was denied. Let me retry the git commands separately.

The shell tool is denied in this session, so I cannot run `git log`/`git diff` or Python. I'll proceed with the read/glob/grep tools and note the limitation. Let me look at the new files and gate wiring.

Now the gates entries, the pr_checks.sh context, and the sizes of the big files.

The shell tool stays denied, so I'll verify by reading code and records. Now the producer's shared machinery that bit4_xx_isa.py relies on.

Now the retained records. Let me check xx_isa.json's summary and controls, oos.json's per-region fields, and the XX run's collect.json structure.

Now the region-0 block to verify the README's RSS table against the record.

Let me verify the README table for the regions where M1 loses to M0 (3, 4, 6, 7) and the close M1-vs-M2 margins.

Record values match the README table. Now oos.json's parameter structure and the XX run's collect.json shape.

Now let me check the git metadata for the commit-order claim (claim 6), since the shell tool is unavailable.

The gitdir sits outside the readable root, so git history is unreachable this session. Let me check the ledger, briefs, and research state for the pool row QPU-80 and the new record's bindings.

The "zero_parameters_max_abs: 0.00e+00" in every region needs a mechanism check against the producer's own 4.4e-16 control. Let me read `output_contrast` and the producer's zero control.

Now `apply_gate` and the `timed` helper, to settle whether the fused law can be bitwise exact.

The exact-zero control looks inconsistent with the producer's own 4.4e-16/2.5e-16 controls. Let me find the producer's zero-control code to compare what each side of those comparisons holds.

One more mechanism check: how the complex-kernel-map group builds its ideals.

The zero control's exact 0.00e+00 has a genuine mechanism (conditional normalization quantizes noiseless contrasts to exact ±1/0). Now checking the runtime pins the README names, and the float-free property of the record.

Let me confirm region 1's hardware and model G16 values in the record, anchoring the outlier conjecture.

# Review: frozen idle-phase fits scored on the XX arm's own compile (branch bit4-idle-phase-xx-isa-score, head 33d42c623)

**Verification method and its limit.** The harness denied every shell call this session (5 attempts: `git log`, `git status`, `wc`), so `git diff origin/main...HEAD`, ruff/mypy, the gates, and any recomputation were not run; the worktree gitdir also sits outside the readable root. Every "computed" verdict below is the retained record's bytes cross-checked against the code and the README, not my own execution. The commands to run are listed at the end.

## Claim verdicts

1. **Padding applied — computed (record), proved (code), one weakness.** `bit4_xx_isa.py:148-150` requires 2 x 5 = 10 timeline matches per region; the record reads "10 of 10" in all 8 regions (xx_isa.json:50, 270, 490, 710, 930, 1150, 1370, 1590), so 80 of 80. End-alignment is sound: `end` includes delay events (bit4_xx_isa.py:90-92) and any delay-structure difference that moves a non-delay op shifts its offset, so a leading, trailing, or mid-circuit padding difference is detected. Weakness: non-delay durations come from the model's table, not the submitted circuit's own duration attributes (bit4_xx_isa.py:106), so a service-side duration change would pass unnoticed; consequence is low, since both sides use the ibm_kingston table and the scoring uses the model schedule regardless.
2. **Parameter mapping — proved by reading.** oos.json keys theta by physical qubit and edge (oos.json:132-144, 205-211); `frozen()` matches names and orders theta in the producer's parameter order (bit4_xx_isa.py:122-127). The own-compile kappa maps own-local to fit-unit-local indices (bit4_xx_isa.py:149), Prog consumes it at `pat[kappa[q]]` and `eidx[ekey(a,b)]` (bit4_idle_phase.py:992-993, 1019, 1022, 1026), and the requires at bit4_xx_isa.py:141-146 pin the same physical qubits and edges, exactly as the producer's held-out path does (bit4_idle_phase.py:1235-1237). Caveat: no control could catch a wrong kappa — the zero control is theta = 0 (kappa-inert) and the wire-permuted mutant is a sensitivity check, not a correctness one — so the own-compile mapping rests on the requires plus the three-line construction.
3. **Controls — computed (record).** Cross-compile parity: max 4.30e-05 against retained `g16_under_xx` (xx_isa.json:461; tolerance 1e-3, bit4_xx_isa.py:57, 182-184); region 0 M1 cross G16 equals oos.json:111 string for string. Zero-parameter control: exactly "0.00e+00" in 8 regions — genuine, with a derivation by reading: `output_contrast` conditions per data bin (gororoba_quantum/pathion_kernel_map.py:227-235), a faithful compile's wrong-selector mass is about 1e-32, far below float64 resolution at 1.0, so noiseless conditionals quantize to exact +1/0/-1; the producer's 4.4e-16 and 2.5e-16 controls (README:93, 95) measured the unconditioned law, where the 1e-16 marginal noise survives. I label the mechanism hypothesis-with-derivation; the control binds at 1e-9 either way. Fused-vs-Aer 4.79e-16 (xx_isa.json:21). Wire-permuted M1 changes the own RSS in 8 of 8 regions, 0.0015 to 0.0317 (xx_isa.json:22, 242, 462, 682, 902, 1122, 1342, 1562), through the detuning block only, V untouched, so the stated reason holds.
4. **Result — computed (record).** own M1<M2 = [0,1,2,4,5,6,7] (7 of 8), cross = [0,1,2,5] (4 of 8), M1<M0 = [0,1,2,5] on both compiles, P1 P2 P3 true and P4 false (xx_isa.json:1782-1793, 1973-1988, 1989-1993). Every README cell I opened matches the record (regions 0, 1, 3, 4, 6, 7 checked; e.g. region 4 own M1 0.599234 at xx_isa.json:981 vs M2 0.608865 at :991). The hardware read is collect.json[1]["measured"][unit][region] (bit4_xx_isa.py:114-115); that file holds one "measured" (results/live/2026-11-30T014017.250890Z/collect.json:7258) after a submission record at index 0, the same convention as the producer (bit4_idle_phase.py:1222). M0 is V0 times the ideal contrast (bit4_xx_isa.py:128, 168).
5. **Reading — inference, supported with two caveats.** M2's own-compile RSS exceeds its cross-compile RSS in 7 of 8 regions (region 3 improves, 1.363241 to 1.245424, xx_isa.json:767, 771), so "M2 degrades" is computed; "because more CZ" is mechanism-plausible (cp applied after each CZ, bit4_idle_phase.py:1000-1001; 157 vs 149 CZ per arm, xx_isa.json:25-39) but the routing change itself is an unexcluded alternative, and region 3's improvement runs against the one-directional phrasing at README:394. "No advantage over visibility alone" (4 of 8) and "G16 cannot separate M1 from M0" (own mean -0.0018 vs hardware +0.0038, SE 0.0214, xx_isa.json:1810, 1815-1817) are computed. The unstated fact: the M1-vs-M0 split {0,1,2,5} vs {3,4,6,7} is exactly the baseline fit unit's low-vs-high M0 R2 split (README:193-202) — see conjecture C1.
6. **Prediction preceded the run — recorded in the tree, not re-verified.** Shell and the git object store are both unreachable this session. In-tree support: xx_isa_prediction.md:3-4 fixes P1-P4 with thresholds before the run, and P4 failed at 0 of 8 (xx_isa.json:1988) — a post-hoc author would not write a failing prediction.

## Defects, ranked by consequence

1. **ci/gates.json:7805** — `core-bit4-xx-isa-self-test` declares `"seconds": 10`, while the README's own measurement reads "4 to 62 s, depending on host load" (README:352-353). The field feeds `--max-seconds` filtering, so a loaded host silently skips a gate the estimate admits; the sibling producer gate carries its measured 416 s. Suggest 60.
2. **bit4_xx_isa.py:192-196** — the wire-permutation control cannot fail for a wrong kappa (claim 2 caveat), but README:349 presents it as if it bound the mapping. One clause fixes the wording.
3. **bit4_xx_isa.py:106** — duration source weakness (claim 1).
4. **README:394** — the CZ attribution overstates directionality; region 3's M2 improves under the same added CZ.
5. **README:347** — "0 difference" without the quantization mechanism invites misreading next to the producer's 4.4e-16 law control (claim 3).

No defects found in the ci/pr_checks.sh lists (correct entries at ci/pr_checks.sh:68 and :123), in xx_isa.json (float-free: no unquoted decimal anywhere; all five input digests match bit4_xx_isa.py:48-54 at xx_isa.json:9-15; the replay declaration at ci/gates.json:7796-7798 satisfies the replays test, since the record is float-free), or in the replay gate's cost estimate (15 s vs measured 7 s, generous).

## Unweighted RSS over 32 outputs

Fair, on one consistency ground: the fits themselves minimized unweighted RSS on the fit unit (README:58-59), so scoring the frozen parameters under the same loss measures transfer rather than loss mismatch. The counts are retained — per-bin probabilities at shots 16384 (collect.json:7259-7314, 3725) — so the shot-noise check is offline: per-bin delta-method variances of the conditional contrast from the arm probabilities and the shot count, one 7 s rerun. Plausible movement: region 4's own M1-vs-M2 win is hairline (1.6 percent), region 7 is 9.7 percent, region 6 is 30 percent, and every M1-vs-M0 margin is at least 37 percent relative. So the weighted count plausibly reads 6 or 7 of 8, and P3 (at least 5) cannot flip — region 6 alone is out of reach of any plausible reweighting, and the M1-vs-M0 split is robust. The README already flags the untested weighting (README:424-425); this sharpens it to region 4.

## Conjectures on regions 3, 4, 6, 7 (M1 loses to M0)

- **C1, inherited split (hypothesis).** The loss set equals the baseline's high-M0-R2 set: where the baseline counts needed no idle phase, the frozen at-bound M1 parameters (7 of 8 regions on the 100 kHz bound, README:296, 406-407) transfer as spurious shape onto the XX arm. Falsifier: refit M1 and M0 per region on the XX arm's own counts offline through the producer's fit machinery, scenario = the XX arm's measured contrast; if the XX-refit M1 also loses in 3, 4, 6, 7 the arm itself carries no idle signature there, and if it wins the frozen transfer is the defect. CPU minutes, no provider job.
- **C2, scale not shape (hypothesis).** Under XX, M1's own G16 reads 0.001 to 0.010 everywhere — nearly the refocused ideal — so its deficit may be mostly a visibility-scale mismatch (v is a baseline-joint fit; region 0 v 0.5344 against V0 0.2099, oos.json:172, 48). Falsifier: refit one visibility per model per region on the XX counts (M0 closed form, M1 a 1-D scale on its retained prediction, the same 7 s rerun); a persistent split after both rescales means the deficit is shape.
- **C3, region 1 residual (hypothesis).** The arm is not clean per region: region 1 hardware G16 -0.140503 (xx_isa.json:344) against M1's -0.003 and M2's +0.257 (:320, :330), hidden by the +0.0038 mean. Falsifier: read the twirled arm's region-1 G16 from the retained results/live/2026-11-30T014308.566921Z/collect.json — twirling removes it (coherent phase) or leaves it (readout or incoherent). One JSON read.

## What QPU-80 should do next

Close at unresolved. No offline computation plausibly moves P3 below 5, and the owner's caveat already bounds the reading: a surviving advantage favors a predictor, isolates no idle phase, and establishes no causal effect of the decoupling (README:397, xx_isa_prediction.md:43-46). If one computation runs before closing, make it the shot-noise-weighted rescore (hardens "7 of 8" and settles region 4) or C2 — the only candidate that could change a reading, not the decision. The causal question needs the paired same-ISA hardware acquisition (README:329), a provider job this result does not justify.

## Verification not run (shell denied)

- `git log --oneline -- docs/evidence/pathion-kernel-map/bit4-idle-phase/xx_isa_prediction.md` and the same for `bit4_xx_isa.py`: confirms commit 78271874f precedes the script (claim 6).
- `git diff origin/main...HEAD`: confirms the change set is exactly the five files reviewed (script, record, prediction, gates.json, pr_checks.sh, README section).
- `"$PYTHON" ci/pinned_tool.py ruff check|format --check` and `mypy` on the new file; `sh ci/pr_checks.sh gates --gates core-bit4-xx-isa-replay,core-bit4-xx-isa-self-test`.
- A one-line variant of the region-0 zero control printing max|law(0) - ideal| (64-vector) to confirm the 1e-16 sits in the marginals, closing claim 3's mechanism.
