# Review of the time-series adapters

Pull request 1650, tier T3. Subject: `timing.py`, `series.py` and their controls.

| Reader | Head | Verdict |
|---|---|---|
| opencode auto-t3 (deepseek-v4.1-flash) | 380b033d7 | fix first |
| agy gemini-4-neon-high | 380b033d7 | fix first |
| opencode iceman-free | 9c486ffea | fix first, documents only |
| agy gemini-4-neon-high | 9c486ffea | fix first |
| Advisor | a9fccc889 | fix first: seeds |
| Codex, hosted | d2311c7d5 | one finding |
| vibe mistral-5-0-flash | 01782a710 | fix first, documents only |

| Finding | Disposition |
|---|---|
| `Scan.kept` ignores the cross term of the quadratures, and A6 fails once it is right | Fixed in 08bffa0fe with a test that fails before it; A6 reported as failed |
| J0509+0856: one session and an omitted red component explain the peak | Confirmed by a run of its own; on the page |
| Leaving out the worst of 55 sessions lowers any peak, so the reading of J1022+1001 falls | Confirmed; the claim is withdrawn and the script holds the control |
| Sessions split at midnight | Fixed: sessions are parted by gaps of half a day |
| The days of the two instruments were paired by a date that changes at noon | Fixed; U1 is 55 percent and still fails |
| "Expected statistic 60" is the signal part | Boundary: stated under Limits |
| A4 and U5 use one linear solver twice; A7 and U8 are partly built in | Boundary: stated on the pages |
| False alarms are drawn from the model that is tested | Boundary: stated on both pages |
| Two passes of ten in U4 are "not surprising" | Refuted: at 1 percent each the chance is 0.4 percent; the page says so |
| No pulsar with red noise in its parameter file is in the first set | Boundary: stated |
| `series.py` has no test and no guard for short or constant series | Fixed |
| PINT and enterprise_extensions hold parts of this | Boundary: stated; neither gives a scan over many noise draws here |
| Seeds written as dates | Fixed in 06850d230; replication beside the first records |
| Stale figures, replay lines, summary row | Fixed |
| The hypothesis that a small share explains the wrong periods is refuted as worded: same share, other outcome | Confirmed; narrowed to a condition that all misses meet and most such plantings pass |
| The scans with one session left out run one after another (Codex) | Fixed, and in `follow_up.py` as well: 62 to 15 s and 27 to 9 s with 6 workers at a load of 20; counts equal, values within 5e-6 |
| The figures behind U1 have no record | Fixed: script and record added |
| The 200 draws at the planted frequency are not in the record | Boundary: the number stands in `follow_up.py` |
