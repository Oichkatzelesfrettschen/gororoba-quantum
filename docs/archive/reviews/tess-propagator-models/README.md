# Review record: orbit propagators and solver throughput of the TESS record

Pull request 1552, tier T3, read on 2026-12-30. Each finding was tested against the source or by a new run.

| Pass | Reader | Head | Verdict |
|---|---|---|---|
| 1 | agy gemini-4-neon-high, two separate runs | first pushed heads | fix first |
| 2 | opencode-go/deepseek-v4.1-flash | 39963bb38 | fix first |
| 2 | vibe mistral-5-0-flash | 39963bb38 | fix first |
| 3 | Advisor | 7037bf52e | no wrong number; four record items |
| 4 | hosted Codex | 93a24502b | one finding |

| Finding | Disposition |
|---|---|
| The box test stopped at 0.99 of the escape limit and hid a miss of 2.78 pixels | Fixed in 39963bb38 |
| The CCD 3 member was not held to the admission rule of its search | Fixed in 39963bb38 |
| One fit of P3 left the bound family | Fixed in 39963bb38; 99b2c9c2f records which row (200 au, radial fraction -0.5) |
| A Kepler function was taken without its helper, at one site and then at a second | Fixed in 39963bb38 and 99b2c9c2f; such an extraction now raises an error, with a test |
| The REBOUND test skipped on a name collision | Fixed in 39963bb38 |
| Throughput text: ratios, T2, T6, a stale cause, unchecked outputs | Fixed in 39963bb38 |
| The timed record run is older than the present script | Fixed in 99b2c9c2f: the page names the commit it ran and says the present script was not timed |
| P3 is false as a statement on every orbit | Fixed in 99b2c9c2f: said in the table |
| The CCD 3 sample ran evenly in distance, the search in its logarithm | Fixed in 99b2c9c2f; median 0.018 and no miss above 0.5 pixel stand |
| Other corners at the inward limit pass 0.5 pixel | Fixed in 99b2c9c2f: a scan of the whole face, which also raised the CCD 3 figure from 2.00 to 2.31 |
| The load averages of the under-load runs have no key | Fixed in 99b2c9c2f: marked as read by hand |
| The test of solver agreement was looser than the page | Fixed in 99b2c9c2f: 1e-9 pixel |
| The test read only the worst rows of the grid, and the limit face had none | Fixed after 7037bf52e: the face is tested; the grid keeps its 12 worst rows, which bound the rest |
| The exception of the near, eastward edge rested on one line of points | Fixed in 99b2c9c2f: the scan of the face puts every miss above 1 pixel there |
| T1 has a baseline that no run uses, T2 changes with the reading | Boundary: both said in the table |
| A profile named in the text is not kept | Boundary: the page says "not retained" |
| No test runs the n-body path without REBOUND | Boundary: it needs the package; the test then skips by name |
| Advisor: the coordinate rules of the sample were compared for the distance alone | Checked: offsets and radial limit of blind_s19_ccd3_cross_score.py follow the same formulas |
| Advisor: the body named two equal runs without saying which | Fixed in the pull request body |
| Codex: the processor half of the combined benchmark ran on all threads, not on 6 | Confirmed by a direct test (12 threads in the new thread after a limit of 6). Fixed after 93a24502b: limit set and checked in the worker, benchmark run again, T5 read anew. The second machine ran again on 2026-12-30 with 6 threads: +6 and +8 percent in the rows, superseded by the next line |
| agy gemini-helium-medium, pull request 1648: the split leaves the processor at most 5 percent, so threads beyond 6 cannot explain gains of 23 and 24 percent | Confirmed by arithmetic, then by a run with a prediction recorded before it: in turn the pair gains 1.3 percent with 6 threads and 0.5 with 32, and the first timing of the card alone takes 21 percent longer |
| opencode-go/deepseek-v4.1-flash, pull request 1648, e19741772: direction of the 21 percent, 3.5 and not 3.6, a cause given as fact, ratios from runs that are not kept, T8 bounded by its own split | Fixed on the page. Its sign remark is a reading of pair over card: the median of the paired ratios is a gain of 1.5 percent |
| opencode/iceman-free, pull request 1648, baf9e8801: T8 cannot fail as run; the row of 12 or 32 threads is named for 6 | Fixed: split and row name follow the thread count of the pair, and a new run with 32 threads decides T8. Its remarks on "21 percent low", 2.8 and 36 percent concern the brief; the page had the right figures |
| vibe mistral-5-0-flash, pull request 1648, e19741772: T5 fails by the rows its text could mean; the first machine has a slow first timing too; the residual of 1 to 2 points does not cover the runs with 6 and 8 percent; ratios from runs that are not kept; row name; lower bound | Fixed on the page and in the script |
| Advisor, pull request 1648, 2d5413de1: the edited script had not run; T8 was runnable | Fixed: run on the second machine, exit 0, record kept |
| Misses of single sample orbits are not kept | Boundary: the summary and the 12 worst are kept; a run gives the rest |
| Agreement of the solvers beyond the 15 states | Boundary: stated under Limits with the reader's larger values |
| The integrated Sun drifts by 7.5e-5 au | Boundary: stated under Limits, 0.02 pixel |
| Two runs of the second machine are not retained | Boundary: stated on the page |

The second vibe run integrated the CCD 4 corner with its own code and ephemeris and got the same 2.7799 pixels.
