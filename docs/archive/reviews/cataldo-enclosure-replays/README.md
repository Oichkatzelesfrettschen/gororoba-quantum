# Cataldo replay and transfer review

The [brief](brief.md) covers the T3 gate, registry, transfer bound and
plan changes at `b595b72a4cb3ab825372b91a993defc36896bfca`. The review
uses the [evidence index](../../../evidence/cataldo-stability-continuation/README.md),
the producer, tests, selected registry and gate changes and the mathematical
inputs. The in-session review precedes the independent report. Neon high
and the Sonnet high fallback returned quota refusals without reports.

## In-session review

The three positive controls read the runner bytes and apply the historical
checks separately. Empty, truncated and whitespace-extended copies each
fail for all three records. The synthetic partition, disjoint center,
failed box, growth floor and bracket mutations isolate individual checks.
The registry pins the originals independently. A valid-looking edited
original therefore still loses its registry digest.

The Riccati producer measures the polynomial radius from L_center.
The additional error radius bounds the distance to the solution. Each
intersection test squares the center distance and the sum of these radii
as rational numbers. Intersections establish compatibility only. The
historical comparison uses two endpoints per box and 14 tracked rows.
The explicit 138 and 144 cardinalities match the agreed subdivision.

The transfer comparison uses the two ordered integrations of a power,
giving the product of consecutive integers. At C = 10 the gamma argument
equals minus two while the regular solution has positive slope. On the
positive real axis the strict Wronskian sign rules out simultaneous
vanishing of the projected regular coordinate. The threshold argument
uses the common Coulomb basis at fixed radius. A basis absorbing the
zero-energy residual changes that projection.

The plan receipt distinguishes the literal radii and stored point from
the exact global classification. The rectangle obstruction concerns
a root tending to zero and a fixed positive edge. It cannot exclude a
contour shifted with stiffness or give algebraic multiplicities.

## Replay evidence

CPython 3.14.7, python-flint 0.9.0 and NumPy 2.5.4 run on the native
AVX2 path. The runner image supplies the library and interpreter builds.
The initial image write with three workers took 11,890 seconds under load.
The independent host timing wrapper terminated before completion.
The producer still wrote a complete record. Its SHA-256 is
`5cc8274174f356c58f6c862d36d2df09c93648f9f33b87d0d4b470fb6ed147c9`.
The host and image bytes differ even on the same CPU. The first differing
anchor error reads 3.6838568837914837e-5 on the host and
3.683856883791489e-5 in the image. The comparison against the original
and the comparison between builds both pass for all 302 disks.

The 138 initial boxes yield 144 final boxes. The maximum relative
bounds are 9.920140481093415e-5 at 2000 and 8.832347231524246e-6 at 400.
The maximum among 14 tracked integrations is 4.800877129611891e-7.
The image rebuild took 2,639 seconds with five workers for the three
records together. All three byte comparisons pass. Reproduce them with

```sh
sh ci/runner_image.sh sh -c '
set -eu
export GOROROBA_WORKERS=5
for name in outer-tail-riccati threshold-wronskian tangential-sweep; do
    "$PYTHON" -B -W error scripts/cataldo_stability_replay.py --check "$name-replay.json"
done'
```

The three producer self-tests and outer_connection.py pass in the image.
The host gate launcher lacks the new Astropy 8.0.3 pin. The pinned image
runs the commands directly. Forty-five targeted tests pass after calibration with the host CI
interpreter. The registry validates 393 claims and 678 acquisitions.
Its mutation self-test passes. The plan tracker and runner ledger pass.

The registry check on main at `071f0e40a` failed after `ef3a593d1` added
20 runs to exposure.json. The old 34 runs remain an exact prefix and
every other field matches. The exposure producer verifies 54 runs and
four readout controls. Only the four evidence digests change for those
claims.

## Independent review and reconciliation

Muse Ember 1.1 Free on OpenCode Go filled the independent seat after
the quota refusals. The review used the same public packet. The controls
file counted three separate byte mutations per real record. The fixture
suite measures field mutations independently.

| Finding | Disposition |
|---|---|
| Inflated disk with displaced center | Accepted. Increasing the real component by 15 and both radii to 10 passed the old historical comparator. Commit `ca791b8d8` checks the exact center, polynomial radius, midpoint and absolute lower bound against the original across all 302 disks. It checks the error against the product of the stored lower and relative bounds as rationals. This last check uses the producer's upward margin. |
| Stale endpoint maximum | Accepted. A maximum of 999 passed the old historical comparator. The fix checks both endpoint labels, radii, argmax boxes and maxima against the rows. Tracked deltas, intermediate halving diagnostics and anchor errors remain outside the historical equivalence claim. The runner checks all their bytes. |
| Sweep value and floor | Partial. Both generations must clear 9/16. The historical contract covers the profiles, solver, grid, verdicts and floor. It supplies no cross-platform eigenvalue tolerance. Adding one after observing the difference would require an independent calibration. |
| Common Wronskian mutation | Accepted. The gate checks the rational bracket against the published limits, orientation and one disk zero, in addition to the cross-version equality. Real exclusion data remain subject to full equality and the registry digest. |
| Input pin checks | Boundary. The plan and registry validators bind original evidence and inputs. The runner ledger binds successors. The replay verifies regeneration. A coordinated change to all authorities requires review of the diff. Duplicating digests inside the comparator would add another editable authority. |
| Mutation coverage | Accepted. The fixtures now cover inflated and inconsistent bounds, endpoint summaries, tracked coordinates, profile fields, both growth floors and corruption of a common disk count. |
| Exposure and plan evidence | Verified separately. The prefix check and exposure replay above justify the four digest updates. The transfer predictions at `bbf6c6d14` precede `2cb972dc2`. The receipt binds its proof and stop reports at `3127d144c`. The tracker verifies their digests and dependency. |
| Radius five and gamma zero | Partial. The first term at five is at least (1033/72)/10 since the amplitude constant exceeds one. The script checks this lower bound. The gamma argument is analytic. Substitution gives minus two with nonzero slope 2/3. Twice the order lies strictly between five and six, so the other factors stay finite and nonzero. |
| Endpoint digits | Accepted as a scope clarification. The scripted test needs only 0.0042. Direct subtraction of the rational upper endpoint gives 105/32 minus 11259763227441/3435973836800, greater than 0.0042276 by cross multiplication. |
| Scope of the comparison | The Whittaker estimate and zero-frequency continuity use analytic arguments. The arithmetic checks support the inequalities and endpoint exclusions. The common-basis obstruction leaves a subtracted formulation open. |
