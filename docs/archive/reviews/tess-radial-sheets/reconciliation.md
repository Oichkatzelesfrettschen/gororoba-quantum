# Review reconciliation: radial sheets, outer grid, slab 6 model and trailed kernel

Tier T3. The brief is kept as sent, for `eaa0be460`.

## First reader: agy, Neon high, on `eaa0be460`

| # | Finding | Disposition |
|---|---|---|
| 1 | `bin_frames` adds a key to `bins.json` at the default width, whose bytes records pin | Fixed: only another width enters the file; a test holds the default keys. |
| 2 | The bank drops radial bins that meet the admissible range near the rim; the tangential lattice ends inside the disk | Fixed for the bins. Boundary for the lattice: it keeps the points inside the disk, as `velocity_grid` does, and the docstring says so. |
| 3 | The record used 64 bins, 96 tracks and no 15 au case | Fixed: the record runs the registered inputs, and the results name the earlier run. |
| 4 | The text explains the point fraction by the error of the trailed fraction | Fixed: each fraction has its own term. |
| 5 | Two comments and a docstring state wrong numbers; a slow Python loop; no inbound link | Fixed. |

## Second reader: opencode, DeepSeek high, on `d882a9311`

| # | Finding | Disposition |
|---|---|---|
| 1 | At the rim, rounding drops bins for some sheet counts | Fixed with a relative slack. At 20 au the earlier function lost 8 to 24 of about 1,300 to 2,000 tracks; a test compares the count with integers. |
| 2 | No test guards the default keys of `bins.json` | Fixed. |
| 3 | The agreement criterion takes the larger of two differences, where the registered text names the trailed one | Fixed in the results; the criterion stays, since it is the stricter one and both values fail. |
| 4 | P-R04 holds for the main branch's model, not for the registered repair | Fixed: the results say so. |
| 5 | The record test compares stored flags with stored numbers; `_core_peak_snr` has no test | Fixed for `_core_peak_snr`, against `shift_sum`. Boundary for the record: its replay takes about 5 minutes and 10 GB, so it runs on demand (`--check`), and it passed on the reviewed code. |

## Hosted round: Codex, on `974e30022`

| # | Finding | Disposition |
|---|---|---|
| 1 | A test draws from a seed that another script owns | Fixed: the fixture is deterministic. The chain test of the read-gap case, merged before, now draws from a stream of its script's own seed. |
| 2 | The integrator runs independent epochs one after another | Fixed: all epochs step together, 0.03 s against 0.56 s, with bit-identical positions. |
| 3 | The analytic trailed fraction loses its digits at short trails and returned 1.41 at 1e-8 px | Fixed with `expm1` and a series, and a test of the limit. The recorded values are unchanged. |

Open: `read_field` at another bin width has no test on tile archives, and no search reads the new bank.

Not run: the Advisor (the tool is absent from the session).
