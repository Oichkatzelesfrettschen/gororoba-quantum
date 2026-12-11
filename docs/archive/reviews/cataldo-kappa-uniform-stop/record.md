# Review record: stop report of the outer data uniform in kappa

Change: docs/evidence/cataldo-stability-continuation/kappa-uniform-stop-report.md with whittaker_kernel_refine.py,
whittaker-kernel-refine.json, whittaker_kernel_limit.py, whittaker-kernel-limit.json and the evidence README. Tier T3
(workspace/review_tier.py: over 300 lines; hard numerics). Readers on head 99c42238e, one brief, read-only: codex
gpt-6.2-sol at high effort and agy gemini-4-neon-high (exit 0 each). The raw reports stay in the ignored local review
directory.

## Findings and outcomes

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | codex 1, agy 2 | Item 5 needs more than continuity in kappa: the implicit-function theorem acts on the half-sheet F+ in lambda = s^2 (C^2, mu > 2) under H1 and H2; a Newton-Kantorovich radius needs enclosed Q, P and derivatives, H1 and H4, and the g remainder; the Hurwitz route needs its own conditions | survives; obstruction 5 rewritten from threshold-expansion.md and finite-part-form-index.md, the claim that the implicit function lives in kappa withdrawn |
| 2 | codex 2, agy 1 | d_rho K = -(W(t) / W(rho))^2 is dimensionless, so u' / u needs a separate bound c_1, not the bound on K | survives; obstruction 2 states the identity (whittaker-tail-comparison.md) and the Riccati route to c_1 <= 1 |
| 3 | codex 1, agy 3 | Item 2 also needs the inward leg from rho_b and the extraction of epsilon(kappa) in B/A; a contraction of one half bounds abs(h) only by exp(1/2) - 1 | survives; obstructions 1 and 3 carry both |
| 4 | agy 6 | Direct ball evaluation of acb.hypgeom_u fails at small abs(z) (measured in whittaker-tail-comparison.md), contradicting "a box enclosure follows" | survives; obstruction 4 cites the measurement and names point evaluations with Taylor-model boxes; both DLMF identities written out |
| 5 | codex 3, agy 5 | K3 passes as a maximum over rho; the single row rho = 400, abs(kappa) = 1e-2 reads 1.09224; K1's lower end rounds 1.2466886 up | survives; the results table states the aggregation, the row and the rounding; the predictions keep their committed text |
| 6 | codex 4, agy 7 | The lead's ranges round inward (3.8729 > 3.87, 1.24539 < 1.2454) | survives; outward ranges [3.7947, 3.8729] and [1.24539, 1.24690] over the eleven rows |
| 7 | codex 5, agy 8 | The k = 0 reduction holds for y = abs(kappa) rho -> 0 at fixed angle; y >= y_0 and the angle need their own arguments; mu-growth holds on the imaginary axis only | survives; the lead and its check state the scope; the k = 0 check (whittaker_kernel_limit.py, run on the committed falsifier) gives 1.24709 at x = 3.8265 and confirms codex's closed form x abs(I_mu(i x) K_mu(i x)) to 5.1e-37 |
| 8 | agy 4 | whittaker_kernel_refine.py reached parallel.py through the import side effect of whittaker_kernel_explore.py | survives; 1f204101e sets the path directly, and its rerun writes the record byte for byte |
| 9 | codex 6, agy 9 | The 7 ms figure is a point evaluation in mpmath, not a box cost; the next-step heading pointed at a completed run | survives; "Cost basis" labels both timings as point evaluations; the run section is renamed and a closing "Next discriminating steps" added |
| 10 | agy 10 | "The successor row", bare ordinals and labels | survives; the status names the plan step and its acceptance with a link, and items carry their titles |
| 11 | agy 11, codex 6 | Negative and self-referential phrasing | survives in part: the obstruction headings and the reading sentences are rewritten; "has not been sampled" and "stays unproved" keep plain negation for an absence that is the fact |

Claims 2 (same kernel, grid containment) and 3 (predictions committed in 255b1f6c6 before the record in 99c42238e)
hold for both readers. Claim 7 (no private facts, links resolve) holds.

## Not read by a reader

The revision commits after 99c42238e: 1f204101e (k = 0 check script, refine import path), 5d47cb897 (rewritten stop
report, limit record, this record) and cfe68e84b (plan step even-branch-count-and-identity closed on its stop reports,
successor step even-branch-certificates, on the owner's choice). The Advisor reads them last.
