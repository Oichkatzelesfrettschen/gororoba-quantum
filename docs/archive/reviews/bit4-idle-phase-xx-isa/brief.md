# Brief: gororoba-quantum PR 1135, frozen idle-phase fits scored on the XX arm's own compile

Read first: AGENTS.md, ci/AGENTS.md and docs/evidence/pathion-kernel-map/bit4-idle-phase/README.md of this worktree (branch bit4-idle-phase-xx-isa-score, head 33d42c623). Work read-only: change no file, never commit, push, stash, submit to a provider or start a cloud resource, spawn no subagents. Read files and run `git diff origin/main...HEAD` and `git log`; compute nothing that writes into this tree. Draw no random numbers. Paths are repository-relative.

## Context

The producer docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py fitted four models of a coherent-phase error to an ibm_kingston run (results/live/2026-11-30T013833.990255Z, the baseline compile): M0 visibility only; M1 six wire detunings plus per-edge static ZZ; M2 a CZ conditional phase per coupled edge; M3 both. Fits are on unit ckmap_e1pe26 per region (8 regions of 6 qubits). Its oos.json scored the XX dynamical-decoupling arm by padding XX onto the baseline compile, but that arm ran on its own compile (results/live/2026-11-30T014017.250890Z). This PR adds bit4_xx_isa.py and xx_isa.json, which score the frozen retained fits on the XX arm's own compile beside the cross-compile score. The prediction and decision rule were committed first (commit 78271874f, xx_isa_prediction.md). The owner's question: does M1's apparent advantage survive when both models score the circuit that actually ran? The owner states that even if it does, it favors a predictor and isolates no idle phase or causal DD effect.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The client applied the XX padding: results/live/2026-11-30T014017.250890Z/submitted-isa.qpy holds the X pulses and delays and isa.qpy none, and Region.sched(plus, "all") on isa.qpy reproduces the submitted timeline aligned at the circuit end in 80 of 80 unit, region and arm pairs (bit4_xx_isa.py timeline_matches). Status: computed. Falsifier: a pulse in the submitted circuit absent from the modeled padding, or an alignment rule (end versus start) that hides an offset that matters for idle-window phases.
2. Parameters map correctly: oos.json sorts theta keys, the script matches them by name to bit4_idle_phase.param_names(phys, edges) and builds Prog with kappa from the baseline fit unit's qubit order and its eidx, as the producer's held-out path does. Status: computed. Falsifier: a parameter applied to the wrong qubit or edge on the own compile (the timelines and qubit sets match, but the local wire order may differ).
3. The controls bind: cross-compile G16 reproduces retained g16_under_xx within 4.3e-5; zero parameters give the ideal contrast under both paddings; fused simulator equals Aer within 4.8e-16 on region 0; a wire-permuted M1 changes the RSS. Status: computed. Falsifier: a control that passes for a reason other than the one stated (for example a mutant that changes RSS only through visibility).
4. Result: on the fit unit, M1 RSS < M2 RSS in 7 of 8 regions own versus 4 of 8 cross; M1 RSS < M0 RSS in 4 of 8 on both; P1 to P3 hold and P4 fails. Status: computed (xx_isa.json summary). Falsifier: a defect in score(), the hardware contrast read (collect.json [1]["measured"][unit][region]), or the M0 prediction (V0 times the ideal contrast) that changes a count.
5. Interpretation in the README "Reading": M1's advantage over M2 grows because M2 degrades with more CZ; M1 shows no advantage over visibility alone on the XX arm; G16 cannot separate M1 from M0. Status: inference. Falsifier: an alternative reading the numbers support equally (for example the advantage over M2 coming from a few regions, or RSS dominated by bins where the ideal contrast is 0).
6. The prediction preceded the run: xx_isa_prediction.md was committed (78271874f) before bit4_xx_isa.py existed in the branch. Status: recorded in git. Falsifier: a prediction edited after the run.

## Questions to answer

- Defects in bit4_xx_isa.py, the gates added to ci/gates.json, ci/pr_checks.sh lists, xx_isa.json and the README section, with file:line.
- Is unweighted RSS over 32 outputs a fair comparator here, and would a shot-noise-weighted score (the counts are retained) plausibly change any count? Name the cheapest check.
- Conjectures the data suggest that no record states, each with a falsifier and cheapest offline test (no provider job), especially about the regions where M1 loses to M0 (3, 4, 6, 7).
- What should QPU-80 do next given this result: close at unresolved, or one offline computation that would change the decision?

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
