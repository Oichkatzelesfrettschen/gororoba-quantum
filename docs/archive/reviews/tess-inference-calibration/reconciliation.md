# Direction and selection review

The [brief](brief.md) covers the numerical change at tier T3. The
initial assessment at 05:52 UTC on December 28, 2026 records three
limits before the independent reports. The fitted covariance misses
the disk target. The selection schedule and opened archive cannot
qualify an independent survey. A different spacecraft table changes
the input digest. The matching table reproduces the observer record.

Gemini Neon high, Iceman, Nemotron Lightning and Flint time out.
Lightning tries a local test that fails to import the module and checks
a matrix identity. The designated test environment supplies the test
counts. DeepSeek Flash, Muse Ember and Big Pickle return quota errors.
The public trial route reaches the output limit on Nemotron Super VL.
Nemotron 3 Nano Omni reads f8ca01d6f and asks to replace the spatial
weights with identity. The [regression](../../../../tests/test_tess_inference_calibration.py)
at 6cd2873f7 checks this objection. It compares the fitted covariance
with direct precision weighting after eliminating the background.
All 34 targeted tests pass. The two new replay checks in the
[measurement record](../../../evidence/tess-tglc-star-model/inference-calibration/RESULT.md)
also pass.

On the resolved head, Hy4 and MiMo report exhausted free usage. The
headless Vibe catalog lacks a free entry. Grok high reports hook errors
and times out. Beam Contributor high reads 6cd2873f7 and recommends
proceeding. The acting review applies the Advisor checklist. The
inventory accounts for all eight claims and the disposition check
passes. The ruling covers the bounded experiments. The two reports
share the same original measurements.

| ID | Ruling | Evidence | Disposition |
|---|---|---|---|
| F1 | falsified | For C = L Lᵀ, L⁻¹ C L⁻ᵀ = I. The independent spatial precision and end-to-end covariance checks both pass on 6cd2873f7. | Retain the Cholesky solve and guard against its removal. |
| F2 | confirmed | The circle covers 45 of 100 with fitted residuals against 57 from input noise and 69 with a Gaussian kernel. | Report the rejection and keep production fits unchanged. |
| F3 | confirmed | One site is unavailable and the season test reuses opened photometry. | Restrict the report to local rankings and photometric transfer. |
| F4 | confirmed | Changing only the observer vectors changes the file digest in the replay. | Use the exact archived table and verify the whole JSON. |
| F5 | confirmed | The independent covariance check on 6cd2873f7 evaluates the full fit with nonidentity spatial noise. | Keep the implementation. |
| F6 | falsified | For whitening W and c = W1, the factor I − ccᵀ/(cᵀc) is symmetric and idempotent. The product with W has the stated profiled Gram matrix. | Describe the projection as orthogonal in whitened coordinates. |
| F7 | confirmed | A changed producer raises the expected ValueError before import on 6cd2873f7. Both recognized versions match. | Keep the two digest checks. |
| F8 | confirmed | The strict ordered zip preserves job labels and the serial and parallel forecasts match byte for byte. | Keep the worker dispatch. |
## New findings
None.
VERDICT: proceed
