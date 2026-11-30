# Deep dive: the pair-B selector-contrast anomaly of the six-qubit complex kernel map (2026-11-29)

- brief.md: the five-role brief (red, black, white, wizard, quantum wizard), updated with the reframing checks
- agy-neon-medium.md: the report (agy gemini-4-neon-medium; Neon high was out of quota)
- tier1-retained.txt: the retained-data half of its Tier 1 recommendation, run on the compute host

Finding: the twins of each pair share one bin-dependent visibility V(y) (per-replica correlation of V_C(y) and V_R(y)
0.77 to 0.99 on ibm_fez and ibm_kingston, 0.35 to 0.97 on ibm_marrakesh with three replicas below 0.77, rms difference
0.03 to 0.08, class means v_U, v_M, v_A equal within about 0.02). Under it
c_C + c_R = v_U and N_C_hat = 8 + (6 v_M - 2 v_A) / v_U for pair B, and c(e_1 + e_3) = (v_U - v_0) / 2, which
reproduces the measured estimates (9.34 / 10.26 / 11.52 predicted against 9.08 / 9.96 / 11.40) and the sign of the
e_1 + e_3 offset by device. Neither "complex deficit" nor "real-twin excess" is the mechanism; the 9:1 leverage of one
shared V(y) on the two twins produces both readings. Candidate physics: coherent ZZ or gate-phase error with no
dynamical decoupling (dd null, twirl false), which the incoherent Aer model omits.

Open: the per-member skeleton comparison inside the fused PUBs; the Aer replay with coherent ZZ and gate-phase channels
(Tier 1, no device time); the orientation-swap control.

The Tier 2 device test ran on 2026-11-30 on ibm_kingston (`results/live/2026-11-30T012150.797374Z/`): DD restores
pair B to 12.0 and pair A to 15.4, and DD with gate and measurement twirling removes the e_1 + e_3 offset; its readout
is CASE-approval.md there.
