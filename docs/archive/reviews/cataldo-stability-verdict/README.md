# Review of the stability verdict and curved-background checks (pull request 1160)

Pull request 1160 changes the verdict logic of `scripts/cataldo_wormhole_stability.py`, adds the curved-background
checks of the Ford-Roman comparison and the second-pass archive magnitudes to `scripts/cataldo_wormhole_ledger.py`,
and updates [the reconciliation note](../../../notes/topics/casimir-wormhole-zpe-reconciliation.md) and
[the archive results note](../../../notes/topics/chatgpt-archive-verified-results.md).

The owner chose three local reviewers for the round: `codex` (gpt-daybreak-blue, high effort, read-only sandbox, MCP
servers off except arxiv and zbmath), `grok` (grok-4.7, MCP calls denied) and `agy` (`gemini-4-neon-medium`), on one
brief of eleven claims with falsifiers, at head 272e8829c. The Advisor reviewed last. The raw reports carry local
paths and stay outside the repository; this record lists each finding they raised.

## Findings and dispositions

1. A complex s^2 candidate read "none found" (codex, grok, agy). A non-real s^2 has a root with Re(s) > 0, and at
   radial stiffness 10 the pair s^2 = -1.6577 +- 0.1767 i matches on both grids and both map scales of the
   finite-difference operator (agy and the session on the default grids, grok on the small grid).
   **Fixed in 92f6684ff and a59da8186**, in two steps. The first read a matched pair as "overstable mode found".
   The Advisor then noted that every run shared one discretization, and the session's Chebyshev collocation of
   the same operator carries no eigenvalue within 0.18 of the pair while it returns the isotropic real mode to
   six digits; the pair's eigenvector sits between y = 3.6 and 8.3. A complex candidate, matched or not, now
   bars "none found" and reads "unresolved", the collocation check is part of the record and of `validate()`,
   and the note's finding 3 states that stabilization by stiffness is open. A shooting solution was attempted
   and did not converge within its time limit.
2. Pfenning and Ford's eq. (46) bounds the sampled density measured against the static vacuum; their eq. (19) adds
   that vacuum's density for the absolute bound (codex, high; agy). **Fixed in 3529ed091 and ba586577b**: the ledger
   and the note state the difference inequality, and the static ratio rests on the hypothesis that the vacuum term
   is of order hbar c / r0^4. The sign convention of R in the paper matches the script's (codex and agy read the
   paper's Einstein-universe and de Sitter checks).
3. The Laplacian of eq. (46) is the spatial part of the four-dimensional wave operator, not the Laplacian of the
   spatial metric (agy, from the paper's source). The two agree at the throat, where g^rr vanishes.
   **Fixed in 3529ed091**: the script uses the measure sqrt(|g|); the value -1/6 is unchanged.
4. The lensing verdict was too broad (codex): an impact parameter below (4/3) r0 refutes a ring of light bent on
   the observer's side, and says nothing about rays transmitted through the throat. **Fixed in ba586577b.** Grok and
   agy held that the magnitude supports the verdict as first written.
5. The Bronnikov `unresolved` flag read one map scale (grok). **Fixed in 92f6684ff**: the maximum covers both.
   The flag is still exercised only through a patched convergence filter.
6. The external probes had no reproducible command (codex, grok). **Fixed in 92f6684ff**: `--row OMEGA:CLOSURE
   --grid N_LO,N_HI` prints one row.
7. The note called the value 5.4e-4 at stiffness 3.275 a maximum where it is the eigenvalue (grok). **Fixed in
   ba586577b.**
8. The free-fall ratio 7.38e76 is no sharper than the open step that keeps the flat bound for a geodesic observer
   (grok, codex). **Fixed in ba586577b**: the note says so.
9. `_search_item` compared a spectral maximum with a literal 1e-6, and two Bronnikov tests did not assert the
   `unresolved` flag (agy). **Fixed in 92f6684ff.** The growing branch compared only real parts of the two map
   scales (agy); **fixed in a59da8186**, which also bounds the imaginary parts.
10. The `Closes:` line of ff9666266 is 78 columns (codex, grok, agy). **Boundary:** the line holds the full issue
    URL, which the commit rule requires and which cannot wrap.
11. Printed eq. (48) has no real solution when the curvature bracket is negative (grok). **Boundary:** the note
    states the condition as the correction staying small against one, which the sentence before eq. (48) gives.
12. The overstable counter on the tangential probes counts a cloud of matches beside the real mode (grok).
    **Boundary:** the verdict of those rows is the converged real mode; the counter is recorded, not classified.

13. The archive note sets a 3.2e-6 fractional offset beside the GW170817 speed bound, and the two are different
    quantities (grok). **Boundary:** the archive note gives the offset as a magnitude of the claim and the bound as
    the measured constraint on gravitational-wave speed; it draws no ratio between them.

## Advisor

The Advisor reviewed the reconciled head f32547cac and held the hosted request for three items: the stiffness-10
pair rested on one discretization (finding 1, second step); no check pinned the "unresolved" reading at
stiffness 4 (`validate()` now requires it, a59da8186); and this section was missing. It also corrected a rate
comparison in the note, which the rewrite of finding 3 removed.

## Hosted review

Codex reviewed head e92c238c6 and raised two findings on `scripts/cataldo_wormhole_ledger.py`, both **fixed in
df8c18c06**: the ten independent quadrature intervals of the window average ran serially (they now map through
`parallel.py` with the ordered sum kept), and `qi_curved_background` computed its baseline ratios at the
default sampling fraction whatever fraction the call named.

## Claims the reviewers confirmed

These results are the reviewers' own computations, recorded here as their evidence:

- the rule for "none found" and "unresolved" (all three, from the control flow);
- the tangential response -100: second-order convergence over N = 600 to 9600 to 74.5504 (agy), and the
  increments 0.196 then 0.049 from 600 to 2400 (grok);
- the stiffness bracket (3.2, 3.3) and the crossing at 3.277; a shooting solution of the s^2 = 0 equation gives
  3.27707063650 (agy);
- the values at tangential response 100, 1000 and 10000 (grok, agy), and 0.562513 at 100000 (agy);
- the throat curvature 1/6, -3/2, 1/3, R = -1 and the bracket -1/3, each by an independent route (all three);
- the geodesic parametrization, the boosted density, the factor 2, the tail below 4e-15 and the shift -5.049e-3
  (all three);
- every archive magnitude, and the GW170817 interval of arXiv:1710.05834 (all three).

## Conjectures from the round

- s^2 = 9/16 + 81/(64 beta_t) + O(beta_t^-2) for a large constant tangential response, from a throat-layer
  expansion (agy; codex and grok note that 9/16 is e^(2 phi) at the throat). Status: hypothesis in the note, not
  re-derived by the session; the session's values give beta_t (s^2 - 9/16) = 1.256, 1.263 and 1.25.
- The short-window slope of the free-fall average tends to -1.183408 (agy). Session run: -1.18340 at
  c tau_0 / r_0 = 1e-5. Codex's candidate -3 pi/8 = -1.178097 is refuted by that limit; the value -1.1780 at the
  note's sampling time is a finite-window coincidence.
- Stiffness threshold 59/18 = 3.27778 (codex). Refuted: the shooting value is 3.27707, and the session's
  eigenvalue at 3.275 extrapolates to 3.2770.
- Remaining work (codex): a variational even-mode bound over a stated class of tangential responses, before any
  odd-mode gauge; (agy): the stability boundary in the stiffness and tangential-response plane with complex modes
  included.

## Gate

Compute workstation, final head of the pull request: pinned ruff format, ruff check and mypy on the four touched
Python files; both self-tests; `sh ci/pr_checks.sh tests` on the two test files; the audit lane of the stability
tests; `scripts/check_markdown_links.py`. The pull-request body carries the counts.
