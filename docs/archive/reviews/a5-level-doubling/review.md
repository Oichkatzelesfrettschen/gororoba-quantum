# Level doubling checks: review record

The change adds `docs/evidence/a5-level-doubling/` with its script and test and edits rows of the A_5 findings ledger. The rules of
`workspace/review_tier.py` read tier T3. Both readers read commit b9dc01070 from one brief with seven claims.

## Readers

| Reader | Route | Outcome |
|---|---|---|
| agy `gemini-4-neon-low` | `workspace/agy-review.sh` | 3 findings; it reran the tests and recomputed the witness and the slice (e_9; 2, 4, 6) from `cd_sign` |
| opencode `opencode-go/subq-savant-1.4-free#high` | `workspace/opencode-redteam.sh --visibility public` | 6 findings and one wording note; its shell was denied, so it checked by reading and by hand |

Row 2 of the table is Savant's first finding, its second one stands in rows 3 and 4 with agy's second and third, and row 8 is the
wording note. Rows 1 to 8 are fixed in 29ffb8022, rows 9 to 11 in f88a36b5b.

## Dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy (high), Savant (low) | A5-227 speaks of independent generic points, which the witness e_1 + i e_26 is not, so the row is not refuted by it | Accepted: the row reads proved for generic pairs, with the irreducibility of V(J) x V(J) and the open conditions as its proof, and names the witness as the limit of the statement; three documents follow |
| 2 | Savant (medium) | rank C = 12 with C^3 = -4 C does not identify two adjoint modules | Accepted: the check reads both Casimir operators, Q^2 = 4 Q, rank Q = 12 and C^2 = -Q, which leaves the modules (1,0) and (0,1) |
| 3 | agy, Savant (medium) | a wrong value in section 3, the pencils or the star scan passes the tests once the record is regenerated | Accepted: a fifth test states each value |
| 4 | agy (low), Savant (medium) | 125 points do not determine a form of degree 16, and four cone points do not prove the kernel statement | Accepted: 17 x 17 points at t = 1 determine the form, and the README derives the independence of the four vectors and the bound 4 |
| 5 | Savant (low) | the empty common support is not in the record | Accepted: the record holds it for the 56 slices |
| 6 | Savant (low) | the program document lists the pencil dimension as open for every level | Accepted: it cites A5-769 |
| 7 | Savant (low) | the witness reads the first key of a counter | Accepted: one key is required, and the record holds its nullities and both border flags |
| 8 | Savant (wording) | the skew block in M_+ is C_z' | Accepted |

## Delta read

agy `gemini-4-neon-low` read the fixes on 29ffb8022 from a brief with six points. It confirmed the irreducibility argument of A5-227
with a second witness and Smith normal forms, the two Casimir operators, the determinant and the kernel frame, and the argument of
A5-399, which moved to proved after the first pass.

| # | Finding | Disposition |
|---|---|---|
| 9 | (medium) the cone test reads the second prime by its keys alone | Accepted: both primes are compared in full |
| 10 | (medium) the test leaves the map identities, the number of cone points, the commutant signature, the slice totals and the first exception unread | Accepted: each is stated |
| 11 | (low) two lines of the null-slice program document keep the converse of A5-617 and call the level 16 unchecked | Accepted: both cite the record |

## Further readers and the Advisor

The owner was offered further readers on f88a36b5b and chose none (2026-12-22). The Advisor read that head with the dispositions above
and overturned none. Its points:

| # | Point | Disposition |
|---|---|---|
| 12 | A5-227 is stated for every odd characteristic, and its nonempty open set was read at two primes | Fixed in the commit of this line: the integer Smith forms of all 7,056 pairs have no invariant factor above 2 |
| 13 | the README names Lean theorems by commit without path and digest | Fixed in the same commit |
| 14 | A5-225 reads proved while the claims row of gororoba-math calls the values at i = j open | Boundary: the row gives a written argument for the 92 degenerate pairs, and only its Lean form is open |
| 15 | the reader counts and the fixing commits | Fixed in the same commit |

## Hosted round

Codex read e7b235f62 and left two findings.

| # | Finding | Disposition |
|---|---|---|
| 16 | (P1) the test recomputes the whole record on every pull request | Fixed: gate `core-a5-level-doubling` of `ci/gates.json` holds the comparison through `--check`, and the test reads one point of each scan and the slice |
| 17 | (P1) the clean-slice scans of the star criterion run serially | Fixed: `star_item` runs one time axis through `parallel.py`; the record keeps its bytes. The 289 determinants of the slice take 6 ms serially |

Rows 16 and 17 are fixed in 6d01a4aa3. agy `gemini-4-neon-low` read that commit and confirmed the order of the parallel scan and the gate
entry.

| # | Finding | Disposition |
|---|---|---|
| 18 | (medium) `--check` reads text, so a record with other line ends passes | Fixed in the commit that adds this row: it compares bytes, and the test plants both changes |
| 19 | (medium) the test sums the star counts without their kinds | Fixed in the same commit: it states the four counts |

## Validation

`python3 -m pytest tests/scripts/test_a5_level_doubling_checks.py`: 6 passed. The command of gate
`core-a5-level-doubling`: exit 0. `ledger.py --check` exit 0.
`scripts/check_markdown_links.py`: every link resolves. The full suite is read on the hosted checks.
