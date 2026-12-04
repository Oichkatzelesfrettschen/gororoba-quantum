# Review verdict

The core transport is sound. A5-742 justifies status `proved`. The pull request has one gate-coverage defect and three evidence-description defects. The mathematical transport does not depend on a row weaker than `proved`.

Python and Singular were not run. Every retained computation below is marked `not rerun`.

## Findings ranked by consequence

1. **SERIOUS — the hosted type gate omits the new producer.**
   **Proved from source.** The lint list includes the producer at `ci/pr_checks.sh:108`, but the `typed_files` list ends without it at `ci/pr_checks.sh:164`. Thus a green `types` check says nothing about the new file. Add `../docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py` to `typed_files`.

2. **SLOPPY — the retained record omits the claimed tool and resource provenance.**
   **Proved from source.** `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/README.md:19` claims Singular 4.4.1, 34 seconds, 87 MB, and says `result.json` holds every value. The record builder at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:501` stores neither a tool version nor timing or memory. `_singular()` invokes an unversioned `Singular` at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:147`. Treat those measurements as `not rerun` and unretained. The 90-second gate estimate at `ci/gates.json:6764` is conservative, but the bundle supplies no retained duration against which to audit it.

3. **SLOPPY — T8 directly checks less than “the arcs stay in W8.”**
   **Proved from source; retained values not rerun.** The generated check establishes the W8 equations, a nonzero Iso residual, and ranks only at \(r=0\) and \(r=3/7\), at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:401`. It does not repeat A5-741’s all-parameter minor argument. The full arc claim remains proved deductively because T1 and T4 transport the already-proved A5-741 arcs. Label the full statement `deduction`; reserve `computed` for the listed sample checks.

4. **SLOPPY — “each verdict rejects its mutant” overstates mutation coverage.**
   **Proved from source.** The docstring at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:588` claims one mutant per verdict. The list at lines 594–612 omits several atomic branches, including the N± and X± T3 directions, `slice_map.monomial`, three T7 directions, and most arc rows. The narrower ledger claim—seventeen mutated records are rejected—is accurate.

## Claims audit

1. **T1 — supported; computed, not rerun.**
   `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:122` tests the exact matrix identity on all 15 matrices from `build_slice("N-").c_basis`. Linearity then gives \(C(Dz)=DC(z)D\). The retained result reports zero failures at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/result.json:251`. The producer tests the stated identity, not a weaker basepoint identity.

2. **T2 — supported; computed, not rerun.**
   `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:131` compares the retained `build_slice("N-").z0` and `build_slice("N+").z0` exactly. `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/result.json:252` records `z0(N+)`.

3. **T3 — supported; computed, not rerun.**
   `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:173` imports the global split-coordinate generators from `strata_regularity.closure_ideals()`. The six source-target pairs at line 86 include both directions for N± and X±. W8 and Iso require one inclusion because \(D^2=1\). The retained normal-form counts are zero at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/result.json:251`. The coordinates are correct: the strata source defines these as split coordinates at `docs/evidence/a5-strata-regularity/strata_regularity.py:127`.

4. **T4 — proved as a deduction.**
   The closure order lists W8’s sole lower nullity-8 orbit as Iso at `docs/evidence/a5-strata-regularity/README.md:71`. T1 preserves nullity. T3 preserves both closures. If a W8 point mapped into Iso, applying involutive \(D\) again would put the original point in Iso. Thus \(D(W8)=W8\); the claimed gap does not occur.

5. **T5–T7 — supported; computed, not rerun.**
   The exact normal-basis solve is `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:201`. The retained matrix is \(-\sigma\), \(\sigma=(4\,5)(7\,8)\), at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/result.json:316`. T6 checks every upper-triangular entry and binds the N+ chart to `build_slice("N+")` at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:281`. T7 checks both ideal inclusions, not radicals, at lines 316–335. `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/result.json:78` records all four zero normal-form counts.

6. **T8–T9 — retained computations supported; not rerun.**
   The component tests evaluate the 144 relations and both minimal primes at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py:430`. `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/result.json:94` records orders \(2,4,4\) and component degrees \(20\), \(20\cap30\), and \(30\). The labels are intrinsic because the two components have distinct degrees, so an unstated kernel-basis identification is unnecessary.

7. **Transport deduction — proved.**
   `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/README.md:37` gives the complete graph transport. T1–T4 already yield
   \[
   \Gamma_0(N+)=D\Gamma_0(N-).
   \]
   A5-741 is `proved`; A5-366, A5-411, A5-415, A5-447, A5-474, and A5-475 are `proved`. A5-418 and A5-421 remain `survives`, but they are bypassed. A5-741 explicitly states that its characteristic-zero identification does not use A5-421’s outstanding premise at `docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md:111`. A5-724 is merely `certified` and affects the still-partial header/weight identification cell, not A5-742’s weight-slice theorem.

8. **Controls — supported; computed, not rerun.**
   The retained failures appear at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/result.json:184` and `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/result.json:161`. Each fails at its stated predicate. Chi\(_9\) is correctly classified as a projective transport at `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/README.md:68`.

9. **Bookkeeping — supported from the table; ledger command not rerun.**
   The sole incidence transition changes W8→N+ real arcs from `open` to `done` and boundary from `partial` to `done` at `docs/evidence/a5-exceptional-fibers/incidences.tsv:32`. Therefore the prior \(27/0/6\) and \(22/10/1\) totals become \(28/0/5\) and \(23/9/1\), matching `docs/notes/topics/a5-exceptional-fiber-status.md:57`. A5-742 is present as `proved` at `docs/evidence/a5-exceptional-fibers/ledger.tsv:717`.

10. **Gate wiring — functionally supported, not run; type coverage defective.**
    The full gate declares `requires: ["singular"]` and runs `--check` at `ci/gates.json:6759`. The second gate runs `--self-test` normally and under `-O` at `ci/gates.json:6773`. Ruff coverage is present; mypy coverage is the finding above.

## Real structure

**Proved.** \(D\) is both complex-linear on \(\mathbb C^{15}\) and real-linear on the physical real space. For
\[
z_k=u_k+i v_k=y_k+i y_{16+k},
\]
the bit-8 sign of \(k\) equals that of \(16+k\). Hence
\[
D(u+i v)=Du+iDv,
\]
or \((u,v)\mapsto(Du,Dv)\). It mixes neither \(u\) with \(v\) nor real with imaginary parts. Chi\(_{16}\), rather than chi\(_8\), supplies complex conjugation; row A5-734 records that distinction. `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/README.md:12` states the coordinate action.

## Conjectures

- **Hypothesis — chi\(_8\) induces an involution of the full twelve-orbit incidence poset.** Expected pairs are \(N+\leftrightarrow N-\), \(X+\leftrightarrow X-\), and \(V^a+\leftrightarrow V^a-\), with W8, Iso, E8-bar, B9, V, and VB fixed. A single nonzero normal form for any proposed closure pair falsifies it. The cheapest test extends `CLOSURE_PAIRS` over all closures returned by `closure_ideals()`.

- **Hypothesis — chi\(_{12}\) gives a second exact W8 N−→N+ transport.** A5-734 already sends the basepoint under chi\(_{12}\), while chi\(_4\) fixes N− and preserves W8 and Iso in the retained control. A failure of T1, any closure inclusion, or the induced slice map falsifies it. The cheapest test parameterizes the current producer by mask 12 and derives its monomial slice matrix.

- **Hypothesis — the same chi\(_8\) mechanism transports any future E8-bar or Iso real-limit theorem from N− to N+.** A failure to preserve the relevant source closure, rank-open orbit, or reduced germ falsifies it. The cheapest test adds E8-bar to T3 and compares the retained N± E8-bar germs before undertaking new arc work.

## Read-only command evidence

- `git rev-parse HEAD` → `fe681e308ff993bb0ddd9dc18155798c8b418168`.
- `git status --short --branch` → clean branch state.
- `git diff --check origin/main...HEAD` → empty output.
- `git log --reverse origin/main..HEAD` places prediction commit `c57f17af9` before producer commit `f34cbffc0`.
- Python, Singular, provider, network, and cloud commands: `not run`.

