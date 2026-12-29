# Review of rank transfer and physical offset pairing

## Brief and scope

Base 1756f1d6a and candidate 554ad1075 define a T3 numerical change.
Challenge the order-statistic count, minimum batch sizes, inclusive
two-sample scan, overlap protection, physical phase labels, velocity
requirement and timing scope. Recount a claim independently and
identify a counterexample each test would accept. Give the source,
evidence, consequence and remedy. Use the retained spread, repeat
and blank data, the control and trajectory modules and their tests.
Exclude new observations and external submissions. The second pass
checks the resolved head and the dispositions of the first.

## First assessment and independent read

The initial assessment checks the direct label enumeration, 183/55
split and support exclusions. A one-pixel separation in either group
passes the old check. The retained geometry already passes both.
SciPy reproduces the rank scan and beta-binomial probabilities.

Neon high through agy reaches four minutes without a verdict. Sonnet
high through agy returns a complete report at 554ad1075. Branch
tracking and worktree metadata change during the read. The reviewed
commit and files remain unchanged. The report has four findings.

1. The proposed timing objection rests on an estimate. A repeat gives
   3.62 to 3.64 ms with concurrent tests. A separate call counter
   verifies 34,453 footprint pairs per replay. Commit e3c077285
   documents the timed operations and repeat count.
2. A missing probability numerator could pass the unit tests. Commit
   e3c077285 adds a 2/5 probability limit with minimum batch two.
3. Testing just the fully separated split misses a constant flag
   count in isolation. Commit e3c077285 checks every small label order.
4. The geometry helper enforces a fixed sample floor. Commit e3c077285
   uses the rank calculation at the requested level and retains the
   original 1% default. A coarser split exercises the difference.

The first reader also proposes spatial controls. Sorting the 183
training locations by row and then column and holding the first or
last 55 against the rest gives exploratory scan tails 0.774376 and
0.463502. Both splits give zero and two flags at 1% and 5%. The splits
overlap and cannot establish exchangeability. The proposed crossed
seed experiment remains necessary for attributing a phase effect.
Marques, Theorem 1 on PDF page 3, gives the complementary count law.

## Second assessment and acting reconciliation

The free DeepSeek and Big Pickle routes report a quota limit. Iceman
and Flint reach their time limits without a verdict. Muse Ember is
unavailable. The Lightning run stops after its reader attempts local
installation outside the brief. Neither installation succeeds. The
review tree stays clean. The remaining evaluation uses only the public
diff and a text-only reader.

NVIDIA Nemotron 3.5 Super VL 120B checks e3c077285. The reader
confirms the rank law, both minimum budgets, scan boundary, spatial
exclusion and phase arithmetic. It proposes an explicit empty-batch
guard. The acting reconciliation refutes the missing guard. The
shared _scores check requires a nonempty tuple for each argument
before _split returns. test_invalid_transfer supplies the empty
list on each side of both estimators and requires ValueError.

The 91-file TESS replay at 554ad1075 passes 1,548 tests and 182
subtests with CUDA and Triton. The revised e3c077285 passes all 26
focused tests. The independent full arc addition on main at 5c26e6b48
passes nine tests and 20 subtests separately. Neither a test run nor
a local rank scan supplies independent survey calibration.

## Hosted review

The reviewer measures 130 to 133 ms for the serial enumeration
in isolation. The production timing covers a different calculation.
The test now maps independent sample-size pairs through the common
process pool and checks all returned label counts in order.
One and three workers return identical counts for 912 label orders
across the 25 cases. Each case checks its own exact masses and tails.
