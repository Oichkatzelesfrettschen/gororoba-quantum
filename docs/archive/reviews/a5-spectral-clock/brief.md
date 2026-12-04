# Brief: review of gororoba-quantum pull request 1159, the spectral-clock record of J_t and the derivation index

Read first: WORKSPACE/AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of
WORKSPACE/gororoba-infrastructure/workspace/reference.md, then AGENTS.md. Work
read-only: change no file except your report (named at the end); never commit, push, stash, submit to a provider or
start a cloud resource; spawn no subagents. Run no Python, test or build on this machine. You may run git here. A
computation runs only on the compute host, in a scratch directory outside every repository:
`ssh COMPUTE-HOST ... python -B SCRIPT`
(copy SCRIPT with scp; the checkout the checkout there sits at the head below with a
clean tree; import cd_core from its gororoba_quantum directory). Keep each computation under 5 minutes. If ssh is
refused in your sandbox, read only and mark each computed claim "not rerun". No random draw is needed.

Material: worktree WORKTREE, branch a5-spectral-clock, head 44d002e7f29af66aa7c2cd28894d949c52f9f0e6; the pull request is
`git diff origin/main...origin/a5-spectral-clock` (5 commits). Files: docs/evidence/a5-spectral-clock/{predictions.md,README.md,result.json},
scripts/a5_spectral_clock.py, tests/gororoba_quantum/test_a5_spectral_clock.py, docs/notes/topics/flagship-derivations.md,
tests/ci/test_gate_derivations.py, ci/gates.json (two new gates, eight derivation fields), ci/AGENTS.md (one sentence),
docs/README.md (two rows), docs/evidence/a5-exceptional-fibers/ledger.tsv (row A5-746),
docs/evidence/a5-scalar-mutation-identifiability/README.md (one bullet). Convention: gororoba_quantum/cd_core.py;
x *_t y = (xy + yx)/2 + t (xy - yx)/2; J_t is the matrix of y -> e_1 *_t y.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. J_t is skew, preserves the planes <e_(2m), e_(2m+1)>, has rate 1 on m = 0 and t cd_sign(32, 1, 2m) elsewhere.
   Status: computed. Support: result.json k1_rates; `scripts/a5_spectral_clock.py --check`. Falsifier: another entry.
2. exp(theta J_t) transfers e_(2m) to e_(2m+1) with probability sin^2(theta) on m = 0 and sin^2(t theta) elsewhere;
   at theta = pi/4 the pairs are (1/2, 1/2) at t = 1 and (1/2, 1) at t = 2. Status: computed at one rational
   rotation, plus a float test against scipy expm. Support: k2_evolution, k3_reference_phase, function evolution().
   Falsifier: the exact check is circular (the matrix is built from the plane rates it then verifies) in a way that
   lets a wrong law pass.
3. Alias sets of t = 1 on the half-integer grid [-8, 8): {-7, -3, 1, 5} for the delay pi/4, {-7, 1} for pi/8 and
   pi/4, {1} for pi/16, pi/8, pi/4; "a shortest delay theta_1 fixes t modulo pi/theta_1". Status: computed by
   integer congruences. Support: alias_set(), README "What the readout cannot decide". Falsifier: a wrong period, or
   a transfer-only statement that is wrong ("confuses t with 4 - t at pi/4").
4. J_t = ((1 + t)/2) L_(e_1) + ((1 - t)/2) R_(e_1), the two operators commute, agree on <1, e_1> and are opposite on
   the other planes, so exp(theta J_t) is the product of two evolutions of t-free operators; the README calls the
   direct multiplexed rotation a replay of t and rejects it, and lists three limits of the second form. Status:
   computed (identity), argued (the interpretation). Falsifier: the second form is the same replay under another
   name, or a limit is missing or wrong. This is the claim to press hardest.
5. README, limit 2: with gains 1 + eps_L and 1 + eps_R the phase ratio reads t - (1 - t^2)(eps_R - eps_L)/2 to first
   order in both gains, and the t = 0 arm measures (eps_L - eps_R)/2. Status: derived by hand, outside the record.
6. The twists q1 (7/5, 1/5 on e_2, e_3) and qind (-1 on e_10) give a non-skew J with squares -7/25 and +1 on one
   plane; "no unitary clock of this form exists"; qind keeps Gram trace 32 and "passes every Gram-pair test" of
   docs/evidence/a5-scalar-mutation-identifiability/README.md. Status: computed (k10_twists), argued (the reading).
7. L^(t)_(e_1 + e_10) has characteristic polynomial x^8 (x^2 + 2)(x^2 + 2 t^2)^7 (x^2 + 4 t^2)^4 and
   L^(t)_(e_1 + e_9) has (x^2 + 2)(x^2 + 2 t^2)^15; basis inputs have spectral weights (0, 1, 0) or (1/2, 0, 1/2)
   (16 each) at e_1 + e_10, survival cos^2(sqrt 2 theta) or cos^4(theta), theta^4 coefficients 4/3 and 5/3. Status:
   computed (k12_generators, k13_basis_inputs).
8. README statements beyond the record: "63 of the 1,024 signs"; "(e_j -+ e_(j xor 11))/sqrt 2 are the kernel and
   the rate-2 vectors"; "Every prediction held on the first complete run" (git history: d8aa14174 predictions,
   79980d9eb producer, a77589b4c record). Status: argued.
9. docs/notes/topics/flagship-derivations.md: each section's statements match the linked record at the linked
   heading, and each evidence class label is right; in particular that the Kingston counts belong to the bit-4
   idle-phase record and not to conditional Ramsey, that no hardware Ramsey rate is retained, that no gate replays
   the Belenos mode-swap analysis or the cataldo_wormhole scripts, and the Lean theorem names with their digests
   (gororoba-math checkout at WORKSPACE/gororoba-math). Status: read from the
   sources. Falsifier: a sentence the linked source does not carry.
10. tests/ci/test_gate_derivations.py fails when a gate's derivation names a missing section or when the index and
    the pointers disagree, and the new gates.json key breaks no reader (ci/manifest.py, ci/run_gates.py,
    ci/runner_image_records.py, scripts/research_state.py). Status: computed (45 tests passed on the compute host).

## Questions to answer

- Does the record overclaim anywhere about hardware, physics or novelty? It states that every result is exact
  algebra of an encoded operator and that the Hamiltonian is proposed.
- Conjecture where nothing is posited: a readout of the multiplication that no programmed angle supplies (the
  zero-divisor generator is the record's candidate); each conjecture with its falsifier and cheapest test.
- Defects: code, claims and records, with file:line. Comment and Markdown voice against the two reference sections.

Report ranked by consequence, every finding tied to a file:line, a command with its output, or a theorem name, each
marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.

The red-team copy adds one line: "Role: red team. Try to break claims 2 to 6 and 9; do not audit style." Paths are written as WORKTREE and WORKSPACE and the compute host by role.
