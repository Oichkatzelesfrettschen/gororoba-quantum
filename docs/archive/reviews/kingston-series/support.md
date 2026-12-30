# Kingston support and remaining calibration time

## Review questions

The first case pass examines two frozen planning records at the
same implementation. Compare the plan, program count and schedule
with the code. Recompute the conditional tails, perturb a single
wire, seek a wrong phase identification and try to spend time after
expiry. Check whether the local wrapper can attribute charges to
one acquisition. The case inputs and reports remain private.

The implementation pass examines the changes from a5e9db48f. Try
to reuse a stale target through the static probe, change a receipt
clock, slip a calibration deadline through the last quota call or
spend more than the reserve permits. Check the SDK and archived
metadata paths, compare the [timings](../../../runbooks/python-style-and-libraries.md#static-support-and-fresh-ibm-checks)
and name a slower run. Check each disposition against the revised
code before the hosted round.

## Planning evidence

The acting review reproduces the exposure and risk calculations.
A simulated quota read that crosses the expiry boundary reaches
the sender on the parent implementation. The new test rejects
that path before the first send.

Gemini Neon High reads 5c26e6b48. Its seven findings have the
following dispositions.

1. The offline structural audit alone cannot grant admission.
   Commit a2c68eec0 checks active client versions and age, then
   replays the archived job and chunk clocks on completion.
2. The prior age check leaves room for an impossible series.
   Commit a2c68eec0 checks minimum remaining wall time, including
   the next window, through the last local check before dispatch.
3. The first settlement already gates the second send in
   `execute`. A diagnostic phase result cannot qualify a physical
   acquisition. The [protocol](../../../evidence/kingston-matched-epochs/README.md)
   keeps the interpretation and authorization requirements separate.
4. The timing floor and calibration equality can stop later
   windows. The sample cannot estimate the frequency. Both checks stay.
5. Additional outside usage can hide a lagging debit. Commit
   a2c68eec0 requires the exact decrease. Another client causing
   that same decrease remains indistinguishable from the balance
   alone. The series requires exclusive use and a final job receipt.
6. The fixed-rate model excludes uncertainty in the rates.
   The protocol adds the nonlinear counterexample whose long residual
   wraps by one turn. Physical sign remains withheld.
7. The earlier feature merges at 5d903cefd. A later checkout
   contains identical bound source. The protocol requires absolute
   paths. Commit a2c68eec0 treats warnings as errors on the series
   route. The version-sensitive SDK decoder and inability to prove
   enforcement of a provider time cap remain limits.

OpenCode Go Iceman Contributor Free checks the same historical
head and the corrected interpretation. Both four-depth records
agree with the manifest on program count and the 2.60 second floor.
The reported discrepancy comes from the three-depth parent.
The two calibration stamps differ. Direct binomial sums refute
the alternate numerical attribution in that report. Its expiry,
budget and nonlinear-model cautions stand. The 125.8 second first
admission minimum measures wall time. Only the execution limits
count against the 80 second acquisition budget.

## Implementation evidence

The planner uses one probe per verified load. The control and
candidate produce the same 782 calibration values in all 54 offline
checks. Both the probe and a separate scan of all 142 templates
reject the same excluded wire on a later read of the device.
The check covers calibration data only. It creates no execution
or drift measurement.

Gemini Neon High reviews a2c68eec0. The two Neon launchers report
a change to shared Git configuration. The state comparisons show
branch tracking and worktree changes. The reviewed commits, indexes
and working files remain unchanged. The following dispositions
apply at 2aafd9c5c.

1. **Capacity and scope.** A synthetic backend with room for only
   100 circuits passed the execution-count check. Restore the
   optional experiment limit beside the execution limit. The probe
   supports the digest-bound static bank only. It can fail on array
   parameters or operations with multiple classical operands outside
   that bank. The mapping protects membership. Its circuit objects
   remain mutable, so the SDK receives copies.
2. **Time.** Include the compiled shot loop when it exceeds the
   width floor. Recheck before consuming approvals and again after
   the last checkpoint. A local delay after consumption can still
   spend approvals without dispatch. Preserve the reservation for
   reconciliation. Server latency and queue time remain unbounded.
3. **Settlement.** Compare decimal balances at both admission
   reads, across pauses and after each final bill. The tests include
   a drain while idle and the 128.2 to 126.2 transition. Check
   distinct settled job identifiers even during partial admission.
   Final replay matches archived shots, option digest, charge and
   job and chunk clocks. The clock test checks chronology. The
   15-second pause runs on the client. Raw hashes bind register files
   to the completion record. Replacing every digest including the
   independent commitment defeats that check. Replay does not
   reconstruct every statistic from the archived shots.
4. **Timing comparison.** The first three pairs confound order
   and load. The median peak increases by 79,884 KiB. Release
   the QPY buffer after writing the reference. The first three
   pairs precede that change.
5. **Client stack.** Bind Pydantic, Requests, urllib3 and the
   configuration file. Verify distributions during completion
   checks too. Source the file before starting Python. The live
   read-only check reaches the exclusion gate under strict warnings.
   A warning on a later SDK path can still stop a series.

OpenCode Go Iceman Contributor Free reviews 2aafd9c5c against
a2c68eec0. It confirms the two capacity guards, SDK copies, decimal
checks and the arithmetic for the first three pairs. Its three
remaining findings have the following dispositions.

1. **Fixed in 3d3b04dcf.** With 125.805 seconds left, the width
   floor passes while the compiled estimate fails. The later
   dispatch guard already stops this send. The new planning test
   reproduces the earlier wasted work. Check the measured minimum
   immediately after compilation and at subsequent target refreshes.
2. **Recovery boundary.** The case checker admits the checking
   state before dispatch. It refuses a trailing attempted, accepted
   or settled job on an interrupted record. The regression covers
   all three. The protocol requires manual reconciliation under the
   same lock because a crash can hide an accepted job. Automatic
   resumption or release would risk a duplicate charge.
3. **Version boundary.** A dependency change can prevent release.
   Replay in the bound environment or reconcile manually. Keep
   the strict comparison for a version-sensitive executor decoder.

The acting review changes a metrics file and its local index hash
together while preserving every field used by the clock check. The
audit accepts that change at 2aafd9c5c. Commit 3d3b04dcf binds the
exact bytes read at settlement to the completion record too. The
new mutation fails and the matching control succeeds.

A separate balanced comparison with the buffer release uses four
pairs. All 72 fingerprints match. Elapsed time improves in all
four pairs while peak memory remains higher. The change in run
order and release timing prevents attributing the difference to
buffer lifetime alone. The targeted suite passes 68 tests.
