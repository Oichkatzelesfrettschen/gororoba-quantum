# QPU-80 noise sweep on the retained 149-CZ compile (zero QPU)

The owner chose this sweep first on 2026-11-30. It asks which noise mechanism, if any, reproduces the bit-4 gap
G16 = lambda_16 - lambda_0 of `ckmap_e1pe26`, and which one XX decoupling removes. One Sonnet worker ran it on
ALIENWARE (qiskit 2.6.2, qiskit-aer 0.18.2) from the brief retained as [1-first-sweep.md](../../../../evidence/pathion-kernel-map/bit4-idle-phase/briefs/1-first-sweep.md). The parent sent
it two corrections from the Advisor's review: use the retained ISA, and pad XX as `live_run.py --dd XX` does.

Method:

- Replica 0 is cut from `results/live/2026-11-30T013833.990255Z/isa.qpy` (PUBs 10 and 11). It has 149 CZ, and its bit-4 wire
  sits on physical qubit 117.
- The circuit is scheduled ALAP with the ibm_kingston durations of the 2026-10-14 `targets.json` read (sx = x = 32 ns, cz
  68 ns, measure 2180 ns). The bit-4 wire then idles for 6.13 us in 24 windows.
- Three mechanisms act on that wire over its idle windows:
  - A: static ZZ with each neighbor;
  - B: quasi-static detuning, averaged by Gauss-Hermite quadrature at 121 nodes (no random draw);
  - C: Markovian dephasing.
- XX decoupling uses qiskit `PadDynamicalDecoupling`, on all qubits and on bit 4 alone.
- Exact density-matrix probabilities give G16 through the Walsh estimator of `g16_dd_reading.py`.

Control: noiseless G16 reads 0 within 2e-16 on all 8 replicas. The parent reran `--self-test`: padding leaves the noiseless
law unchanged (max dP 2.4e-16).

| Mechanism | Strength | No DD | XX on all qubits | XX on bit 4 only |
|---|---|---|---|---|
| A, static ZZ | 20 kHz | +0.002 | +0.002 | +0.002 |
| A | 50 kHz | +0.014 | +0.012 | +0.012 |
| A | 100 kHz | +0.087 | +0.045 | +0.049 |
| B, quasi-static detuning | 20 kHz | -0.004 | 0.000 | 0.000 |
| B | 50 kHz | -0.021 | 0.000 | 0.000 |
| B | 100 kHz | -0.047 | 0.000 | 0.000 |
| C, dephasing | T_phi 200 us | -0.004 | -0.004 | -0.004 |
| C | T_phi 100 us | -0.008 | -0.008 | -0.008 |
| C | T_phi 50 us | -0.015 | -0.015 | -0.015 |

## Superseded reading

The first conclusion of this record was "no single bit-4 mechanism reproduces the gap; static ZZ has the wrong sign". The agy
Neon high red team of 2026-11-30 refutes the reasoning behind it, and the extended sweep below confirms that.

- **Carrier:** logical bit 4 does not stay on the measured wire q4 (physical 117). In replica 0 it starts on local wire q2,
  takes the orientation phase on q5, and reaches q4 late in SELECT. The first sweep's noise sat on the wrong wire for most of
  the schedule.
- **Static ZZ arm:** it was gated on q4's idle windows only, and it applied twice the physical Hamiltonian. With
  physical scheduling the sign is negative.

The table above stays as the record of what that sweep computed. Its static-ZZ rows are not evidence about the device.

## Extended sweep (second Sonnet worker, ALIENWARE, exact density matrices)

It used the same retained ISA and estimator, and its controls hold:

- noiseless G16 is 0 to 1e-15;
- restricting the new code to wire 4 reproduces the first sweep's +0.0873 to 4e-15;
- the readout map matches an explicit 64 x 64 matrix to 1e-17.

[out_wires/result.json](out_wires/result.json) holds the per-wire and per-edge runs, and [out_extend/result.json](out_extend/result.json)
holds the four new families.

| Mechanism | G16, no DD | G16, XX on all qubits |
|---|---|---|
| quasi-static detuning on wire q1, sigma 20 kHz (12.16 us idle) | -0.217 | within 0.001 of 0 |
| detuning on q3, 20 kHz (10.22 us idle) | -0.191 | within 0.001 of 0 |
| detuning on q4, 20 kHz (6.13 us idle) | -0.004 | within 0.001 of 0 |
| static ZZ on edge (0, 3), +-20 kHz, both idle | -0.149, -0.145 | within 0.001 of 0 |
| static ZZ on every edge, +50 kHz | -0.196 | -0.024 |
| readout asymmetry on bit 4, P(0\|1) - P(1\|0) = 0.03 | -0.117 | -0.117 |
| T1 from the run's calibration, and halved | +0.008 | -0.003 to -0.006 |
| sx over-rotation, +-2 percent | positive, at most 0.056 | |
| CZ conditional phase, +-0.05 rad | -0.851, -1.101 | unchanged |

agy's independent code gives -0.217, -0.191 and -0.004 for the three detuning rows. Agreement of two implementations on one
schedule is computed evidence, not a device measurement. The parent's message to the worker named agy's values, so the
worker knew the targets.

What the calibration recorded with the run allows (`record.json` `placed_qubit_calibration`, calibration 2026-11-29T17:16 PST):

- Readout asymmetry on the bit-4 qubits reads 0 to 0.0146, short of the 0.031 to 0.043 the gap needs.
- T1 is too long to matter.
- sx error excludes the 7.4 percent over-rotation that sx would need.
- CZ error does not exclude a conditional phase of 0.015 rad, which would reach the gap but survives XX decoupling.
- The repository holds no Heron ZZ value.

A fit of the eight hardware Walsh characters, after one global scale, cannot separate q1 detuning, q3 detuning and edge
(0, 3) ZZ near 25 kHz (chi-square 2.6 to 2.8 on 8 characters, against 12.6 for the ideal).

## Out-of-sample test (owner's choice, 2026-11-30)

A third Sonnet worker ran on ALIENWARE (`qpu80_oos.py`, sha256 26a9b2668a676ffe...; result
[out_oos/result.json](out_oos/result.json), 84f44845dba93e24...). The prediction was written in its brief before the run.

Setup:

- On each of the 8 regions of the PR 1088 baseline, two models were fitted to the 32-bin contrast of e1 + e26 alone. M1
  has static detunings on the six wires plus static ZZ on the coupled edges, and a visibility. M0 is visibility only.
- Both then predict four held-out units on the same region.
- Controls: the zero-parameter simulation reproduces the ideal laws to 4e-16, a synthetic M1 is recovered to 6e-11, and a
  known-bad perturbation of M0 gives 0 of 8 wins.

Results:

| Held-out unit | Regions where M1 beats M0 |
|---|---|
| e1 + i e26 | 8 of 8 |
| e1 - i e26 | 8 of 8 |
| e1 + e3 | 7 of 8 |
| e1 + i e3 | 6 of 8 |

- The model reproduces the hardware's sign flip on the complex twins from the circuit structure alone. G16 of e1 + e26 reads
  -0.165 on hardware against -0.143 in the model (sign agreement 7 of 8). The twins read +0.159 and +0.145 against +0.142
  (6 and 7 of 8).
- The preregistered criterion (M1 beats M0 on both twins on at least 6 of 8 regions) is met.

Limits:

- The two twin columns are one prediction: M1's contrasts for e1 + i e26 and e1 - i e26 are equal bin for bin.
- The +-100 kHz parameter bound binds in 7 of 8 regions, and 3 still bind at +-200 kHz, so the fitted values are
  effective parameters, not physical rates. The repository holds no Heron ZZ or detuning value to check them against.
- Region 1 fits poorly, and region 5 gets the sign wrong on the fitted unit.
- No competing coherent-error model (CZ conditional phase, sx over-rotation) was fitted the same way.

The test therefore supports the idle-phase model as predictive. It does not identify the mechanism.

## Status

Hypothesis (agy's rank 1, unrefuted by both sweeps): the gap is coherent phase built up over several long idle windows on the
wires q1 and q3 and the edge (0, 3) of the 149-CZ compile. Those wires idle twice as long as bit 4's own wire, and XX
decoupling refocuses the phase.

Several mechanisms reach the measured size at some strength, so the model needs a test on data it was not fitted to. agy names
the test, at no QPU cost:

- fit one per-region set of wire detunings and edge ZZ on e1 + e26;
- predict the complex twins (which mirror the sign), e1 + e3 and the 155-CZ compiles;
- then rerun it on the merged A5-242 ISA.

[The bit-4 idle-phase producer](../../../../evidence/pathion-kernel-map/bit4-idle-phase/README.md) supersedes the scratch scripts below and adds the CZ conditional-phase competitor.

The producer scripts stay on ALIENWARE in `~/scratch/qpu80-sweep/` by sha256 until they are rewritten to the producer rules:

- `qpu80_retained.py` 878adad70731ba4c70f85da4e1a06c1d0d7754a5ce9ed41c53e66797ff50f496
- `qpu80_core.py` 93352742e80e53ce615b988de276e665ef11a217ab9a09a95d4b072ad1d875a4
- `qpu80_lib.py` 91cae867f8d05940c9671e4adcc3321365503717531ee1864830d17efca4c595
- `qpu80_extend.py` ca24d2bd4b32fc13f6beef3d467afd0fbf4dde9969f8def25598c42ebfcc1209
- `qpu80_wires.py` 9aea5afed89f3fcab91f8f69d06891b3116dfd9352092ee86e0d95c4cd6311d7
