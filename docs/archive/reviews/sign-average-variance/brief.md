# Brief: which mechanisms the photonic, superconducting, A_5 and TESS programs share

Run `date` first and after each question. Report by minute 9 if your session is limited to about 12 minutes, otherwise by
minute 25. The questions are ranked: answer them in order, and a report cut off after question 2 is still useful.

You start in a git worktree of the public repository gororoba-quantum at commit e3a9be444 (origin/main). Read its AGENTS.md
first. Edit no tracked file and add none to the worktree; never commit, push, stash, submit to a provider, run a publisher
or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws,
~/.netrc, any auth.json or .env) and no other repository. Run code freely with python3 (numpy is installed), each
computation under 2 minutes, scratch files under TMPDIR only. Exact algebra goes through gororoba_quantum/cd_core.py.

## Material

| Program | Read |
|---|---|
| Belenos and Ascella (photonic) | docs/evidence/quandela/noise-model/README.md, docs/evidence/quandela/seed_recurrence.json, docs/notes/quandela/belenos-capabilities.md, docs/evidence/a5-photonic-crosschecks/README.md, docs/evidence/hardware-residuals/tuna-quandela/REPORT.md |
| IBM Heron | results/live/2026-12-27T044443.777443Z/RESULT.md, results/live/2026-12-27T224405.674268Z/RESULT.md, docs/evidence/kingston-frame-angle/README.md, docs/evidence/a5-kernel-sign-decode/README.md, docs/evidence/hardware-residuals/ibm/REPORT.md |
| A_5 (32-dimensional Cayley-Dickson algebra) | docs/notes/topics/a5-hardware-algebra-synthesis.md, docs/evidence/a5-exceptional-fibers/README.md, docs/evidence/cd-sign-pauli-structure/README.md |
| TESS moving-object fits | docs/evidence/tess-tglc-star-model/: cd-bridge-results.md, gls-walsh-results.md, gls-robust-results.md, annulus-residual-results.md, gls-bins/README.md, cd-shuffle-null/README.md, inference-calibration/RESULT.md |

Unmerged work, read with `git log -p origin/main..BRANCH` or `git show BRANCH:PATH`; other sessions own these branches and
some still change: quandela/mitigation-pair (docs/evidence/belenos-mitigation-pair/README.md,
docs/design/belenos-mitigation-pair-case.md), tess/phase-transfer (PR 1568, survey-response/PHASE_TRANSFER.md),
tess/propagator-models (PR 1552), iqm/loss-by-setting (PR 1537), hephaistos-dyson-candidates (PR 1306, as
origin/hephaistos-dyson-candidates), tess/detector-calibration, tess/velocity-controls, tess/ztf-second-stage-checks,
signed-field/held-inclination, spectra/radio-lines.

## Findings so far (a finding is repeated only with new evidence)

- cd-bridge-results.md: every column-orthogonal sign family, Cayley-Dickson tables included, gives the sign-flip null one
  mean square; box kites and A_5 fibers have no map into the TESS detector. Its falsifiers are stated there.
- A review of 2026-12-27 settled: the TESS cross-sector candidate is neither confirmed nor excluded; the sector 59 offset
  median of -12.7 is on record and unexplained; modular A_5 ranks await a lift to characteristic 0; the 29.70 Hz window of
  the IBM shot records was set after the scan. Belenos was outside that review.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. One identity underlies all four programs. For a quadratic form x^T M x and a group of sign changes D_h with orthogonal
   columns, the mean of D_h M D_h over the group is diag(M). So the group mean sees the diagonal alone and every
   off-diagonal term is lost. Status: elementary. Falsifier: a program below where the averaged object is no quadratic form.
2. The lost part means something different in each program. IBM: coherent gate error is off-diagonal, and random Pauli
   frames remove it from the mean and leave it in the variance between frames (V_frame, share 0.975). A_5: the kernel of L_a
   is off-diagonal, since ||L_a e_j||^2 = |a|^2 for every basis input. TESS: correlation between time bins is off-diagonal,
   so a sign-flip null cannot see it. Status: hypothesis. Falsifier: a program whose stated effect survives the average.
3. A frame acts before the measurement and changes the state; a TESS sign flip acts after it and changes only arithmetic.
   So frames reduce coherent error as 1/k while flips reduce nothing, and the TESS counterpart of a frame is a new
   realization (sector, camera, roll). On Belenos the counterpart is a new compiled mesh. Status: hypothesis. Falsifier: a
   retained Belenos or Ascella run where averaging k seeds does not reduce the error as 1/k.
4. For a two-term operand a = e_i +- e_j write L_a^T L_a = 2 I + S. Then S has eigenvalues in {-2, 0, 2} with equal counts
   at -2 and 2, so trace(S^2) = 8 N with N the nullity, and the variance of ||L_a h||^2 over uniformly random sign vectors h
   is 16 N. So the spread over random sign inputs reads the nullity that the mean cannot see. Status: derived by hand.
   Falsifier: one two-term operand of A_4 to A_6 that breaks it. Say also where it fails for four-term operands.
5. A per-channel normalization that divides counts by a calibration figure moves the error of that figure into the result:
   the Belenos default divides by t_out, and an unnormalized kernel gave TESS sector 59 98 percent of a combined weight.
   Status: analogy. Falsifier: a reason the two do not share one error propagation.

## Questions

1. For each claim: does it hold, in what exact scope, and to which known theorem or textbook fact does it reduce? Give the
   step or number that fails. Say plainly where a link is only a shared word.
2. Name connections between any two programs, however small, that no record states. For each: its class (shared identity,
   shared estimator, shared defect, or physical link), the elementary fact it might reduce to, its falsifier, and the
   cheapest test on retained data that the link was not read from. Include links you tried and refuted.
3. Which raw records are retained and unread, or read by an analyzer that cannot see what they hold? Name file and field.
4. What question is nobody asking? Which prediction in the four programs is weakest? What surprised you?
5. Prior work: name a published method each program lacks, with title and identifier only when you are sure of it, and mark
   it "unverified" otherwise. Cryptography is out of scope.

Report ranked by consequence, under 160 lines. Tie each statement to file:line, a command with its output, or a derivation,
and mark it proved, computed, measured or hypothesis. Print the report as your answer. Stop each shell job you started, then
end with a last line `VERDICT: proceed` or `VERDICT: fix first`.
