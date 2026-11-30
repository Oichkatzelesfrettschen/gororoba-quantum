# Written case: coherent-phase test of the complex map's shared visibility, on ibm_kingston

Status: awaiting the owner's approval. Nothing is submitted until the owner approves this case. Each of the three jobs is
a binding dry run and `--submit` back to back through `scripts/approved_run.sh`, with
`scripts/pathion_kernel_map_check.py pathion_complex_kernel_map 4 20` as its check.

## What it measures

The six-qubit complex kernel map of PR 1077 (group `pathion_complex_kernel_map`: e_1 + i e_3, e_1 + e_3, e_1 +- i e_26,
e_1 + e_26, each in two arms, 11 PUBs) showed one bin-dependent per-output visibility V(y) that each twin pair shares
(`results/live/2026-11-29T183039.871579Z/CASE-approval.md`, "Mechanism"). Its class means v_U, v_M, v_A set
N_C_hat (pair B) = 8 + (6 v_M - 2 v_A) / v_U and c(e_1 + e_3) = (v_U - v_0) / 2. The runs used no dynamical decoupling and
no twirling. The candidate physics is a coherent phase error (static ZZ during idle windows, or a coherent gate phase),
which dynamical decoupling refocuses and Pauli twirling converts into stochastic noise, while incoherent relaxation
survives both.

Three jobs on one placement, back to back: the baseline (no DD, no twirl), `--dd XX`, and `--dd XX --twirl`. Question:
does dynamical decoupling, alone or with twirling, remove the bin dependence of V(y) and bring the twin estimators back to
16 and 12?

Why a noise simulation cannot answer it: the calibrated Aer model is incoherent and already gives a uniform V(y) for these
circuits (replayed_statistics of PR 1077); the offline DD comparison `scripts/ibm_dd_compare.py` (fake:kingston, 20 kHz
model detuning) predicts that XX lowers the simulated outcome distance by 0.12 to 0.19 on these members
(`docs/archive/reviews/pathion-complex-kernel-map/deep-dive/dd-compare-fake-kingston.json`), which shows only that the
model detuning, an input, is refocusable. Whether the device's V(y) comes from such a term is the quantity.

## Jobs, shots, seconds

Primary account (404 s remaining at the dry runs, instance sha256 e3de05b6901e), ibm_kingston, 16,384 shots, repetition
delay 20 us, replica floor 0.5, exclusions 0-4 and 16, `--max-execution-seconds 40` per job. The three dry runs place the
same 8 replicas on the same qubits (first replica 104, 105, 106, 107, 117, 125). The complex map's three jobs billed 1.20
to 1.43 times their estimates.

| Job | Dry run | Options | Replicas | PUBs | Estimate | Expected billed | Seeds (draw 2026-11-28T081947Z) |
|---|---|---|---|---|---|---|---|
| 1 | 2026-11-30T012150.797374Z | none | 8 | 11 | 8.7 | 11 to 13 | #266, #267 |
| 2 | 2026-11-30T012247.751612Z | `--dd XX` | 8 | 11 | 8.7 | 11 to 13 | #268, #269 |
| 3 | 2026-11-30T012342.184351Z | `--dd XX --twirl` | 8 | 11 | 8.7 | 11 to 13 | #270, #271 |

Total: estimate 26.1 s, expected billed 33 to 39 s, worst case 120 s, against 404 s.

## Preregistered readout and decision rules

Per job, over non-void replicas (void: pair-A visibility c(e_1 + i e_3) + c(e_1 + e_3) at or below 0); replica intervals
are Student t at 95 percent. B = (|v_U - v_0| + |v_M - v_A|) / V_out is the bin-dependence index of pair B, from the
per-output contrasts of e_1 + i e_26 and e_1 + e_26 averaged over the two twins (they share V(y)).

1. Resolution: each twin pair's pooled c_C + c_R exceeds 4 pooled standard errors; an unresolved job reports and enters no
   comparison.
2. Shared V(y): per replica, the per-output visibilities of e_1 + i e_26 and e_1 + e_26 correlate above 0.8 in the
   baseline; otherwise the mechanism's premise fails on this placement and rules 3 to 5 are reported but not decided.
3. Coherent phase supported: job 2 or job 3 lowers B by at least half against job 1, its pair-B N_C_hat (+i and -i) lies in
   [11, 13], and |c(e_1 + e_3)| lies within 3 replica standard errors of 0.
4. Coherent phase refuted on this placement: neither job 2 nor job 3 moves B outside job 1's replica interval.
5. Twirl separation: if job 3 meets rule 3 and job 2 does not, the term is a coherent gate error that twirling converts
   and DD does not refocus; if job 2 meets it, an idle-window phase that DD refocuses.
6. Stopping rule: one job per row, in the order of the table. No resubmission after a failed rule; exit codes 4 and 5 of
   `approved_run.sh` are never rerun. A job whose check refuses is reported, and the remaining jobs run.
