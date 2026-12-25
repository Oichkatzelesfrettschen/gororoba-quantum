# Review record: kernels of idempotents and square-zero elements

Two readers read commit 9a05ea802 with one brief of seven claims: GLM 5.3 (reasoning high) and Mistral 5 Flash (reasoning max),
both through `vibe` in a git worktree. Each run was stopped at about 12 minutes by the life of the sign-in token and asked for its
report. GLM recomputed claims 1, 2, 3 and 5 with programs of its own. Mistral checked the proofs by hand, and its program did
not finish.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| Statement 4, n = 4: the real-type idempotents have real dimension D - 2 in a variety of complex dimension D - 2, so they are not dense | GLM | refuted for the Zariski topology, which is the one semicontinuity uses: a polynomial that vanishes on the real points of the quadric vanishes on it. The text named no topology | the n = 4 case now rests on the four kernel vectors x* y, y = 1, e_8, (a, 0), (b, 0) |
| Statement 4, n = 4: Corollary 7.3 of arXiv 0905.2987 gives the multiplicity 8 on the family (a, b), a and b imaginary and independent, and states no minimum over A_4 | Mistral | survives; the reduction to that family was missing | the citation is gone, for the same reason |
| Statement 2: L_u (L_c + L_y) L_u needs e_h in the nucleus | Mistral | refuted: it uses J^2 = -I and L_y J = -J L_y alone, and GLM checked it exactly over Q at levels 4 and 5 | none |
| Row A5-791 reads as if x* and x* e_h spanned the kernel at n = 3 and 4 | GLM | survives | the row states the kernel by level |
| Conjecture: ker L is O(-2)^4 at n = 4 | GLM | refuted: 2 linear sections, not 4 | statement 7 gives O(-2)^2 + O(-3)^2 |
| The float search for dimension 20 has no retained artifact | Mistral | holds as the README says; the sentence stays marked exploratory and outside the record | none |
| Conjecture: the nullity of c + y is half the multiplicity of N(y) at every complex y | both | open; GLM's 350 samples at n = 4 and 5 agree. The eigenvalues r i and -r i of L_y have equal multiplicity since J anticommutes with L_y, so it holds where L_y is diagonalizable at them | none |
| Alternator dimension 20 in A_5 | both | open; neither reader has an argument or an element | none |

## Counts of k-potents and the kernel sheaf at level four

The same two readers read commit 64bc30ac.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| Statement 7: a common factor over Q(i) can lose degree modulo a prime | GLM | survives as a gap in the wording; the exact gcd over Q(i) is 1 (GLM) | the argument takes homogeneous forms, whose degree the reduction keeps |
| "B + B e_8 is alternative" cites no theorem | Mistral | survives | Artin and Schafer are named |
| Conjecture: nullity 4 at every null operand at n = 4 | GLM | refuted: 8 at i + e_1 | statement 7 says so |
| Conjecture: nullities above 4 occur at n = 4 | Mistral | holds: 6 and 8 at exact points | as above |
| Conjecture: the four generators are dependent exactly where the nullity exceeds 4 | GLM | open; twelve exact points agree | none |
| The stated count at q = 9 and where p divides k - 1 | both | holds in their enumerations | none |
| `formula()` tests q, not the characteristic, against k - 1, and gives 92 for 172 at D = 4, q = 9, k = 4 | Mistral | survives | the characteristic decides; the tests enumerate q = 9 |
| Conjecture: the count holds at D = 16 | GLM | holds: the proof covers every D = 2^n >= 4; not enumerated there | none |

## G_2 derivations, t_8 and the archive section

The same two readers read commit e237134dc.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| The verifier ignores the ranks and Jordan types, and two table rows are untested | GLM, Mistral | survives | types come from the ranks of all powers; the self-test covers the four types |
| The coefficient -6 is tested at one other value | Mistral | survives | the sum carries the coefficient as a symbol |
| "c near 0.3" is not refuted by integrality | Mistral | survives | the text refutes 3/10 alone |
| "A zero divisor is purely imaginary" has no proof in the section | Mistral | survives | one line of proof |
| The cited Lean module is absent from gororoba-math main | Mistral | survives | that pull request merges first, and the citation then gains digest and commit |
| The index is read on one derivation | GLM, Mistral | holds; one suffices for a simple algebra, and GLM checked 21 | the text says so |
| Row A5-793 reads `proved` where the script computes ranks | Mistral | survives | the row cites the classification by section and page |
| The third operator of the triality triple is never exercised | GLM | refuted: `triality_failures` subtracts x (-a y); the restriction to imaginary a was unstated | the text names it |
| Conjecture: the index 2^(n-3) holds on all 14 basis derivations | Mistral | holds: invariant forms on a simple algebra are proportional | none |
| Conjecture: values 2 cos(2 pi m / n) come arbitrarily near 0.3 | Mistral | holds: roots of unity are dense on the circle | none |
| Conjecture: z^2 + d, d = i t, has an attracting fixed point exactly for \|t\| below a threshold | GLM | holds: the main cardioid meets the imaginary axis at t = sin(u) (1 - cos(u)) / 2, cos(u) = (1 - sqrt 3) / 2, about 0.636 | none |
| Conjecture: some sign combinations of the A5-751 motions reach all four nonzero orbits | GLM | open; its search found two types | none |
| Conjecture: every coupling of arXiv 2612.29286 reduces to t_8 on one matrix | GLM | refuted: the file has 1623 couplings, most of them with four-forms | none |

## The whole change

Iceman, a free OpenCode Go model, read commit b1593dd1c with the dispositions above; the paid row ahead of it was closed by its
allowance. It replayed the three records and recomputed the count and the triality sum.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| The verifier of the kernel record accepts empty samples, identity levels and elements, and any schema | Iceman | survives | it demands the schema, the draw, every case and the number of draws; six tests |
| The verifier of the G_2 record accepts an empty index and any schema | Iceman | survives | schema and levels are demanded; three tests |
| The verifier of the count record ignores the formula and dimension of the control | Iceman | survives | both are checked; two tests |
| Statement 4 passes from independence at one point to the least value in one step | Iceman | survives as wording | the dense open set is named |
| The Lean proof of the count cannot be checked in this worktree | Iceman | boundary | the citation carries path, digest and commit once that pull request merges |

## Last reader

The Advisor read commit 749971255 and then e2282a5b8. In the same first pass it read the two companion changes, gororoba-math 6d7745164
and gororoba-open 2d06f9881, and had no finding against their code.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| gororoba-math `AlternatorTraceExclusion.v` was not compared before dimension 20 was called open | Advisor | survives; the file excludes rank 4 alone, so rank 12 stays open | the Pixton note cites the file and its scope |
| `formula()` is wrong at prime powers | Advisor, after Mistral | survives | the characteristic decides; q = 9 is enumerated |
| Six earlier findings have no disposition here | Advisor | survives | the rows stand above |
| The Lean citations need digest and commit before the hosted round | Advisor | survives | both modules are pinned at their merge commit |
| The central-charge paragraph has no check in the tree | Advisor | survives; the algebra holds | a test in exact fractions |

## Hosted round

Codex read commit 1141161a7.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| The draw behind the kernel samples stands in no seed ledger, since the script resolves its seeds at run time | Codex | survives | the draw is owned by the script: values 0 to 19 used, the rest unused |
| Six field enumerations run serially | Codex | survives | chunks run through the shared pool; the gate grants its workers |
| The index checks run serially | Codex | survives | the Leibniz rows, the trace ratios and the orbit ranks run through the pool; so do the identity levels and the line certificates of the kernel record |

## Conjectures settled on 2026-12-25

| Conjecture above | Result | Record |
|---|---|---|
| The nullity of c + y is half the multiplicity of N(y) at every complex y | refuted for the algebraic multiplicity at y = e_1 + e_10 + i e_11: 6 against 8; proved for the dimension of the eigenspace | [strata](../../../evidence/cd-null-operand-strata/README.md) |
| The four generators are dependent exactly where the nullity exceeds 4 | proved, with the nullities 4, 6, 8 and 10 | [strata](../../../evidence/cd-null-operand-strata/README.md) |
| Some sign combinations reach all four nonzero orbits | holds for sums of four basis derivations with signs; three terms reach two orbits | [G_2 checks](../../../evidence/cd-g2-spin8-checks/README.md) |

## Strata, box-kite counts and signed sums

GLM 5.3 (reasoning high) and Mistral 5 Flash (reasoning max) read commit a93c8b1c8 with one brief of nine claims and traced the proofs by
hand. GLM checked the sign table with a program of its own; neither ran an independent count before its report was due.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| "Rank w is at most 4" has no reason in the text | GLM | survives | w lives on a quotient of dimension 5, where an alternating form has rank at most 4 |
| The pure case does not say why f x g leaves the plane of f and g | Mistral | survives | the step is written out |
| `verify` asks only for some change under the mutant, where the text says 16 | both | survives | the value is pinned |
| `verify` accepts one case split into two entries | GLM | survives | one entry a case; the draws of a case are held by `--check`, which recomputes the record |
| `verify` of the G_2 record ignores the terms of the six derivations | Mistral | survives | they are compared with the chart |
| The bullet on (-Laplacian)^alpha names an energy, which can be read as the quadratic form, where the identity holds | both | survives as wording: the archived sentence squares the function | the bullet states the integral of the square |
| Row A5-794 omits a' x b' = 0 at the isotropic planes | Mistral | survives as wording: for a pure operand it follows | the row says so |
| "Hidden" is undefined in the box-kite record | GLM | survives | defined as T_n - B_n(S) |
| Conjecture: at n = 5 the nullity still depends on the imaginary parts alone where N(a) != 0 | GLM | open | row of the work ledger |

DeepSeek V4.1 Flash (reasoning high) read commit 1514d7698 with these dispositions. With programs of its own it compared about 230,000 null operands
over five primes with the table, counted the box-kites at dimensions 16 to 256 and enumerated the 9,660 signed sums; every number agrees. The fixes came after
this reading; the Advisor read the resolved text, and no further local reader saw it.

| Finding | Verdict | Action |
|---|---|---|
| The box-kite induction states Q_S(i, j) = -Q_s(i, j) also at i = s, where it fails | survives; the counts were unaffected | the case excludes s among i, j and i xor j, and a test holds the statement at dimension 32 |
| The proof computes one pair of an octahedron and asserts the edges of all three | survives | Q_S(i, i xor j) = Q_S(i, j) by e_i (e_i e_j) = -e_j, tested at dimension 32 |
| "-4 i(...) vol" reads as a factor i, where a contraction is meant | survives | written as the contraction |
| `verify` accepts 999 failures of 90 draws and a repeated row of signed sums | survives | both are refused; draws and first sums are held by `--check`, which recomputes the record |
| u^2 covers SO(2) over C and not over F_5 | holds; the statement is over C | the text says so |
| "Half the multiplicity" fails for the algebraic multiplicity alone | survives | the text proves the statement for the dimension of the eigenspace |
| Row A5-795 says that the numbers depend on the basis, without a second basis | survives | they are the numbers of this basis |
| The first archive bullet is known | survives | Chan and Dokovic, Proposition 2.1, is cited |
| Conjecture: the table holds over every field of odd characteristic with a square root of -1 | open; the determinant on bivectors is -2^28 (DeepSeek), and an exploratory run over F_9 and F_49 put 1,178 and 1,128 null operands on the table | row of the work ledger |

The hosted Codex round read commit b31a0a975.

| Finding | Verdict | Action |
|---|---|---|
| The constant -4 belongs to the Pfaffians of w, and w ^ w is twice that: -8 at a = e_1, b = e_2 | survives; the rank argument is unaffected, and the three local readers missed it | every statement writes (w ^ w)/2, the record names the constant by the Pfaffian, and a test holds the value at e_1, e_2 |
