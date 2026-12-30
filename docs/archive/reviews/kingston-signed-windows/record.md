# Signed Kingston reference review

The T3 review covers the [signed design](../../../evidence/kingston-matched-epochs/README.md),
the clock and circuit checks, Python configuration, library register and
[import profiles](../../../runbooks/python-style-and-libraries.md#kingston-circuit-archives-and-ibm-imports).
The brief asks for counterexamples to circuit identity, timing,
phase identification, readout qualification and the execution budget.
A structural check must withhold an invalid record. A measurement claim
requires independently retrieved observations.

## Neon high

The acting review preceded the independent read. Gemini 4 Neon high
returned seven findings on `e73935d94` and recommended fixes. The
wrapper reported concurrent changes to shared branch tracking and
other worktree configurations. The reader checkout remained clean
at the reviewed commit. The changes in `a227bfc4f` address the
offline defects.

1. **Dispatch remains separate.** The campaign rules in
   `gororoba_quantum/live_run.py` require isolated groups. Equal-shot
   static programs share a tier in `submission_batches`. Asynchronous
   dispatch cannot guarantee sequential completion. Separate invocations
   lack a shared reservation. The offline reference cannot submit.
2. **Per-window precision.** The design now explains why even zero
   residual can fail at the visibility floor. A pooled estimate cannot
   establish persistence. The proposed factor-of-two error in the echo
   radius assumes a four-term sign interaction. The primary estimand
   instead averages 36 on-minus-off pairs across both signs. The squared
   coefficients sum to `2 sum(w²) / (36 shots)` under independent shots.
3. **Dependent controls.** The same wire enters two readout families.
   A one-cell failure probability over eight independent windows is a
   lower bound. Treating both families as 16 independent trials requires
   an extra assumption. Neither calculation certifies current readout.
4. **Identification.** Mirrored rotations remove a linear trend in
   pair position against block index. Actual clock time can differ.
   Depth aliases, partner selection, asymmetric readout, idle phase
   and spectator coupling restrict interpretation. The five echo
   placements cannot identify the cause of a phase on a separate edge.
5. **Clocks and programs.** The reader checks typed exposure, unique
   complete template sets, program names, job lifetimes, widths,
   maximum gap, age and settled charge. Scalar parts use their index
   as identity. One chunk per job is a restriction of the design.
   Syntactically valid fixtures can still describe invented jobs.
6. **Circuit identity.** The reference checks each replica's physical
   register map and each probe wire's rotations, partner preparation,
   CZ gates and barriers. Mutation tests remove the preparation or Y
   rotation and swap measurement wires. The before-CZ correction on
   the target alone differs intentionally from the earlier all-layout
   intervention. The wrapper caps worker threads and the register
   preserves the historical host observation separately from active pins.
7. **Cost.** Extrapolating three earlier jobs cannot bound a heterogeneous
   job. Neither integer rounding nor linear overhead scaling follows
   from those charges. A first settled job, a campaign reservation,
   raw input checks and case-specific approval remain requirements.
   Six successful blocks cannot replace the planned eight for persistence.

## DeepSeek v4.1 Flash high

The second independent reader examined `a227bfc4f`, the seven earlier
dispositions and the same physical hypotheses. It recommended fixes.
The acting review compared each claim to the retained records, the
source and independent synthetic mutations.

1. **Precision floor upheld.** The shared-zero margin is negative at
   512 kept and magnitude 0.65 even with zero residual. The added
   example in `d13b6d42d` and a synthetic 423 versus 89 split on X
   with balanced Y demonstrate the failure just above that floor.
2. **Aliasing upheld.** A separate synthetic check gives identical
   integer counts at −0.14 and −0.14 + π/2. The replacement diagnostic
   reports each partner modulo π/2 and withholds sign. An odd-depth
   control can distinguish these ideal branches. Asymmetric readout,
   detuning and spectators remain alternative sources of phase.
   Testing isolated and packed readout with matched idle durations
   would help separate them. The offline reference makes no such
   hardware inference.
3. **Pooled fixture defect upheld.** An earlier exploratory checker
   accepted one lost window. Its successor applies the public clock
   reader and separate count checks in all eight windows. It rejects
   11 mutations including the lost window, an eight-second window
   over a 70-second span, and a microsecond window. Only clock and
   program structure belong to the public reader. The count fixtures
   are synthetic and cannot establish physical persistence.
4. **Forecast limitation upheld.** A fixed-rate model for one
   auxiliary cell gives 0.9541 failure probability over eight
   independent windows. At a family threshold of 0.05, 56 of 144
   historical cells reject their exact point forecasts after
   Bonferroni correction. The calculation cannot predict a future
   run with that precision. Retain the auxiliary checks.
5. **Cost and circuit boundary.** The extrapolation from three jobs
   gives 42.969 seconds. It cannot establish expected cost. Eight
   proposed ten-second limits alone cannot enforce a reservation.
   The reader found no circuit mismatch. Further mutation testing
   reproduced a named register reversal with unchanged global indices.
   The test fails before `d13b6d42d` and passes after the register
   comparison. The same commit routes the complete measurement check
   through the worker pool and distinguishes median memory from maxima.

## Verification

On Linux x86-64 with CPython 3.14.7, the targeted suite passes
12 tests. The signed JSON and QPY match with one and two workers.
The signed QPY digest is
`51b9e47261dc6689e3d3379f1bacfc99acbef090e21847edff8c52a3f1d4d915`.
Pinned Ruff, mypy, shellcheck and the 366-distribution register pass.
The Runtime inventory matches 31 classes, 148 fields and 26 probes.
The negative self-tests reject altered inventory inputs. The full
overnight suite and device execution are not run for this change.
