# QPU-80 noise sweep on the retained 149-CZ compile (zero QPU)

The owner chose this sweep first on 2026-11-30. It asks which noise mechanism, if any, reproduces the bit-4 gap
G16 = lambda_16 - lambda_0 of `ckmap_e1pe26`, and which one XX decoupling removes. One Sonnet worker ran it on
ALIENWARE (qiskit 2.6.2, qiskit-aer 0.18.2) from the brief in `docs/local/briefs/qpu80-noise-sweep.md`. The parent sent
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

No single bit-4 mechanism reaches the measured -0.126 to -0.165 in the swept range. B tops out at -0.047, and XX removes it.
C reaches -0.064 only at T_phi 10 us, and XX leaves it in place. A has the wrong sign at every strength from 5 to 200 kHz,
and XX halves it. The marrakesh reading of -0.020 fits B at sigma 48 kHz or C at T_phi 37 us.

Within this model, the gap is not a property of the bit-4 wire's idle noise alone. It needs a mechanism on other wires or on
the readout. The parent's prediction held for B and failed for A. The fresh-compile context run (fragment [0, 1, 2, 3, 4, 16],
transpiler seed 64202) is confounded by qubit placement and is not retained.

[out_retained/result.json](out_retained/result.json) holds the sweep (sha256 `bc3b0e6df9ee4cfe150232bad1e1f55903350de2cca5cf3024de447a90e23ba6`). The producer scripts
stay on ALIENWARE in `~/scratch/qpu80-sweep/`:

- `qpu80_retained.py` 878adad70731ba4c70f85da4e1a06c1d0d7754a5ce9ed41c53e66797ff50f496
- `qpu80_core.py` 93352742e80e53ce615b988de276e665ef11a217ab9a09a95d4b072ad1d875a4
- `qpu80_lib.py` 91cae867f8d05940c9671e4adcc3321365503717531ee1864830d17efca4c595

They carry absolute paths, a transpiler seed outside the seed ledger, a `multiprocessing` pool in place of `parallel.py`, and
lint and type findings. They enter the repository only after a rewrite to its producer rules (`--out`, `--check`,
`parallel.py`, no seed for the retained-compile path), which is open under pool row QPU-138.
