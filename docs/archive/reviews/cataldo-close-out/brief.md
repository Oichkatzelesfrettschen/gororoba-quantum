# Brief: red team of gororoba-quantum PR 1152, the Cataldo general-omega number ledger and declared-response radial stability

Read first: the workspace AGENTS.md, then WORKTREE/AGENTS.md. Work read-only: change no file and create none (your answer is printed to stdout, which the caller saves); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read only the files named under Material and the sources they cite; do not open docs/local or any path outside this worktree.

Compute: this machine takes no computation (owner rule). Run any Python, SymPy or NumPy check only on the compute workstation: write the script under a scratch directory there over ssh, and run it with the pinned interpreter with `-I` there. The branch is checked out there at a checkout of the branch (detached at origin/cataldo-general-omega-stability). Keep each computation under 10 minutes. No random draw is needed.

Material (worktree WORKTREE, branch cataldo-general-omega-stability; diff with `git diff origin/main...HEAD`):
- scripts/cataldo_wormhole_stability.py and tests/scripts/test_cataldo_wormhole_stability.py
- scripts/cataldo_wormhole_ledger.py and tests/scripts/test_cataldo_wormhole_ledger.py
- docs/notes/topics/casimir-wormhole-zpe-reconciliation.md, sections "Number ledger for general omega" (from line 150) and "Radial stability under a declared fluid response" (from line 218)
- docs/notes/topics/chatgpt-archive-verified-results.md, section "Wormhole, Casimir and zero-point-energy claims" (from line 120)
- Sources: Gonzalez, Guzman and Sarbach, Class. Quantum Grav. 26, 015010 (2009), arXiv:0806.0608; Bronnikov, Lipatova, Novikov and Shatskiy, Grav. Cosmol. 19, 269 (2013), arXiv:1312.6929 (eq. 9); Cataldo 2026, arXiv:2611.20168.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The ghost-scalar control reproduces the published Ellis-Bronnikov growth time: tau/r_throat = 0.84605 on four grids against 0.846 (note line 233 to 235). Status: computed. Support: _control_item in the stability script; test_reduction_checks_and_ghost_scalar_control. Falsifier: the potential W = -3/(1 + x^2)^2 does not follow from the cited paper, or the solver returns 0.846 with a mutated potential.
2. The Bronnikov 2013 stable control: eq. 9 of arXiv:1312.6929 (h eta'' + (h' - 2h/(r^2 x)) eta' - U eta = s^2 eta, U = (12 h x^2 + 3h - 3 h' x r^2 + 1)/r^4, h = a x^n / r^n) is transcribed correctly, its three parameter cases return no growing mode, and a lowered potential opens one (note lines 236 to 254). Status: computed. Support: _bronnikov_item; test_bronnikov_stable_and_mutant (full grid) and test_bronnikov_verdicts_small_grid (150/300 points). Falsifier: a transcription error in h, U or the first-derivative coefficient; a boundary condition that suppresses growing modes; a mutant that grows only through discretization.
3. The declared response (delta p_r = omega delta rho, tangential response by a named closure, "slope" or "isotropic") is consistent: linearized conservation agrees with the perturbed Einstein equations, and the reduction to one master equation in proper radial distance is exact. Status: computed (SymPy). Support: the reduction checks in the stability script. Falsifier: a term that survives the Bianchi check; a gauge that is singular at the throat.
4. Verdicts of the bounded search (note lines 246 to 271): omega = 3 carries one growing even mode under both closures (0.6712 and 1.0731 r0/c); omega = 1 with the slope closure returns 0.8460 r0/c, the ghost-scalar value; omega = -3/2 is ill-posed, with its largest growth rate scaling as the square of resolution. Status: computed, converged across two grids and two map scales. Falsifier: a mode that fails to converge, a spurious mode from the compactified map, or a closure that is not what the note says it is.
5. The ledger identities: signed ADM mass M = c^2 r0 (omega - 1)/(2 G omega); one-sided null-energy integral I_V = -((1 + omega)/(omega - 1)) M c^2, with omega = 1 as a separate case; regime III zero r_max = r0/(1 - omega); the full off-throat lateral tidal coefficient gamma^2 (1 - b/r) Phi'/r + (gamma^2 - 1)(b' r - b)/(2 r^3), with the finite-station bound 97509.2 km (note line 195). Status: computed, with Lean statements in gororoba-math PR 173. Falsifier: a sign or factor error against Cataldo's own equations, or a maximum of the lateral term off the throat for omega = 3 and r_s >= 2 r0.
6. The archive verdicts (chatgpt-archive-verified-results.md lines 120 to 160): the fixed-length formula (hbar c/(2 pi^2 |rho|))^(1/4) returns (360/pi^4)^(1/4) d = 1.387 d, a restatement of the plate gap; the throat-to-cavity pressure gap is 45.6 orders; the Lifshitz energy of identical nonmagnetic passive plates is bounded by the perfect-conductor value. Status: computed. Falsifier: a magnitude error, or a material class for which the bound fails (magnetic, active or nonidentical plates are excluded by the statement; check that the exclusion is stated).
7. The time-budget change (commit 6b8f781b7) keeps coverage: the small-grid tests in the pull-request lane fail when the verdict they guard fails. Status: hypothesis. Falsifier: a mutant (for example the Bronnikov potential shift set to 0, or the phantom branch made well-posed) that the small-grid tests still pass.

## Questions to answer

- Which claim is weakest, and what single computation decides it?
- Does a matching static geometry with a different matter model already explain why one metric shows three dynamics (claim 4 against claims 1 and 2)? Name the structural reason, or refute it.
- Conjecture where nothing is posited: a criterion on the closure (the tangential sound speed, or the sign of a potential term at the throat) that predicts growth or stability across the declared closures; give its falsifier and cheapest test.
- Defects: code, claims and records, each with file:line.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer, under 200 lines.
