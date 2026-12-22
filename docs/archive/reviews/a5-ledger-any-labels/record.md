# Field labels of the A_5 findings rows that read any

The record judges each row of
[ledger.tsv](../../../evidence/a5-exceptional-fibers/ledger.tsv) whose primes column read `any` at
commit 9b5a73af3 against the definition in `ledger.py`, then "a statement independent of the field"; the
same pull request widens that definition to rule 4 below.
The label change edits the primes cell alone: 53 rows read `char0`, 11 `both`,
7 `32009`, and 23 keep `any`. The same pull request adds prior sources to the basis cells of A5-661 and
A5-765, two rows that read `odd` before and after.

## Rules, applied in order

1. A row that states `p = 32009`, or whose deciding computation ran over that ring alone, reads `32009`.
2. A row decided by computations at both split primes reads `both`.
3. A row about real operands, H-orbits, spectra, norms, or readings of circuits built from real operands
   reads `char0`. A row that joins several clauses takes the label of its narrowest clause.
4. A row whose statement names no coefficient field, or holds over every ring that receives its integers,
   keeps `any`. A5-453, A5-500 and A5-606 hold over every commutative ring that receives Z[i] and say so in
   the claim; the vocabulary has no value for that class, and `char0` would drop the finite fields with a
   square root of -1.
5. A row whose deciding computation records no field keeps its label and reads UNRESOLVED below.

A superseded row takes the label of the row that replaces it (A5-040, A5-044, A5-052), except where its own
claim names no field (A5-076).

A label of `odd` fits a bare kernel dimension of a two-term operand (A5-764). Each row here that names
such a dimension also asserts something over a narrower field, so none takes `odd`.

## Kernel dimensions

Exact ranks (python-flint 0.9.0, `fmpz_mat` and `nmod_mat`) of left multiplication built from
`cd_core.cd_sign`. `--` marks a prime that divides a coefficient denominator. Every operand has over Q the
dimension its row states. The control `e1+e10` reads 8 over Q and 16 over F_2. All 930 two-term operands
of D = 32 read 0, 4, 8, 12 at 342, 168, 168, 252 operands over Q, F_3, F_5 and F_7, and 16 over F_2.
The self-test rejects a substituted operand and a constant sign table. The producer is
[operand_kernels.py](operand_kernels.py) and its output [operand-kernels.json](operand-kernels.json);
`operand_kernels.py --check operand-kernels.json` rebuilds the output and compares the bytes.

| Operand | D | Q | F_2 | F_3 | F_5 | F_7 |
|---|---|---|---|---|---|---|
| e1+e17 | 32 | 0 | 16 | 0 | 0 | 0 |
| e1+e9 | 32 | 0 | 16 | 0 | 0 | 0 |
| e1+e26 | 32 | 4 | 16 | 4 | 4 | 4 |
| e2+e27 | 32 | 4 | 16 | 4 | 4 | 4 |
| e17-e10 | 32 | 4 | 16 | 4 | 4 | 4 |
| e1+e10 | 32 | 8 | 16 | 8 | 8 | 8 |
| e1-e10 | 32 | 8 | 16 | 8 | 8 | 8 |
| e1+e18 | 32 | 12 | 16 | 12 | 12 | 12 |
| e17-e2 | 32 | 12 | 16 | 12 | 12 | 12 |
| e1+e24 | 32 | 12 | 16 | 12 | 12 | 12 |
| B12 | 32 | 12 | 24 | 12 | 12 | 12 |
| C8 | 32 | 8 | 24 | 8 | 8 | 8 |
| A16 | 32 | 16 | 24 | 16 | 16 | 16 |
| e1+e10-e18+e25 | 32 | 16 | 24 | 16 | 16 | 16 |
| rank path t=0 | 32 | 8 | 16 | 8 | 8 | 8 |
| rank path t=1/2 | 32 | 4 | -- | 16 | 4 | 12 |
| rank path t=1 | 32 | 12 | 16 | 12 | 12 | 12 |
| rank path t=3/2 | 32 | 4 | -- | 8 | 4 | 4 |
| rank path t=2 | 32 | 16 | 24 | 16 | 16 | 16 |
| A5-208 plane beta=-2 | 32 | 8 | 16 | 16 | 12 | 8 |
| A5-208 plane beta=-1 | 32 | 16 | 24 | 16 | 16 | 16 |
| A5-208 plane beta=-1/2 | 32 | 8 | -- | 16 | 12 | 8 |
| A5-208 plane beta=0 | 32 | 8 | 16 | 8 | 8 | 8 |
| A5-208 plane beta=1/2 | 32 | 8 | -- | 16 | 12 | 8 |
| A5-208 plane beta=1 | 32 | 16 | 24 | 16 | 16 | 16 |
| A5-208 plane beta=2 | 32 | 8 | 16 | 16 | 12 | 8 |
| A5-208 plane beta=3 | 32 | 8 | 24 | 8 | 12 | 8 |
| A5-209 plane beta=-2 | 32 | 8 | 16 | 8 | 12 | 8 |
| A5-209 plane beta=-1 | 32 | 8 | 24 | 8 | 8 | 8 |
| A5-209 plane beta=-1/2 | 32 | 8 | -- | 8 | 12 | 8 |
| A5-209 plane beta=0 | 32 | 12 | 16 | 12 | 12 | 12 |
| A5-209 plane beta=1/2 | 32 | 8 | -- | 8 | 12 | 8 |
| A5-209 plane beta=1 | 32 | 8 | 24 | 8 | 8 | 8 |
| A5-209 plane beta=2 | 32 | 8 | 16 | 8 | 12 | 8 |
| A5-209 plane beta=3 | 32 | 8 | 24 | 12 | 12 | 8 |
| A5-210 chord s=0 | 32 | 16 | 24 | 16 | 16 | 16 |
| A5-210 chord s=-1 | 32 | 8 | 24 | 8 | 8 | 8 |
| A5-210 chord s=1/2 | 32 | 8 | -- | 8 | 8 | 8 |
| A5-210 chord s=1 | 32 | 8 | 24 | 8 | 8 | 8 |
| A5-210 chord s=2 | 32 | 8 | 24 | 8 | 8 | 8 |
| n64 | 64 | 0 | 32 | 0 | 0 | 0 |
| o64 | 64 | 28 | 32 | 28 | 28 | 28 |
| n128 | 128 | 0 | 64 | 0 | 0 | 0 |
| o128 | 128 | 60 | 64 | 60 | 60 | 60 |

Operands outside A5-764 depend on the field: the rank path at t = 1/2 (A5-213) reads 4 over Q, 16 over F_3
and 12 over F_7, and the plane of A5-208 at beta = -2 reads 8 over Q and 16 over F_3.

## Verdicts

| Row | Old | New | Reason | Evidence |
|---|---|---|---|---|
| A5-004 | any | any | theorems over any Noetherian local ring, no residue-field hypothesis | claim and basis text |
| A5-013 | any | any | the doubling automorphism (a, b) -> (a, -b) is defined over Z | A5-013 basis; structure/ |
| A5-023 | any | any | the doubling automorphism (a, b) -> (a, -b) is defined over Z | A5-013 basis; structure/ |
| A5-025 | any | any | the doubling automorphism (a, b) -> (a, -b) is defined over Z | A5-013 basis; structure/ |
| A5-033 | any | both | the refuting nilpotents of X- are decided at both split primes; E8-bar also over Q(i), which one label cannot add | A5-303, A5-304; A5-449 |
| A5-034 | any | both | two minimal primes of degrees 3 and 4 | A5-020, A5-307 |
| A5-035 | any | both | two minimal primes of dimensions 5 and 4 on the header slices; also over Q(i) | A5-639; A5-449 |
| A5-037 | any | char0 | exact rank of a real base matrix of a Lie algebra | a5-kernel-bundles/result.json |
| A5-038 | any | any | argument that names no coefficient field | basis text |
| A5-039 | any | 32009 | the stalled saturation inputs are ring 32009 | working/runs/{s2,e8_b,e8nm_b,e8vb_b}/input.sing |
| A5-040 | any | both | superseded by the jet-truncated route of A5-031, which is labeled both | A5-031 |
| A5-042 | any | 32009 | msolve eliminations over F_32009 | working/kaggle-tpu/src/a5-e8vb-msolve-tpu.py; decision record |
| A5-043 | any | 32009 | minAssGTZ and minAssChar runs on ring 32009 | working/runs/k2struct/iso.sing, xm.sing |
| A5-044 | any | both | superseded by the jet-truncated route of A5-031, which is labeled both | A5-031 |
| A5-045 | any | 32009 | certificate over F_32009 | working/build/arc/arc-report.md |
| A5-046 | any | any | argument that names no coefficient field | basis text |
| A5-047 | any | any | UNRESOLVED: the ranks 137 of 265 and 53 of 240 record no field; left unchanged | findings note names no prime for this test |
| A5-049 | any | both | pair flip checked at the split-prime specializations; also over Q(i) | structure/README.md; A5-024 |
| A5-051 | any | any | argument that names no coefficient field | basis text |
| A5-052 | any | both | stage times of the successor row, both primes | A5-246 |
| A5-053 | any | any | host resource mechanism; no coefficient enters | findings note |
| A5-054 | any | any | host resource mechanism; no coefficient enters | findings note |
| A5-055 | any | any | host resource mechanism; no coefficient enters | findings note |
| A5-056 | any | any | integer arithmetic: 54 x 12 differs from 155 | claim text |
| A5-057 | any | 32009 | chart inputs are ring 32009 | working/distribute/kernels/a5-chart-* |
| A5-069 | any | both | the basis states both primes | basis text; structure/w8-kp |
| A5-074 | any | any | UNRESOLVED: the stopped symbolic run records no prime; left unchanged | structure/arcs-iso-w8/README.md |
| A5-075 | any | 32009 | the claim states p = 32009 | claim text |
| A5-076 | any | any | method claim that states no rank; its successor A5-320 is any. The ranks 20 and 24 in the basis hold over every field of characteristic other than 2 | A5-764; kernel table below |
| A5-175 | any | both | rests on L = K2 through degree 5 at both primes | basis text |
| A5-178 | any | char0 | Gram spectra are real numbers (1.528, 10.472) | census.json |
| A5-179 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-180 | any | char0 | also asserts sign patterns of the scalar mutations B_t at real t != 0, a characteristic 0 statement, so odd would be wider than the row | A5-726; kernel table below |
| A5-182 | any | char0 | also asserts sign patterns of the scalar mutations B_t at real t != 0, a characteristic 0 statement, so odd would be wider than the row | A5-726; kernel table below |
| A5-184 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-185 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-186 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-187 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-188 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-189 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-190 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-191 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-192 | any | char0 | also asserts sign patterns of the scalar mutations B_t at real t != 0, a characteristic 0 statement, so odd would be wider than the row | A5-726; kernel table below |
| A5-193 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-194 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-195 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-196 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-197 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-198 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-199 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-200 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-201 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-202 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-203 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-204 | any | any | equality of compiled meshes; no algebra operand in the claim | A5-204 analysis records |
| A5-206 | any | char0 | H-orbits of the rank strata, established over Q(i) and C | A5-359, A5-366; hardware-orbits/result.json |
| A5-207 | any | char0 | H-orbits of the rank strata, established over Q(i) and C | A5-359, A5-366; hardware-orbits/result.json |
| A5-208 | any | char0 | orbits and nullities that change with the prime | kernel table below; hardware-orbits/result.json |
| A5-209 | any | char0 | orbits and nullities that change with the prime | kernel table below; hardware-orbits/result.json |
| A5-210 | any | char0 | H-orbits of the rank strata, established over Q(i) and C | A5-359, A5-366; hardware-orbits/result.json |
| A5-211 | any | char0 | H-orbits of the rank strata, established over Q(i) and C | A5-359, A5-366; hardware-orbits/result.json |
| A5-212 | any | char0 | H-orbits of the rank strata, established over Q(i) and C | A5-359, A5-366; hardware-orbits/result.json |
| A5-213 | any | char0 | orbits and nullities that change with the prime | kernel table below; hardware-orbits/result.json |
| A5-218 | any | both | concerns the modular quadric components of W8 and E8-bar | A5-062, A5-015, A5-016 |
| A5-219 | any | char0 | float64 singular values of real matrices | contact_order.txt |
| A5-228 | any | char0 | identity or statistics of an estimator on real contrasts | nhat-bias records |
| A5-229 | any | char0 | identity or statistics of an estimator on real contrasts | nhat-bias records |
| A5-230 | any | char0 | identity or statistics of an estimator on real contrasts | nhat-bias records |
| A5-231 | any | char0 | identity or statistics of an estimator on real contrasts | nhat-bias records |
| A5-232 | any | char0 | H-orbit classes V and VB | nhat-bias/result.json; hardware_orbits.py |
| A5-233 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-234 | any | char0 | nullities 28 and 60 hold in every odd characteristic; the row also infers from real hardware ratios | nhat-bias/result_wide.json; kernel table below |
| A5-235 | any | both | Macaulay bound 167 against h_3 of W8: 600 at 32009 and at least 551 at 32029 | findings note, W8 rows; A5-139; A5-140 |
| A5-238 | any | char0 | identity or statistics of an estimator on real contrasts | nhat-bias records |
| A5-239 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-240 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-241 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-242 | any | char0 | readings, estimates or models of circuits built from real A_5 operands; real-valued quantities | collect and analysis records of the row |
| A5-243 | any | char0 | H-orbits of the rank strata, established over Q(i) and C | A5-359, A5-366; hardware-orbits/result.json |
| A5-254 | any | char0 | torus and SL(2) structure of a real Lie stabilizer | a5-klein-torus/result.json; cd-tower report |
| A5-255 | any | char0 | torus and SL(2) structure of a real Lie stabilizer | a5-klein-torus/result.json; cd-tower report |
| A5-259 | any | char0 | stabilizer and orbit dimensions over Z and Q(i) | a5-a6-stabilizer/result.json |
| A5-261 | any | char0 | proved over ordered coefficient domains | CdHalfFold.v |
| A5-266 | any | any | analysis design and registry behavior; no algebra | ledger-audit record |
| A5-267 | any | any | analysis design and registry behavior; no algebra | ledger-audit record |
| A5-288 | any | any | UNRESOLVED for the measurement: the run records no prime; the equality itself is linearity of the normal form. Left unchanged | summary.json of the run |
| A5-317 | any | char0 | H-orbits of the rank strata, established over Q(i) and C | A5-359, A5-366; hardware-orbits/result.json |
| A5-319 | any | 32009 | the claim states p = 32009 | claim text |
| A5-320 | any | any | refutation of a workload proposal that names no prime | probe.json |
| A5-372 | any | char0 | complex optical matrix compared to a rational tolerance | ascella-hardware-kernel-scope.json |
| A5-453 | any | any | stated over every commutative ring that receives Z[i] | gororoba-math Rocq sources named in the basis |
| A5-494 | any | any | identity of integer polynomials, reduced to every field | basis argument |
| A5-500 | any | any | stated over every commutative ring that receives Z[i] | gororoba-math Rocq sources named in the basis |
| A5-606 | any | any | products, split coordinates and signs are identities over Z[i] | twin-sign-relation.json |

## Residual

- A5-047, A5-074 and the run of A5-288 record no field.
- `both` rows A5-033, A5-035 and A5-049 also have Q(i) evidence; the column holds one value.
- The gororoba-math claims pin lists every findings row at a fixed commit and digests the whole line, so a
  later advance of `QUANTUM_FINDINGS` moves the digest of each changed row.

## Review

Pull request 1376, tier T3 by size. `agy` on gemini-4-neon-low read e21693ad6, and opencode on
subq-savant-1.4-free at high effort read d445bed6a, both on the six claims of [brief.md](brief.md). The second reader had
no shell.

| # | Finding | Raised by | Disposition |
|---|---|---|---|
| 1 | Rows over rings that receive Z[i] keep `any`, which the column defines as independent of the field | agy, Savant | Fixed: rule 4 and the column definition in `ledger.py` state the class |
| 2 | The producer's docstring promises a check it does not name | agy | Fixed in d445bed6a |
| 3 | The credit in A5-765 reads wider than Remark 3(iv) | agy | Fixed in d445bed6a: the credit names the identity and the multiplicativity of N |
| 4 | The header of this record omits the two credit edits | agy | Fixed in d445bed6a |
| 5 | The reviewed text quotes the conclusion of Remark 3(iv) alone, so the argument credited in A5-765 is unverified | Savant | Refuted: arXiv 2403.18645v2, opened at the remark, reaches index two through n(x^m) = n(x)^m |
| 6 | A5-040, A5-044 and A5-052 take the label of their successors, whose field their own text does not name | Savant | Boundary: the rule for superseded rows says so, and the three rows are superseded |
| 7 | A5-235 reads `both` while its basis measures h_3 >= 551 at 32029 alone | Savant | Fixed: the verdict row cites A5-140, h_3 = 600 at 32009, above the bound 167 |
| 8 | The producer maps the 44 named operands in a serial loop | hosted Codex | Fixed: `parallel.ordered_map` |
| 9 | The finite-field dimensions of the operands with more than two terms rest on one computation | hosted Codex | Fixed: a second route, the recursive doubling product with its own elimination, recomputes each one; the self-test rejects F_3 nullity 4 for the rank path at t = 1/2 |

Findings: 9. Fixed 7, refuted 1, boundary 1. The Advisor, last among the local readers, found nothing that changes a
label.
