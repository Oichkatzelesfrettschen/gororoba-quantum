# Review record: the sign parity of Cayley-Dickson blocks

Pull request 1369, tier T3 (gate files). `agy` on gemini-4-carbon-medium read 3d4a32497 at the owner's request and proved the three
main claims again, with checks through A_9 and rank 3. `opencode` on subq-savant-1.4-free read 4b6faeef3 and derived every step by hand.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | A two-photon readout needs the block's class for its scale, and one photon reads the parity in half the time | carbon | survives | the design candidate is removed; the README states the one-photon reading and proposes no job |
| 2 | Retained Belenos jobs already hold two-photon readings of such sign products | carbon | survives | cited as a reason against a job; the count of 96 products was not rerun |
| 3 | The 600 s month belongs to IBM | carbon | refuted | the public offer record of Quandela gives 600 QPU seconds a month (PR 1368); IBM's window has the same number |
| 4 | High-bit cancellation fails on cosets, and finiteness is trivial | carbon | survives | restricted to a subgroup; the finiteness sentence is removed |
| 5 | The closed form of the twist has predecessors | carbon | survives | credited to the sign-rank note, Ren and Zhao, and Bales |
| 6 | The replay runs serially for 33 s and checks rank 2 alone | carbon, Savant | survives | worker pool, rank 3 through A_5 |
| 7 | Theorem 7.18 of Levratti's preprint implies the case of one flat against itself | Savant | survives | credited in Scope |
| 8 | Three classes were known absent through D = 128 | Savant | confirmation | the README credits the census |
| 9 | "Hadamard sign blocks on Belenos" is loose | Savant | survives | reworded |
| 10 | "Twice the time" lacks a source | Savant | survives | the measured seconds stand in its place |
| 11 | Step 1 counts over H where the sum runs over a coset | Advisor | survives | corrected |

The first control, at A_3, held no odd block and proved nothing; the record uses A_4.

Findings: 11. Survives and fixed 9, refuted 1, confirmation 1.
