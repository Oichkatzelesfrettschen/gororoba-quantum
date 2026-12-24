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

The agy seat was vacant (account quota reached, an empty report); the fallback list filled it.

| Reader | Verdict | Findings |
| --- | --- | --- |
| agy, Neon high | not run: quota | - |
| opencode, `beam-contributor` high | revise | 1 |

| # | Finding | Disposition |
| --- | --- | --- |
| 5 | The Mimura and Toda note attributes `pi_6(G_2) = Z_3` to Remark 7.12' (p. 361), which the reader read as `pi_4(G_2) = Z_2`. | Refuted: the page image of p. 361 at 200 dpi prints `pi_6(G_2) = Z_3, pi_8(F_4) = Z_2`. |

## Changes after the first pass

- Two sources registered: the 1961 printing of Atiyah and Hirzebruch (pp. 17, 18 and 31 read as images by the
  author of this record) and Mimura and Toda 1991 (pp. 359, 361, 419, 420 and 442 read as images).
- The falsifier column of row A5-394 names Mimura and Nishimoto for the `G_2` cell structure; Mimura and Toda print
  no cell decomposition of `G_2` on the pages read, in the index or in a text search of the scan.
- The second route to `d_6 = d_9 = +-2` (eight cells, Theorem 6.2 of Chapter VII, `Sq^1`, the torsion list) was
  checked by hand: the mod 2 Poincare series has eight terms, so the mod 2 boundaries vanish; the nonzero `Sq^1`
  makes each boundary twice an odd number; 2 as the only torsion prime makes the odd number a unit.

## Validation on `71b43f889`

`python3 docs/verify_sources.py`, `python3 -m unittest check_verify_sources`, `python3 scripts/check_markdown_links.py`,
`python3 -I ci/check_us_spelling.py origin/main HEAD`, `sh ci/pr_checks.sh lint` and the ledger tests (48 passed) each
exit 0.

## Open

- The component condition for Theorem A of Mostow 1962 on the five nullity-8 orbits is shown for identity
  components only.
