# Review record: norm defect of the sedenion product and the screen of the export

Pull request 1381, branch `topics/archive-screened-conversations`, tier T3. Two readers read one brief: `agy` on
gemini-4-neon-low at afbceed3, which ran its own exact checks, and the free `opencode-go/subq-savant-1.4-free` reader, which
could not run code and read the files of ecde2d3e.

| Claim | agy | Savant | Disposition |
|---|---|---|---|
| 1. The closed form and the 136 points | holds | holds | holds |
| 2. K = P^T P - 1 and the kernel g2 | the g2 step unchecked | holds after the fix | fixed, see 1 |
| 3. The 84 projectors as codes | a sign in the coefficient function | holds after the fix | fixed, see 2 |
| 4. The bound 1/6 | holds | holds; the measurement is incomplete as written | fixed, see 6 |
| 5. Subalgebras with zero divisors | unchecked in the script | holds; one ambiguous sentence | fixed, see 3 and 7 |
| 6. Table, tags and novelty | two tags too strong | one label | fixed, see 4, 5 and 8 |
| 7. The tests | hold | hold | holds |

## Findings and dispositions

1. agy, the kernel of P is called g2 without a check: fixed in ecde2d3e. The script shows that each of the fourteen kernel matrices is a
   derivation of the cross product.
2. agy, `signed_paulis` returns the negated coefficient where X and Z overlap an odd number of times: fixed in ecde2d3e, with a test
   on a matrix that is not symmetric. The 84 projectors are symmetric, so their verdict was unaffected.
3. agy, no check builds an eight-dimensional subalgebra: fixed in ecde2d3e for the 42 planes.
4. agy, "holds when both halves are imaginary" rests on one element: fixed in ecde2d3e. Three polynomial identities give the eigenvalues of
   L_v^T L_v for every element, hence the square of the determinant; see 9 for its sign and 11 for its source.
5. agy, a list of false claims carries the tag of the script: fixed in ecde2d3e, the tag is removed.
6. Savant, the 84 operators sum to a projector and not to 1: fixed, the note names the missing element.
7. Savant, "holds one of its annihilators" reads as a property of the plane: fixed, the note names the zero divisor.
8. Savant, a column "Decided" holds undecided and vague claims: fixed, the column reads "Examined".

## Further reader

The owner chose `opencode-go/deepseek-v4.1-flash` at the T3 offer. It read 62a24892 with the dispositions above, found no error in the
norm defect, the g2 kernel or the agreement of the two determinant formulas, and reported four defects.

9. The three identities give the square of the determinant and leave its sign open: fixed. The determinant is a polynomial whose square is
   R^2, so it is R or -R, and the script evaluates it at e0, where both are 1.
10. `subalgebras` tested one of the two signs of each plane, so disposition 3 claimed more than the check: fixed. It runs over the 84 signed
    elements and requires one span for both signs of a plane.
11. The determinant and the spectrum are published and recorded in this repository (Koebisu, Theorem 3.7; Skiouris, Theorem 4.1), and the
    section cited neither: fixed, both are cited and the script counts as a replay.
12. Disposition 4 said that the script proves the determinant, and the index names an Advisor review that this record lacked: fixed, the
    disposition is corrected and the Advisor's section follows.

## The Advisor

It read 83309ba9 with the dispositions above and confirmed 9 to 12.

13. "Stood in neither repository" was too strong: for fixed a the norm defect is the form of L_a^T L_a - |a|^2, whose eigenvalues and
    eigenspaces Theorem 7.2 of arXiv 0905.2987 gives for imaginary halves. Fixed: the item cites it and claims only the closed form that
    is symmetric in the two factors.
14. The keyword search had missed two notes, so each item was searched again in the vocabulary of the papers: fixed. The subalgebras are the
    quasi-octonion copies of Cawagas (Proposition 2), the 24 vertices are one box-kite, the two projector factors are the sectors of
    `singular_sector_dynamics.md`, and the frame constant and the span of 22 are elementary; each item says so.
15. "Mostly textbook lines" was not measured: fixed. Reading the class showed two errors of the note: one of the 1,857 records was a
    slice footer, and 59 tagged claims of the lowest rank had no verdict although the text said that every tagged claim was examined.
    The 59 have verdicts now, and a random sample of 40 describes the rest.
16. The count of 306 conversations was questioned: it stands. The ranking holds 318, and twelve were read in full before the screen.
17. The index line omitted the further reader: fixed.

## Hosted round

Codex reviewed f2c323e4 and reported no finding. The corrected counts of disposition 15 came after it and change prose alone.

## Measured

The script exits 0 and six tests pass. The enumeration of four-term annihilators took 1,505 ms in one process, so it runs through
`parallel.py`; every other loop stays under the 100 ms floor (largest 83 ms).
