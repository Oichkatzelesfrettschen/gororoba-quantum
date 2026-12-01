# Brief: Heron r2 device choice and design gaps for the A_5 scalar-mutation successor case

Read first: workspace AGENTS.md, then the "Reviews and merges detail" section of gororoba-infrastructure workspace/reference.md, then AGENTS.md ("QPU time and calibration", "Hardware services"). Work read-only: change no file and write nothing to disk (your answer is captured from stdout); never commit, push, stash, submit to a provider, read IBM or any provider account, or start a cloud resource; spawn no subagents. You run on a build host that takes no jobs: read files and run git, rg, sed and cat only; run no Python and no computation. Where a claim needs a computation, name the computation, its cost and the host, and leave it unrun.

Material (gororoba-quantum main, working directory workspace gororoba-quantum):
- docs/evidence/a5-scalar-mutation-identifiability/README.md (the record and its "Successor design (proposal)" section), predictions.md, result.json, scripts/a5_scalar_mutation_identifiability.py
- docs/evidence/a5-scalar-mutation/README.md (the family B_t and its product convention)
- docs/notes/ibm_quantum/machine-capabilities.md (sections 1 to 8: shared facts, quota, fresh read per machine, dynamic circuits, repetition delay, retained runs by machine, what we can program)
- docs/notes/machine-routing.md (routing table), docs/notes/algebra_circuit_rules.md ("Hardware probes")
- results/iqm/cases/a5-complex-kernel-garnet/ (the Garnet case, its prediction.json and its run)
- gororoba-infrastructure handoff/programs/a5-scalar-mutation-identifiability.md (the outside analysis with the selector circuit and the shot law)
- GitHub issue 1067 of gororoba-quantum (closed 2026-11-30), readable with gh issue view 1067 --comments

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. A rerun of the pure-complex nullities or of the compiled SELECT sign maps cannot separate A_5 from any B_t at any shot count. Status: nullities computed (ledger row A5-720, the identifiability record); sign maps computed at t = 1/2, 2, 3 and -3 in the FC-038 audit but not retained (pool row MATH-303). Falsifier: a pure-complex nullity or a sign entry of a hardware-row operator that differs between t = 1 and some t > 0, read from the product formula x *_t y = (xy + yx)/2 + t (xy - yx)/2.
2. The successor observables of the record separate the family: the ordinary-pair amplitude of J_t (selector Z law (1 - r^2)/(1 + r^2), r = t/q, first order in r - 1; X law -2r/(1 + r^2), stationary at r = 1), the non-pure witness nullity [q^2 = 1] + 15 [q^2 = t^2], the kernel orientation t e_0 + i e_3, the basis associator (t^2 - 1) e_2 and the Gram form (2 + 30 t^2) I_31. Status: computed in the record except the selector laws, which are hypotheses until a circuit is compiled. Falsifier: a listed observable that takes equal ideal values at t = 1 and t = 1/2, or a selector law that disagrees with the operator it encodes.
3. IBM Heron r2 is justified for this case only as (a) a cross-device replication of the Garnet case, whose s124 reading sits 5.64 standard errors from its noisy prediction 3.948193, and (b) a packed job of 16 or more qubits carrying the whole first campaign (t in {1/2, 1, 2}, controls t = -1 and t = 0, resolution arms t = 0.95 and 1.05, rotated ordinary pairs, a readout pair and drift sentinels) on disjoint qubits. Status: hypothesis (a routing argument). Falsifier: a routing rule of machine-routing.md or AGENTS.md that sends this case to Tuna-17, Kaggle or IQM, or a count showing the campaign fits under 16 qubits with no reason for the device.
4. ibm_fez is the best of the three Heron r2 backends for it: the observables are static circuits, fez is the device of packed placement, ibm_marrakesh is the replication device and ibm_kingston is for dynamic circuits with a corner-qubit readout fault. Status: hypothesis from the capability note. Falsifier: a dated fact in machine-capabilities.md (dead qubits or couplers, readout outliers, two-qubit error, repetition delay, retained-run collapse history, quota) that ranks kingston or marrakesh above fez for static packed circuits.
5. The 5.64 se Garnet residual is a reason to replicate rather than evidence about B_t. Status: hypothesis. Falsifier: a record that ties s124 to the scalar mutation parameter.

## Questions to answer

- Which of ibm_fez, ibm_kingston and ibm_marrakesh should this case use, ranked, with the dated facts from machine-capabilities.md that decide it. Name what a fresh calibration read on the submitting day must confirm.
- Which of the seven preregistration items of the successor design are under-specified or unsatisfiable on Heron r2 (fixed normalization, mutation control, blind arm, shot law, why a noise simulation cannot answer, coherent parameters measured in the same job, seconds and cost). For each, the smallest addition that fixes it.
- Where a first-order observable on Heron is dominated by a coherent error (over-rotation, ZZ crosstalk in packed placement, readout asymmetry) so that r - 1 = 0.05 cannot be resolved; give the error scale you would need to read, by file and line.
- Whether --dd or --twirl helps or hurts a first-order amplitude observable here, from docs/notes/ibm_quantum/hardware-controls.md.
- Conjecture where nothing is posited: a Heron-specific observable (for example a device property) that separates t more cheaply than the listed ones, with falsifier and cheapest test.
- Defects in the claims above, the design text and the routing argument, with file:line.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
