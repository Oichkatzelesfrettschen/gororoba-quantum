# Review record: corrections of the Stiefel search record

Subject: the literature section of `docs/evidence/a5-stiefel-pfaffian-germs/README.md` and one sentence of
`docs/evidence/stiefel-pfaffian-higher/README.md`, pull request 1502, tier T1. The brief gave four claims, each with its
falsifier: the hypercomputation report is identified without contradiction, Chatelin's pairs lie on H^perp, the counts 31
and 651, and no overstated reading scope or private path.

## Readers

| Reader | Commit | Outcome |
|---|---|---|
| agy, gemini-4-helium-medium | `e69fd23d0` | Four claims hold; one note. Exit 5: another session changed the shared git configuration, the tree itself is unchanged |
| opencode, Iceman | `7b9c9f37d` | Three claims hold, the first refuted in its wording; two findings |
| Codex, hosted | `7b9c9f37d` | No finding |
| Advisor | `03a136a20` | Asked for a disposition of the Iceman finding, a check by reference number, and this record |

The commits after `7b9c9f37d` change wording alone.

## Findings

| Finding | Disposition |
|---|---|
| Corollary 4.8.2 is paraphrased without excluding the zero pair | Fixed: "a nonzero (a, b)" |
| The Wayback paragraph still says "unlocated 2007 report" | Fixed: it names the report that Semantic Scholar lists as of 2007 |
| "dated 2007" sits beside a report of 2003 | Fixed: the index dates it 2007, the report is of 2003 |
| "read for each citation of the preprint" rests on a search for the author's name | Checked: a search for the reference number, ranges included, gives [10-12] in the 2024 paper, [14-16] twice in that of Zhilina 2023, [15, 17] in 2021 and [20-22] in Guterman and Zhilina 2023; each is background or notation |

## Checks

- Gaussian binomials: 31 subspaces of dimension 4 in GF(2)^5, 651 in GF(2)^6, exact.
- Corollary 4.8.2 and Theorem 4.8.2 read in the book, pp. 142 and 143.
- The sha256 of neither README before the change occurs in another repository of the workspace.
