# Kingston transfer of the Gram classifier

One new calibration tests whether a preselected classifier still works across all 16 sign
patterns on the same device. The result decides whether the four-wire pattern library stays
eligible for packed classification or needs diagnosis before reuse. A classical calculation
already gives each label. Aer models independent calibrated errors. It cannot measure correlated
errors, drift or state preparation across the simultaneously occupied Kingston sites.

## Predictor and comparison

For the two-by-two signed block M, put B = M/2 and G = B* B, where * denotes conjugate
transpose. The four entries of M have unit modulus, so tr G = 1. Singular blocks give
eigenvalues (1,0). The other sign patterns have orthogonal columns and give (1/2,1/2).
The first moment tr G/2 is always 1/2. Both selector bits zero at the second moment has
probability tr(G²)/2 = 1/2 or 1/4. The midpoint 3/8 gives equal ideal margins of 1/8.
The [pattern module](../../../gororoba_quantum/pathion_gram_moment_tower.py) implements the
eight real and eight complex patterns. The 416 block occurrences reuse their pattern labels.

The [November 29 measurements](../2026-11-29T165013.404827Z/collect.json) give 15 replicas,
zero wrong classifications over 240 pattern-replica cells and mean aligned and misaligned
values 0.471275 and 0.249155. The new dry plan predicts 0.487710 and 0.252949 and a
minimum pooled margin 0.110596. The planned first-moment mean is 0.499112. These are Aer
predictions. A fresh selection can reuse old sites. It tests the placement procedure together with calibration.
The comparison cannot attribute a change uniquely to time.

## Allocation and admission

One default IBM Open Plan job on ibm_kingston runs pathion_gram_transfer. The 35 static
circuits include 32 moment circuits, one isolated repeat of the first second-moment
circuit on replica zero, and two all-wire assignment controls. Circuit identity
defines the roles. IBM may reorder or split execution. The plan occupies 60 sites in
15 disjoint four-wire replicas. Each full circuit supplies 15 simultaneous observations.
Across science circuits the allocation yields 3,932,160 replica outcomes from 262,144
science repetitions. The full job uses 286,720 repetitions at 8,192 shots per circuit.

The weakest aligned cell on November 29 measures 3375/8192, only 303 counts above
the threshold. The largest sample standard deviation across placements for one pattern
is 0.0275. Under independent Bernoulli sampling the standard error of a difference
between two proportions at n shots each is at most sqrt(1/(2n)). At 2,048 shots the
0.05 isolation tolerance spans 3.2 such errors. At 8,192 it spans 6.4. A true gap
of 0.025 leaves 3.2 errors of headroom at the higher exposure. The isolated control
and comparison with the retained exposure motivate the allocation. Correlated drift can
defeat this calculation. A passing control applies to one pattern on replica zero.

The case admits a fresh layout under the same source digest, seed pair, policy, group
and job budget. Require at least eight replicas and at least half the best admissible score for each replica. Use one seed and three joint candidates. Exclude
0 through 4 and 16 plus every live exclusion. Keep the ordinary static configuration,
without decoupling or twirling. Require the compiled ideal statevector check on each
replica. The [mechanical check](../../../scripts/gram_transfer_check.py) verifies each
plan and the pre-send view. The latter requires the live revalidation and backend record.
The initial dry plan precedes that read. Approval and recovery require the subsequent receipt.

At a 20 microsecond repetition delay and 4 ns per device tick, 2 seconds plus 8,192 times
the sum of delay and Target gate-time lower bounds gives 8.444 seconds. Allow about 12 billed seconds
using the earlier [pricing comparison](../2026-11-29T063605.864320Z/CASE.md) factor 1.36
and rounding up. Refuse a scaled estimate above 12 seconds. The factor estimates overhead and supplies no upper bound. One 20-second execution
ceiling, a combined 20-second ceiling and a 20-second reserve fit the 369 seconds read.
Billing and splitting remain uncertain. The two seed indices in case_meta.json supply
one transpiler seed and one simulator seed, respectively.

## Frozen decision

1. Join actual bitstrings by PUB identity, register and placement. Verify the archive,
   one job, all 35 circuits, 8,192 shots per register, and the execution calibration.
   Missing data, changed calibration values touching the circuits, or a failed join void
   the job. Retain all outcomes and charges.
2. For each wire compute P(1|1) − P(1|0) from the simultaneous assignment pair. Void
   a replica if any wire falls below 0.80 or its mean first moment leaves [0.40,0.60].
   Report every exclusion. Require at least eight valid replicas and 75% of those placed.
   Require replica zero valid. Require the isolated versus packed replica-zero absolute
   second-moment difference at most 0.05. A failed health requirement voids the comparison.
3. Pool raw equal-exposure counts over valid replicas. Require each second moment strictly
   on its predicted side of 3/8 and at least 75% of valid replicas individually correct
   for every pattern. Ties fail. Report all 16 signed margins, real and complex separately,
   and the unfiltered result alongside. Require the all-placement pooled classifications
   to agree. Use unrounded counts for every decision.
4. Require aligned mean at least 0.45, misaligned mean in [0.235,0.265], every pooled
   first moment in [0.45,0.55] and overall first mean in [0.47,0.53]. A miss on a
   healthy job fails transfer. Report 4 times the class mean gap as descriptive visibility.
   These are fixed engineering criteria for this job. They supply neither an independence
   assumption across tiles nor a device-wide confidence interval.
5. Run the wrapper with one attempt. Stop after one submission. Preserve the recovery marker on uncertain submission.
   Never retry wrapper exits 4 or 5. A failed prediction never triggers another job.

## Owner approval

> Approve the written Kingston case for one guarded attempt after review and merge. Stop on any failed gate or uncertain send.
