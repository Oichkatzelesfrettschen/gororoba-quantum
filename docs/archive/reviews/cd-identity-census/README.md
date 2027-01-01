# Review of the identity census and the sign automaton

Scope: `docs/evidence/cd-bracketing-depth/` (identity census, frozen pairs, prior work) and `docs/evidence/cd-sign-automaton/`, with the sentences of other records that cite them. Tier T3.

## Neon (agy, high), head `d3be40fa3`

The reader ran the checks, wrote its own counts from the sign table and opened the cited papers.

| Finding | Severity | Disposition |
|---|---|---|
| The criterion for laws with one word on each side ignores the multiplicity of a variable; (xy)(zx) = (wy)(zw) and x(x(yz)) = w(w(yz)) refute it | blocker | Fixed. The statement now asks for equal multiplicities and for nodes with distinct nonzero sums, and gives the general term c(c - 1)/2. `word_shifts` compares it with the doubling rule on all 1,818 generic words of at most five leaves in three variables; without the new term 1,704 of them fail. Both counterexamples are checked |
| The proof of the triangle count names the triple (p, q, s) where the code uses (p, q, p xor s) | defect | Fixed in the text. The code and the Walnut statement had the right triple |
| The recurrence was proved for one equation, and the triangle count uses three signs at once | defect | Fixed. The proof gives the missing step, `simple_roots` confirms it at all 67 subspaces, and `graph_triangles` counts the triangles of the graph itself at h = 8 and 16 |
| The modular comparison needs the denominator of the listed fraction in its bound | defect | Fixed. The bound is 2^70 times 2^15 against 2^92, and the script checks each divisor |
| Order of the authors of arXiv 2202.11826; section of arXiv 1102.2124 that holds the depth formula | defect | Fixed after reading both papers: J. Huang and E. Lehtonen; sections 5.3 and 6.4 |
| The step from rank 2 to rank 3 can change the sign | wording | Fixed |
| The term of two occurrences of one factor is linear and depends on the multiplicity mod 4 | wording | Fixed |
| The three substitutions are involutions, so a reversed direction would pass | missing | Fixed. The self-test uses a 5-cycle and requires its inverse to fail |
| All frozen pairs of six factors, and 144 of the 176 of seven, share a part and collapse to five factors | contribution | Adopted with its proof. It explains the common limit and answers the open question of the first version. `core` recomputes the counts, also 660, 288 and 135 at eight factors |
| The defect in the printed Table 1 of arXiv 1602.02843 | missing | Added, with the note that holds it |
| Three primes do not suffice at eight factors | prediction | Recorded under "Open" |

## DeepSeek V4.1 Flash (opencode, high), head `8d0530f47`

| Finding | Severity | Disposition |
|---|---|---|
| Equal depth totals freeze the sign, and the text compares the frozen case with the flexible law alone; x y = y x has the limit 1 | defect | Fixed. The text names the three values 0, 66/155 and 1 |
| The divisor bound of the recursion has no stated reason, and the bound at k = 8 is below 2^92 | wording | Fixed. The sum over the kept columns is 2^r or 0, which gives the divisor |
| No script tests that a collapse multiplies the count by D^(k - j) | question | Fixed. `--check` compares all 28 pairs of six factors at D = 8 with the pairs of five. The reader's own counts at D = 4 cannot fail, since the quaternions associate; its counts at D = 8 can |
| `graph_triangles` fails at h = 2, and h = 4 is not counted | question | h = 4 is counted now. At h = 2 the graph has no vertex, which the record states |
| The index says that the linearized laws have the same count | wording | Fixed |
| The archive note credits statement 2 with the rule for the edges | wording | Fixed: statement 1 |

The reader confirmed the induction of the substitutions, the two orbits, the 155 subspaces (91 entered with +1, 64 with -1), the collapse counts up to eight factors, the 23 states and the citations.

## Readers without a report

Mistral 5 Flash (vibe) ended without a finished answer, and Andorra Code reached its limit of 30 minutes. Neither counts as a reading.

## Last local reader and checks

The Advisor read the reports of both readers with their dispositions and asked for the citation of the Lean theorem before the hosted round; the depth-law record
now names it. On the head that goes to the hosted round these pass on a Linux x86-64 workstation: the six gates of the two records, the `lint` and `types` lanes of `ci/pr_checks.sh`, the seed checks and
the spelling check. Hosted checks: not run. GitHub starts no job for the account since 2026-12-31 (billing lock), and the owner admits a merge on the hosted
Codex round until it is cleared.

The hosted Codex round on 2e72ffe76 left one finding: the substitution checks ran in a serial loop that takes more than 100 ms. They and the direct counts at dimension 8 now go through
`parallel.py`, and the record states the time of the loops that stay serial.
