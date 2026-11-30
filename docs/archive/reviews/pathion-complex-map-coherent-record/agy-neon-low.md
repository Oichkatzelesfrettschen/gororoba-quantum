# Review of gororoba-quantum PR 1100 (head `35d6c8f94`)

Ranked by consequence. Every item carries its evidence tag (`proved`, `computed`, `measured`, `hypothesis`) and location.

## 1. Defects (ranked by consequence)

1. **Claim 3 falsified — `qubit_profile` counts twirl/logical `x` gates as DD pulses (`proved`)**
   - [pathion_complex_map_coherent_record.py](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/scripts/pathion_complex_map_coherent_record.py#L231-L232) counts every `x` gate on measured qubits as a DD pulse (`dd_pulses_measured_qubits`).
   - In [pathion_complex_map_coherent_phase.json](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/results/live/pathion_complex_map_coherent_phase.json#L380-L388) (PUB 1), `ops_twirl` has `x: 724` against `delay: 516`. An XX DD sequence requires at least 2–3 delays per `x` pair (`x_dd <= 2/3 * delays`), so at least 208 (and for standard `d/4-X-d/2-X-d/4`, at least 380) of the 724 `x` gates are twirl or logical `x` gates, not DD pulses. PUB 0 (`x: 5792`, `delay: 7426`) exceeds `2/3 * 7426 = 4950` by at least 842 `x` gates.
   - This falsifies the "3.6 to 4.2 times the decoupling pulses" ratio in [CASE-approval.md](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/results/live/2026-11-30T012150.797374Z/CASE-approval.md#L77-L78) and [research_state.json](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/docs/state/research_state.json#L17451).
   - **Compute-host check** (count only `x` gates flanked by `delay` on the same qubit):
     ```sh
     GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -c '
     from qiskit import qpy
     for tag, p in [("dd","2026-11-30T014017.250890Z"),("twirl","2026-11-30T014308.566921Z")]:
         cs = qpy.load(open(f"results/live/{p}/submitted-isa.qpy","rb"))
         c = cs[1]
         by_q = {}
         for inst in c.data:
             for q in inst.qubits: by_q.setdefault(c.find_bit(q).index, []).append(inst.operation.name)
         dd_x = sum(1 for ops in by_q.values() for i,n in enumerate(ops) if n=="x" and i>0 and i+1<len(ops) and ops[i-1]=="delay" and ops[i+1]=="delay")
         tot_x = sum(ops.count("x") for ops in by_q.values())
         print(tag, "pub1 dd_x:", dd_x, "total_x:", tot_x)'
     ```
     Refutes Claim 3's ratio if `twirl` `dd_x` is materially below `total_x` (724).

2. **Claim 4 falsified — near-zero baseline `v_out` dominates `profiles` before OLS (`proved`)**
   - [pathion_complex_map_coherent_record.py](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/scripts/pathion_complex_map_coherent_record.py#L160-L164) guards `b_index` with `if abs(v_out) > 1e-6`, but computes `k_u`, `k_m`, and `profiles.append(v / v_out)` outside the guard, then averages `profiles` across replicas (line 196).
   - Baseline has near-zero pair-B visibility on at least one replica (producing `b_index` CI `[-1.45, 1.57]` and `n_c_hat_pair_b_interval` `[-29.8, 26.0]`, [pathion_complex_map_coherent_phase.json](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/results/live/pathion_complex_map_coherent_phase.json#L143-L169)). Dividing each replica by its own `v_out` before averaging amplifies that replica's noise by `1 / v_out`, swamping the other 7 replicas in `baseline_to_dd` OLS (`p = 0.53, 0.49`) and inflating `k_u` / `k_m` CIs by ~10x relative to `dd_to_twirl`.
   - **Compute-host check** (inspect per-replica `v_out` and re-run OLS on pooled `v / v_out`):
     ```sh
     GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -c '
     import json, numpy as np, scripts.pathion_complex_map_coherent_record as m
     for tag in ("baseline","dd"):
         r = json.loads((m.LIVE/m.RUNS[tag]/"record.json").read_text())
         c = json.loads((m.LIVE/m.RUNS[tag]/"collect.json").read_text())[1]["measured"]
         id_ = {x["name"]: np.asarray(x["ideal"], float) for x in r["groups"][0]["members"]}
         ic = np.sign(m.output_contrast(id_["ckmap_e1pie26_plus"], id_["ckmap_e1pie26_minus"]))
         ir = np.sign(m.output_contrast(id_["ckmap_e1pe26_plus"], id_["ckmap_e1pe26_minus"]))
         vs = [(m.output_contrast(c["ckmap_e1pie26_plus"][i], c["ckmap_e1pie26_minus"][i])*ic + m.output_contrast(c["ckmap_e1pe26_plus"][i], c["ckmap_e1pe26_minus"][i])*ir)/2 for i in range(8)]
         print(tag, "v_out:", [round(float(v.mean()), 4) for v in vs])'
     ```
     Confirms domination if any baseline replica has `|v_out| << 0.1` (and re-running `ols` on `mean(vs_dd)/mean(v_out_dd) - mean(vs_base)/mean(v_out_base)` tests whether P1 still fails).

3. **Claim 3 delay-ratio ambiguity (`proved`)**
   - [CASE-approval.md](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/results/live/2026-11-30T012150.797374Z/CASE-approval.md#L78) and [research_state.json](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/docs/state/research_state.json#L17451) state "0.25 to 0.43 of its delay". That range is the ratio of `delay_total_measured_qubits` (PUB 1 `2804/11244 = 0.249`, PUB 7 `44090/101626 = 0.434`), which is not a summary field in `template_diff`, whereas `longest_delay_ratio_range` is `0.34 to 0.50` ([pathion_complex_map_coherent_phase.json](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/results/live/pathion_complex_map_coherent_phase.json#L286-L289)), and `P4_twirl_densifies_dd` is `false` (only 39/48 qubits, 4/6 in PUB 1, have a shorter longest delay).

4. **Claim 2 & Claim 5 minor overstatement — "compile identically" (`proved`)**
   - [research_state.json](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/docs/state/research_state.json#L17451) says "the baseline and twirled arms compile identically". `template_diff` only checks `per_qubit_partners` equality on `isa.qpy` ([pathion_complex_map_coherent_record.py](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/scripts/pathion_complex_map_coherent_record.py#L322-L327)), not single-qubit gates or global instruction order.

## 2. Verdict on Claims 1–6

- **Claim 1 (`computed` -> confirmed)**: Every entry in [pathion_complex_map_coherent_phase.json](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/results/live/pathion_complex_map_coherent_phase.json#L141-L271) matches [CASE-approval.md](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/results/live/2026-11-30T012150.797374Z/CASE-approval.md#L21-L29) to reported precision, and `run_reading` implements the `CASE.md` formulas. Compute-host replay:
  `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/pathion_complex_map_coherent_record.py --check results/live/pathion_complex_map_coherent_phase.json` -> `record matches its recomputation`.
- **Claim 2 (`computed` -> confirmed, with scope note)**: Seeds `#266, #268, #270` and PUBs 3–10 (pair B + real twins; 157 vs 149 and 125 vs 117 CZ/replica) are confirmed (`proved` from CZ counts that PUBs 3–10 differ beyond commuting reordering). `reorder_within_blocks` is a necessary condition only (as documented at line 35).
- **Claim 3 (`computed` -> falsified)**: Falsified on pulse attribution (Defect 1) and imprecise on total vs longest delay (Defect 3).
- **Claim 4 (`computed` -> falsified)**: Not a fair test of P1 due to near-zero `v_out` domination (Defect 2).
- **Claim 5 (`reading` -> partially confirmed)**: `evidence_class` and `status` match [research_state.py](file:///home/eirikr/worktrees/gororoba-quantum/a5-complex-map-coherent-record/scripts/research_state.py#L136-L150) for all four claims. The first three claims match their `CASE-approval.md` sources without overstatement. The fourth (`ibm-kingston-pathion-complex-kernel-map-arm-readings`) inherits Defects 1–4.
- **Claim 6 (`measured` -> proved)**: All four added `.qpy` files in `results/live/archives/` match their respective `isa.qpy.sha256` pointers byte-for-byte via `sha256sum`. SHA-256 second-preimage resistance excludes a different archive carrying the same digest.

## 3. Synthesis Questions

- **Does the compile confound (Claim 2) change any statement in the PR 1088 readout beyond the correction section?**
  Yes, one refinement (`proved`): PUBs 0–2 (`e_1 + i e_3`) were **not** recompiled across arms (136 CZ, identical partner order on all three arms), while `e_1 + e_3` (PUBs 7–8) **was** recompiled (125 vs 117 CZ). Thus `N_C_hat` of pair A and `c(e_1 + e_3)` remain confounded by the recompile of `e_1 + e_3`, whereas `c(e_1 + i e_3)` alone is an unconfounded baseline-to-DD comparison.
- **Conjecture on DD's different routing (`hypothesis`)**:
  Under incoherent noise, DD's +8 CZ/replica routing on PUBs 3–10 predicts *lower* unpadded visibility than baseline's 149/117-CZ routing (while PUBs 0–2 stay equal). Because DD's measured pair-B visibility rose (`0.265 -> 0.355`), either XX DD overcame the extra 8-CZ incoherent penalty, or the 157-CZ routing avoided a higher-error edge / coherent crosstalk resonance in the 149-CZ routing.
  - **Falsifier**: An incoherent Aer replay of `baseline/isa.qpy` vs `dd/isa.qpy` under the same calibration snapshot showing `dd/isa.qpy` has *higher* visibility than `baseline/isa.qpy` on PUBs 3–10.
  - **Cheapest zero-QPU test**: Sum calibrated per-edge CZ errors on PUBs 3–10 from `record.json` for `baseline/isa.qpy` vs `dd/isa.qpy`, and run a paired incoherent Aer replay of both unpadded `isa.qpy` files under the same calibration.
