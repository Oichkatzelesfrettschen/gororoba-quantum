# Review record: stop report of the outer data uniform in kappa

Change: docs/evidence/cataldo-stability-continuation/kappa-uniform-stop-report.md with whittaker_kernel_refine.py,
whittaker-kernel-refine.json, whittaker_kernel_limit.py, whittaker-kernel-limit.json and the evidence README. Tier T3
(workspace/review_tier.py: over 300 lines; hard numerics). Readers on head 99c42238e, one brief, read-only: codex
gpt-6.2-sol at high effort and agy gemini-4-neon-high (exit 0 each). The raw reports stay in the ignored local review
directory.

## Findings and outcomes

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | codex 1, agy 2 | Item 5 needs more than continuity in kappa: the implicit-function theorem acts on the half-sheet F+ in lambda = s^2 (C^2, mu > 2) under H1 and H2; a Newton-Kantorovich radius needs enclosed Q, P and derivatives, H1 and H4, and the g remainder; the Hurwitz route needs its own conditions | survives; obstruction 4 (item 5) rewritten from threshold-expansion.md and finite-part-form-index.md, the claim that the implicit function lives in kappa withdrawn |
| 2 | codex 2, agy 1 | d_rho K = -(W(t) / W(rho))^2 is dimensionless, so u' / u needs a separate bound c_1, not the bound on K | survives, and the Advisor sharpened it (below): obstruction 1 now rests on c_1 alone, from the same identity (whittaker-tail-comparison.md) |
| 3 | codex 1, agy 3 | Item 2 also needs the inward leg from rho_b and the extraction of epsilon(kappa) in B/A; a contraction of one half bounds abs(h) only by exp(1/2) - 1 | survives; obstructions 1 and 3 carry both |
| 4 | agy 6 | Direct ball evaluation of acb.hypgeom_u fails at small abs(z) (measured in whittaker-tail-comparison.md), contradicting "a box enclosure follows" | survives; obstruction 3 cites the measurement and names point evaluations with Taylor-model boxes; both DLMF identities written out |
| 5 | codex 3, agy 5 | K3 passes as a maximum over rho; the single row rho = 400, abs(kappa) = 1e-2 reads 1.09224; K1's lower end rounds 1.2466886 up | survives; the results table states the aggregation, the row and the rounding; the predictions keep their committed text |
| 6 | codex 4, agy 7 | The lead's ranges round inward (3.8729 > 3.87, 1.24539 < 1.2454) | survives; outward ranges [3.7947, 3.8729] and [1.24539, 1.24690] over the eleven rows |
| 7 | codex 5, agy 8 | The k = 0 reduction holds for y = abs(kappa) rho -> 0 at fixed angle; y >= y_0 and the angle need their own arguments; mu-growth holds on the imaginary axis only | survives; the lead and its check state the scope; the k = 0 check (whittaker_kernel_limit.py, run on the committed falsifier) gives 1.24709 at x = 3.8265 and confirms codex's closed form x abs(I_mu(i x) K_mu(i x)) to 5.1e-37 |
| 8 | agy 4 | whittaker_kernel_refine.py reached parallel.py through the import side effect of whittaker_kernel_explore.py | survives; 1f204101e sets the path directly, and its rerun writes the record byte for byte |
| 9 | codex 6, agy 9 | The 7 ms figure is a point evaluation in mpmath, not a box cost; the next-step heading pointed at a completed run | survives; "Cost basis" labels both timings as point evaluations; the run section is renamed and a closing "Next discriminating steps" added |
| 10 | agy 10 | "The successor row", bare ordinals and labels | survives; the status names the plan step and its acceptance with a link, and items carry their titles |
| 11 | agy 11, codex 6 | Negative and self-referential phrasing | survives in part: the obstruction headings and the reading sentences are rewritten; "has not been sampled" and "stays unproved" keep plain negation for an absence that is the fact |

Claims 2 (same kernel, grid containment) and 3 (predictions committed in 255b1f6c6 before the record in 99c42238e)
hold for both readers. Claim 7 (no private facts, links resolve) holds.

## Advisor

The Advisor read the revision through 584f4e5e2 and raised five points, each acted on:

- abs(K(rho, t)) <= c_1 (t - rho) follows from the integral form of K, so c_1 alone gives the Volterra norm
  c_1 M / (2 rho_b) and the log-derivative bound; the kernel ratio over min(t, 1 / abs(kappa)) concerns a branch the
  contraction does not use. Obstructions 1 and 2 merged into one on c_1, with predictions D1 to D3 committed in
  3d0bcdf6c before the sample whittaker_derivative_bound.py ran (all pass; largest c_1 1.01710). A two-row smoke test
  on the authoring machine preceded that commit and is disclosed beside the predictions. The Advisor also flagged that
  Re L changes sign on the imaginary axis where the Coulomb term lowers the local wavenumber; the record states c_1 as
  1 plus a Liouville-Green excess.
- Pull request 1198 had already stop-reported items 2 and 5; the status names those reports. The question that put
  the plan-step choice to the owner described the two parts as meeting neither disjunct, which was wrong; the owner's
  choice stands, since both disjuncts now hold.
- The 2e-4 gap between the finer sample and the k = 0 limit reads as consistent with the t spacing, without claiming
  to separate it from finite kappa and k.
- The plan receipt binds digests at the commit where all of them hold.
- The lease line of the shared lab host for the k = 0 run had stayed open for seven hours; its release line is written.

## Not read by an external reader

Commits after 99c42238e: 1f204101e, 5d47cb897, cfe68e84b, 584f4e5e2, 3d0bcdf6c, 6f3450de0 (the c_1 results, the
merged obstruction and this record) and 3ec6050e2 (the receipt rebind).

## Hosted round and correction

The one hosted Codex round ran on 3ec6050e2 and posted no findings (pull request 1242, merged e4e5b1140). After the merge
the Advisor recomputed the Liouville-Green limit of the c_1 reading: the report gave 1.0193 at abs(kappa) = 0.75,
rho = 20, C = 4 from mu^2 - 1/4 = 6.25, where mu^2 - 1/4 = 5.75 gives 1.0203 (1.0191 at C = 10). Both stay above the
sampled 1.01710 and 1.0159 and below the 1.05 of D1, so every verdict stands; the corrected report lands with a new
plan receipt. The commits after 584f4e5e2 had no local reader before the hosted round; the Advisor read them after the
merge.

## Review of the correction (pull request 1244)

Tier T2 (workspace/review_tier.py), one brief covering this correction and the gororoba-infrastructure ledger commit
ef4b634f, which had landed without its T2 review: codex gpt-6.2-sol and agy gemini-4-neon-medium at medium, exit 0
each, then the Advisor. Both readers confirm the corrected figures (937/900 and 3739/3600 under the square root) and
the D1 to D3 verdicts.

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | codex 4 | 1.0203 and 1.0191 are leading Liouville-Green estimates, yet the report used them as bounds | survives; the reading names them estimates and adds the exact limit through DLMF 13.14.21 (1.020358, 1.019140) with two finite-t ratios, which show the supremum exceeds the sample; the rise beyond 50 / abs(kappa) stays an estimate |
| 2 | codex 4, agy 4 | The receipt calls 1.24709 the supremum and rounds the closed-form gap 5.093e-37 inward to 5e-37 | survives; the receipt says sampled maximum on the x grid and 5.1e-37 |
| 3 | agy 6 | The list of commits without a local reader omitted 6f3450de0 and 3ec6050e2 | survives; both named |
| 4 | codex 1 to 3, agy 1 to 3 and 5 | Findings on the private work ledger entries of the same commit range (item closure wording, missing parts of the successor entry, the hypgeom_u failure cases, a superseded receipt revision) | dispositioned in the private ledger repository with its own review record |

The pair read the branch at c1d38c96c. The exact-limit commit 89d2318cf and the receipt rebind ea8e3ecf1 had the
Advisor and the hosted round alone.

Owner ruling (2026-12-11, question tool): the exact lemma of finite-part-form-index.md closes item 6 of the plan step,
and its unproved parts (the Pontryagin completion and the self-adjointness of the finite-part form) join step
even-branch-certificates; the receipt and the step action carry the ruling.

Readers of pull request 1244: the pair read c1d38c96c; the Advisor read through b2731c58 of the ledger branch and
3b8cb1e76 here; the hosted Codex round on 3b8cb1e76 posted no findings. The last commit adds the exact-proof route to
the acceptance of step even-branch-certificates, so the fifth part (a proof, not an enclosure) can close; no reader saw
it before the merge.
