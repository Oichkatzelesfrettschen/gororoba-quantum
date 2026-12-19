# Review record: quotient and coefficient recovery from Gram residues

Pull request 1299, branch `analysis/quotient-recovery`. Tier T3 (over 300 lines, hard numerics), read by `workspace/review_tier.py` of gororoba-infrastructure.

Readers, per the owner's ruling of 2026-12-18 (codex is out of usage until 2026-12-21, so no codex reader and no hosted `@Codex review` round): `agy` on gemini-4-neon-low and the free `opencode/muse-ember-1.1-free` reader on one brief (`brief.md` beside this file), then the Advisor. Both read 24908dd57. agy ran the three test files and the audit on the build host; Muse could not run a shell.

| Claim | agy | Muse | Disposition |
|---|---|---|---|
| 1. Rank-one Gram residue uniqueness, with the Lean scope limited to the two-class fiber as a hypothesis | confirmed | confirmed | holds |
| 2. Sharp magnitude and sign bounds, primitive bounds, odd-scale ratio recovery | confirmed | confirmed; `B = 1` proof edge | holds |
| 3. Counterexamples to norm, positivity, PSD priors and magnitude-only annihilators | confirmed by the audit and tests | confirmed statically | holds |
| 4. Decoder correspondence; the audit imports neither decoder | confirmed | confirmed | holds |
| 5. Audit record determinism and counts | the rerun is byte-identical (`audit.json` 5f78e1e6…) | counts match statically | holds |
| 6. Digest lists | one stale digest | lists not dependency-closed | fixed; Boundary |

## Findings and dispositions

1. agy 1, the digest of `coefficient-identifiability.md` predates the control cross-link: fixed in f08959251 (813002e2…).
2. Muse 1, receipts unverified by Muse: agy measured them, `pytest` on the three test files reading 56 passed and the audit rerun byte-identical.
3. Muse 2, no test feeds finite-design intensities through interpolation into `recover_sector`: Boundary; `control-identifiability.md` states that the code starts from the interpolated coefficients, and the fiber theorem is proved in the note. A test of the whole chain stays open.
4. Muse 3, the digest lists cover the decisive files and not every imported producer: Boundary; the commit binds the tree, and each list names the files its claims read.
5. Muse 4, `sign_components` returns `()` on the zero vector: Boundary; the documented domain is nonzero, and `recover_magnitudes` rejects zero.
6. Muse 5, the root-exclusion argument is stated for `k ≥ 3` while the signed threshold includes `B = 1`: Boundary; the audit witness `(1,1,0)` against `(1,−1,0)` covers necessity at one bit and two bits suffice for signed unit vectors; the note's bytes are pinned by digest, so a wording change goes to a successor.

## Conjectures

- Rank splitting of the full A5 control (agy): the control observation splits into the scalar and sector ranks the note computes, at every level.
- Rank constancy on `H_5` fibers (Muse): the Gram rank is constant on each fiber of the observation.

## Measured

agy, on the build host: the three test files pass (56 tests); `coefficient_recovery_audit.report()` with `GOROROBA_WORKERS=2` reproduces `audit.json` byte for byte. Hosted checks on f08959251: lint, types, contracts, tests (core, scripts) and the four arm lanes pass. The Lean source cited at gororoba-math 1a2e7036e has sha256 146f7f3b…, and 1a2e7036e and 5bc24b642 are on gororoba-math main through the merge of pull request 308.
