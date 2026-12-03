# Review record: Cataldo Casimir-like wormhole reproduction and reconciliation (PR #1146)

Three local reviewers audited PR #1146 (`scripts/cataldo_wormhole_bounds.py`,
`tests/scripts/test_cataldo_wormhole_bounds.py`, `docs/notes/papers/2611.20168.md`,
`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md`, and cross-links) at
fixed head `b9776d485` under the burgundy-team brief: `codex`
(`gpt-daybreak-blue-latest`, `high` effort), `opencode` (`opencode-go/glm-5.3`),
and `agy` (`gemini-4-neon-xhigh`).

## Brief summary

Claims under review:

1. `scripts/cataldo_wormhole_bounds.py` reproduces Cataldo (`arXiv:2611.20168v1`)
   metric, stress tensor, Garattini (`arXiv:1907.03623v1`) Planck scale, and
   human traversability bounds cleanly in exact rational and float64 arithmetic.
2. Coordinate-volume null-energy integral `-(4/3) (c^4/G) r_0` is separated from
   proper-volume exotic mass (`pi / sqrt(3)` factor) and decoupled from Pais
   Superforce and maximum-tension claims.
3. Ford-Roman (`arXiv:gr-qc/9510071v1`) quantum-inequality comparison is
   explicitly conditioned on field, state, observer, sampling function, sampling
   time, and local curvature.
4. Visser (1995) realizability/ANEC/thin-shell comparisons are accurately
   sourced, computed, and non-binding, with zero private path leaks.

## Findings and dispositions

1. **Section 5 Visser calculations were prose-only and dropped `c^4` in SI
   (Blocking — all three reviewers).** Upheld. Added
   `visser_realizability_and_anec_w3()` to `scripts/cataldo_wormhole_bounds.py`
   computing `a_eq`, `tau(r_0)`, `tau / 1.6e11`, Visser's 1D affine-parameterized
   radial null-geodesic ANEC integral `I_Gamma = -2 c^4 / (9 sqrt(3) G r_0)`
   (verified against adaptive quadrature to float64 precision; `4 pi / (9 sqrt(3))`
   dimensionless factor), and the Poisson-Visser thin-shell comparison values.
   Pinned all values in `validate()` and `tests/scripts/test_cataldo_wormhole_bounds.py`,
   and restored explicit `c^4` in SI notation in the reconciliation note.
2. **Misattributed thin-shell stability citation to Visser (1995) §15.2.6
   (Blocking — `codex`, `agy`).** Upheld. Corrected attribution to Poisson and
   Visser (*Phys. Rev. D* 52, 7318, 1995, `arXiv:gr-qc/9506083`) and defined
   the 2+1D shell parameter `beta_0^2 = dp/dsigma` distinctly from bulk `omega = 3`.
3. **Weak tests and decoupled Einstein checks (Blocking/Reachable — `codex`,
   `opencode`, `agy`).** Upheld. Evaluated Einstein `(t,t)`, `(r,r)`, `(theta,theta)`
   and Bianchi directly from `shape_b`, `exp_2phi`, and `stress_energy_si` via
   4th-order central finite differences across `omega in {3, 1, -3/2}`, added
   exact `Fraction` general-`omega` exterior trace verification, derived
   hardcoded literals (`-3`, `4/3`, `is_traceless`, exact boosted QI multiplier
   `333/256`), tightened `validate()` tolerances on all headline figures, and
   added mutant-killing tests (including a `shape_b` perturbation test and CLI
   `--out`/`--check` round-trip).
4. **Domain guards, dynamic `brentq` bracket, `[0, 1]` quadrature, IAU 2015
   solar mass, and rounding/citation hygiene (Reachable/Boundary — all three
   reviewers).** Upheld. Guarded `exp_2phi` against non-positive bases and poles,
   classified `omega = -1/3` explicitly as `dark_energy_boundary`, integrated
   `coord_integrand_u` over `[0.0, 1.0]` with general-`omega` proper-factor
   verification, replaced `SOLAR_MASS_KG` with IAU 2015 `GM_sun / G` (updating
   solar-mass equivalents to `45,148`, `90,296`, `163,779`, `24,831`, and
   `22,574 M_sun`), used exact `r_peak = (3 + sqrt(21)) / 6` cross-checked
   against `minimize_scalar` plus a dynamic `brentq` upper bracket, fixed
   `0.5869 -> 0.5870 l_P`, separated `quad` error estimates from closed-form
   residuals, added Ford-Roman eqs. `34-46, 53, 56-58, 93-95` and boosted
   curvature radius `r'_c = sqrt(27/32) r_0`, pinned `gororoba-math` commit
   `e364162ec` + SHA-256 instead of an ephemeral branch name, added a
   `docs/README.md` map row for `2611.20168.md`, and removed the informal
   derivation interjection in comments.

## Post-fix verification

- `scripts/cataldo_wormhole_bounds.py --self-test`: PASS.
- `ruff check`, `ruff format --check`, `mypy`, `pytest tests/scripts/test_cataldo_wormhole_bounds.py`: PASS.
- `scripts/check_markdown_links.py`, `ci/local_path_guard.py`: PASS.
