# Review of the projective support census

## Brief

Test three claims: the block reduction for supports of two, three and four coordinates; the independent control of the 16D
four-coordinate counts; the two registry claims and their digests. Each reader gets the pages, the scripts, the retained
tables and the falsifier of each claim.

## First pass

Gemini read the head before dcf895f94.

| # | Finding (first reader) | Disposition |
|---|---|---|
| 1 | format, lint and types fail | Fixed in cdda5baf6 |
| 2 | control.py shares the sign and the elimination, and sees p = 3 alone | Fixed in 282d34f98: own doubling and elimination, 16D dependent supports at p = 5. Boundary: chunking, a second coefficient batch and the orbit weights at 32D and 64D have no independent check |
| 3 | loops over 100 ms run serially | Fixed in 71e39e1ea |
| 4 | nonzero coefficients unstated in the registry; SymPy check unscripted | Fixed in 282d34f98 and 71beceba0 |
| 5 | proof steps | Fixed in 71beceba0 and dcf895f94 |
| 6 | two early commit subjects lack a component | Boundary: a rewrite of pushed commits needs a forced push |

## Second pass

The T3 reader of the free order answered "fix first" and Mistral 5 Flash "proceed", both on dcf895f94.

| # | Finding | Disposition |
|---|---|---|
| 1 | loops inside a case run serially for seconds | Boundary: `ordered_map` runs the cases, so each worker already holds one; a map inside a worker would run inline |
| 2 | the independent control covers the 16D four-coordinate table alone | Fixed: the page says so |
| 3 | the page misstates what the two sides of the full-matrix check share | Fixed |
| 4 | an empty support set raises an unnamed NumPy error | Fixed: `four.py` refuses it by name |
| 5 | two sentences on open questions are wider than meant | Fixed: "that four does not divide", and the dimensions of the F3 rows |
| 6 | the divisibility by four may hold from dimension 8 | Fixed: tested at dimension 8 for six primes, no exception; the hypothesis now starts there |
| 7 | Mistral: the first registry claim lacks "nonzero coefficients" | Fixed |

## Replays

`control.py` prints "All 23520 full matrices agree". `four.py` reproduces the 16D rows of four.txt after the change.
