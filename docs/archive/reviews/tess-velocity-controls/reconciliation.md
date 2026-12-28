# Signed motion and control review

The [brief](brief.md) covers the frozen velocity comparison, geometry
and control checks against e3a9be444. The acting assessment at 17:56 UTC
on 2026-12-28 precedes the independent reports. The change takes T3 for
hard numerics, parallel projection and more than 300 lines.

Neon High times out at eight minutes without findings. Low remaining
weekly quota on the alternative subscription route leads to OpenCode
Zen free. DeepSeek Flash, Muse Ember and Hy4 Flash report free limits.
The Iceman route rejects the high variant and retries at its default.
The first hosted spelling check rejects eight British variants of
center. The local variable rename in 1fa0e729a preserves the moving
site table and projection table byte for byte. The other checks pass.

The initial device test covers six modules, 161 passes and eight
subtests with 28 audit cases deselected. The 17 velocity tests run
separately including their audits. The standalone package-only type
command omits the composed-limit source and reports two fixture
errors. The configured types lane includes it and passes 1,898 files.
The geometry table agrees for one and three workers. The blind run
takes 1,155 seconds from the input checks through both detectors on
a GeForce RTX 4090 Laptop GPU. This timing includes two zero replays
and does not measure a hardware speedup.

The second OpenCode routes through Nemotron Lightning, Flint and
MiMo Flash report free limits. The public NVIDIA catalog supplies
Nemotron 3.5 Super VL 120B with the fix diff, code, report, counts
and a compact site and geometry join. The first reader requests
fixes. The second reader confirms the resolved comparison. Both
reviews use public material. The acting review reconciles each
finding against the source.

The final six-module run has 161 device-enabled passes and eight
subtests. The separate audit run adds 29 passes and 15 subtests.
All 18 velocity tests pass together, including the new output check.
On the resolved driver, the ordinary and per-shell peak tables
match both original moving runs byte for byte at core (0, 0) on
camera 1 CCD 4 and core (7, 1) on camera 3 CCD 2 respectively.

| Reader | Revision | Brief SHA-256 |
|---|---|---|
| Zen Iceman free | 0e4ed91a5929be51a405aae74ae23a2cd114ec4f | 6332dd91eea0be7f732b27952638f409b6d0961211590cad1eb22332b391cc86 |
| NVIDIA Nemotron | 07a24d1b2a8633fa616eb4b5c3dd1e79ba6cabbc | 2da04434be22bdc8df12ab6f1adc5e1d5247729fe920796fa56b359a93f9fec8 |

F1 through F4 come from the acting review, F5 from the spelling check,
F6 and F7 from Iceman and F8 through F14 from Nemotron.

| ID | Ruling | Evidence | Disposition |
|---|---|---|---|
| F1 | confirmed | The rank of the field maximum is 7 of 20 on camera 1 CCD 4. Its spatial rank is 2 and the observed tail exceeds all 19 controls. | Keep the 5% family threshold open. The report and tests in 0e4ed91a5 distinguish both statistics. |
| F2 | confirmed | Masking gains four and loses two at the same 16 clear locations at 0.26. The masked ring gains two and loses three. | Keep the pairs separate and retain the power limit in 0e4ed91a5. |
| F3 | confirmed | At each of the 64 fast 80 au sites the same-place sign reversal tests geometry. Sixty westward paths fit and zero eastward paths fit. | 77a6ade1a retains both assignments. Only the original assignment has images. |
| F4 | confirmed | Before the entry guard a forward call could silently ignore a rate table. The new test rejects it before input access. | Fixed in 77a6ade1a. Restore field settings on exit. |
| F5 | confirmed | The first spelling run reports eight identifiers. | Fixed in 1fa0e729a. Recomputed projections and paths reproduce byte for byte. |
| F6 | confirmed | The prior script counted midpoint errors as described but its header did not say so. Column 1965, row 473 accounts for the entire difference. | Fixed in 07a24d1b2. Print wrong_strict and wrong_midpoint together. The retained counts stand. |
| F7 | confirmed | The output test fails on the old header and passes with the two labels. | Fixed in 07a24d1b2. Enforce 18 and 19 in the affected group and 92 and 93 overall. |
| F8 | confirmed | The resolved summary and output regression reproduce 18 versus 19 at +18 on camera 3 CCD 2 and totals 92 versus 93. | Keep both labels. |
| F9 | confirmed | At rates of magnitude 6 and 18 the strict comparisons are 42 to 31 and 124 to 102. Midpoint excess on the first detector is zero at both. | Retain the failed strict prediction. |
| F10 | confirmed | Only 161 of 163 eligible bins pass at column 1965, row 473. Neither shell nor bank admits a full path there. | Keep it among midpoint hits alone. |
| F11 | confirmed | Four trials per joint cell and 64 per signed rate. The cuts are 7.5205 and 7.1591. The 32 and 15 unlisted sites remain misses. Unplanted matches total zero. | Keep the detector-specific common cut and the original denominators. |
| F12 | confirmed | The geometry join gives five and fifteen strict hits with an impossible true-shell path. Seventy-two more have a geometric alternative before deduplication. | Keep the distinction between possible and selected. |
| F13 | confirmed | The within-core assignment couples all axes. Across the detector each factor and distance pair occurs four times at each rate. Equal totals hide 21 gains and 21 losses. | Limit confounding with flux and distance to the within-core comparison. The site effect remains. |
| F14 | confirmed | All 94 exterior recoveries have the predicted sign. Changing locations changes the background. The conditional controls share the observed spectrum. | Preserve the joint calibration and independent-position requirements. |
## New findings
None.
VERDICT: proceed

## Hosted review

The single hosted round on 03f2086d1 identifies serial reconstruction
of the independent pairs. Each worker now receives the detector
identifier, original WCS header, timing and paired listings explicitly.
The shared ordered process pool keeps the site order. Each worker
builds the WCS locally, caches a single header and restores its prior
field settings after every pair. The geometric projection also uses
the shared pool, with a core as the unit of work. GPU scoring retains
one prefetch thread and one device owner.

At one and three workers respectively the two-detector extraction
takes about 3 and 4 seconds and the geometry calculation takes 102
and 40 seconds. These are single runs with one-second timestamps,
one thread per math library and a memory cap of 8 GiB. The complete
512-site and 512-geometry tables agree byte for byte with their
originals at both settings. The three-worker sign reversal also
matches all 512 original rows. The 19 velocity tests include a fresh
worker settings regression on the second detector.
