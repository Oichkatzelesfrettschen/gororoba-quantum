# gororoba-quantum

Quantum circuits whose structure comes from the gororoba-open Cayley-Dickson
algebra kernel, targeting IBM Quantum Heron r2 backends. Left multiplication by a
basis unit is a signed permutation of the 2^k basis states, so it is unitary on
k qubits; two algebraic defects the kernel measures classically become hardware
observables. [docs/README.md](docs/README.md) maps every document by area and task.

## Start here

- Pick the interpreter for the task from [docs/PYTHON.md](docs/PYTHON.md#defaults); exploratory hypercomplex and quantum work starts on `gq-max`, and retained records stay on the pinned interpreters.
- Pick the algebra library for the dimension from [docs/notes/hypercomplex-libraries.md](docs/notes/hypercomplex-libraries.md); `cd_core` stays the specification.
- Machine skill, by name: `program-quantum-hardware`, with four procedures, one per provider: `ibm-heron` (its device reference covers ibm_fez, ibm_kingston and ibm_marrakesh), `iqm-garnet`, `quandela-belenos` and `quantum-inspire-tuna17`.
- Capability notes: [docs/notes/ibm_quantum/machine-capabilities.md](docs/notes/ibm_quantum/machine-capabilities.md) and [docs/notes/quandela/belenos-capabilities.md](docs/notes/quandela/belenos-capabilities.md); the routing table [docs/notes/machine-routing.md](docs/notes/machine-routing.md).

The [source index](docs/INDEX.md) separates hosted papers from ignored local copies.
The [source library](docs/sources/README.md) retains licensed primary PDFs, per-paper notes,
download identities, and the [Koebisu rank-stratum research plan](docs/notes/koebisu_rank_stratum_research.md). The
[coordinated research roadmap](docs/RESEARCH_ROADMAP.md) records the cumulative
objectives, evidence boundaries, ownership, and ordered delivery gates.

Earlier preparations keep their original text as history: the
[campaign preparation](results/ripple/CAMPAIGN_PREPARATION.md), the
[atlas preparations](results/ripple/PREPARATION.md), the
[correction preparation](results/ripple/CORRECTION_PREPARATION.md) and the
[integrated campaign directive](gororoba_quantum/RIPPLE_CAMPAIGN.md). Which of
their acquisitions ran, and which conclusions stand, is recorded below and in
the research state.

## Research state

[docs/state/research_state.json](docs/state/research_state.json) and
[docs/state/research_state_resolved.json](docs/state/research_state_resolved.json) are one registry of every claim with
its evidence class, boundary, pinned evidence and reproducing gates, and of every retained acquisition of every
provider. The first file holds the acquisitions and the proposed, open and exploratory claims, the second the
established, withdrawn and superseded ones. `"$PYTHON" scripts/research_state.py --write` renders the readable state document on demand, and
`"$PYTHON" scripts/results_index.py summary` counts runs and coverage gaps
([generated views](docs/runbooks/generated-views.md)). The
[derived closure view](docs/evidence/evidence-closure/README.md) preserves cross-branch coverage, denominator
gaps and unresolved dependencies separately from the registry.

## Contents

- `gororoba_quantum/cd_core.py` -- Cayley-Dickson sign table ported from
  cd_kernel, plus associator and zero-divisor enumeration.
- `gororoba_quantum/verify.py` -- fail-closed checks: the sign tensor against the
  kernel's hash-pinned multiplication tables, the zero-divisor corpus against
  the kernel CSV, norm multiplicativity, the exact C881 sign-row bridge, and
  phase-degree and Walsh-spectrum rules along the ladder.
- `gororoba_quantum/boolean_anf.py` and `modular_arithmetic.py` -- exact Boolean
  coefficient extraction, bounded Reed-Muller interpolation, quadratic polar
  rank, and controlled modular-permutation synthesis through signed Mersenne
  rotations, ANF networks, scratch-free cycle transpositions, or explicit
  one-clean-ancilla cycle transpositions, or bounded minimum-cost Boolean
  target flips. `target_flip.py` factors whole-register permutations before
  expanding their predicates; gororoba-math `rocq/quantum/TargetFlipN21.v` certifies the three
  scheduled N=21 multiplier witnesses.
- `gororoba_quantum/factoring/` (`core.py`, `order_finding.py`, `hybrid_shor.py`) --
  a bounded order-finding demonstration, executable at N = 15 and compile-only
  at N = 21, with no key material, protocol or attack:
  classical admission and decoding around faithful `|1>` semiclassical order
  finding, plus a credential-free plan, simulation, and decode CLI.
- `gororoba_quantum/claim_boundaries.py` and `CLAIM_BOUNDARIES.md` -- executable
  finite witnesses and a sourced audit separating Walsh sampling, LCU arithmetic,
  and annihilator fibers from claims about hidden polynomials, exceptional
  Jordan mechanics, and global zero-divisor topology.
- `gororoba_quantum/sedenion_bundle.py` -- real normalized zero-product pairs,
  seven quaternion charts, SU(2) transition maps and Cayley-frame automorphisms.
- `gororoba_quantum/ripple_dynamics.py` -- exact finite associator recurrences,
  all seven signed box-kite graphs, and 672 local phase-circuit checks.
  [RIPPLE_DYNAMICS.md](gororoba_quantum/RIPPLE_DYNAMICS.md) derives the
  protocol and a single-job hardware proposal; [results/ripple](results/ripple/README.md)
  retains replayable evidence and a portable interactive visualization.
- `gororoba_quantum/annihilator_strata.py` -- exact signed two-term kernel census
  and published maximal-annihilator lift witnesses through dimension 256.
  `docs/notes/cayley_dickson_annihilator_sources.md` records primary
  theorems and the source-pinned Rust and Rocq work reused by the audit.
- `gororoba_quantum/rank_polynomials.py` and `rank_charts.py` -- exact
  spectral rank predicates and fixed-minor kernel charts for general coefficients.
- `gororoba_quantum/skew_schur_charts.py` -- exact dimension-32 reduced rank
  certificates, kernel lifts, sphere metrics, and polynomial pivot domains
  across all 30 doubly-pure coefficient directions.
- `gororoba_quantum/principal_skew_atlas.py` -- an explicit finite cover of
  every nonzero doubly-pure input, a conditioned initial pivot, exact principal
  refinement, and kernel-restricted overlap maps across changing ranks.
- `gororoba_quantum/schur_acceleration.py` -- exact first-order admission,
  complete affine acceleration certificates, and separating witnesses for
  second-order rank obstructions at dimension-32 centers.
- `gororoba_quantum/nullity_twelve_locus.py` -- the complete real quadratic-compatible
  velocity set at `e1+e18`, exact equation reconstruction and a certified
  decomposition into two linear pieces of dimensions 15 and 17.
- `gororoba_quantum/nullity_twelve_curves.py` -- an exact rational slice,
  rank-preserving symmetries and automorphism flows that realize every `A15`
  direction. The proof in `docs/` combines those witnesses with the published
  `B17` family to establish the complete selected-center tangent cone.
- `gororoba_quantum/four_support_rank.py` and `four_support_geometry.py` --
  exact real ranks, connected smooth strata, complete kernel frames, closure
  maps, and a partner-incidence model on support `{1,10,18,25}`.
- `gororoba_quantum/four_support_doubling.py` -- structural ordinary-doubling
  frames and inverse maps for the same support at every higher stage.
- `gororoba_quantum/four_support_homology.py` -- an explicit finite CW model,
  integral cancellation certificates, and the restricted cohomology ring.
- `gororoba_quantum/rank_attachments.py`, `rank_path_topology.py`, and
  `integral_homology.py` -- exact polynomial attachment certificates, a proved
  restricted pair-space model, and integral homology with torsion certificates.
  [RANK_STRATUM_TOPOLOGY.md](gororoba_quantum/RANK_STRATUM_TOPOLOGY.md) gives
  the derivations, all-dimensional restricted construction, and global proof obligations.
- `gororoba_quantum/compile_evidence.py` -- reproducible multi-seed FakeFez
  compilation with pass-level synthesis, routing, layout, and topology capture.
- `docs/design/factoring/notes.md` -- what Cayley-Dickson structure can and
  cannot contribute to Shor's algorithm, against the RSA-2048 resource floor.
- `docs/design/factoring/hybrid-shor.md` -- host/QPU boundary, coefficient
  derivations, bounded hardware frontier, evidence levels, falsifiers, and the
  roadmap beyond `N = 15`.
- `gororoba_quantum/MODULAR_SYNTHESIS.md` -- the N=21 impossibility
  falsification, exact target-flip method, Rocq boundaries, and precision frontier.
- `gororoba_quantum/HARDWARE_PLAN.md` -- the joint submission plan for every
  experiment group: claims and falsifiers, calibration-to-circuit pipeline,
  deciding statistics, QPU cost, and the path to the first submission.
- `gororoba_quantum/packing.py` and `variance.py` -- disjoint replica placement
  and packing of compiled circuits, and the shot, layout, and instance
  variance decomposition with replicate intervals.
- `gororoba_quantum/select_lcu.py` -- ancilla-selected left multiplication with
  equivalent DiagonalGate and direct Reed-Muller sign strategies, plus validated
  sparse pair-state preparation.
- `gororoba_quantum/predict.py` -- every algebraic prediction, from cd_sign and
  cd_multiply; no circuit builder imports it.
- `gororoba_quantum/designs.py` -- the four designs, checked by statevector and
  operator equality over every instance, including both SELECT sign strategies.
- `gororoba_quantum/experiments.py` -- experiment groups: a primary circuit, its
  controls, their ideals, and the summary of each design's observable.
- `gororoba_quantum/live_run.py` -- live system discovery, circuit-derived
  capability admission, degraded-hardware-filtered routing, recursive Target
  validation, ESP-and-coherence-ranked selection, joint disjoint replica placement,
  cross-group PUB fusion with namespaced result registers,
  direct pinned-system probing, approval-gated cross-system reselection, local
  noise simulation, gated client-side Sampler submission, and execution-time
  replay.
- `gororoba_quantum/QPU_OPTIMIZATION.md` -- matched folded-QPE and N=21
  feed-forward families, exact labeled laws, bounded statistical and charged-time
  optimization, invocation reservations, and artifact-bound unapproved cases.
- [Local simulation and precision](gororoba_quantum/LOCAL_COMPUTE.md) -- explicit
  CPU policy, precision-at-budget selection, finite cost scenarios, failed
  branching qualification, and separate CUDA/Aer capability evidence.
- `gororoba_quantum/runtime_contracts.py` -- credential-free checks for packed
  and fused static and dynamic circuits, joint placement, exact PUB
  cardinalities, capability and routing admission, recursive Target support,
  coherent calibration snapshots, bounded-angle system isolation,
  renewed-approval enforcement, every-job revalidation, submission recovery,
  archive integrity, per-replica result order, twirling shots, and
  source-manifest stability.
- `gororoba_quantum/DESIGN_NOTES.md` -- mechanism, prediction, observable, and
  falsifier for each design, and the live-calibration policy.
- `results/live/<UTC start>/` -- retained JSON and QPY evidence. Schema 7 adds
  observable contracts, bounded experiment selection, invocation budgets, and
  execution-cost approval binding to the fused-PUB timing and usage records. Earlier
  schemas remain historical evidence under `results/live/README.md`.
- `results/hw_estimate/` -- fixed ibm_fez design compiles and the replayable
  FakeFez modular-synthesis crossover capture.

## Designs

- Design A turns the octonion associator into a Fano Z-string read out as a
  deterministic measurement bit (3 qubits, ancilla-free).
- Design B turns a sedenion zero divisor into perfect destructive interference
  through a one-ancilla linear combination of unitaries (4 data qubits + 1
  ancilla), compiled to 46 CZ on ibm_fez.
- Design C measures the Walsh spectrum of the associator phase at dims 8, 16,
  and 32, with sign-flip and omitted-block controls. The high-bit exemplar
  escalates from a Bernstein-Vazirani character through a rank-2 quadratic to
  a non-flat cubic spectrum with exact closed-form probabilities.
- Design D sweeps the relative phase of design B's input and fits offset,
  visibility, and phase of the (1 - s cos phi)/2 fringe.

## Setup

```sh
PYTHON="${PYTHON:-$(command -v python3)}"
cd gororoba_quantum
"$PYTHON" verify.py  # reads GOROROBA_ROOT and GOROROBA_MATH (Setup, below)
"$PYTHON" designs.py
"$PYTHON" claim_boundaries.py
"$PYTHON" sedenion_bundle.py
"$PYTHON" annihilator_strata.py --max-dimension 256
"$PYTHON" -m factoring
"$PYTHON" target_flip.py
# TargetFlipN21.v is rendered and checked by gororoba-math ci/check_quantum_sources.sh
# (docs/runbooks/rocq-replay-route.md)
"$PYTHON" modular_arithmetic.py
"$PYTHON" -m factoring.order_finding
"$PYTHON" compile_evidence.py --seeds 20261010 \
  --candidate one_clean_cycle >/dev/null
"$PYTHON" runtime_contracts.py
"$PYTHON" -m factoring.hybrid_shor plan 15
"$PYTHON" -m factoring.hybrid_shor simulate 15 --shots 256 --seed 7
"$PYTHON" live_run.py --out ../results/live
```

The final command reads live calibration and performs local compilation and
noise simulation. It omits `--submit` and sends zero quantum jobs. Every
`live_run.py --submit` invocation runs a written case the user approved,
bound by record digest under `AGENTS.md`.

requirements.txt pins the tested numpy, qiskit, qiskit-aer, and
qiskit-ibm-runtime versions. The modules run from gororoba_quantum/, which puts
their sibling imports on sys.path: a flat module as a script, the factoring/
package with `-m`. They form no installable package, and pyproject.toml carries
only lint and type-check configuration. The IBM Quantum credential
is read from the qiskit account store (`~/.qiskit/qiskit-ibm.json`), not from
this repository. The kernel ground-truth tables are located through `GOROROBA_ROOT`
(default `../gororoba-open`, beside this repository), and one proof through `GOROROBA_MATH`, a
gororoba-math checkout at the commit of `ci/gororoba_math.pin`; `verify.py` needs both, the circuit
modules neither.
