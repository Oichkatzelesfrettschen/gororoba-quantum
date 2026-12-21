# Review reconciliation: search limits inventory

Brief: [brief.md](brief.md). Reader: agy on gemini-4-neon-low (exit 0), all seven claims confirmed, including an
offline sandboxed rerun of the census (the five TSV files unchanged), a recount of the census totals and of the
single-limit attribution over 18,198 rows, the class rules, every grid-cost figure, and the edge-band scale (298
bodies inside and 318 outside within 14 px of the science boundary, 2.5 and 2.7 percent).

| Finding | Disposition |
|---|---|
| L16 cites the `huber_kappa` signature, not the line that sets the Huber constant | survives: L16 cites blind_search.py:20, where HUBER_C enters from gls_photometry.py |

Second reader: opencode-go/subq-savant-1.4-free at high (exit 0; no shell or workspace-guide access in its session,
so it read files only).

| Finding | Disposition |
|---|---|
| `except TypeError, ValueError:` at known_bodies_by_limit.py:177 is a Python 3 syntax error, so the census cannot run | refuted: Python 3.14 accepts unparenthesized multiple exception types (PEP 758); the census ran under python3 3.14.10 on the build host and in agy's sandbox, and the pinned ruff format keeps this form |
| L11 quotes margins.tsv at 9 au and mixes reach with margin | survives: L11 gives the 8 au row's reach (425.3, 150.3) and margins (432, 152) beside the 30 au pair |
| The counts table has no bucket for `node_spacing` and none for on-science bodies without elements | survives: two columns, `outside_node_spacing` and `no_elements`, both zero over both CCDs, so the other columns still sum to `on_science` |
| The 7.0 floor is called the lowest retained R while per-shell thresholds go to 6.047 | survives: the text and the constant's comment say the lowest overall R and name the per-shell minimum |
| L10 cites the null-seed line for the CCD 3 scope | survives: L10 cites `set_ccd` and `check_field` (:119-140) |
| "4 threads" has no support in the census path | survives: the Method says one process |
| "three rules" lists four | survives: "four rules" |
