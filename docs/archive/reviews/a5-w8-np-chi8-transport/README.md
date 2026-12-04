# W8 -> N+ by chi_8 transport (PR 1153, A5-742): local review

The owner chose the reviewers on 2026-12-03: codex daybreak-blue high, agy Hydrogen high and grok as reviewers, and
agy Flash high and opencode glm as red teams. agy Flash was absent from the account's model list, and the owner
named agy Neon medium in its place. A session-side read-only review ran first. The Advisor read last, twice.

| Report | Head read | Mode |
|---|---|---|
| [session review](session-review.md) | fe681e308 | read-only, no computation |
| [codex](codex.md) | fe681e308 | review |
| [grok](grok.md) | fe681e308 | review |
| [agy Hydrogen high](agy-gemini-4-hydrogen-high.md) | fe681e308 | review |
| [opencode glm](opencode-glm-5.3.md) | fe681e308 | red team, shell denied |
| [agy Neon medium](agy-gemini-4-neon-medium.md) | 1ad1a055c | red team, after the fixes |

| Finding | Reviewer | Disposition |
|---|---|---|
| Transversality of the N+ weight slice was a premise with no check | session review, codex, Hydrogen | fixed in f6826d66f to 09f936a16: T10 computes the orbit tangent (rank 6) and the joint rank with the nine normals (15); its expectation was written before the first run |
| "Every premise checked exactly" overstated T4 and the all-parameter rank statement, which are deductions | session review, grok | fixed: the README and the pull-request text mark T4 and the rank statement as deductions |
| The producer was outside the type lane | codex | fixed: added to `typed_files` of `ci/pr_checks.sh` |
| Verdict coverage: fields that `verdicts()` read without a mutant | codex, opencode | fixed: mutants added (24 at 1ad1a055c) |
| T4's Iso step was one sentence short; the slice-matrix entries were unchecked | Hydrogen | fixed in c6994dcf0: the sentence, a verdict on the entry set and a mutant |
| The T10 control (one normal replaced by a tangent vector) is forced to rank at most 14 by counting | Advisor, first pass | fixed in 1ad1a055c: the control is removed and the README says why; a tangent-rank mutant stays |
| `verdicts()` accepted a slice matrix that is not a signed permutation, and a zero limit vector | Neon 1, 2 | fixed in 0b45e1bfe: two verdicts and two mutants (26) |
| The N+ frame F and det B(0) are read from retained records, not rebuilt | Neon 3, Hydrogen | boundary: A5-474 and A5-475 are proved rows; stated as residual risk in the pull request |
| chi_4 on the X pairs and chi_9 are recorded without a verdict; three checked fields have no mutant | Neon 4 | boundary: `--check` recomputes them and compares bytes; the self-test covers the verdict function only, as the README states |
| The self-test mutates recorded fields, not the computation | session review | boundary: stated in the README; the mathematical controls run inside `--check` |
| Hosted Codex (9499a34f6), P1: the 105 chart entries of `chart_binding()` are compared in a serial loop | hosted Codex | boundary: the two loops take 0.14 s together (measured, three calls); a pool costs more than the loop, and the closure reductions already run through `parallel.ordered_map` |
| Conjectures: the N+ Iso germ pullback by the same route; a closed formula for the induced map on W8 -> N- | grok, Hydrogen | recorded, not run |

The Advisor's second pass accepted the table and asked for this record, the pull-request text at the final head
and the check results on the final head before the hosted round.

Validation at 0b45e1bfe on the compute workstation (Singular 4.4.1): both gates pass, `ledger.py --check` exits 0,
lint and types exit 0.
