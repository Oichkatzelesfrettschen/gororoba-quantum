# Review record: sources behind the kernel-bundle topology records

Tier T3. The brief is `brief.md` beside this record.

## First pass, head `17c45b45f`

| Reader | Verdict | Findings |
| --- | --- | --- |
| agy, Neon high | revise | 4 |
| opencode, `deepseek-v4.1-flash` high | accept | 0 |

| # | Finding | Disposition |
| --- | --- | --- |
| 1 | The Hodgkin 1975 note places the `beta(rho_i)` statement on p. 83; the page is p. 85. | Fixed in `7be72f94f`. |
| 2 | The Mostow 1955 note omits the connected-group hypothesis of the Definition and Theorem 4.1 (p. 263). | Fixed in `7be72f94f`. |
| 3 | Row A5-394 states Theorem 3.1 of Mostow 1955 without the component condition the README carries. | Fixed in `7be72f94f`. |
| 4 | The Mostow 1962 note's heading omits Sections 2 and 3. | Fixed in `7be72f94f`. |

## Later pass, head `71b43f889`

The agy seat was vacant (account quota reached, an empty report). The first fallback route, another model
through agy, was not run: the account's usage read 0 percent remaining for every model group. The free opencode
order filled the seat and chose `beam-contributor`. Its report addresses the Mimura and Toda page claims alone;
the pages listed under "Pages read as images after the first pass" cover the other claims of the later-pass brief.

| Reader | Verdict | Findings |
| --- | --- | --- |
| agy, Neon high | not run: quota | - |
| agy, another model | not run: quota | - |
| opencode, `beam-contributor` high | revise | 1 |

| # | Finding | Disposition |
| --- | --- | --- |
| 5 | The Mimura and Toda note attributes `pi_6(G_2) = Z_3` to Remark 7.12' (p. 361), which the reader read as `pi_4(G_2) = Z_2`. | Refuted: the page image of p. 361 at 200 dpi prints `pi_6(G_2) = Z_3, pi_8(F_4) = Z_2`. |

## Advisor, last reader

The Advisor read head `71b43f889` and then the head that first filed this record, with every disposition above.

| # | Ruling | Disposition |
| --- | --- | --- |
| A1 | Finding 5 is refuted by the page image; the second route to `d_6 = d_9 = +-2` is a valid deduction. | No change. |
| A2 | Four acceptance checks had not run on the merged head. | Fixed: all six ran on `71b43f889`, exit 0. |
| A3 | The pages cited after the first pass had no independent read. | Fixed: the pages listed below were read as images. |
| A4 | The falsifier column of row A5-394 changed, so the claim that only basis and evidence changed was false. | Fixed: stated here and in the pull-request body. |
| A5 | The later-pass report covers one claim, and the skipped fallback route was unrecorded. | Fixed in this record. |
| A6 | The record's link, spelling and lint checks ran before it was committed. | Fixed: rerun on the committed record, exit 0. |

The hosted round read `dc0b14bfe` and returned no finding. The commits after it change this record and merge the
default branch, which had dropped a reproduction-seed entry the branch still carried.

## Changes after the first pass

- Two sources registered: the 1961 printing of Atiyah and Hirzebruch and Mimura and Toda 1991.
- The falsifier column of row A5-394 names Mimura and Nishimoto for the `G_2` cell structure; Mimura and Toda print
  no cell decomposition of `G_2` on the pages read, in the index or in a text search of the scan.
- The second route to `d_6 = d_9 = +-2` (eight cells, Theorem 6.2 of Chapter VII, `Sq^1`, the torsion list) was
  checked by hand: the mod 2 Poincare series has eight terms, so the mod 2 boundaries vanish; the nonzero `Sq^1`
  makes each boundary twice an odd number; 2 as the only torsion prime makes the odd number a unit.

## Pages read as images after the first pass

- Atiyah and Hirzebruch 1961: pp. 8, 17, 18, 19, 31, 32, 33, 36 and 37. The class of spaces of 1.1, the theorems of
  2.1, 2.3 and 2.4, the corollary of 2.5, Theorems 5.2 and 5.3, the first special cases of 5.4,
  Proposition 5.7 with its corollary and conjecture, Theorem 5.8 and paragraph 5.9 agree with the note. Pages 7, 16, 34, 35
  and 38 and the copyright page were read as images by the registering pass alone.
- Mimura and Toda 1991: pp. 203, 347, 359, 360, 361, 416, 419, 420, 441 and 442 agree with the note. Pages 357 and 440,
  the copyright page and the index were read by the registering pass alone.

No hosted reader can open the retained PDFs, so these page reads are the check of the page claims.

## Round ledger of the nullity-8 record

`docs/evidence/a5-kernel-bundles-nullity8/ledger.md` takes no new row: the change corrects which source prints a
statement and asks no new question.

## Validation on the head that files this record

`python3 docs/verify_sources.py`, `python3 -m unittest check_verify_sources`, `python3 scripts/check_markdown_links.py`,
`python3 -I ci/check_us_spelling.py origin/main HEAD`, `sh ci/pr_checks.sh lint` and the ledger tests (48 passed) each
exit 0.

## Open

- The component condition for Theorem A of Mostow 1962 on the five nullity-8 orbits is shown for identity
  components only.
