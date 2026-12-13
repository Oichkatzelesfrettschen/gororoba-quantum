# Derivations beside the flagship results

Each section states, for one result, why the signal exists, what could mimic it and what result rejects the
explanation, with the evidence class of the headline statement (**exact**, **simulated**, **measured** or
**proposed**) and the gates of `ci/gates.json` that run its programs. The derivation itself stays in the linked record; a
gate entry names its section here through its `derivation` field
([ci/AGENTS.md](../../../ci/AGENTS.md#on-demand-gates)). A successful replay checks the stated scope and does not
extend it.

## Conditional Ramsey

- **Why the signal exists.** In H / hbar = (omega_A Z_A + omega_B Z_B + J Z_A Z_B)/2 the two states of a Bell sector
  share one Z_A Z_B eigenvalue, so both Bell rates are blind to J and the Bell-only design has rank two. With B
  prepared in 0 and then in 1 the Ramsey rates of A are omega_A + J and omega_A - J, and their difference is 2 J
  ([model and design matrix](../conditional_ramsey_hamiltonian.md#model-and-design-matrix)).
- **What could mimic it.** B relaxing during the idle pulls the rate of A given B = 1 toward that of A given B = 0
  and lowers J; a wrong preparation of B mixes the two coherences; a Stark shift on the conditional arms, a drifting
  rate or a non-diagonal term breaks the linear phase model
  ([B in the wrong state](../conditional_ramsey_hamiltonian.md#b-in-the-wrong-state),
  [nuisances](../conditional_ramsey_hamiltonian.md#nuisances-the-design-leaves-in-place)).
- **What rejects it.** The fourth rate is redundant under the model: a resolved residual of
  nu_odd + nu_even = nu_(A|0) + nu_(A|1) rejects a static diagonal pair Hamiltonian. It does not name the
  responsible term ([limits](../conditional_ramsey_hamiltonian.md#what-it-does-not-establish)).
- **Class.** The identity and the ranks are exact. The standard errors and the power of the residual are simulated
  ([power record](../../evidence/conditional_ramsey_power/README.md)). Measured: the Tuna-17 coupler map retains
  conditional-arm fits of J and omega (claim `qi-tuna17-coupler-zz-map` of
  [research_state.json](../../state/research_state.json), an exploratory reanalysis). No run collects the Bell
  odd and even rates, so the four-rate falsifier is unmeasured, and the ibm_kingston pair cases were retired
  without a run.
- **Gates.** `core-272`, `core-300`, `core-301`, `core-332`, `core-333`.

## Kingston XX arm

The retained ibm_kingston counts that apply the same discipline belong to the bit-4 idle-phase record of the
pathion kernel map, a different circuit family from conditional Ramsey.

- **Why the signal exists.** An echo of X pulses on every qubit refocuses an idle phase and leaves a static CZ
  conditional phase in place, so the two frozen models predict different output shapes on the XX arm
  ([frozen fits](../../evidence/pathion-kernel-map/bit4-idle-phase/README.md#frozen-fits-on-the-xx-arms-own-compile-bit4_xx_isapy-xx_isajson)).
- **What could mimic it.** Visibility alone (M0) predicts the ideal shape too, and the routing change between the
  two compiles is not separated from the added CZ count
  ([reading](../../evidence/pathion-kernel-map/bit4-idle-phase/README.md#reading)).
- **What rejects it.** The predictions P1 to P4 and the decision rule entered git before the run
  ([xx_isa_prediction.md](../../evidence/pathion-kernel-map/bit4-idle-phase/xx_isa_prediction.md)). The counts
  contradict the static CZ phase of the size fitted on the baseline arm on the e_1 + e_26 units. They do not separate
  the idle-phase model from visibility alone, and the reading is post hoc.
- **Class.** Measured counts scored against frozen fits.
- **Gates.** `core-bit4-idle-phase-replay`, `core-bit4-idle-phase-self-test`, `core-bit4-xx-isa-replay`,
  `core-bit4-xx-isa-self-test`.

## Photonic herald probability

- **Why the signal is absent.** For y = sum_i c_i e_i and a basis input e_j, XOR multiplication sends each
  coefficient to a distinct coordinate, so ||L_y e_j||^2 = sum_i c_i^2 for every j. An LCU herald of L_y / alpha
  succeeds with probability sum_i c_i^2 / alpha^2 on every basis input: 1/2 for e_1 + e_9 (nullity 0) and for
  e_1 + e_10 (nullity 8). More shots of basis inputs measure one number that both operators share
  ([spectral decomposition](../../evidence/a5-photonic-crosschecks/README.md#a5-coefficient-and-spectral-decomposition)).
- **What measurement sees it.** Interference between inputs: kernel vectors, bright superposition controls and
  phase-sensitive sign mutations. In the time domain the two operands agree through order theta^2 on every basis
  input and differ at order theta^4 on sixteen of them
  ([spectral clock, K13](../../evidence/a5-spectral-clock/README.md#a-zero-divisor-as-the-generator)).
- **What could mimic a kernel reading.** An associative three-qubit circuit reproduces the encoded sign observable,
  and the retained Ascella slice acts inside the embedded A_4
  ([scope](../../evidence/a5-photonic-crosschecks/README.md#scope-and-denominator-successor)).
- **What rejects it.** The identity fails on one basis input with another squared norm. The README names no numeric
  decision threshold for a device run; a case would have to state one.
- **Class.** Exact, an ideal operator identity and no calibrated device prediction.
- **Gates.** `sources-a5-photonic-basis-replay`, `sources-a5-photonic-spectrum-replay`.

## Belenos mode-swap repeat

- **Why the signal exists.** One circuit compiled under four seeds returns four meshes whose endpoints differ far
  beyond counting noise, so a contrast between two meshes needs a measured mesh variance as its reference
  ([question](../../design/belenos-mode-swap-interleaved-case.md#question)).
- **What could mimic a placement effect.** Per-seed mesh error, hour-scale drift and a slot with larger mesh error
  (slot 5) ([reading](../../design/belenos-mode-swap-interleaved-case.md#reading)).
- **What rejects it.** The preregistered statistic compares each block with the mesh variance: 23 of 30 blocks
  move against binomial error alone and 1 of 30 against the measured mesh variance, so the earlier deltas read as
  mesh error ([outcome](../../design/belenos-mode-swap-interleaved-case.md#outcome)). A credible follow-up controls
  the mesh, the slot and the time order.
- **Class.** Measured, preregistered.
- **Gates.** `core-belenos-mode-swap-interleaved-check`, `core-belenos-mode-swap-interleaved-analysis`.

## Cataldo wormhole

- **What is derived.** Consequences of an assumed static metric: the stress components from the Einstein
  equations, the tidal bound at the throat and the transit law T proportional to r_0^(1/4)
  ([reconciliation note](casimir-wormhole-zpe-reconciliation.md#number-ledger-for-general-omega-ei)).
  `gororoba-math` proves them in Lean: `einstein_tt_w3`, `einstein_rr_w3`, `einstein_thth_w3` and `bianchi_w3`
  in `lean/GororobaMath/Relativity/CataldoWormhole.lean` (sha256
  `18ae876806b6f25711c573a9aeccd937a894b020537d7e484d7dfb21dab6c4c9`, commit `e364162ec`), and
  `radialTidal_throat`, `throatBound_iff`, `transit_fourth_power` and `transit_fourth_power_omega` in
  `lean/GororobaMath/Relativity/CataldoWormholeMass.lean` (sha256
  `40bc3e480599270a2caf6f8afb55118c2f1f7bfbdfb702753e8fdf7dc7797d82`, commit `3a27951af`).
- **What is not derived.** A physical source. Both Lean modules state that a matter source, a microscopic field
  model and a dynamical stability statement lie outside them, and the required amplitude exceeds the quantum
  Casimir amplitude by 3.70e85
  ([discrepancy 1](casimir-wormhole-zpe-reconciliation.md#1-physical-casimir-energy-vs-casimir-like-classical-ansatz-pe)).
- **What could mimic a source.** A traceless stress such as the Brown-Maclay tensor shares the scaling of the
  ansatz and cannot be the sole source of the regular omega = 3 wormhole, whose exterior trace is positive
  ([discrepancy 2](casimir-wormhole-zpe-reconciliation.md#2-emergent-traceless-casimir-tensor-vs-traversable-wormhole-stress-tensor-pei)).
- **What rejects it.** The mathematics is rejected by a failed identity. No retained statement names an
  observation that would reject the metric as a description of a physical object, since none is claimed.
- **Class.** Exact (Lean and exact scripts) for the consequences; no source is proposed. The throat-hypotheses and
  exotic-source records add numerical transmission rows checked against leading-order laws, an order-of-magnitude
  supernova estimate, and model-level arithmetic on the Maldacena-Milekhin-Popov construction; the intercept record
  adds a computer-checked symbolic assembly beside 30- and 45-digit integer-relation searches on 120-digit solves, and the catalog-extensions
  record a two-dimensional vacuum estimate and converted published limits.
- **Gates.** `core-cataldo-wormhole-bounds-replay`, `core-cataldo-wormhole-ledger-replay`,
  `core-cataldo-wormhole-bounds-self-test`, `core-cataldo-wormhole-ledger-self-test`,
  `core-cataldo-wormhole-stability-self-test`, `core-cataldo-threshold-hypotheses-replay`,
  `core-cataldo-outer-tail-riccati-self-test`, `core-cataldo-outer-tail-riccati-replay`,
  `core-cataldo-tangential-sweep-self-test`, `core-cataldo-tangential-sweep-replay`,
  `core-cataldo-outer-connection` ([transfer bound](../../evidence/cataldo-stability-continuation/outer-connection-limits.md)),
  `core-cataldo-impedance` ([Newton disks and rectangle](../../evidence/cataldo-stability-continuation/impedance.md), [Wigner logarithm](../../evidence/cataldo-stability-continuation/wigner-exponent.md)),
  `core-cataldo-threshold-wronskian-self-test`, `core-cataldo-threshold-wronskian-replay`,
  `core-cataldo-exotic-source-bounds-self-test`, `core-cataldo-exotic-source-bounds-replay`,
  `core-cataldo-throat-hypotheses-self-test`, `core-cataldo-throat-hypotheses-replay`,
  `core-cataldo-intercept-derivation-self-test`, `core-cataldo-intercept-derivation-replay`,
  `core-cataldo-catalog-extensions-self-test`, `core-cataldo-catalog-extensions-replay`,
  `core-cataldo-throat-response-self-test`, `core-cataldo-throat-response-check`, `core-self-test-11`,
  `core-record-check-12`; the replays compare the
  [retained records](../../evidence/cataldo-wormhole/README.md), the
  [throat-hypotheses record](../../evidence/cataldo-throat-hypotheses/README.md), the
  [throat-response record](../../evidence/cataldo-throat-response/README.md) and the
  [exotic-source record](../../evidence/cataldo-exotic-sources/README.md) byte for byte (that record adds numerical
  transmission rows and literature-quoted magnitudes beside its exact arithmetic). The stability search keeps its
  self-test gate, and `core-record-check-12` replays its
  [verdicts record](../../evidence/cataldo-wormhole/README.md#stability-verdicts-record), which holds the search's
  verdicts and deciding eigenvalues under a threshold margin; `core-self-test-11` runs that record's self-test.

## Rust identifiability

- **Why the statistic exists.** For a target derivative t and a nuisance Jacobian N the promotion statistic is the
  whitened residual r = (I - P_N) t: a large raw response carries no information when t lies in the nuisance span
  (`gororoba-open`, `experiments/identifiability/RESULTS_2026-09-09.md`, "Interpretation" and "Derived
  repository-level insight").
- **What could mimic it.** Conventional nuisance modes: the boundary-differential design is detectable under a
  narrow model and nearly degenerate once plausible modes are admitted.
- **What rejects it.** An exact target-shaped nuisance collapses identifiability to numerical zero, and a claim
  whose r collapses under a justified nuisance expansion stays model-degenerate.
- **Class.** Simulated on synthetic targets. Positron transport is named there ("Candidate domain integrations")
  as a candidate target of the inference layer, with laser, target-thickness and detector-acceptance nuisances;
  the entry is proposed, and it derives no positron source and measures no gain.
- **Gates.** None in this repository.

## A5 spectral clock

- **Why the signal exists.** J_t = L^(t)_(e_1) rotates <1, e_1> at rate 1 and fifteen planes at rate t s_m, so the
  transfer probabilities are sin^2(theta) and sin^2(t theta) while the real kernels of B_1 and B_2 coincide
  ([derivation](../../evidence/a5-spectral-clock/README.md#why-the-signal-exists)).
- **What could mimic it.** Aliases of t modulo pi/theta_1, the relabeling that reverses the sign, a differential
  gain between the left and right evolutions, and a compile that takes t as an angle
  ([mimics](../../evidence/a5-spectral-clock/README.md#what-could-mimic-it-per-arm)).
- **What rejects it.** The falsifiers K1 to K13. At design level both compiled forms program t, so the e_1 clock
  is rejected as a test of the multiplication and stands as a readout of a programmed encoded spectrum
  ([rejection](../../evidence/a5-spectral-clock/README.md#what-would-make-us-abandon-the-explanation)).
- **Class.** Exact for the operator statements; the encoded evolution is proposed.
- **Gates.** `core-a5-spectral-clock`, `core-a5-spectral-clock-self-test`.

## A5 zero-divisor clock

- **Why the signal exists.** A = L^(t)_(e_1) and B = L^(t)_(e_b) commute on the block of e_4 for b = 10 and
  anticommute there for b = 9, so e_4 survives exp(theta (A + B)) with cos^4(t theta) against
  cos^2(sqrt 2 t theta); the series differ first at theta^4
  ([derivation](../../evidence/a5-zero-divisor-clock/README.md#why-the-signal-exists)).
- **What could mimic it.** Any pair of commuting or anticommuting quaternion units gives either law, one symmetric
  product-formula step gives both arms the law cos^4(t theta), and t is supplied to A and B
  ([reduction](../../evidence/a5-zero-divisor-clock/README.md#what-the-readout-reduces-to)).
- **What rejects it.** The falsifiers Z1 to Z15. As a check of a composed operator it is rejected by a contrast
  error above 0.00030 at the chosen step count; as a test of an unknown multiplication it is rejected at design
  level ([rejection](../../evidence/a5-zero-divisor-clock/README.md#what-would-make-us-abandon-the-explanation)).
- **Class.** Exact for the identities, simulated for the values at theta = 1/4; the encoded evolution is proposed.
- **Gates.** `core-a5-zero-divisor-clock`, `core-a5-zero-divisor-clock-self-test`.
