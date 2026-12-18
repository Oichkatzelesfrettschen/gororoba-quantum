# Review record: remote-crop ePSF templates (gororoba-quantum PR 1305)

Tier T3 (`workspace/review_tier.py`: 518 changed lines). Reviewed head c718269e7
on one brief, kept with the raw reports in the ignored local review directory
because it names local paths. Readers: `codex` gpt-6.2-sol at high,
`agy` gemini-4-neon-high through the adversarial run script (exit 0, tree
unchanged), and `opencode-go/subq-savant-1.4-free#high` added by the owner
through the question tool. Savant could not read the workspace guides outside
the checkout and read the repository guide alone.
| Finding | Readers | Disposition |
|---|---|---|
| Crop-to-crop agreement bounds nothing: identical one-pixel crops agree while a field kernel at another pixel returns -1/120 | codex, agy, Savant | Survives. `stability` and the counterexample test land in b010c4873; the field gate on bin masks lands in the design at 1ad8381d3, with crop-gate and field-gate support fixed per bin after the Advisor read. |
| The nearest pair lies on one contour of a column-plus-row gradient | codex, agy, Savant | Survives. Fixed in b010c4873: `remote_crops` places crops symmetrically about the field; test `test_bracketing_crops_see_a_gradient_the_lower_left_pair_misses`. |
| The per-exposure prediction ignores intrabin motion and binning | codex, agy | Survives. Fixed in the design: an injection-only reference runs the binned injected-minus-original images through the unchanged B1 pipeline. |
| "Before any flux" misstates when the template term exists | codex | Survives. Fixed in the design: crop gate before field flux, field gate after the star fit and before scores. |
| `cross_responses` omits the fit's 60-pixel and half-energy cuts and takes one mask | codex, agy, Savant | Survives. Fixed in b010c4873: NaN on unadmitted support, per-exposure masks; test against `fit_patch` returning None. |
| Flooring diverges from the fit's signed sampling | agy, Savant | Survives. Fixed in b010c4873: `floor` keyword, signed for prediction, floored for injection. |
| Stability passes on one valid exposure while injection needs all | codex, agy | Survives. Fixed in b010c4873: every exposure needs kernels and admitted support. |
| Symmetric test grid hides a transpose; one repeated grid hides cadence errors | codex, agy | Survives. Fixed in b010c4873: asymmetric distinct grids against a map_coordinates oracle. |
| Grids join images by position alone | codex, agy | Survives. Fixed in b010c4873: required cadence identifiers, equal and unique. |
| One nonfinite node, used or not, invalidates an exposure; errstate hid it | codex, agy, Savant | Survives. Fixed in b010c4873 as an explicit whole-grid rule with its test. |
| Grid shape validated after placement; unreachable length branch | agy | Survives. Fixed in b010c4873. |
| Finite inputs can overflow the kernel sum | codex | Survives. Fixed in 46e4d8bdf. |
| `remote_crops` assumes equal crop and field width; rejects numpy integers | Savant | Survives. Fixed: crops take the field width; integral types accepted, booleans rejected. |
| Grid anchor, sector order and sky-overlap exclusions unfrozen | codex, agy | Survives. Fixed in the design and toml. |
| The registration ceiling biases density matching; earlier fields met it in 0, 0, 1, 0 and 3 of 4 | codex, agy, Savant | Survives as a design risk. Both rankings are committed; a sector withholds below median density ratio 0.75 or outside a factor of two in G 10 to 14 count. |
| Transfer from non-target to target CCDs is untested | codex, agy, Savant | Boundary. A pass qualifies non-target CCDs only; target transfer needs its own check. |
| Crop registration couples crop and field | Savant | Boundary. Crops fit on the exposure WCS without a separate translation; the field gate measures any relative centroid offset. |
| Saturation bleed crosses an 11-pixel gap | agy | Boundary. The mask dilation is 7 rows, below the gap, but physical bleed from a saturated star can run farther along a column. The empty pixel and source-ID intersection rule and the field gate bound its effect on the field; the dilation length is unchanged. |
| Prediction 1 (18 of 20) contradicts the 20-of-20 decision | agy, Savant | Survives. Fixed: prediction 1 forecasts all 20. |
| Prediction 4 and crop exclusions missing from the toml; digest field unnamed | codex, agy, Savant | Survives. Fixed in the toml; both digests recomputed and equal. |
| "The model that failed" and "zero isolated" overstate scope | codex, agy | Survives. Fixed: the failure names the bounded refit, and the count names the 20 reference projections. |
| Independence stated as fact | agy | Survives. Fixed: the bracketing argument carries `Hypothesis:`. |
| Only `remote_crops` typed | agy | Survives. Fixed: every function is annotated and mypy checks the bodies. |
| `inject_remote_template` validates `mask` and leaves it unused | agy, Savant | Boundary. The argument keeps parity with `inject_moving_source`; detector masks and saturation apply downstream to the injected images, as the docstring states. |
| `template_star_counts` is empty | agy, Savant | Boundary. The remote kernel uses no template stars; the crop fits record their own star counts. |
| Crops share the estimator, flux-ratio formula, WCS and exposure systematics with the field | agy | Boundary. Fixed in the design's scope: injection response measures loss relative to the shared estimator, not fidelity to the true PSF. |
| PSF wings beyond the 11 by 11 aperture | Savant | Boundary. The predecessor defines flux as aperture flux on 11 by 11 for both fit and injection; wing flux lies outside both. |
| The 1e-14 tolerances are platform-sensitive | Savant | Survives. Fixed: 1e-13. |
| The sign-pattern assertion is stronger than rejection needs | Savant | Fixed by replacement: the bracketing and counterexample tests assert gate outcomes. |
| Query chronology needs a dated inventory | codex | Survives. Fixed in the design: queries carry UTC times in the committed candidate table. |
| Record the pixel and contributing source-ID intersections between field and crops | codex | Survives. Fixed in the design: both intersections must be empty. |
| Passive voice in the design | agy | Survives. Fixed where the design states a rule. |

Advisor, read last on 1ad8381d3, held the freeze on five design points, each fixed in the following commit: one support per gate (crop gate on the full aperture before field flux, field gate on bin masks after the star fit); the bin cadence of the star fit against per-exposure injection (each exposure takes its bin's crop grid at its own phase); signed kernels in the gates against the floored kernel in the template term; a bracketing pair as a field-eligibility condition before ranking; and a feasibility forecast (prediction 0) for a ceiling that could only withhold. It also named the scope sentence on the shared estimator and the missing record rows above.

Validation on the compute workstation, Python 3.14.7 with the pinned requirements: `ci/pinned_tool.py` ruff check, format and mypy exit 0; pytest on the four TESS test files, 42 passed, exit 0; `scripts/check_markdown_links.py` resolves every link. The final head and its run appear in the pull request.

Hosted Codex round on 5470e87e4, requested once through
`scripts/codex_review_request.sh`: one P1 finding. The test fixtures built
ePSF grids in serial loops, against the process-pool rule of
`gororoba_quantum/parallel.py`. Survives. Fixed in d60196287: `_distinct` and
`_gradient_kernels` map through `parallel.ordered_map`; the four TESS test
files pass, 42 tests, and all ten hosted checks pass on d60196287. The pull
request merged at 8c9a1f4f9 on the owner's word.
