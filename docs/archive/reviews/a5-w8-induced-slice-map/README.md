# Review of the W8 induced slice map (pull request 1091)

The owner chose no local reviewer and one red-teamer for head 3001051d8: `agy` on `gemini-4-neon-high`, on
[brief.md](brief.md). Its report is [redteam-agy-neon-high.md](redteam-agy-neon-high.md) and was read-only (clean
`git status` after the run). The Advisor reviews last. Each finding is checked against the source below.

| Finding | Check | Outcome |
|---|---|---|
| 1. `--verify` passed seven tamper classes: a repeated digest line, a subdirectory, rehashed record values, a replaced map log, the N- check script copied over the N+ one, error lines and zeroed controls in a check log, an error line in the high log, and drift of the witness signs | reproduced on a temporary copy: the first `--verify` passed each | fixed: `--verify` regenerates every script, collects each record from its logs, reads every log for error lines, end markers and nonzero controls, rejects repeated digest lines and subdirectories, and restores the cross-cell check; `--self-test` (new gate) requires nine tampered copies to fail |
| 2. Over Q(i), G_wp = diag(r) G_wm diag(c), so the N+ reductions add no ideal-level test; the global sign -c passes; the N+ header ideal is never computed | reproduced: `transport_identity` finds r, and the sign-flip run of the session gives 36 and 70 remainders at 32009 | accepted: the identity is a `--verify` check, a sign-flip control enters the record at three primes, and the README and ledger row state that the checks rest on three header files and name the N+ header computation as the open independent test |
| 3. The status note still listed the W8 map as open (layer 3, slice dependence), omitted A5-724 from the W8 row, filed the result under 2026-11-23, and the T1 claim overstated two named slices as slice independence | read the note at the head | fixed: layer 3, the W8 incidence row and the slice-dependence bullet name A5-724; the result moves to a 2026-11-29 section; README and note say "two named slices" |
| 4. `emit`, `collect` and `check_script` restate about 140 lines of the X module; `--check` changed arity; `verify` dropped the cross-cell check | read both modules | partly accepted: the cross-cell check is restored; the restatement stays because the X module binds its tables at module level, and the README now says so |
| Claims 1, 2 and 4 sound; the header files match the k2-span and receipt digests | | no change |
| Conjecture: G is block-diagonal by a diagonal sign subgroup of the stabilizer (ten blocks, no parity mixing, det = -i 2^464) | | recorded in the README as `hypothesis` with its test |

The session added a correction outside the report. Ledger row A5-713's four W8 unit cells hold two computations: the
relation lines pair N- at one root with N+ at the other. The [w8-12h README](../../../evidence/a5-weight-slice-unit-cells/w8-12h/README.md)
and the status note record it. The status note's independence row no longer lists W8 in Macaulay2 as open, since
A5-608 and A5-609 certify it.
