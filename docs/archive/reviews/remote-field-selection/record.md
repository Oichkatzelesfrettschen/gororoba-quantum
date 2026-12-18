# Review: remote-template field selection

Change: the frozen field-selection computation for the ED138 remote-template calibration, its run and its outcome
(`docs/evidence/tess-tglc-star-model/remote-field-selection.md`, `remote_field_selection.py` and ten tables).
Tier T3 by `workspace/review_tier.py` (over 300 lines, data tables). Reviewed head 34cc0bd1e. Readers on one brief:
`codex` gpt-6.2-sol at high effort as reviewer and `agy` gemini-4-neon-high as adversarial reviewer; the Advisor
reads last.

| Finding | Reader | Disposition |
|---|---|---|
| The design's decision rule needs four passing fields in every sector, so sector 93 withholds the method; the outcome called the four-sector set a narrowing | codex, agy | Survives. Fixed: the record states the decision (the calibration withholds at selection) and drops the narrowing. |
| Injection uses the lower crop alone, so a linear gradient does not cancel; the prior-work text described a pair mean | codex, agy | Survives. Fixed: the text gives the departures of the lower crop, pair mean and crops for a quadratic width, and states that the design interpolates nothing. |
| Withheld sector 93 keeps its hulls in the exclusion list before sector 104 | agy | Boundary, measured. The frozen rule excludes every selected field and crop. `audit` replays with sector 93's hulls removed; sector 104 selects the same four fields with the same verdict (`remote-field-replay.tsv`). |
| The sector 93 overlap census had no committed receipt | codex, agy | Survives. Fixed: `audit` records, at each square's turn, every source whose hull meets it (`remote-field-overlaps.tsv`). |
| Query cache writes ADQL, response and time separately, so an interrupted refresh can pair a new query with an old response; `select` runs without a passing `validate` | codex | Survives. Fixed: response then receipt land by atomic rename, a response counts only through its receipt or a matching row of the committed ledger, and `select` requires the validation marker for the same selector and grid record. |
| Queries ledger duplicates receipts on a rerun and lacks a header from the script | codex, agy | Survives. Fixed: `queries.tsv` lists fresh requests only, with a header. The five reference queries repeat the five target validation queries by content; both stay, under distinct names. |
| Serial hull and polygon construction against the process-pool rule | codex, agy | Survives. Fixed: retained hulls, candidate hulls, their exclusion tests and the density queries map through `parallel.ordered_map`; the walk stays serial, since each decision depends on the last. |
| Masked CSV cells pass `np.isfinite` | agy | Survives. Fixed: a masked identifier, position or magnitude fails the load. |
| Header fetch reads the body before checking the byte range | codex | Survives. Fixed: the fetch requires HTTP 206 and reads at most one byte past the header. |
| Cone padding neither wraps right ascension nor guards the pole | agy | Survives. Fixed: both raise. All ED138 squares lie far from either. |
| The ceiling-free walk's added fields do not all fail the ceiling | codex | Survives. Fixed: four of five fail; sector 104 rank 100 is below the ceiling walk's cut and untested. |
| Ranking precedes the bracket test, against the TOML's order | codex | Boundary. The walk tests the bracket in rank order before any ceiling or pick, which selects the same fields as filtering first; the record states that the rank column numbers the whole window. |
| Crops include squares outside the density window | codex, agy | Boundary. The frozen computation reads "eligible" as clear and illuminated; the record states the reading. |
| The balance rule uses sector medians; field 4/765/721 has a bright ratio of 0.470 | agy | Boundary. The design names the sector's ratio; the record states the reading and the field. |
| Validation squares lie on target CCDs only | codex, agy | Boundary. The record states that agreement on the other CCDs rests on the shared code path. |
| Cone margin does not bound proper motion | codex | Survives. Fixed in the record: the 17-pixel margin covers the 4-pixel search and any star slower than about 26 arcseconds per year over 10.4 years. |
| Self-reference, rounding of the 104 margin, missing sha256 of the QLP notes, approximate PATHOS pitch | agy, codex | Survives. Fixed. |
| Polygon and WCS edges differ on boundary stars | codex | Boundary. Stated in the record; the measured worst case is one star in 19886. |
| The committed tables cannot reconstruct the window cut: 802 out-of-window counts live only in the raw responses | codex | Survives. Fixed: `remote-field-density.tsv` lists all 1815 counts. |
| The sector 93 withhold was called order-independent although 46 overlaps come from earlier sectors' picks | codex | Survives. Fixed: the record separates the 118 order-independent overlaps from the 46 that follow the frozen order. |
| The record decided that photometry qualifies nothing | Advisor | Survives. Fixed: the record states both consequences, the unattainable five-sector qualification and the 16 fields' remaining power to refute, and leaves the photometry decision to the owner. |
| Mission PRF models were missing from the prior-work search | Advisor | Survives. Fixed: the SPOC models enter an exploratory gate forecast (`prf_gate_forecast.py`). |
| `except urllib.error.URLError, TimeoutError:` is Python 2 syntax, so the selector cannot import | Savant | Refuted: Python 3.14 accepts an unparenthesized exception list without `as` (PEP 758), and the repository pins 3.14.7; `py_compile` under 3.14.7 and the cache replay pass. |
| PRF sampling of 9 per pixel is hardcoded | Savant | Survives. Fixed: each node file is read with its header's `NSAMP` (9) and `CRPIX1P`, `CRPIX2P` (59) asserted. |
| The field-gate forecast uses the full aperture, while the design's field gate uses the B1 mask | Savant | Survives. Fixed: the record names it among the forecast's assumptions. |
| The two-star ceiling difference report has no code path | Savant | Boundary. The selector writes the target counts to the summary, and the record reads the comparison from it (exact agreement). |
| Header fetch writes non-atomically and a cached header is reused unchecked; the validation marker omits the frame tables | Savant | Survives. Fixed: headers land by atomic rename, every header read is checked against the committed frame table, and the marker covers `gaia-frames.tsv` and `remote-field-frames.tsv`. |
| PRF downloads write non-atomically and are not checked against the committed file table | Savant | Survives. Fixed: atomic rename and a digest check against `remote-field-prf-files.tsv` on every read. |
| Bracket-before-ranking equivalence is asserted, not shown | Savant | Survives. Fixed: the record states the reason, that the walk applies the crop exclusions in either reading. |
| A malformed receipt raises; an empty bright cone raises; the validation fallback has no code path | Savant | Boundary. Each fails closed; validation passed, so the fallback never ran. |
| "The 16 selected fields" beside 19 selected squares in the summary; "seven tables" | Savant | The first is a Boundary (sector 93's three are withheld and listed in the census); the count reads ten tables. |

Validation after the fixes, on the compute workstation with Python 3.14.7: `ci/pinned_tool.py` ruff check, format and
mypy exit 0; a replay of `headers`, `validate` and `select` from the retained responses reproduces the frame,
validation, summary and candidate tables byte for byte and issues no new query; `audit` issues none either. Known-bad checks with the network patched to raise: `select` without a
validation marker refuses ("run validate on these inputs first"); a response with one flipped byte and a response with
neither receipt nor ledger row each reach the network; an intact receipted response is reused without it.

After the Savant fixes, on Python 3.14.7: ruff check, format and mypy exit 0 on both scripts; `py_compile` passes; a
replay from the retained responses reproduces the frame, validation, summary and candidate tables and the PRF pair
table byte for byte with no new query; a header with one flipped byte stops `headers` ("frame header differs from the
committed frame table"), and a PRF file with one flipped byte stops `forecast` ("PRF file differs from the committed
table").

opencode Savant (`opencode-go/subq-savant-1.4-free#high`) read head c84882cf0 on the owner's request. The owner omitted the hosted Codex round on 2026-12-18 because of usage.

The Advisor read the final head a0850d123 last and raised no blocking finding.

Advisor, read last on 0aec2d514, held the hosted round for four items, each fixed in the following commit: the decision
paragraph's verdict on photometry, the two codex rows without a disposition (density table, order dependence), known-bad
checks for the receipts and the validation gate, and the stale pull-request body. It also named the mission PRF models
as unsearched prior work and the ceiling margins of two sector 66 fields (train 30 at 1/1305/1, a quadrant of 5 at
4/1485/1) as zero-margin evidence for the owner's photometry decision.
