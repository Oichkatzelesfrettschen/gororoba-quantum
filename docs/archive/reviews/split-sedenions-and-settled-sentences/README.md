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
| Further sentences call the VB degree-3 component or Cohen-Macaulayness open (agy, iceman) | accepted; five places in the findings note and one in the characteristic-0 note |
| "Stays open here as a Rees elimination" contradicts the result (beam) | no change: it names a route that never finished; the result came by arcs |
| The 32-generator sentence omits caveats of A5-542 (agy) | no change: the paragraph states generic s2 and the box, and links the row |
| A5-005 to A5-016 are absent from `ledger.tsv` (iceman) | no change: resolved rows stand in `ledger_resolved.tsv` by rule |

Reading the status page for these findings showed that A5-597 settles the VB fiber over Q(i), which rows A5-005 and A5-016 do not mention;
the first wording of this change said characteristic 0 was not addressed, and it now cites A5-597.
