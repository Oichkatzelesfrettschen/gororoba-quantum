# Review of the Cataldo close-out (pull request 1152)

Pull request 1152 adds the following:

- the general-omega number ledger: `scripts/cataldo_wormhole_ledger.py`;
- the radial stability search under a declared fluid response: `scripts/cataldo_wormhole_stability.py`;
- their tests;
- the evidence-ladder, number-ledger and stability sections of
  [the reconciliation note](../../../notes/topics/casimir-wormhole-zpe-reconciliation.md);
- the archive verdicts of [the archive results note](../../../notes/topics/chatgpt-archive-verified-results.md);
- the plan record `docs/state/plans/casimir-like-wormholes.json`.

The owner chose one local reviewer for the round: `agy` on `gemini-4-neon-medium`, with every MCP server disabled. It worked from [the brief](brief.md) at head 143198fdf. Its report is [review-agy.md](review-agy.md). Both files are retained with the worktree path written as WORKTREE and the compute host named by its role. The reviewer ran its checks on the compute workstation in a scratch directory. `git status` of both checkouts after the run was clean. The Advisor reviews last, after these dispositions.

## Findings and dispositions

1. Claim 7 is falsified. The pull-request lane lost coverage of the omega = 1 and omega = 3 searches, of the isotropic closure and of the radial signal speed: a mutant that raises in those paths, or that flips the sign of the speed, passed every pull-request test. **Fixed in 5247e57a3.** A parametrized small-grid test (150 and 300 points) now pins the growth times 0.846, 0.6712 and 1.0731 r0/c within 1e-3, and checks that the radial signal speed squared equals omega at every sample. The phantom test checks the -1.5 sample, a new test checks the background density, and the weakened-potential mutant moved into pytest (the reviewer's fifth finding). `validate()` now requires the omega = 3 growing modes. The pull-request lane passes 20 tests in 16.2 s; the audit lane passes 2 tests in 34.5 s.
2. The Bronnikov mutant sat at the singular throat. Lowering U by 6/(1 + x^2)^2 changes it at x = 0, where h = 0 degenerates the operator, so the mode it opens is an edge band. **Confirmed and fixed in 5247e57a3.** A probe on the compute workstation reproduced the band: the top s^2 runs 4.990, 4.995 and 4.998 at N = 150, 300 and 600, with its eigenvector peaked at grid index 0. The mutant well is now 16 x^2/(1 + x^2)^3, which vanishes at the throat. It opens one converged interior mode, s^2 = 0.685553, 0.685358 and 0.685309 at the three resolutions, peaked near index 0.24 N. The note states both behaviors.
3. `_growing()` admitted complex values with Re(s^2) <= 0, which gave a wrong convergence test and a NaN growth time. **Fixed in 5247e57a3.** Only Re(s^2) > 0 counts as growing. Each search grid records the converged complex pairs with Re(s^2) <= 0 as `overstable_candidates`, and `validate()` requires none outside the ill-posed rows. The self-test passes at full resolution, so none occur in the nine runs.
4. The N3a prose called the ratio negative for 0 < omega < 1. **Fixed in 5247e57a3.** In that range M < 0 and (1 + omega)/(omega - 1) < 0, so the signed ratio I_V/(M c^2) is positive. The prose now names the fraction and the signed ratio separately.
5. The weakened-potential mutant ran only in the self-test. **Fixed in 5247e57a3** as `test_weakened_ghost_potential_moves_growth_time`.

## Claims the reviewer confirmed

These results are the reviewer's own computations, recorded here as its evidence:

- the ghost-scalar control (tau/r0 0.846045 against 0.846, and the exact W through the supersymmetric partner);
- the transcription of Bronnikov eq. 9, matching the generic reduction to 1.1e-16, with no growing mode in the three stable cases;
- the declared-response consistency;
- the omega = 3 growth times (0.671203 and 1.073070) and the phantom resolution ratios (4.008 and 4.010);
- the ledger curvature components, and the throat maximum of the lateral term for r_s/r0 from 1.05 to infinity;
- the finite-station bound of 97509.223 km;
- the archive magnitudes (ratio 1.38652, gap 45.569 orders).

## Conjecture

The reviewer proposed a structural reason why one metric shows three dynamics, together with a stability criterion:

- **Structural reason.** The radial response alpha fixes the principal symbol, and alpha with a non-barotropic stiffness p_x fixes the throat potential.
- **Criterion.** No tangential response beta_t removes the omega = 3 mode while p_x = 0.

The note records the criterion as finding 5, with the status hypothesis and its falsifier. The model-independent step of the plan tests it.

## Advisor round

The Advisor read the dispositions above and raised seven items:

1. The falsifier of finding 3 was already met: the reviewer's p_x = 4/r^5 run removed the omega = 3 mode. **Confirmed and fixed in 938c7adca.**
   - Rerunning with alpha = beta = 3 on grid pairs (150, 300) and (300, 600) gives top s^2 = 0.8684, 0.3376, 0 and 0 for p_x = 0, 2, 4 and 6 over r^5. The p_x = 0 row reproduces the isotropic record, 1.0731 r0/c.
   - The Bronnikov field supplies p_x = 4(1 + h)/r^5, which is 4/r^5 at its throat.
   - The script now carries two closure probes, `stiff:4` and `beta:100`. `validate()` and a pull-request test require the first to find no growing mode and the second to keep s^2 above 9/16.
   - Finding 3 now bounds the mode to barotropic responses. Finding 5 records the beta_t scan (-10, 0, 10 and 100, top s^2 falling toward 0.575).
2. The pool rows were stale. **Fixed** in gororoba-infrastructure, which records the completed round, the current head and the conjecture.
3. The close of gororoba-open issue 211 rested on the absence of helpers. **Answered** in a follow-up comment on the issue: under the T^-5/2 measure the density scales as s^-3, so the s^-4 assertion fails there. The issue stays closed on that derivation unless the owner asks for a ported fixture.
4. The note called the mutant mode "one", but only even parity had been checked. **Fixed in 938c7adca.** Each parity has one mode, and the two are degenerate at s^2 = 0.685309 to six digits. That the throat decouples the sides is recorded as a hypothesis.
5. The Bronnikov control dropped complex pairs without counting them. **Fixed in 938c7adca.** Each parity records `overstable_candidates`, and `validate()` requires none.
6. The hosted checks had been read only on earlier heads. Each pull request has them read once on its final head before the hosted review is requested.
7. The acceptance list of issue 213 is met:
   - Item 1: the test asserts strict increase over a 65-point grid from 0 to 1 at N = 3, 8, 16 and 32.
   - Item 2: no doc or test in `imbalance_energy.rs` calls 3/8 a minimum of the linear law. The attractor wording elsewhere in the crate describes other dynamics.
   - Item 3: does not apply, since the change adds no new functional.

The reviewer's own scripts (`check_part1.py` to `check_part4.py`) lived in a scratch directory on the compute workstation and are not retained. Their outputs are quoted in [review-agy.md](review-agy.md), and the probes this round relies on are in the script and its tests.

## Hosted Codex round

Codex reviewed head c7143669d and raised one P1 finding: the stability batches stayed below the default threshold of 64 items in `parallel.ordered_map`, so they ran serially, against the parallel rule of the repository `AGENTS.md`. **Fixed in e45381544.** The control, background, search, Bronnikov and closure-probe maps now pass `min_items=1`, and the full self-test runs in 24.3 s wall at 574% CPU. The thread was answered and resolved.

The same round found nothing on gororoba-math pull request 173 or gororoba-open pull request 327. The latter merged as 377223e85.
