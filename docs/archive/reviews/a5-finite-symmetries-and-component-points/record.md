# Review of the finite symmetries of A_5, the degree-20 W8 component and the component point counts

Tier T3. The brief asks if the finite action is proved, if the degree-20 component is identified, if the counts and their
prediction stand, and which sentence of the records lacks a check.

## First reader: Gemini Neon high, at 5db80b279

Verdict: fix first.

| # | Finding | Disposition |
|---|---|---|
| 1 | That the involutions carry H-orbits to H-orbits is asserted and not checked | Fixed in 8854fed39: conjugation by each sign matrix keeps the Lie algebra of H |
| 2 | The counter runs serially | Fixed: the repository's pool |
| 3 | The exclusion of Segre sections holds over F_5 only | Fixed: the statement names the group over F_5, and the exclusion over every extension rests on the singular locus (A5-806) |
| 4 | Controls that cannot fail, and input that is not validated | Fixed: a quarter-turn mutant, rows 0 and 16, complex linearity, homogeneous input, distinct degrees |
| 5 | The field and a Hilbert-function sentence are wrong | Fixed: Q(sqrt 3) is stated and the sentence is gone |
| 6 | Conjecture: an explicit linear map carries the component to the section w = 0 | Confirmed with a script of its own (5fb65191f) |

## Second pass: DeepSeek V4.1 Flash high, Mistral 5 Flash and Andorra, at b3a4c6631

DeepSeek: fix first. Mistral and Andorra: proceed.

| # | Finding | Disposition |
|---|---|---|
| 1 | A5-456 already proves that the degree-20 prime is a hyperplane section of the same closure, and the row does not cite it (DeepSeek) | Confirmed: README, script and row cite A5-456 and claim the equations of Z, the linear-algebra proof, the singular locus and the exclusion of the Segre sections only |
| 2 | The two involutions induce one permutation, so the action has an image of order two and not Z_2 x Z_2 (DeepSeek) | Confirmed and fixed |
| 3 | That the group has order 36 is not checked (DeepSeek, Mistral) | Fixed: the record counts the distinct products, and a trivial psi_4 gives 12 |
| 4 | A5-013 does not name V^a+ and V^a- (DeepSeek) | Fixed in the row |
| 5 | That H is defined over Q is not checked (Mistral, DeepSeek) | Fixed: the entries of the generators are required to be rational |
| 6 | `normalizer_kind` without its guard passes the self-test (DeepSeek) | Fixed: a map with one changed split sign must be refused |
| 7 | A second variable order equal to the first passes every check (DeepSeek) | Fixed: the two orders are required to differ |
| 8 | The control on the root of -1 changes PHI and w together; a dropped rank check passes (DeepSeek) | Fixed: each is changed alone, and a test changes three ranks of the record |
| 9 | The F_9 counts that the predictions name are not retained (Andorra, DeepSeek) | Boundary: the predictions keep their committed bytes; the README says that those counts support nothing |
| 10 | The last two formulas are fitted, and their derivation is not written (Mistral) | Fixed: their coefficients are the base-5 digits of the F_5 counts; the F_13 counts are the test |
| 11 | The nullity of N+ and N- enters through a default (Mistral) | Fixed: an explicit table |
| 12 | Five coordinates that PHI sends to zero are not named (Mistral) | Fixed |
| 13 | The tests call `self_test` only, so an empty exchange table passes (Andorra) | Refuted at that head, where a test rebuilt the record through `validate`; since the hosted round the gate does that, and a test changes one orbit of the record and expects `validate` to refuse it |
| 14 | The rank-4 section as the adjoint variety names no reason; who proposed the map is no evidence (DeepSeek) | Fixed: the incidence variety is named, the sentence on the map is gone |
| 15 | The gate times are low (Mistral, DeepSeek) | Fixed: 3 s and 65 s |
| 16 | The README gives the singular locus as the points with a = 0, and the script proves containment only (DeepSeek) | Fixed: the text says singular at least there, which is all the exclusion uses |

Readers counted again with code of their own: small cases by brute force (Mistral), every set over F_13 in reversed order and over
F_17 at one root, where all seven formulas hold (DeepSeek). The F_17 counts are not retained here.

Open hypotheses of the readers, none tested: `eps_4 eps_5` acts on the W8 coordinates as an involution that is no scalar;
the intersection of the two W8 components is irreducible of degree 10; the degree-30 component is a section of a higher
Segre embedding, or a cone over a surface. A5-456 already gives a parametrization of the degree-30 component.

## Advisor, at d1577bd79

| # | Finding | Disposition |
|---|---|---|
| 1 | The finding on the singular locus has no disposition | Fixed: row 16 above |
| 2 | The checks ran on the branch and not on the head merged with main; the link check did not run | Fixed: run on the merged head |
| 3 | No reader saw the paragraph of `ci/layout-and-gates.md` | Checked against PR 773, which counts 1,355 float-carrying or non-JSON files in 55 gates; the class is now named so |

## Hosted Codex, at e4beaaf38

| # | Finding | Disposition |
|---|---|---|
| 1 | The tests replay retained records inside the behavioral suite | Fixed: the replays stay in the three gates, and the tests use constructed inputs |
| 2 | The counts of the Segre sections and of the section of Z run serially | Fixed: both go through the shared pool |

The merge check then failed on two scripts of one module name, so the counter is `component_point_counts.py`; only the link
of the predictions changed.
