# Review of the Hephaistos contaminant ledger after four papers were read in full

## Brief

Five claims: every value of the four papers stands on the page named; Zackrisson2026 rejects its 6 and 60 as contamination rates; the
expected numbers and densities are right; Ren2024 misconverts its density; the page states D at the strength of the paper. The falsifier of
each is a page, a table or a recomputation that differs.

## First pass

Gemini Helium medium read 66a77de9e and answered "fix first".

| # | Finding | Disposition |
|---|---|---|
| 1 | `candidates.tsv` states a brightness temperature above 1e8 K for G without its error | Fixed in dd03dec6c |
| 2 | Table 3 is cited for the redshift, the morphology and the class of D | Fixed in dd03dec6c: Sections 4.1, 4.2.2 and 4.3 |
| 3 | the density argument lacks its radius, the Poisson tail and the rounding in Blain2024 | Fixed in dd03dec6c |
| 4 | the core index of G has the opposite sign from the fluxes of the paper | Fixed in dd03dec6c: both values stand |

## Second pass

Iceman, Iceman contributor and Mistral 5 Flash read dd03dec6c. Iceman and Mistral 5 Flash answered "fix first", Iceman contributor
"proceed". All three reproduced every expected number and density.

| # | Finding | Disposition |
|---|---|---|
| 1 | Section 4.2.2 does not hold the point source of D (two readers) | Refuted: its text gives the point-like appearance in Figure 1 as support; the two-column extract places the line above the heading. The word is now "point-like" |
| 2 | the bullet of Ren2025 mixes the paper with a reading and a computation (two readers) | Fixed: each sentence carries its tag |
| 3 | the bound of 10^8 K does not rest on the size, it is not significant | Fixed |
| 4 | the 15,000 per steradian is the estimate of Suazo2024 | Fixed |
| 5 | the fainter population stands in Section 5, outside 5.1 | Refuted: the passage lies between the headings 5.1 and 5.2 |
| 6 | "marks the figure" can read as a value printed by Blain2024 | Fixed: the value is marked as computed here |
| 7 | the section of the density in Blain2024 is not confirmed | Refuted: "3 WISE-DETECTED BACKGROUND GALAXIES" holds it, with footnote 6 |
| 8 | "seven candidates" names no list | Fixed |
| 9 | the probability at 3.25 arcsec names no density | Fixed |
| 10 | the conclusion adds that D is fainter than the known Hot DOGs | Fixed: the caveat stands beside the claim |
| 11 | the probability at a mean of 1.3 is 4.0e-4 | Refuted: the mean is 1.28 before rounding, which gives 3.7e-4 |

Conjecture left open by all three: a population of 0.55 to 0.78 per square degree about 1 mag below the limit of Assef et al. (2015) would
account for the candidates. The page names the count that tests it.

## Advisor

Ruling on 22cb83c51: proceed to the hosted round. It rules from this record and not from the papers, and confirms refutation 11: a Poisson
count reaches seven with probability 3.7e-4 at a mean of 1.28 and 4.0e-4 at 1.3.
