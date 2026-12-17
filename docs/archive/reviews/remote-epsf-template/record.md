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
| Crop-to-crop agreement bounds nothing: identical one-pixel crops agree while a field kernel at another pixel returns -1/120 | codex, agy, Savant | Survives. Fixed in b010c4873: a field gate compares the field B1 kernel with the injected crop on the bin masks; test `test_crop_agreement_alone_does_not_bound_field_response`. |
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
| Saturation bleed crosses an 11-pixel gap | agy | Refuted for bleed from inside a crop: the dilation is 7 rows, below 11. A star outside both crops can affect both; the field gate covers the effect on the field. |
| Prediction 1 (18 of 20) contradicts the 20-of-20 decision | agy, Savant | Survives. Fixed: prediction 1 forecasts all 20. |
| Prediction 4 and crop exclusions missing from the toml; digest field unnamed | codex, agy, Savant | Survives. Fixed in the toml; both digests recomputed and equal. |
| "The model that failed" and "zero isolated" overstate scope | codex, agy | Survives. Fixed: the failure names the bounded refit, and the count names the 20 reference projections. |
| Independence stated as fact | agy | Survives. Fixed: the bracketing argument carries `Hypothesis:`. |
| Only `remote_crops` typed | agy | Survives. Fixed: every function is annotated and mypy checks the bodies. |

Validation after the fixes at 46e4d8bdf on the compute workstation:
`ci/pinned_tool.py` ruff check, format and mypy exit 0; pytest on the four
TESS test files, 42 passed, exit 0; `scripts/check_markdown_links.py` resolves
2091 files.
