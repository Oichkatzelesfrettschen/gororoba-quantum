# Brief: review of gororoba-quantum pull request 1162, the zero-divisor clock record

Read first: WORKSPACE/AGENTS.md, then the sections "Comments, commits and pull-request
detail" and "Reviews and merges detail" of
WORKSPACE/gororoba-infrastructure/workspace/reference.md, then AGENTS.md. Work
read-only: change no file; never commit, push, stash, submit to a provider or start a cloud resource; spawn no
subagents. Run no Python, test or build on this machine. You may run git here. A computation runs only on the compute
host, in a scratch directory outside every repository: `ssh COMPUTE-HOST ... python -B SCRIPT` with the interpreter
the pinned interpreter (ci-py3.14.7) and GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 (copy SCRIPT
with scp; the checkout the checkout there sits at the head below with a clean
tree; import cd_core from its gororoba_quantum directory). Keep each computation under 5 minutes. If ssh is refused
in your sandbox, read only and mark each computed claim "not rerun". No random draw is needed.

Material: worktree WORKTREE, branch a5-zero-divisor-clock, head 3102ed2ef11c453f97a3447e08a0e87ed40b6201; the pull request is
`git diff origin/main...origin/a5-zero-divisor-clock` (4 commits). Files:
docs/evidence/a5-zero-divisor-clock/{predictions.md,README.md,result.json}, scripts/a5_zero_divisor_clock.py,
tests/gororoba_quantum/test_a5_zero_divisor_clock.py, docs/notes/topics/flagship-derivations.md (one section),
tests/ci/test_gate_derivations.py (one COHORTS entry), ci/gates.json (two gates), docs/README.md (one row),
docs/evidence/a5-exceptional-fibers/ledger.tsv (row A5-748). Convention: gororoba_quantum/cd_core.py;
x *_t y = (xy + yx)/2 + t (xy - yx)/2; A = L^(t)_(e_1), B = L^(t)_(e_b), G = A + B, b = 10 or 9. The predecessor is
docs/evidence/a5-spectral-clock/README.md on main.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. A and B preserve the eight blocks {j, j xor 1, j xor b, j xor 1 xor b}; off the block of e_0 both square to
   -t^2; for b = 10 they commute on the four blocks with the bit of value 4 set and anticommute on the other three,
   for b = 9 they anticommute on all seven; on the block of e_0 they anticommute only at t = +-1 and
   {A, B} e_b = (t^2 - 1) e_1. Status: computed (Fraction, t in {1, 2, -1, -2, 1/2}). Support: result.json algebra,
   algebra_item(). Falsifier: another pattern; a check that passes for a wrong pattern.
2. e_4 survives exp(theta G) with cos^4(t theta) at b = 10 and cos^2(sqrt 2 t theta) at b = 9, e_0 with
   cos^2(sqrt 2 theta) at every t. Status: computed (minimal-polynomial identities in probe_law(), arb enclosures at
   theta = 1/4, a float test against scipy expm). Falsifier: probe_law() infers a law from an identity that does not
   imply it (it checks G^4 e = -4 t^2 G^2 e and a weight; press this); the 1e-60 comparison in within() hides a gap.
3. The symmetric product formula is exact on a commuting block; on an anticommuting block one step is
   cos^2(a) + sin(a) cos(a) A/t + sin(a) B/t with a = t theta / n, the n-step survival is
   cos^2(n arccos(cos^2(a))), and the one-step contrast is exactly zero. Status: computed at one rational rotation
   (half angle 4/5, 3/5) and by enclosures at theta = 1/4. Falsifier: formula_item() is circular or the rational
   rotation is degenerate; the "one step returns no contrast" sentence is wrong for the e_0 reference or for t < 0.
4. At theta = 1/4 the ideal contrast is 0.001206770641 (t = 1) and 0.015160950983 (t = 2); the contrast error is
   below 0.00030 from n = 2 (t = 1) and from n = 7 (t = 2), above at n = 1 and n = 6. Status: computed (arb, 256
   bits). Falsifier: an independent evaluation of the closed forms that disagrees; decimal() rounding through float
   that misprints a digit; below_budget decided on a midpoint and not on an enclosure.
5. The reference at e_0 is equal for b = 9 and b = 10 at every n; its error is within a factor of two of
   3.0e-4 (1 + 3 t^2) / n^2 at n = 8; at t = 1 it equals the contrast error at every n. Status: computed; the last
   sentence is argued in the README. Falsifier: a derivation showing the estimate is the wrong form.
6. Controls: reversing e_1 e_4, e_4 e_1, e_1 e_5, e_5 e_1 exchanges the two laws and reverses the contrast sign
   exactly at every n with the reference unchanged; reversing the plane of e_2 changes no probe or reference value
   and flips the t = 1 echo sign on the block of e_2 alone; the far flip changes neither operator. The word
   A B A^T B^T is a diagonal sign at t = 1 (+1 where the bit of value 4 is set, for b = 10) and +-t^4 off the block
   of e_0 at t = 2, not orthogonal. Status: computed. Falsifier: a mutant that is not skew, or a control that cannot
   fail. The README reads the owner's phrase "single-plane echo mutation" as the two-sided reversal; say whether
   another reading is more natural and what it would compute.
7. Process claim: predictions.md entered git in fd3b5107f before the producer, and all fifteen predictions held on
   the first complete run. Check each of Z1 to Z15 in predictions.md against validate() and result.json: name any
   prediction validate() does not check, checks more weakly than written, or that the record contradicts.
8. Claim limits (README "What the readout reduces to" and "What would make us abandon the explanation"): t is
   supplied to A and B, the record recovers no unknown t, the contrast is commutation against anticommutation on
   one block, exact algebra and simulation only. Press this hardest: does any sentence in the README, the index
   section, the docs/README row or ledger row A5-748 claim more than that?

## Questions to answer

- Is the result trivial? Name the smallest known identity it reduces to and say whether the README states it.
- Self-test: does each of the eleven controls pair a baseline with a mutant that can fail?
- Defects: code, claims and records, with file:line. Comment and Markdown voice against the two reference sections.

Report ranked by consequence, every finding tied to a file:line, a command with its output, or a theorem name, each
marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
