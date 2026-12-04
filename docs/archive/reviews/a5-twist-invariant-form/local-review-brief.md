# Brief: gororoba-quantum pull request 1156, the invariant form of the twisted left multiplications

Read first: the workspace agent guide, then its reference sections "Reviews and merges detail" and the review-brief
rules, then the agent guide of this repository. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or
start a cloud resource; spawn no subagents; call no MCP tool except arxiv and zbmath for a citation check.
This machine is a build host that takes file reads and git only: run no Python, test or proof command here. A
computation you need runs on the compute workstation, each run under 5 minutes. [The execution paragraph is
redacted in this record: it named the compute host, the interpreter and the read-only checkout.] If your sandbox blocks ssh, reason from the retained files and say so. No random sampling is needed.

Material: this directory is the worktree of branch `a5-twist-invariant-form` at head 6b974c03b (fixed for the
round). Read the change with `git diff origin/main...HEAD`. Files: `docs/evidence/a5-twist-invariant-form/`
(predictions.md, README.md, result.json), `scripts/a5_twist_invariant_form.py`,
`tests/gororoba_quantum/test_a5_twist_invariant_form.py`, the row A5-745 of
`docs/evidence/a5-exceptional-fibers/ledger.tsv`, two entries of `ci/gates.json`, and
`docs/archive/reviews/a5-twist-invariant-form/pasted-claims-verification.md`. Context records:
`docs/evidence/a5-twist-invariants/README.md` (rows A5-735, A5-736) and
`docs/evidence/a5-scalar-mutation-identifiability/README.md`.

Notation: A_k is the Cayley-Dickson algebra of dimension 2^k with the sign convention of
`gororoba_quantum/cd_core.py`; for a linear map Q of the pure subspace, x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2);
L^Q_u is left multiplication by u in that product; A_u is the pure block of ordinary left multiplication by a pure u.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. For every k >= 2 and every linear Q (symmetry and definiteness not assumed), the space F(Q) of symmetric M with
   (L^Q_(e_i))^T M + M L^Q_(e_i) = 0 for all pure basis units e_i is R I when Q is scalar (zero included) and 0
   otherwise. Status: proved in prose. Support: README section "Statement and proof". Falsifier: a gap in a proof
   step, in particular the block form of L^Q_u, the claim that ker A_(e_i) on the pure space is the line R e_i at
   every k, the step from Q A_u = A_u Q^T to "e_i is an eigenvector of Q^T", and the XOR step that equalizes the
   eigenvalues; or a counterexample at any k.
2. The exact computation agrees at k = 2..5: dim F = 1 at t in {0, 1/2, 1, 2, -3}; dim F = 0 on the listed
   non-scalar twists including two non-symmetric ones; the sign-table mutant gives dim F = 2. Status: computed.
   Support: result.json, the script's --check and --self-test. Falsifier: the linear system in `form_dimension`
   does not encode the stated equation (transpose placement, symmetric parametrization, which units enter), a
   control that cannot fail, or a mutant that is not the stated one.
3. Without the symmetry of M the space G(Q) equals F(Q) on the test set except at k = 2, t = +-1, where it has
   dimension 4. Status: computed, with "G(Q) = 0 for every non-scalar Q" recorded as an open hypothesis.
   Support: README sections on G and "Open". Falsifier: a non-scalar Q with G(Q) != 0 (try to construct one, or
   prove the reduced equation of the README has only the zero solution).
4. The kernel of A_u on the pure space has dimension 1 + nullity(L_u), equal to 5 and 9 at u = e_1 + e_10 for
   k = 4, 5, so the proof's kernel step holds at basis units only. Status: computed. Falsifier: a different value.
5. R(s) = 60 (1 - s)^2 / (2 + 30 s)^2 (s = t^2) is the squared coefficient of variation of the Gram eigenvalues of
   L_(e_1) in B_t, R(1/2) = R(9) = 15/289, and s' = (1 + 7s)/(15s - 7) pairs equal values for s > 7/15. Status:
   computed and elementary. Falsifier: an arithmetic error; a wrong domain for the involution.
6. Ledger row A5-745 states no more than claims 1 to 4 and its novelty bound ("a corollary of the commutation step
   of A5-736, no literature search beyond the works held") is accurate. Status: record. Falsifier: an overclaim,
   or a known theorem or paper that already states claim 1 (name it with a citation you opened).
7. The verification table's 46 verdicts follow from their stated evidence; rows D1 to D12 (derivations) are each
   correct as mathematics. Status: record; literature rows were read on the cited pages of privately held copies,
   which you cannot open, so judge those rows for internal consistency only. Falsifier: a derivation row whose
   verdict or "smallest reason" is wrong (D6, D8, D10 and D11 carry the most content).

## Questions to answer

- Is the prose proof of claim 1 complete at every k >= 2? Name the weakest step.
- Does the result reduce to a known statement (for example about derivations, invariant forms of nonassociative
  algebras, or the structure algebra of a mutation)? Give the reference and say what remains new, if anything.
- Conjectures the evidence suggests and no record states, each with its falsifier and cheapest test.
- Defects in code, claims and records, with file:line.

Report ranked by consequence, every finding tied to a file:line, a command with its output, or a theorem name, and
marked proved, computed or hypothesis. Print it as your answer, under 150 lines.
