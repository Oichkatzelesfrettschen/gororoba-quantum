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
4. agy, "holds when both halves are imaginary" rests on one element: fixed in ecde2d3e. The script proves the determinant for every element
   by three polynomial identities, and the note states that formula.
5. agy, a list of false claims carries the tag of the script: fixed in ecde2d3e, the tag is removed.
6. Savant, the 84 operators sum to a projector and not to 1: fixed, the note names the missing element.
7. Savant, "holds one of its annihilators" reads as a property of the plane: fixed, the note names the zero divisor.
8. Savant, a column "Decided" holds undecided and vague claims: fixed, the column reads "Examined".

## Measured

The script exits 0 and six tests pass. The enumeration of four-term annihilators took 1,505 ms in one process, so it runs through
`parallel.py`; every other loop stays under the 100 ms floor (largest 83 ms).
