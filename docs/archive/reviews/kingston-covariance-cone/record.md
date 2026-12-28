# Kingston covariance-cone review

Tier T3. The change adds nonconvex restricted likelihood fitting, cone
boundary acceptance and conditional bootstrap calibration for existing
packed-shot observations. The briefs challenge the objective, covariance
gradient, starts, embedding and simulation threshold. Review inputs
contain the public analysis code and its targeted tests.

Gemini 4 Neon high read d3408d367 and returned fix first. Commit 84463b28c
resolves its findings.

| Finding | Disposition |
|---|---|
| Nonfinite, negative or primal-infeasible certificates | Check finite score and objective, nonnegative residuals and primal cone membership. Calibrate on nonfinite and negative-variance mutations. |
| Invalid shape, design and shot covariance | Verify finite inputs, integer design coordinates, symmetry, positive semidefiniteness and design rank before fitting. |
| Block complementarity cancellation | Use the Frobenius norm of the product. The test rejects a cancellation witness. |
| Lone-start certification and NaN ordering | Require two distinct certified origins and agreement. Exclude nonfinite losses from candidate selection and retain individual start failures. |
| Diagonal-fit threshold mismatch | Recompute the observed statistic under the same assumed covariance used by each scenario. |
| Boundary trial and failure propagation | Anchor a failed SLSQP trial above a feasible starting objective. Backtrack over singular projected trials. Record numerical failure per start, and propagate structural input errors. |
| Weak numerical envelope and nesting | Retain the evaluated embedded null and compare the observed lower candidate envelope with each draw's upper candidate envelope. The envelope concerns explored candidates. |
| Seed and source provenance, tests | Use the repository seed parser, bind the replay and acquisition index and add finite-difference, recovery, malformed-input and calibration checks. The targeted seed scanner finds zero unaccounted literals and zero plain flags. |

Antigravity Sonnet high read 84463b28c and found that multiplying the outcome
units could make all starts appear stationary. Commit f75d3c59f normalizes
the fixed-design residual and shot covariance using a common outcome scale.
Multiplying the scale changes both restricted objectives by the same
log-scale constant. The gain stays invariant. Components return in the
original squared units. The unit-regression covers scales 0.0001 and
10,000, and the fixture includes two random frame identities. Covariance
admission uses a relative positive-semidefinite tolerance. The CLI rejects
a seed without a simulation. The literal in the counting test reaches a
stub estimator. The seed scanner verifies both touched sources.

The certificate covers stationary candidates. Start agreement addresses
the numerical ambiguity among the starts tried. The per-scenario binomial
limit applies to the named plug-in nuisance settings. Reusing normal
vectors makes the stress contrasts paired. Global
optimization and physical drift require separate evidence.

Workstation verification with warnings as errors passes the 19 targeted
tests, pinned Ruff format and lint, and mypy. The retained replay reproduces
48.74458830708991 with zero embedding error. The full shot-covariance
threshold is 48.74458830634683. The diagonal-fit threshold is
48.921762726650286. All four 64-draw scenarios retain zero unresolved
draws and zero possible exceedances. The per-scenario one-sided limit
is 0.045730 rounded upward. The full workflow on base 4c6c55528 passes.

The hosted Codex review of caf5cf3a4 required dispatch of the independent
SLSQP starts and a documentation map link. The starts now go through the
ordered process map; draw workers reuse its serial nested-worker policy.
The review index links this record. The observed output agrees across
one and six workers.
