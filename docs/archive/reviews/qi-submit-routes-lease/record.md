# Review record: four Quantum Inspire submit routes under the submit lease

The MCP tool, the wave route, the one-CZ-null script and the interleaved series take the account's submit lease on a
hardware backend type. Tier T3 (hardware submission code). The usage notes hold the rule and the routes outside it:
[Quantum Inspire usage](../../../notes/quantum_inspire/usage.md).

## Readers

| Reader | Commit read | Findings |
|---|---|---|
| agy, gemini-4-neon-low | 5fd62582a | 0; nine claims held |
| opencode, subq-savant-1.4-free (Go), high | 5fd62582a | 9; static reading only, base revision not readable |
| opencode, nemotron-3.5-lightning-free (Zen), chosen by the owner as the further T3 reader | ea5fdf8c1, with this record | 0 new; confirms the dispositions of findings 1 to 5 and 9, the six recorded then |

## Findings of the second reader

| # | Finding | Disposition |
|---|---|---|
| 1 | A wave's next batch is refused beside an in-doubt batch only when the grantor refuses a second take by the same holder; the notes and the tests leave that open | Fixed: the grantor's `lease_take` refuses every take while a lease is live, whoever asks, and the usage notes now state it; a test submits a wave batch that stays `planned` and shows the next one refused with no further write |
| 2 | "Emulator batches take no lease" is wrong for the Ry emulator, which the API flags `is_hardware` | Fixed in the usage notes |
| 3 | The brief says the lease precedes the account read, while the backend type is read first and the interleaved series reads the status first | Boundary: both reads precede the lease by design and write nothing; the usage notes state the first |
| 4 | The backend type is read twice, and a flag that changed between the reads would skip the lease | Boundary: the flag is a property of the backend type; the second read belongs to `qi_platform.py`, whose bytes retained records pin |
| 5 | The interleaved series retries on any "N more" text, not on the two known messages | Boundary: every attempt repeats the idle read, and a run directory with a checkpoint and no receipt stops the series, so a retry cannot submit twice |
| 6 | A repeat submit on a completed case takes the lease, and can be refused by it, before the durable guard names the real reason | Boundary: the guard lives in the pinned `_submit`; the repeat writes nothing and the lease is released at once |
| 7 | `qi_replicated_series_run.sh` asks for the lease command even on an emulator type | Fixed in the usage notes; the script is unchanged |
| 8 | No test runs two concurrent submits | Boundary: a test blocks a second thread on the held submit lock past its deadline, and nested sessions raise; the pair covers both ways a second submit can meet the first |
| 9 | `docs/state/plans/tuna-readout-mapping-identifiability.json` pins a digest of `qi_mcp_server.py` | Refuted as a live pin: the plan names c289af0d at revision 55b6dcb88, and `main` already holds 10ac8919 before this change |

The Advisor read the branch after the three readers, asked for the Ry wording in every place and for rows 6 to 8, and found no
defect in the code.

The first 16 hexadecimal digits of each edited file's sha256 on `main` appear in no tracked file of `main` (`git grep`).

The second reader could not run the tests on the base revision. With `main`'s `qi_platform_wave.py` in place, three wave lease tests
fail on the missing lease take or the unleased client, none on an import.
