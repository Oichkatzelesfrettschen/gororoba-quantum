# Retained contrast controls

## Observation contracts

Run `python3 -B -W error scripts/retained_contrasts.py` from the repository root. The command reads three
digest-pinned JSON members through the evidence ledger's path and pointer resolver. Its Gram pair shares a
dimension-256 support index and differs by the norm-level policy. Its Kingston interaction uses 65,536 as the
effect scale and 8,192 packed shot vectors per setting as the sampling unit. The anchor and interaction
denominators give eight placements per shot. The projection preserves the recorded interval
[185/65536, 9791/65536]. The command reports the two Gram sources
as incomparable under their retained zero, multiplicity and sampling policies.

The 600 paired Gram differences total -417,102 in units of 0.00001. Xarray 2026.9.0 and DuckDB
2.0.1.dev2611192121 reproduce that sum. Exact Xarray alignment and a DuckDB full outer join reject or expose
a removed sample index. Both still require the domain adapters for artifact identity, zero policy and packed
shot normalization. The pilot keeps the standard-library projection.

## Exact Jordan recurrence

A column step either preserves the kernel or intersects it with a hyperplane that halves its size.
The number of steps that preserve a kernel equals 32 divided by its size. Fourier diagonalization
bounds the even transfer's annihilator by `t^6 product(t-r)` for r in {1, 2, 4, 8, 16, 32}. For a chosen
root r, the filter `product(E-s)` over the other roots leaves only its coefficient. Dividing by
`r^6 product(r-s)` recovers that coefficient using rational arithmetic. The check then compares the whole
count sequence, withholds level 12 from extraction, and uses the direct sign-table census as an independent
control. All six persistent coefficients are nonzero in each bin. Every bin needs one zero factor for an
impulse at level zero. Its minimal recurrence therefore has order seven from level zero and order six from
level one. Signed output distinguishes a complement pair; the absolute defect puts both states in the
same bin.

Run `python3 -B -W error docs/evidence/cd-bracketing-depth/bracketing_depth.py --recurrence` to print the certificate.
The existing bracketing check validates its persistent and startup coefficients.

## Gram root policies and border controls

Run `python3 -B -W error scripts/cd_gram_spacing_controls.py`. Use `--limit 24` for the bounded exploratory
record in [spacing-bounded.json](spacing-bounded.json). The comparison regenerates the retained support indices and evaluates identical supports under
eight combinations of zero, norm and other integer-level policy. Each regenerated index reproduces the
corresponding pinned ratio at its stored precision. The code rejects nonreal roots and roots too close
to an integer exclusion boundary. It compares the exact radical with the
full complex antisymmetric representation. Deleting a coordinate enforces a null singular value in the
odd-dimensional compressed matrix. Restoring that artificial zero after deletion does not recover the
spectrum of the full representation. The retained statistic with the norm level appended remains a
separate observable.

The bounded read compares the first 24 supports from each dimension-256 cohort. All 48 paired
root sets have the same size. The largest matched root difference is below 1e-12. The all-root
mean is 0.5640 in the earlier cohort and 0.5767 in the later cohort. These are exploratory prefixes,
and their difference does not by itself establish a difference in the population means.

The [full record](spacing-full.json) covers 300 earlier and 600 later supports at dimension 256.
Every exact and numerical root count agrees. The largest matched root difference is 1.201e-12.
The eight policies agree on whether every ratio is defined. The matched all-root means are
0.57265849 and 0.57959579 (standard errors 0.00232196 and 0.00181834). The retained compression
with the norm level appended reproduces each all-root ratio within 1.001e-12 for these supports.
The difference between the two all-root cohort means persists under the matched norm policy.
These cohorts consist of different supports and sampling variation remains open.

Half units occur in 29 of 300 earlier supports and 74 of 600 later supports. Standardizing both
groups to the pooled half-unit membership reduces the difference from 0.006937 to 0.005197.
This is a descriptive composition check. It leaves other support differences and sampling
variation open.

The border controls shuffle the border, pair or shuffle the sector blocks, or replace the sector blocks
with norm-matched DIII matrices. The two fold donors differ only for the independent-fold comparison.
The dense comparison uses the retained Gaussian and DIII streams. The repeated support indices are
deterministic. No new random draw enters the calculation. In the bounded read DIII leaf substitution
raises the mean in dimensions 512 and 1,024 by 0.0143 and 0.0171, with descriptive values 0.0062 and
0.0055 computed by the same formula. The one-layer control does not establish a complete explanation of the recursively nested
model.

The full comparison uses 600, 400 and 200 samples at levels 8, 9 and 10. The values are paired
mean changes in the gap ratio. Parentheses give the sample standard deviation of the changes divided
by the square root of the sample count. Cyclic donors reuse samples across indices, so these descriptive
values do not establish sampling uncertainty for the donor-shuffle contrasts.

| Control | 256 | 512 | 1,024 |
|---|---:|---:|---:|
| Replace the empirical border with a different sample's border | 0.00781 (0.00169) | 0.00974 (0.00156) | 0.00768 (0.00158) |
| Make the donor folds independent | -0.00005 (0.00195) | 0.00112 (0.00166) | 0.00038 (0.00172) |
| Replace empirical sector blocks with norm-matched DIII blocks | 0.01901 (0.00201) | 0.01963 (0.00178) | 0.01545 (0.00220) |
| Dense operand minus the DIII control | -0.03584 (0.00197) | -0.04055 (0.00184) | -0.03939 (0.00207) |
| Add half-unit coefficients minus overwriting them | 0.00030 (0.00168) | 0.00000 (0.00114) | -0.00029 (0.00113) |

The predecessor nested-minus-split offsets are 0.00825, 0.01129 and 0.00810. The border
replacement restores most of that scale in the one-layer control. Independent folds alone
have a smaller measured effect, while replacing the empirical leaves overshoots at all three
levels. These interventions isolate candidate mechanisms in a one-layer model. Interactions
in the recursively nested model and the cause of the dense shortfall remain open.

The full replay uses Python 3.14, NumPy 2.5.5, SciPy 1.18.1 and python-flint 0.9.0, with one BLAS
thread per worker. Source SHA-256 bindings are in the projection. Use `--check` with the full
record on the same numeric stack. The ordinary test lane only checks the bounded projection.

The exact half-unit check finds the same reduced matrix for the real and imaginary half units after
removing the e0 row and column. Before removal the two matrices differ in two entries. In the sector basis,
the off-diagonal block before the basis normalization is 2i times the identity at dimensions 16 through 256.

## Kingston placement model

Run `python3 -B -W error scripts/kernel_echo_frames_crossed.py`. The command replays the predecessor
placement report, verifies the hashes of the retained raw publications, and checks their selector
marginals against the collection. The sampling covariance uses the joined packed shot vectors and the
Jacobian of the kernel ratio. The model fits separate placement variances for the fixed and random
preparations, plus frame and residual components. It reports nominal profile intervals and repeats the
fit after leaving out each placement. Four fixed optimizer starts must agree on the attained likelihood
within 1e-6. The five placements limit the precision of the variance estimates. The model treats placement
effects for the two preparation forms as independent random intercepts. Shared effects and variation
in the response to echo across placements remain open. Conditional intervals describe the fitted
model with its estimated covariance.

The fit estimates placement variance at 0.614 with the fixed form and 0.0131 with random frames.
Their nominal profile intervals are [0.164, 3.944] and [0, 0.206]. The matched predecessor's spreads describe observed
values, including counting uncertainty. The crossed estimates describe variance components under the fitted
model and preserve the broad uncertainty from only five placements. Frame variance reaches the boundary
at zero, with nominal upper limit 0.051.

The retained run uses one published timing window. A binary shot-array index does not establish
a wall-clock time for pyGSTi stability analysis. The November 30 Kingston case also requires matching
placement, routing and compiled circuits across its own epochs. Its circuit family differs from the
five-placement echo case. No spectral drift interval follows from pooling those jobs.
