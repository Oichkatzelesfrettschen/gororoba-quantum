# Coherent idle phase on the 2026-11-06 ibm_fez kernel-map compile: prediction before the forward scan

Written 2026-12-02, before the scan ran (pool row QPU-80 close-out; agy Neon red team of the QPU-80 options, option
O4a and conjecture C1). The A5-242 parent case found that no tested noise model predicts the positive G16 of the
nullity-12 units on ibm_fez (+0.103 on e1 + e18, results/live/2026-11-06T183538.809814Z). The models tested there were
incoherent (depolarizing, T1 and T2, readout). A coherent idle phase (the producer's M1 family: a static detuning per wire
and a static ZZ per coupled edge, accrued over the idle windows of the compiled schedule) was never run on that compile.

## Method, fixed before the run

`fez_forward_scan.py` builds each replica region of the six primary units (e1 + e17, e1 + e26, e2 + e27 at nullity 4;
e1 + e10, e1 + e18, e1 + e24 at nullity 12) from the retained `isa.qpy` with the producer's `Region` and `Prog`,
under the ibm_fez durations of `docs/evidence/heron_platform/targets.json`. It does not fit. It evaluates G16 at unit
visibility on a fixed grid of M1 parameters: each wire detuning and each edge ZZ alone at +-10, +-30, +-60 and +-100 kHz;
every pair of wire detunings at the four +-100 kHz corners; and all six wires together at +-10 to +-100 kHz. The grid holds
no random draw. Hardware G16 per replica comes from the run's `collect.json`.

## Prediction

- P1. On e1 + e18, the largest model G16 over the grid exceeds +0.02 in at least 3 of 5 regions, so a coherent idle
  phase can produce the sign the incoherent models could not (conjecture C1 holds).
- P2. On the nullity-4 units, the same grid reaches negative G16 below -0.02 in at least 3 of 5 regions.

Addendum written 2026-12-02 after the per-unit scan and before the joint scan (Advisor review of PR 1139): the A5-242
observation is joint, negative G16 at nullity 4 while positive at nullity 12 on the same qubits. The four scanned
units share one set of six physical qubits per region, so one parameter point, set per physical qubit and coupler, drives
all four.

- P3. At least one point of a fixed joint grid gives G16 below -0.02 on e1 + e26 and e2 + e27 and above +0.02 on
  e1 + e18 and e1 + e24 together, in at least 3 of 5 regions.

Falsifier of P3: no joint grid point gives that pattern in any region; then the sign pattern is not reachable by one
static idle phase on this grid, and the incoherent-only scope of the parent statement stays the whole correction.

Falsifier of C1: the largest model G16 on e1 + e18 never exceeds +0.02 in any region. Either outcome leaves A5-242
unresolved. A coherent idle phase that can produce the sign removes only the statement that no noise model does; it
identifies no mechanism, since the scan is not a fit.
