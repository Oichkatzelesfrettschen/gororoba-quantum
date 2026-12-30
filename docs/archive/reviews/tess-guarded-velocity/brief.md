# TESS velocity and orbit checks

Review base 380d1e4407ea6e589feb38e0f28481b7f3151bb6.
The first pass examines 59e79657daceba515de9642d182459e832db2b8b.
The next pass examines cee4211f73862ead0245afd25c864a6fc667c68b.

Examine the diff and [two schedules](../../../evidence/tess-tglc-star-model/survey-response/GUARDED_VELOCITY.md)
in a clean checkout. Recount all scheduled trials, including vetoes.
Check whether injected truth can affect selection, whether half-pixel
rounding changes the support, and whether the calibration controls share
the target geometry. Check the median with signed zeros, missing data
and noncontiguous arrays. Trace the actual orbit consumer through its
import chain. Identify a test that could pass with the wrong dependency.
Use read-only source and JSON checks. Report each issue with severity,
location, falsifier and decisive check.

The next pass also examines the observer path restoration and common
control bins. Try to reproduce the five objections to the original
execution coverage, missing rows, first-cohort schema, alternate
calibration check and missing-engine fixture on the revised head.

The fixed text packet for the replacement reader contains the complete
replay, the two changed test files, the median diff, the method and
relevant fit, rank and bank functions. It omits the images and large
JSON records. Its SHA256 is
`d61b85dd988133f54c6e49438718e438da9ad81015011958783b4799b81c7b7e`.
