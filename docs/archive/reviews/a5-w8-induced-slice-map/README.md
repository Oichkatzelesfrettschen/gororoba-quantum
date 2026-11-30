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

## Second red-team review: whether the two long Singular runs are needed

At the owner's request, `agy` on `gemini-4-neon-medium` red-teamed the need for two runs, on
[brief-singular-runs.md](brief-singular-runs.md). Its report is
[redteam-singular-runs-agy-neon-medium.md](redteam-singular-runs-agy-neon-medium.md). The two runs are the W8 -> N+
header degree-2 relations and the stalled unit-replacement Rees cells of A5-713.

| Finding | Check | Outcome |
|---|---|---|
| The N+ header run is not needed: `witnesses.py` `sign_iso` verifies on the canonical header inputs that t9 -> -t9 carries J and the 24 generators onto the N+ ones with signs c; the substitution fixes m, so the N+ relation ideal is the c-image of the N- one | read `witnesses.py` `sign_iso` (parse_header of both canonical inputs, a monomial-parity sign test per generator) and rows 17 and 18 of `witnesses.jsonl` (`ok` true at both primes) | accepted: the README and ledger row A5-724 state it; the run would test engine determinism only |
| A5-713 is not needed to decide the W8 fiber cone (A5-066, A5-475, A5-608, A5-609 decide it); as a method test, one cell suffices, with per-cell checkpoints, the two linear germ equations substituted, and the `modulo` colon of the E8-bar v4 runs | the four cells are two computations (w8-12h README); the `modulo` speedup is the E8-bar measurement the report cites | recorded for the owner: an optional method run of about 9 to 11 h on ALIENWARE WSL, not started |
| The header-slice degree-2 run splits by a Klein four-group into four product blocks (87, 73, 70, 70), but its cost is the global std(J + m P_2) (95 percent of 6,904 s), which m couples across blocks | not reproduced; the report computed the split by a parity scan | recorded as the report's `computed` claim; no change |

## Advisor

The Advisor reviewed last, after both red-team rounds, together with pull request 1093.

| Finding | Outcome |
|---|---|
| The sign-drift self-test control ran on a copy already tampered by the previous mutant, so it could not fail for the reason it names | fixed: it runs on a fresh copy; ten controls |
| `--verify` would reject a `__pycache__` directory left by an import | fixed: exempt, with a passing self-test case |
| The quadric half of the N+ collapse and the block structure were copied from the red-team report | fixed: `transport_identity` also checks that diag(r) carries the 144 quadrics; the block sizes and the determinant are recomputed with SymPy on the compute workstation; the parity claim stays attributed |
| Stale run time, reduction count and weight sentence | fixed in the README, the run script comment and ledger row A5-724 |
| No bounded tests of the new verify helpers or the sign-flip kind | fixed: nine new test cases |
| Checks ran on the owner's build host | the owner chose the compute workstation; every later run, and the final checks of both heads, ran there |

## Hosted Codex round (head 91319fe6c)

| Finding | Outcome |
|---|---|
| P1: `--self-test` ran its independent controls in a serial loop, against the `parallel.py` rule | fixed: each control is a picklable item that copies the directory to its own temporary one in a worker, rebinds `HERE` there and runs `verify`; `parallel.ordered_map` maps the ten items |
