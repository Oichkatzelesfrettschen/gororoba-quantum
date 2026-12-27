# Review record: the Gram path sampler below the frontier

Tier T3. Brief: [brief.md](brief.md).

## First reader: agy, gemini-4-neon-high, on 837a3a7c3

The reader reran the self-test, the tests, the contracts lane and the full `--check` (record reproduced), checked every float
field against 50-digit arb arithmetic, and enumerated the words at n = 4 through length 4. It could not falsify Q0, the
exactness of Q1 to Q3, the equivalence of `moment` with `moment_combine` and the block route, the remaining README numbers
or the supports.

| Finding | Disposition | Commit |
|---|---|---|
| Fatal: the consequence states x = O(ln n), dropping the 1 / c factor while c rises with m, and omits the eps conditions | Fixed: the README states the proved count only, its conditions ln N_J = O(ln n) and 1 / eps = poly(n), that c rises with the support size, and that J and the per-sample cost sit outside the bound | d492de0b1 |
| Fatal: the consequence splices the ratio interval and the sample-count interval | Fixed: rho in [1, 4^n / mu] and S(eps) in [mu N_J^2 4^(-n) / eps^2, N_J^2 / eps^2], stated separately | d492de0b1 |
| Fatal: "within the range measured above the frontier" is false for the rate | Fixed: the rate lies inside the predicted band of Q4 and wider than the above-frontier range | d492de0b1 |
| Fatal: the floor-regime sentence rounds x inward and ignores k = 16 cells with a ratio up to 5.21 | Fixed: the claim is limited to the six k = 32 cells (x from 2.96 to 4.61) and names the k = 16 counterexamples | d492de0b1 |
| Serious: wrong producers pass (corrupted log2 fields, uncancelled letters, wrong degrees, missing blocks, a perturbed moment, decoupled fields) | Fixed: `validate` checks row fields, degree range, bracket order and width, moment against ratio and mu, and recomputes every log2 field; the cross-check with `moment_combine` compares both bracket ends; the self-test and a test compare `moment` with full word enumeration; tests compare letters with matrix defects and degrees with the Gram-moment rule, and reject tampered cells and a wrong mu. A missing-blocks producer is guarded by `--check` | d492de0b1 |
| Serious: the frontier and Q4 read rounded midpoints | Fixed: both read the conservative ends of the exact x bracket; the README states it | d492de0b1 |
| Sloppy: Q3 and Q4 pass on an empty set; validate divides by x without a guard | Fixed: both refuse an empty set; validate requires a positive x | d492de0b1 |

## Second reader: opencode-go/deepseek-v4.1-flash (first row of the T3 order), on 409489c5a

| Finding | Disposition | Commit |
|---|---|---|
| Fatal: validate checks only internal consistency, so a wrong producer that writes its own bytes (exact floor + 1, a scaled N_J, a missing block, an in-range wrong degree) passes it and --check | Fixed by independent controls on the producer's functions: a test compares a computed row's exact floor with eigvalsh, mu with the group route of the fixed-space producer and ln N_J with an independent sum; a test runs build_result on one support and compares mu with the group route and the second moment with word enumeration, so a missing block fails; the degree test compares with the Gram-moment rule. validate itself stays a consistency check, as its docstring says | 4b92ddc9c |
| Serious: the consequence calls the sampler polynomial where the bound covers the sample count | Fixed: the README says sample count, and names J and the cost of a word as outside the bound | 4b92ddc9c |
| Low: Q4 drops a cell whose x bracket straddles 1, and reads the rounded ln N_J | Fixed: Q4 takes every cell whose bracket reaches 1; the rounding of ln N_J (1e-6) sits far from the band edges on every cell (2.05 and 5.53 against 2 and 6) | 4b92ddc9c |
| Low: "rises with the support size" overstates two overlapping ranges | Fixed: the README says the range shifts upward and that the ranges overlap | 4b92ddc9c |

## Last reviewer: the Advisor, on 4b92ddc9c

It signed every disposition above. The fatal finding of the second reader stands as a boundary with controls: validate stays a
consistency check, and the computed fields rest on the function-level tests and on --check. It asked for the disclosure of the
verdict rules that changed after the first output (now in the README, with the rerun changing only the producer digest), a
note on two loose phrases of the unchanged predictions (now in the README), the measured gap in place of "loose by a bounded
factor", corrected timings, and a build_result test without a patch that the pool workers would not see.
