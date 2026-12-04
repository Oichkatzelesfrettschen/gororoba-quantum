# Review record: Iso -> N- two-sided real limits (pull request 1166)

Two command-line reviewers read the change at commit `738fe1af578422f350dc3d3950b1bcbee37f2c2a` on one brief, read-only
and without rerunning any computation: `codex` (gpt-daybreak-blue, high effort) and `grok`. Neither found a
counterexample to the statement of row A5-750, and both judged `survives` the right status. The findings below were
checked against the source before any edit.

## Findings and resolution

| Finding (reviewer) | Verdict against the source | Resolution |
|---|---|---|
| `iso_on_arc` lists the four germ residuals in the order of the W8 producer, (s4, s7, quadric, s8), while the record declares J0 as (s4, s7, s8, quadric) (codex) | Confirmed: the quadric residual 218 r^2 of iso-flip sat in position three | `iso_on_arc` is a map keyed by generator, and the verdict reads `s8` by name |
| The iso-c limit lying off the degree-20 prime of K_W8 is reported and not gated (codex) | Confirmed: the expectation was `None` | The expectation is `False`, with a record mutant that sets the degree-20 count to zero |
| The identification Gamma_0 = Proj F(I) is labeled a cited theorem, while its bridge (Schur kernel, Pfaffians as Pluecker coordinates, graph closure as blowup) is an argument of the record (codex) | Confirmed | The table of the README separates the cited inputs from the argument, marked as carrying no machine check |
| "Every prediction held" overstates: the second clause of L7 is not evaluated, and L8 and L9 are hypotheses (grok, codex) | Confirmed | The sentence names what was evaluated, what was not, and the one unpredicted observation |
| The README states rank 10 for small r != 0 from samples at r = 0 and r = 3/7 without the connecting step (grok); codex judged the step supplied by the finite ten-minor order | Both hold: the conclusion is sound and the sentence was missing | The README states the step: every principal 12 x 12 minor vanishes identically and a principal 10 x 10 minor has finite order |
| The ledger basis says iso-flip has rank 12; the record supports rank 12 at r = 3/7 (grok) | Confirmed | The ledger basis says "rank 12 at r = 3/7" |
| The 19 record mutants exercise the verdict function, not the computation; b-tangent's rank 8 is gated at one parameter value (both) | Confirmed | The verdict requires every 10 x 10 minor of b-tangent to vanish, with a mutant; the self-test requires `predictions_held`; the README says which mutants recompute. Two source mutants of the producer, run outside the reviewers (an iso-c coefficient 5 r^2 -> 6 r^2, and the rank test disabled), fail `--check` and `--self-test` respectively |
| A5-421, cited for the weight slice, has status `survives` (both) | Confirmed, and its open obligation is unused here | The README says so |
| The Singular replay gate is on demand, so ordinary checks run the self-test alone (codex) | Confirmed; this follows the repository rule for Singular replays | No change |

## Advisor pass

The Advisor read both reports and the resolutions last. It found nothing that changes the result and asked for: the
ledger basis to carry the narrowed prediction sentence and the mutant count of 21; a regression test of the named
residuals and of the degree-20 gate (added); a sentence naming the generating set the residuals use, whose quadric is
the W8 one (added); and a statement that `predictions.md` changed after the round in its ledger id alone (two
lines, A5-748 to A5-750, because `main` took A5-748 during the round), which `git diff e304c6cc2 HEAD` on that file
shows.

## Hosted review

The hosted Codex review of commit `05f5389d3` raised one finding: the two X exclusion rows ran serially after the
process pool. Each row is now a stage of the same `parallel.ordered_map` call; the regenerated record differs in
`producer_sha256` alone.

## Status

A5-750 stays `survives`. Both reviewers name the same weakest steps: curve selection for the realization of every
point of Gamma_0, and the graph-to-fiber-cone bridge, which row A5-743 also carries as an argument. Promotion follows
the pattern of A5-741 (a review accepting the argument) or a machine-checked universal Pfaffian lemma and local
product.

## Conjectures the reviewers proposed, none tested

- Gamma_0 meet C_20 is a threefold; test: the dimension of K_Iso plus the pullback of the degree-20 prime.
- Gamma_0 lies in C_30 scheme-theoretically; test: reduce the degree-30 generators modulo K_Iso through the map of A5-731.
- The character chi_8 of A5-742 transports the statement to Iso -> N+.
