# Iso -> N- induced-map theorem and germ equality (PR 1154, A5-743, A5-744): local review

The owner chose the same reviewers as for PR 1153 on 2026-12-03: codex daybreak-blue high, agy Hydrogen high and
grok as reviewers, opencode glm and agy Neon medium (in place of the absent agy Flash) as red teams. The Advisor
read last.

| Report | Head read | Mode |
|---|---|---|
| [codex](codex.md) | f41ff51d2 | review |
| [agy Hydrogen high](agy-gemini-4-hydrogen-high.md) | f41ff51d2 | review |
| [grok](grok.md) | f41ff51d2 with uncommitted edits of theorem.md | review |
| [opencode glm](opencode-glm-5.3.md) | f41ff51d2 with uncommitted edits of theorem.md | red team, shell denied |
| [agy Neon medium](agy-gemini-4-neon-medium.md) | 43e07df1d | red team, after the fixes |

grok and opencode started while the first fixes to theorem.md sat uncommitted in the worktree, so their findings
on parts U and L address a text between f41ff51d2 and 43e07df1d. Each finding below was checked against 43e07df1d.

| Finding | Reviewer | Disposition |
|---|---|---|
| Item 2 claimed isomorphisms of the algebraic Rees algebras through an analytic chart map | codex, Hydrogen | fixed in 515721c91: analytic Rees algebras and algebraic fiber cones only; no algebraic Rees map is claimed |
| U2 was typed over the wrong ring and stated as an equality | codex, grok | fixed: a congruence modulo m I_S over kappa = R/m, with pf6 and pf8 of S in m I_S |
| U3 read as a map on I/mI | codex | fixed: a formula for classes; the ledger row follows in 904cb6555 |
| The germ arrow of item 1 pointed the wrong way | grok | fixed: psi carries V(J0) onto the header germ, and psi^* carries I_H onto I_W |
| Part P: irreducible fibers over an irreducible base do not give irreducibility; reducedness was asserted | codex, grok, Hydrogen, opencode | fixed: transitivity of SO(7, C) on nonzero null vectors, Krull's bound for the part u' = 0, R_0 and S_1; A5-366 is cited as an independent route |
| L3 used invariance of an ideal not yet known reduced; L4 needed the ideal equality and that the h_j generate; L6 cited no flatness source | Hydrogen, grok, opencode | fixed: reducedness from A5-744 part P, congruence invariance of the 10-Pfaffian ideal, Nakayama, and flatness of O -> O^an through the completion |
| K3 is vacuous: it tests the wrong scalar | codex | refuted: `OQ` is the unit of Q(i) (`iso_nm_induced_map.py:63`), and K3 changes 40 entries |
| K3 had no mutant | opencode | fixed in 43e07df1d (24 mutants) |
| `verdicts()` accepted a bool or a negative count | Neon 1 | fixed in 7ef059580: counts are ints at least 1; one mutant per producer (25 and 21) |
| C^* acts through a square root, so rho is single-valued near the identity only | Neon 3 | fixed in 7ef059580: stated under Objects; L3 and L4 use g near the identity |
| Witt's theorem gives O(7, C), not SO(7, C) | Advisor | fixed in 904cb6555: the reflection clause |
| The two producers read the basepoint from two retained files without asserting that they agree; two JSON inputs are outside `SOURCES` | Neon 2 | boundary: A6a (the header frame) and A1 (invertible pivot blocks, X(0) = D(0) = 0) fail for another basepoint |
| `unit.txt` cofactors are not checked free of v; a dummy argument of `closures` | Hydrogen, Neon 4 | boundary: the file is pinned by sha256 and holds no v; the identities are compared as polynomials |
| `equivariance.flipped_failures` has no verdict; two checked fields have no mutant | Neon 4 | boundary: recomputed and byte-compared by `--check` |
| Hosted Codex (21e12b794), P1: the 210 equivariance checks run in a serial loop | hosted Codex | boundary: `equivariance()` takes 0.33 s on a first call and 0.14 s on a second (measured); a pool costs more than the loop, and the Schur identities and minors already run through `parallel.ordered_map` |
| Conjectures: the same germ equality at N+ from `map-ip-qi.sing`; c SC^T M as a closed formula on W8 -> N- | grok, Hydrogen | recorded, not run |

The Advisor's last pass accepted the table and asked for the ledger row to follow the restated theorem, this
record, and the pull-request text and check results on the final head.

Validation at 7ef059580 on the compute workstation: the four gates pass, `ledger.py --check` exits 0, the link
check, lint and types exit 0. 904cb6555 changes text only.
