# Bit-4 idle-phase producer: which coherent phase reproduces the G16 gap of e1 + e26

[bit4_idle_phase.py](bit4_idle_phase.py) rebuilds the zero-QPU noise sweeps of the A5-242 bit-4 character gap from the retained
PR 1088 run and adds a competitor to the idle-phase model. It supersedes the scratch scripts that
[the noise-sweep record](../../../archive/reviews/a5-242-redesign/noise-sweep/README.md) lists by sha256. The records are
float-free JSON (numbers as fixed-decimal strings), so their replay needs no runner-image binding.

| File | Content |
|---|---|
| `bit4_xx_isa.py`, `xx_isa.json` | the frozen fits scored on the XX arm's own compile beside the cross-compile score (gates core-bit4-xx-isa-replay and -self-test) |
| `fez_forward_scan.py`, `fez_scan.json` | forward scan of a coherent idle phase on the 2026-11-06 ibm_fez compile (gates core-bit4-fez-scan-replay and -self-test) |
| [fez_scan_prediction.md](fez_scan_prediction.md) | prediction for the forward scan of a coherent idle phase on the 2026-11-06 ibm_fez compile, written before the scan |
| [xx_isa_prediction.md](xx_isa_prediction.md) | prediction and decision rule for scoring the frozen fits on the XX arm's own compile, written before that run |
| `wires.json` | per-wire quasi-static detuning and per-edge static ZZ on region 0, with and without XX; Walsh fingerprint against the baseline hardware arm |
| `extend.json` | families D to G on region 0 (ZZ on every edge, readout asymmetry, T1, sx over-rotation, CZ conditional phase), scans and roots at G16 = -0.126 and -0.165 |
| `oos.json` | held-out fits of M0, M1, M2 and M3 on all 8 regions, with the termination state of every selected fit |

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py --self-test
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py --out DIR
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py --check docs/evidence/pathion-kernel-map/bit4-idle-phase
```

`--out` and `--check` take 467 s on ALIENWARE and `--self-test` 416 s (wall time at the default 32 workers, qiskit 2.6.2, qiskit-aer 0.18.2, scipy 1.17.1,
numpy 2.2.6, Python 3.14.9; the host was shared, see Limits). The gates `core-bit4-idle-phase-replay` (`--check`) and
`core-bit4-idle-phase-self-test` (`--self-test`) carry these wall times as their `seconds`. Platform of the records: AMD Ryzen 9 7945HX (Zen 4) under WSL2, numpy
dispatch up to AVX512_ICL (AVX512_SPR not found), OpenBLAS 0.3.32 core Cooperlake with 32 threads; the gate is proven on that machine
only. Every loop over independent items goes through `ordered_map` of `gororoba_quantum/parallel.py`: every fit start of every region,
model and bound is one pool item, and the best fit of each region and model is reduced from them in start order. The one exception is
the sum over the 121 Gauss-Hermite nodes of a detuning spec, which stays a reduction inside its pool item because its weighted sum is
order-dependent and the 1192 specs of the two tables already outnumber the workers. The records draw no random number: the quasi-static
detuning averages over 121 Gauss-Hermite nodes, and every fit starts from a fixed list.

## Method

Inputs, each pinned by sha256 in the producer and recorded under `inputs_sha256`:

- `results/live/2026-11-30T013833.990255Z/isa.qpy` (PR 1088 baseline, 11 PUBs, 8 replica regions of 6 qubits), its `collect.json`
  (hardware laws per replica) and `record.json` (per-qubit T1 and readout flips of the run's calibration, never refetched);
- `collect.json` of the two decoupled arms of the same case (`2026-11-30T014017.250890Z`, `2026-11-30T014308.566921Z`);
- the ibm_kingston `cz`, `sx`, `x` and `measure` durations of `docs/evidence/heron_platform/targets.json` (digest of that sub-table);
- the group ideals of `gororoba_quantum/pathion_complex_kernel_map.py`.

Each region is cut out of the packed ISA, scheduled ALAP with the ibm_kingston durations and padded with delays. XX padding on every
qubit uses `PadDynamicalDecoupling`, as the Sampler option `dynamical_decoupling.sequence_type=XX` does. The retained compile is
used as is: no transpile call and no transpiler seed enter the producer.

G16 = lambda_16 - lambda_0 by the Walsh estimator of
[nhat_spectral.py](../nhat-bias/nhat_spectral.py): lambda_c is the Walsh coefficient c of the output contrast over that of the ideal
sign vector. Noiseless G16 reads 0 on every region.

Mechanisms, each applied over the idle windows of the undecoupled schedule and cut at the midpoints of the operations that touch the
wire or edge (the XX pulses play inside the windows):

- detuning: rz(2 pi delta tau) on a wire, delta quasi-static and normal with width sigma (121 Gauss-Hermite nodes);
- static ZZ: rzz(2 pi xi tau) on a coupled edge, over the windows where both qubits idle ("both") or either idles ("union");
- families D to G: ZZ on every edge, an exact readout confusion map, amplitude damping from the recorded T1, sx and x over-rotation,
  and cp(delta) after each CZ.

Held-out fits on each of the 8 regions, fitted on the 32-bin contrast of ckmap_e1pe26 (scipy trf, fixed start lists, 200 model evaluations
per start at most; V is a bounded fit parameter of M1, M2 and M3 in [0, 1], and M0 takes it in closed form, clipped to [0, 1]) and scored on four units with the parameters frozen.
The start lists are fixed: M1 11 starts (zero, then +-15 and +-40 kHz on every wire, alternating, and on every edge); M2 66 starts (zero;
+-s on every edge and alternating for s = 0.02, 0.06, 0.2 rad; then, for s = 0.1, 0.3, 0.6, 1.0 rad, each edge alone at +-s, both
alternations and +-s on every edge); M3 the 11 M1 starts with zero phases and two starts from the best M1 and M2 fits (13). Starts outside
a bound are clipped onto it and repeats dropped (the 0.25 rad bound leaves 38 M2 starts). The M2 list is denser than the M1 list, which
favors M2 in the fit-parity test.

| Model | Fitted parameters |
|---|---|
| M0 | 1: V only (ideal contrast times V) |
| M1 | 12: six wire detunings and one static ZZ per coupled edge (11 mechanism parameters, kHz, bound 100), V |
| M2 | 6: one CZ conditional phase per coupled edge (5 mechanism parameters, rad, cp applied after each CZ of that edge, bound pi, one full period), V |
| M3 | 17: M1 and M2 jointly (16 mechanism parameters), V |

The held-out units are ckmap_e1pie26 and ckmap_e1mie26 (the complex twins), ckmap_e1pe3 and ckmap_e1pie3. The fused simulator
(a product of 64 x 64 gate blocks and diagonal phases) is exact; Aer density matrices serve modes 1 and 2 and the cross-checks.

## Prediction on M2, fixed before the first run of the competitor

The parent's prediction: M2 fits e1pe26 as well as M1 but predicts the complex twins worse than M1 on at least 5 of 8 regions,
because a CZ phase is not refocused by XX and the hardware XX arm reads +0.004. The producer's docstring fixes the reading before
the run:

The margin of 0.05 and the pooled-twin rule are this record's reading of the parent's wording, fixed in code before the first run:

- fit parity: R2 of M2 on e1pe26 is at least R2 of M1 minus 0.05 on at least 5 of 8 regions;
- twin loss: the summed squared residual of the two twins is larger under M2 than under M1 on at least 5 of 8 regions.

## Controls (`--self-test`, each raises on failure)

Measured on ALIENWARE; the maxima run over 8 regions.

| Control | Result | Threshold |
|---|---|---|
| zero-parameter fused law against the ideal law, all models and units | 4.4e-16 | 1e-12 |
| noiseless G16, all models and units | 0 | 1e-12 |
| XX padding leaves the noiseless law unchanged | 2.5e-16 | 1e-12 |
| fused simulator against Aer, one gate or rotation per item (M1, M2, M3 at a fixed parameter vector) | 5.3e-16 | 1e-12 |
| fused simulator against the independent mode 1 and mode 2 builders, with and without XX (detuning, ZZ, cp) | 1.7e-16 | 1e-12 |
| cp(delta) as one gate against rz, rz, rzz | 2.1e-14 | 1e-9 |
| readout confusion map against an explicit 64 x 64 Kronecker matrix, and its bit order | 6.9e-18 | 1e-14 |
| known good: synthetic data generated by M1 (V = 0.65), fitted: fit rss and worst held-out rss | 8.7e-26, 1.3e-25 | 1e-8, 1e-6 |
| known good: synthetic data generated by M2, fitted: fit rss and worst held-out rss | 6.6e-30, 9.4e-30 | 1e-8, 1e-6 |
| mutant: the other model predicts the twins of synthetic M1 data (and of M2 data) with this much more residual than the generating model | M2 on M1 data at least 2.8e11 times, M1 on M2 data at least 1.2e11 times | 1e3 |
| known bad: ideal contrast plus a perturbation that differs per unit, held-out wins over M0 (32 region-unit pairs) | M1 0, M2 1 | at most 4 |
| wire-4 ZZ at 100 kHz against the first sweep (out_retained, replica 0) | +0.0873 to 3.7e-15, with and without XX | 1e-9 |
| CZ conditional phase +-0.05 rad against out_extend | -0.8509 and -1.1014 to 0, with and without XX | 1e-9 |
| detuning on q1, q3, q4 at 20 kHz against out_wires | -0.217, -0.191, -0.004 to 0, with and without XX | 1e-9 |
| bound corner: synthetic M1 data with wire 2 at +140 kHz and the (1, 5) edge at -130 kHz (both beyond the 100 kHz bound), fitted from the production starts | every fit feasible and ended on a tolerance (status 2); 3 to 5 of 11 coordinates on a bound; fit rss 0.375 to 0.954 against 2.77 to 5.97 for the truth moved onto the bound | pass rule below |
| retained parity of the committed records, and four mutants (a wire-table G16 +2e-6, an extend root -2e-6, an M1 fit rss +2e-6, an M1 nfev +1) | 4118 values within tolerance; each mutant raises | all four raise |

The bound-corner pass rule as first fixed, before the first corner run: every fitted parameter is feasible;
the fit ended on a tolerance; each coordinate of the truth beyond the bound rests on that bound with the truth's sign; the selected
residual does not exceed that of the truth moved onto the bound; the truth is out of reach (residual above 1e-6). The production starts
failed the third clause in all 8 regions: 6 regions put no beyond-bound coordinate on its own bound and 2 put one there, because the
fits reach other corners at a residual 5 to 11 times lower than the truth on the bound (hypothesis: the surface aliases, since
100 kHz over a 10 us idle window is a full turn; falsifier: a start list that recovers the signs). The enforced rule drops that clause and requires at least one coordinate on a bound instead; the start list is
unchanged. The finding bears on the real fits: M1 sits on the 100 kHz bound in 7 of 8 regions as a corner of a multimodal surface, which
the control shows to be the outcome of these starts on data beyond the bound, not a recovery of a larger true value.

The known-bad control passes 1 of 32 held-out pairs under M2 (region 0, ckmap_e1pe3), so a single M2 win over M0 on one region is
inside the false-positive rate of this test.

## Reproduction of the retained records

`--out` and `--check` compare every mapped table value of the three fresh records with the retained `out_wires`, `out_extend` and
`out_oos` of the noise-sweep directory (the scratch values are floats, the new ones fixed-decimal strings) and raise on any miss: 4118
values (wires 1895, extend 1770, oos 453) on the committed records. The tolerance is 5.0e-7, half a unit of the sixth decimal; a
field printed to fewer decimals (the idle times, V, V0, chi2 and the kHz parameters at 4, the readout flips at 5, T1 at 3) takes half a
unit of its own last decimal. The records reproduce these mapped fields, not the whole retained `result.json` records:

- wires: all 152 table rows (label, dd, lambda_0, lambda_16, G16), the idle times, the three hardware arms (replica lambda vectors,
  means, standard errors, G16 per replica), the ideal-against-baseline distance, the 40 ranked fits and the 35 best-per-family fits
  (label, G16, rms, chi2, v and the eight lambda); the top fit is zze 0-3 union at xi = -25 kHz (rms after one global scale 0.0374);
- extend: the calibration, all 178 table rows (the retained labels omit the strength suffix, so rows pair by retained label, dd and
  mechanism in table order), every scan point, the 18 roots at G16 = -0.126 and -0.165, and the extremes;
- oos: per region the physical qubits and edges, V0, V, the fit residual, the near-degenerate fit count, the evaluation count of the
  selected M1 fit (exact), the 11 parameters, the M1 and M0 residual and R2 of the five units, the G16 of hardware and M1, the
  near-spread bounds, and the M1-beats-M0 win lists (twins 8 of 8, e1pe3 7 of 8, e1pie3 6 of 8).

The fields of the new records without a retained counterpart stay out by name (`PARITY_EXCLUDED` in the producer): the M2 and M3 models,
the tight-bound records, the convergence fields other than that evaluation count, and the summary other than the win lists.
`--self-test` calibrates the comparison on both sides: the committed records pass, and four records with one value moved are rejected.

Not reproduced: the first sweep's A, B and C grid on the bit-4 wire alone (out_retained; only its +0.0873 value serves as a control),
its fresh-compile path (transpiler seed 64202, which no retained record pins), the Gauss-Hermite convergence table, the per-fit lambda
vectors beyond the 40 ranked rows, the wall times, the termination states of the unselected starts (`all_start_rss`), the uncentered R2,
and the per-region recovery and null records of out_oos (they run in `--self-test` instead of the records, because their 1e-30
residuals depend on the machine).

## Mode 1: per-wire detuning and per-edge ZZ (region 0)

Region 0 sits on physical qubits 107, 104, 125, 106, 117, 105 (local q0 to q5) with edges (0,3), (1,5), (2,4), (3,5), (4,5). Idle time
of the undecoupled schedule: q0 13.27 us, q1 12.16 us, q2 10.90 us, q3 10.22 us, q4 6.13 us, q5 2.06 us; the run lasts 16.35 us.

| Mechanism | G16, no DD | G16, XX on all qubits |
|---|---|---|
| detuning on q1, sigma 20 kHz | -0.2171 | -0.0000 |
| detuning on q3, sigma 20 kHz | -0.1909 | -0.0001 |
| detuning on q4, sigma 20 kHz | -0.0037 | 0.0000 |
| detuning on all six wires, 20 kHz | -0.2302 | -0.0006 |
| static ZZ on edge (0,3), 20 kHz, both idle | -0.1449 | -0.0000 |
| static ZZ on edge (0,3), 50 kHz, either idle | -0.8384 | -0.0174 |

Walsh fingerprint (8 supported characters 0, 4, 10, 14, 16, 20, 26, 30): the baseline hardware lambda are 0.385, 0.250, 0.327, 0.332,
0.221, 0.356, 0.050, 0.286. After one global scale (v = 0.276), the ideal circuit sits at rms 0.099 and chi2 12.6 on 8 characters.
The best single mechanisms reach rms 0.037 to 0.041 and chi2 2.6 to 2.9: ZZ on edge (0,3) at -25 kHz (union), detuning on q3 at 25
kHz, detuning on q1 at 25 kHz. They do not separate. `wires.json` lists the best fit per family and the top 40.

Hardware G16 of the three arms (mean of 8 replicas): baseline -0.1648, XX +0.0038, XX with twirling -0.0119.

## Mode 2: families D to G (region 0)

| Mechanism | G16, no DD | G16, XX on all qubits |
|---|---|---|
| D: static ZZ on every edge, +100 kHz | +0.3105 | -0.0959 |
| E: readout from the run's calibration | +0.0114 | +0.0114 |
| E: bit-4 asymmetry P(0|1) - P(1|0) = +0.03 | -0.1165 | -0.1165 |
| F: T1 of the run's calibration | +0.0081 | -0.0033 |
| F: T1 halved | +0.0084 | -0.0059 |
| G: sx over-rotation +2 percent, all wires | +0.0560 | +0.0560 |
| G: CZ conditional phase -0.05 rad, +0.05 rad | -0.8509, -1.1014 | unchanged |

Roots of G16 = -0.165 (no DD value, then XX value): static ZZ on every edge at 47.8, 78.6 and 159.9 kHz (-0.021, -0.060, -0.122
under XX); readout asymmetry 0.0430 (smaller error 0) or 0.0416 (smaller error at calibration), unchanged by XX; sx over-rotation
-7.7 percent, unchanged by XX; sx and x over-rotation -7.4 percent (-0.113 under XX); CZ conditional phase -0.0176 and +0.0166 rad,
unchanged by XX. Recorded calibration of the six qubits: readout flips 0 to 0.031 and T1 153 to 272 us. The recorded asymmetry |P(0|1) - P(1|0)|
is at most 0.014, short of the 0.042 the readout root needs; the calibration holds no CZ conditional-phase value to set against the
phase roots. `extend.json` holds the scans.

## Mode 3 and 4: held-out fits

### Fit unit ckmap_e1pe26

| Region | R2 M0 | R2 M1 | R2 M2 | R2 M3 | M2 within 0.05 of M1 |
|---|---|---|---|---|---|
| 0 | 0.272 | 0.970 | 0.709 | 0.980 | no |
| 1 | -0.033 | 0.703 | 0.473 | 0.806 | no |
| 2 | 0.265 | 0.988 | 0.792 | 0.991 | no |
| 3 | 0.992 | 0.997 | 0.994 | 0.998 | yes |
| 4 | 0.917 | 0.989 | 0.965 | 0.990 | yes |
| 5 | 0.315 | 0.826 | 0.529 | 0.917 | no |
| 6 | 0.960 | 0.980 | 0.973 | 0.989 | yes |
| 7 | 0.941 | 0.991 | 0.983 | 0.993 | yes |

### Complex twins (summed squared residual of ckmap_e1pie26 and ckmap_e1mie26)

| Region | M0 | M1 | M2 | M3 | M2 worse than M1 |
|---|---|---|---|---|---|
| 0 | 5.541 | 0.274 | 2.300 | 0.273 | yes |
| 1 | 4.935 | 1.403 | 5.718 | 2.895 | yes |
| 2 | 5.543 | 0.199 | 1.455 | 0.172 | yes |
| 3 | 0.137 | 0.084 | 0.111 | 0.120 | yes |
| 4 | 0.520 | 0.153 | 0.226 | 0.175 | yes |
| 5 | 2.501 | 0.675 | 1.715 | 0.654 | yes |
| 6 | 0.264 | 0.202 | 0.222 | 0.222 | yes |
| 7 | 0.281 | 0.226 | 0.168 | 0.184 | no |

### ckmap_e1pe3 (squared residual)

| Region | M0 | M1 | M2 | M3 | best model |
|---|---|---|---|---|---|
| 0 | 4.126 | 0.767 | 1.029 | 1.371 | M1 |
| 1 | 2.626 | 5.580 | 3.279 | 8.189 | M0 |
| 2 | 2.823 | 1.167 | 0.706 | 0.467 | M3 |
| 3 | 0.721 | 0.615 | 0.547 | 0.879 | M2 |
| 4 | 1.027 | 0.910 | 0.436 | 1.852 | M2 |
| 5 | 2.143 | 0.737 | 0.985 | 1.382 | M1 |
| 6 | 1.498 | 1.040 | 1.138 | 2.422 | M1 |
| 7 | 1.712 | 1.021 | 1.049 | 0.188 | M3 |

### ckmap_e1pie3 (squared residual)

| Region | M0 | M1 | M2 | M3 | best model |
|---|---|---|---|---|---|
| 0 | 3.833 | 0.436 | 1.142 | 1.616 | M1 |
| 1 | 2.085 | 0.969 | 3.109 | 4.610 | M1 |
| 2 | 5.850 | 0.997 | 1.639 | 1.049 | M1 |
| 3 | 1.235 | 1.401 | 0.956 | 1.019 | M2 |
| 4 | 2.019 | 1.057 | 1.027 | 0.726 | M3 |
| 5 | 1.179 | 0.901 | 0.852 | 2.294 | M2 |
| 6 | 2.286 | 2.539 | 2.009 | 3.286 | M2 |
| 7 | 1.616 | 1.519 | 0.819 | 0.226 | M3 |

### G16 of ckmap_e1pe26 against hardware, per region

| Region | hardware | M1 | M2 | M3 |
|---|---|---|---|---|
| 0 | -0.309 | -0.343 | -0.390 | -0.333 |
| 1 | -0.286 | -0.133 | 0.001 | -0.108 |
| 2 | -0.369 | -0.367 | -0.468 | -0.366 |
| 3 | 0.010 | 0.001 | -0.035 | 0.007 |
| 4 | -0.146 | -0.164 | -0.104 | -0.151 |
| 5 | -0.031 | 0.040 | -0.064 | -0.010 |
| 6 | -0.028 | -0.049 | -0.019 | -0.015 |
| 7 | -0.159 | -0.129 | -0.152 | -0.154 |

### G16 under XX on every qubit (fit unit, fitted parameters frozen)

| Region | M1 | M2 | M3 |
|---|---|---|---|
| 0 | 0.000 | -0.390 | -0.205 |
| 1 | -0.003 | 0.001 | -0.012 |
| 2 | -0.012 | -0.468 | 0.003 |
| 3 | -0.002 | -0.035 | -0.414 |
| 4 | -0.008 | -0.104 | -0.026 |
| 5 | 0.003 | -0.064 | -0.023 |
| 6 | -0.000 | -0.019 | -0.262 |
| 7 | 0.001 | -0.152 | 0.013 |
| mean | -0.0026 | -0.1539 | -0.1159 |
| hardware, XX arm (8 replicas of its own compile) | 0.0038 | | |

### Wins by held-out unit (regions, of 0 to 7)

| Unit | M1 beats M0 | M2 beats M0 | M3 beats M0 | M1 beats M2 | M2 beats M1 |
|---|---|---|---|---|---|
| ckmap_e1pie26 | 8 of 8 (0,1,2,3,4,5,6,7) | 6 of 8 (0,2,3,4,5,7) | 8 of 8 (0,1,2,3,4,5,6,7) | 7 of 8 (0,1,2,3,4,5,6) | 1 of 8 (7) |
| ckmap_e1mie26 | 8 of 8 (0,1,2,3,4,5,6,7) | 7 of 8 (0,2,3,4,5,6,7) | 8 of 8 (0,1,2,3,4,5,6,7) | 6 of 8 (0,1,2,3,4,5) | 2 of 8 (6,7) |
| ckmap_e1pe3 | 7 of 8 (0,2,3,4,5,6,7) | 7 of 8 (0,2,3,4,5,6,7) | 4 of 8 (0,2,5,7) | 4 of 8 (0,5,6,7) | 4 of 8 (1,2,3,4) |
| ckmap_e1pie3 | 6 of 8 (0,1,2,4,5,7) | 7 of 8 (0,2,3,4,5,6,7) | 5 of 8 (0,2,3,4,7) | 3 of 8 (0,1,2) | 5 of 8 (3,4,5,6,7) |

### G16 against hardware, sign agreement and mean absolute error (8 regions)

| Unit | M0 | M1 | M2 | M3 |
|---|---|---|---|---|
| ckmap_e1pe26 | 0 of 8, 0.167 | 7 of 8, 0.042 | 6 of 8, 0.075 | 8 of 8, 0.031 |
| ckmap_e1pie26 | 0 of 8, 0.159 | 6 of 8, 0.057 | 8 of 8, 0.080 | 7 of 8, 0.050 |
| ckmap_e1mie26 | 0 of 8, 0.146 | 7 of 8, 0.039 | 7 of 8, 0.064 | 7 of 8, 0.024 |

M0 predicts a G16 of exactly zero, so it agrees in sign nowhere. A G16 below 1e-9 counts as no predicted sign
(`SIGN_ZERO`); before that rule, Walsh roundoff of about 1e-16 gave M0 two or three chance agreements per unit.

Convergence of the selected fits (the best start of each region and model; `convergence` of each model in `oos.json`, counts in
`summary.convergence`): all 32 ended on a tolerance (least_squares status 2, success) after at most 36 evaluations (M1), 47 (M2), 33 (M2 at
0.25 rad) and 63 (M3); none ended on the 200-evaluation limit, so the limit stayed at 200 and the producer raises when a selected fit does not
succeed. Among the unselected starts, 1 of 88 (M1), 31 of 528 (M2), 4 of 304 (M2 at 0.25 rad) and 20 of 104 (M3) ended on the limit.

Parameter bounds: M1 and M3 detunings and ZZ reach the 100 kHz bound in 7 of 8 regions; M2 and M3 phases stay inside +-pi in every
region (0 of 8 at the bound). With M2 bounded at +-0.25 rad, the bound binds in 2 regions and the clauses read the same (twin loss on
7 of 8 regions, fit parity on 4 of 8).

## Verdict on the prediction

- Fit parity does not hold: M2 reaches R2 within 0.05 of M1 on 4 of 8 regions (3, 4, 6, 7), fewer than the 5 required. These are the
  regions where the ideal contrast already fits (M0 R2 of 0.92 to 0.99). On the four regions that carry the gap (0, 1, 2, 5; M0 R2 of
  -0.03 to 0.31) M2 reaches R2 0.47 to 0.79 against 0.70 to 0.99 for M1.
- Twin loss holds: M2 leaves a larger residual than M1 on the complex twins on 7 of 8 regions (all but region 7), at the pi bound and at
  the 0.25 rad bound.
- The fit-parity count does not hinge on the margin: M2 stays within the margin of M1 on 4 regions for every margin from 0.03 to
  0.19 (the R2 gaps of the four regions that fail are 0.196, 0.230, 0.261 and 0.297) and reaches 5 only at 0.20.
- The denser deterministic M2 start grid leaves both counts unchanged. With 66 starts (10 before: the per-edge starts at +-0.1, 0.3, 0.6
  and 1.0 rad, both alternations and +-s on every edge were added), M2 ends on the same minimum in 7 of 8 regions at the pi bound and in
  7 of 8 at the 0.25 rad bound. Region 1 is the exception: R2 0.424 became 0.473 (0.195 became 0.287 at 0.25 rad), which is still 0.230
  below M1. Fit parity stays 4 of 8 (regions 3, 4, 6, 7) and twin loss stays 7 of 8, so the verdict is the same. The M3 fits, which
  start from the best M2 fit, move on region 1 and shift the M3 columns of the tables.
- The prediction as stated therefore does not hold; its twin-loss half does. The refuted half is the premise that a CZ phase fits
  the fitted unit as well as the idle-phase model.

What else the competitor shows:

- M2 is not a null model. It beats M0 on ckmap_e1pie26 on 6 of 8 regions and on ckmap_e1mie26 on 7 of 8 (and on their sum on 7 of 8), and its G16 agrees in sign with hardware on the twin
  ckmap_e1pie26 on 8 of 8 regions (M1 6 of 8) with a larger mean absolute error (0.080 against 0.057).
- On the e3 units M1 does not dominate: M2 has the smaller residual on ckmap_e1pe3 on 4 of 8 regions and on ckmap_e1pie3 on 5 of 8.
- The XX arm separates them, as a post hoc cross-compile hypothesis: it entered the producer after the first M2 fits were visible, and the
  separation is structural, since a CZ phase is a gate and M2's XX values equal its no-DD values region for region. With the parameters
  frozen and XX on every qubit, the model mean over the 8 regions is -0.0026 +- 0.0017 (standard error over regions) for M1, -0.1539
  +- 0.0629 for M2 and -0.1159 +- 0.0561 for M3, against +0.0038 +- 0.0214 (standard error over replicas) for the hardware XX arm (unit
  visibility: M1 -0.0050, M2 -0.3131). With the earlier 10-start M2 list the M2 mean read -0.1674. A CZ phase survives decoupling, so
  the arm favors the idle-phase model as its reading (M2 lies 2.4 combined standard errors from the hardware mean, M1 0.3). The XX arm
  compiled separately (seeds 266, 268, 270 give different regions), so the comparison crosses compiles and a compile difference stays a
  confounder; a paired same-ISA hardware acquisition would settle it, and it needs a separate provider approval (not run).
- M3 fits e1pe26 best (R2 0.81 to 0.998) and predicts worse than M1 on the twins on 4 of 8 regions, the signature of 17 fitted
  parameters (16 mechanism parameters and V) against 32 bins.


The XX arm's comparison in this section crosses compiles. Its successor, scored on the XX arm's own compile, is
"Frozen fits on the XX arm's own compile" below: with visibility matched, M1 equals visibility alone and M2's shape
fails in every region.

## Frozen fits on the XX arm's own compile (`bit4_xx_isa.py`, `xx_isa.json`)

The prediction and decision rule were committed before the run ([xx_isa_prediction.md](xx_isa_prediction.md)).
`bit4_xx_isa.py` takes each region's retained parameters and visibility from `oos.json` without refitting, and scores
every unit against the XX arm's counts on two compiles:
- **cross:** the baseline compile, padded with XX (the comparison above);
- **own:** the XX arm's compile (`results/live/2026-11-30T014017.250890Z/isa.qpy`), padded with XX.

The own-compile padding equals the circuit the service received, `submitted-isa.qpy`. In every region, the start,
end, qubits and angles of every pulse match the submitted circuit in all 10 unit and arm pairs, aligned at the circuit
end. `isa.qpy` holds the circuits' own gates and no decoupling pulse or delay.

Both compiles use the same six qubits and coupled edges per region, and both arms of a unit route to one CZ count. Per
arm, the own compile routes 157 CZ against 149 on the fit unit, 125 against 117 on ckmap_e1pe3, and 136 against 136 on ckmap_e1pie3.

Controls, each raised on failure:
- The cross-compile G16 reproduces the retained `g16_under_xx` within 4.3e-5 (tolerance 1e-3), which measures the rounding of the retained parameters.
- Zero parameters on the own compile give the ideal contrast under both paddings, with 0 difference. The noiseless conditional contrasts are exact ±1 or 0, so this control reads 0 while the producer's law control reads 1e-16.
- The fused simulator equals the Aer builder on region 0, on the fit unit and on ckmap_e1pe3 (a unit whose wire order differs from the fit unit's), within 1e-10. The record states the tolerance, and `--self-test` prints the measured value (5.7e-16 on ALIENWARE), so last-bit values stay out of the replayed bytes.
- A wire-permuted M1 changes every region's own-compile RSS. This is a sensitivity check: it binds neither the sign of the change nor the wire mapping, which rests on the qubit and edge requirements.
- The producer's own inputs (baseline compile, its counts, the duration table) are pinned beside the XX inputs.

The record was written on ALIENWARE (WSL, 32 threads) under the pinned host environment `ci-py3.14.7`: qiskit 2.6.2,
qiskit-aer 0.18.2, numpy 2.5.4, scipy 1.18.1. The full record takes 6 s and the region-0 self-test 4 to 62 s, depending
on host load.

### Fit unit ckmap_e1pe26 against the XX arm, frozen visibility (RSS over 32 outputs)

| Region | CZ per arm (cross, own) | hardware G16 | M0 RSS | M1 RSS cross | M1 RSS own | M2 RSS cross | M2 RSS own | M1 G16 own | M2 G16 own |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 149, 157 | 0.038 | 1.941 | 0.621 | 0.621 | 3.592 | 6.645 | 0.001 | -0.486 |
| 1 | 149, 157 | -0.141 | 3.077 | 1.798 | 1.771 | 5.022 | 5.134 | -0.003 | 0.257 |
| 2 | 149, 157 | 0.010 | 1.275 | 0.802 | 0.800 | 3.034 | 5.202 | -0.010 | -0.562 |
| 3 | 149, 157 | 0.019 | 1.353 | 2.020 | 2.010 | 1.363 | 1.245 | 0.001 | -0.051 |
| 4 | 149, 157 | 0.055 | 0.294 | 0.608 | 0.599 | 0.510 | 0.609 | -0.007 | -0.126 |
| 5 | 149, 157 | 0.011 | 1.030 | 0.510 | 0.507 | 1.510 | 1.957 | 0.002 | 0.006 |
| 6 | 149, 157 | 0.031 | 0.349 | 0.513 | 0.508 | 0.410 | 0.722 | 0.001 | -0.085 |
| 7 | 149, 157 | 0.007 | 0.277 | 0.604 | 0.594 | 0.319 | 0.658 | 0.001 | -0.233 |

Hardware XX G16 over the 8 regions: mean 0.0038, SD 0.0606, SE 0.0214.

Mean model G16:

| Model | Cross | Own |
|---|---|---|
| M1 | -0.0026 | -0.0018 |
| M2 | -0.1539 | -0.1600 |
| M3 | -0.1159 | -0.1746 |

Regions (of 8) where M1's RSS is below M2's and below M0's, by unit:

| Unit | M1 < M2, cross | M1 < M2, own | M1 < M0, cross | M1 < M0, own |
|---|---|---|---|---|
| ckmap_e1pe26 | 4 | 7 | 4 | 4 |
| ckmap_e1mie26 | 4 | 6 | 4 | 4 |
| ckmap_e1pe3 | 7 | 7 | 7 | 7 |
| ckmap_e1pie26 | 4 | 7 | 4 | 4 |
| ckmap_e1pie3 | 8 | 8 | 8 | 8 |

### Visibility matched on the XX counts (post hoc, added after review)

The frozen visibilities come from the baseline arm. Here each model's frozen prediction (its shape at unit visibility)
is rescaled by the one visibility that fits it best on the XX counts of its region and unit. This is a one-parameter
refit per model, region and unit, so it is a secondary reading. It separates the shape of a prediction from the
baseline visibility it carried. The scale is the unconstrained least-squares one: M2's reaches -0.03 in region 1 on the
fit unit and its twins, where its shape anticorrelates with the counts.

| Region | v M0 | v M1 own | v M2 own | M0 RSS | M1 RSS cross | M1 RSS own | M2 RSS cross | M2 RSS own |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.4352 | 0.4367 | 0.2359 | 0.318 | 0.317 | 0.318 | 3.586 | 5.788 |
| 1 | 0.2713 | 0.2744 | -0.0328 | 0.722 | 0.721 | 0.721 | 2.956 | 3.069 |
| 2 | 0.4044 | 0.4079 | 0.2901 | 0.202 | 0.201 | 0.202 | 2.934 | 4.495 |
| 3 | 0.2710 | 0.2723 | 0.2944 | 0.146 | 0.145 | 0.146 | 0.148 | 0.155 |
| 4 | 0.3481 | 0.3519 | 0.4340 | 0.294 | 0.298 | 0.295 | 0.502 | 0.607 |
| 5 | 0.2885 | 0.2923 | 0.3326 | 0.403 | 0.397 | 0.397 | 1.475 | 1.954 |
| 6 | 0.3106 | 0.3125 | 0.3548 | 0.345 | 0.345 | 0.345 | 0.408 | 0.718 |
| 7 | 0.3499 | 0.3520 | 0.4606 | 0.274 | 0.274 | 0.275 | 0.310 | 0.647 |

On the fit unit, with visibility matched:
- M1's RSS is below M2's in 8 of 8 regions own and 8 of 8 cross.
- M1 is within 10 percent of M0 in 8 of 8 own and 8 of 8 cross.
- M1's RSS is below M0's in 2 of 8 own and 6 of 8 cross.

### Reading

- **P1 holds.** M1's mean G16 moves from -0.0026 to -0.0018.
- **P2 holds.** M2's mean G16 moves from -0.1539 to -0.1600.
- **P3 holds.** At frozen visibility, M1's RSS is below M2's on the fit unit in 7 of 8 regions own, against 4 of 8 cross.
- **P4 fails.** At frozen visibility, M1 differs from M0 by more than 10 percent in every region: it is lower in 0, 1, 2 and 5 and higher in 3, 4, 6 and 7, identically on both compiles.
- **Decision rule, as written.** M1's advantage over M2 survives on the circuit that ran.
- **Visibility drives both frozen-visibility splits.** With visibility matched, M1 sits within 10 percent of M0 in every region on both compiles, and below M2 in every region on both compiles.
  - So under XX, the frozen M1 predicts the ideal shape, as visibility alone does: its phases are refocused.
  - The frozen M2 predicts a shape the counts contradict on the fit unit and both twins in every region, on either compile. On the held-out e3 units it does so in 7 of 8 regions (ckmap_e1pe3) and 4 of 8 (ckmap_e1pie3).
  - Each model keeps one frozen visibility on both compiles, so the cross-to-own growth (4 to 7 against M2) comes from M2's shape changing with the compile. The 4-against-4 split against M0 is a scale effect: it disappears when visibility is matched.
  - The comparison against M2 holds in 8 of 8 regions on both compiles at matched visibility.
  - M2's own-compile RSS exceeds its cross-compile RSS in 7 of 8 frozen-visibility regions and rises in region 3 only at matched visibility. The routing change (more CZ, redistributed over the edges) and the added CZ count are not separated.
- **What the XX arm supports.** On the e1 + e26 units it contradicts a static CZ conditional phase of the size M2 fitted on the baseline arm, and it agrees with the ideal shape. That fits a refocusable error, an idle phase among them, but it does not single one out: M1 is no better than visibility alone.
- **G16 cannot decide between M1 and M0.** The ideal G16 is 0 and the hardware reads +0.004 (SE 0.021).
- The reading is post hoc, since both models were built knowing the +0.004. It favors a predictor only, and it isolates no idle phase and no causal effect of the decoupling (owner, 2026-12-01).
- The RSS is unweighted. The agy neon review reported that weighting each bin by its shot-noise variance changes no count on the fit unit (reviewer-computed, not retained).

## Coherent idle phase on the ibm_fez compile (`fez_forward_scan.py`, `fez_scan.json`)

The prediction was committed before the scan ([fez_scan_prediction.md](fez_scan_prediction.md)). The A5-242 parent case
tested only incoherent models (depolarizing, T1 and T2, readout) against the positive nullity-12 gap on ibm_fez. `fez_forward_scan.py`:
- builds each replica region of the retained 2026-11-06 compile (`results/live/2026-11-06T183538.809814Z/isa.qpy`) with `Region` and `Prog` of `gororoba_quantum/idle_phase_schedule.py`, under the ibm_fez durations passed explicitly;
- evaluates G16 at unit visibility, with no decoupling, on a fixed grid of 156 static M1 parameter points (each wire and edge alone at ±10 to ±100 kHz, wire pairs at the ±100 kHz corners, all wires together). It does not fit.

Deviation from the prediction file: G16 is undefined on e1 + e17 (support {16}) and e1 + e10 (support {0, 4, 8, 12}), so
the scan covers e1 + e26 and e2 + e27 (nullity 4) and e1 + e18 and e1 + e24 (nullity 12). This was found when the first
run raised.

Controls: zero parameters give the ideal contrast in every region. Every region of a unit has the identical local
schedule (ibm_fez durations are uniform: sx 24 ns, cz 68 ns on 344 of 352 couplers), so each region gives the same model
extremes.

| Unit | Nullity | Hardware G16 (mean of 5) | Model G16 range over the grid | Grid points above +0.02 |
|---|---|---|---|---|
| e1pe26 | 4 | -0.1555 | -1.414642 to 1.266766 | 40 of 156 |
| e2pe27 | 4 | -0.1179 | -1.585371 to 1.713428 | 21 of 156 |
| e1pe18 | 12 | 0.1035 | -1.340235 to 1.344977 | 45 of 156 |
| e1pe24 | 12 | 0.0810 | -1.767334 to 1.906095 | 63 of 156 |

Joint test (prediction P3, added before it ran): the four units share one set of six physical qubits per region, so one
parameter point, set per physical wire and coupler and mapped into each unit's wire order, drives all four. On a joint
grid of 372 points per region (each parameter alone at ±5 to ±100 kHz, wire pairs at ±20, ±50 and ±100 kHz corners,
all wires together), 76 points give G16 below -0.02 on both nullity-4 units and above +0.02 on both nullity-12 units,
in every region. The smallest needs one parameter at 5 kHz, where G16 reads -0.110 (e1 + e26), -0.077 (e2 + e27), +0.088
(e1 + e18) and +0.039 (e1 + e24), against the hardware means -0.156, -0.118, +0.104 and +0.081.

Reading:
- **P1, P2 and P3 hold.** Conjecture C1 survives jointly: one static idle phase of a few kHz reproduces the whole A5-242 sign pattern, negative at nullity 4 and positive at nullity 12, with magnitudes of the observed size.
- **The parent case's "no noise model predicts the positive nullity-12 gap" holds for incoherent models only.**
- **The nullity-dependent sign of G16 does not discriminate the algebra from a coherent idle error** on this compile: a single few-kHz detuning or ZZ phase produces it.
- **The scan is a forward grid at unit visibility, not a fit.** It identifies no mechanism, and A5-242 stays unresolved.

## Scheduling code (`gororoba_quantum/idle_phase_schedule.py`)

The producer `bit4_idle_phase.py` keeps its pinned bytes. Its region scheduling and fused phase programs also live in
`gororoba_quantum/idle_phase_schedule.py`, where `Region` takes the duration table of the backend that ran. An AST
comparison finds every copied definition identical except that one parameter. `fez_forward_scan.py` builds every
region there. `bit4_xx_isa.py` builds its own-compile regions and programs there and reads its baseline regions
through the producer's `region_data`.

The two copies are independent, and a change to one does not reach the other. Both scans pin the producer's sha256, so
only the successor can drift. Their replay gates (`core-bit4-xx-isa-replay`, `core-bit4-fez-scan-replay`) byte-compare
the records and cover it in place of a source pin.

## Briefs

The five worker briefs, with the predictions each recorded before its run, are in [briefs/](briefs/): the first sweep, the
extended sweep, the out-of-sample fit, this producer with the competitor, and the review fixes.

## Limits

- The 100 kHz bound binds in 7 of 8 regions for M1 and M3, so the fitted values are effective parameters, not physical rates. The
  repository holds no Heron ZZ or detuning value to check them against.
- The two twin columns are close to one prediction: M1's model contrasts for e1 + i e26 and e1 - i e26 are equal (its G16 is
  identical on the two twins in every region), and only the hardware contrasts differ.
- M1 keeps the retained 100 kHz bound, and M2 takes one full period. M2 has 6 fitted parameters and M1 12, so parity is a harder
  test for M2; the twin and XX results do not depend on that count. The 66-start M2 list found a lower minimum on one region of 8; a
  denser list or a non-local method is untested (hypothesis: parity stays at 4 of 8; falsifier: an M2 fit within 0.05 R2 of M1 on region
  0, 1, 2 or 5). Near-degenerate fits (within 5 percent of the best residual) exist in most regions and are listed as `near_spread_rss`; for
  M2 they count starts among 66, so many repeat one minimum.
- The bound-corner control shows that the production starts do not recover a truth beyond the 100 kHz bound (Controls), so the at-bound
  M1 parameters are corners of the fit and not rate estimates.
- Region 1 fits poorly under every model, and region 5 gets the sign of the fitted unit wrong under M1.
- Fits use 32 bins of one unit per region. Held-out wins of one region are single comparisons; the known-bad control shows one
  chance M2 win in 32.
- The XX-arm comparison above crosses compiles. The frozen fits scored on the XX arm's own compile are in "Frozen fits on the XX
  arm's own compile": the frozen M2's shape fails on the XX arm in every region, and M1 matches visibility alone.
- The verdicts rest on held-out prediction only. Fitted parameter values are not interpreted, since the bound-corner control shows the
  fit surface is multimodal at the bound.
- RSS and R2 are unweighted over the 32 bins, so the win counts are descriptive. A shot-noise-weighted score from the retained counts
  is untested and could move a close region.
- The records fix the arithmetic of one machine class. The byte replay held on ALIENWARE at the default worker count (32 threads, 467 s) and at
  GOROROBA_WORKERS=6 (745 s), and `--self-test` passed in 416 s. Another session's jobs held the host during these runs (load average 36 to
  57 on 32 threads), so each wall time exceeds an idle host's: the first `--out` of the restructured producer, started at load 4, took 337 s.
  Another CPU or library build can move the last printed digit of a fit.
- Every number is simulation. The mechanisms are hypotheses that reproduce a measured gap; none identifies the cause.
