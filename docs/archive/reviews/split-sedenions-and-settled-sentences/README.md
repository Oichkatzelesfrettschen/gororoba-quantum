# Review record: split sedenions and settled sentences

Change: the derivation trace invariant of `docs/notes/packages/manual/checks/algebra_interplay.py` and the sentences of the A_5 notes that
called settled results open. Tier T2.

| Reader | Head | Verdict |
|---|---|---|
| agy, gemini-helium-medium | 2eb6147d0 | fix first |
| opencode, iceman-contributor-free | 2af36b559 | fix first |
| opencode, beam-contributor | 2af36b559 | fix first |

| Finding | Disposition |
|---|---|
| The elimination has no check of its own (all three) | accepted; every basis vector is multiplied out against the Leibniz rule, and the form must be symmetric |
| Which signatures the other doubling parameters give | agy computed all 16 vectors: (0, 14) for the two with compact octonion parent, (8, 6) for the other 14; no retained check holds this |
| McCrimmon's hypotheses are not shown to hold | refuted for the reals: Theorem 4.1 was read on the page and asks for scalars without 2- or 3-torsion; the note states that condition and the action on pairs |
| Further sentences call the VB degree-3 component or Cohen-Macaulayness open (agy, iceman) | accepted; six places in the findings note and one in the characteristic-0 note |
| "Stays open here as a Rees elimination" contradicts the result (beam) | no change: it names a route that never finished; the result came by arcs |
| The 32-generator heading lost its state and the sentence omits caveats of A5-542 (agy) | accepted for the heading, which reads survives; the paragraph states generic s2 and the box, and links the row |
| The formula in dimensions 64 and up rests on a written proof, with integer checks of the attaining family alone (beam) | no change: the sentence says so; no findings-ledger row holds this result |
| A review copy under `a5-exceptional-fibers/working/consult-round3` has the old wording | no change: it is the text a past reader was given |
| A5-005 to A5-016 are absent from `ledger.tsv` (iceman) | no change: resolved rows stand in `ledger_resolved.tsv` by rule |

Reading the status page for these findings showed that A5-597 settles the VB fiber over Q(i), which rows A5-005 and A5-016 do not mention;
the first wording of this change said characteristic 0 was not addressed, and it now cites A5-597.

## Literature

Searched on 2026-12-26: OpenAlex by keyword (Cayley-Dickson, derivations, isomorphism or classification; 20 works, titles and abstracts of
the first eight) and two web searches (real forms of split sedenion derivations; Schafer 1954). Read on the page: McCrimmon 1985, abstract and
Theorem 4.1 with its proof. Not opened: Schafer 1954. No source found states the classification of these two real forms. The abstract of
Wilmot, arXiv 2505.11747v4, sorts split sedenion algebras by 180 and 84 zero divisors. An exploratory count of imaginary two-term zero
divisors gives 112 for one split doubling over the octonions, 160 for the all-split tower and 84 for the sedenions, so his classes are not
matched to these two tables.

## Pinned bytes

The digests of the changed package files before this change stand in `results/kaggle/*/submission.json` alone, which record the tree each past job
was given and already differ from the present tree in other files; none is a live binding.
