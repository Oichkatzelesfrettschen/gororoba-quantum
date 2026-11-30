# Review record: chunked pool for the IQM native compile (QPU-91, issue 1058)

The owner chose `codex` on gpt-daybreak-blue-latest at high effort, and agy on gemini-4-neon-low as red and black team, on 2026-11-29. Both ran read-only at 22b31bcaa. The Advisor reviewed last. codex's sandbox blocks sockets, so it ran no timing. agy ran its timings on the compute workstation.

## Findings and dispositions

1. An empty case built the IQM backend. `chunk_circuits(0, w)` returned one empty range, so `--limit 0` took 5.8 s and 442 MB against 0.07 s on main (agy measured; codex proved it from the source). Fixed in f32e0a441: no circuit gives no chunk. `--limit 0` now takes 0.15 s and 22 MB, with the same bytes as main.
2. The pooled and serial wall times differ within run-to-run noise. Spawned workers run with one BLAS thread while serial keeps the defaults (agy). The PR claims "not slower", not a speedup.
3. Memory per worker is about 500 MB at 2 workers (agy). At 32 workers this is a hypothesis of about 16 GB, recorded as residual risk.
4. "Each chunk holds at least 40" holds for pooled chunks only. A single serial range may be smaller (codex, agy). The docstring states the serial case.
5. Claims 2, 4 and 5 were confirmed: byte-identical reports across 8 more runs (agy), no pinned bytes, and no change needed in the neighboring pools.

## Validation at f32e0a441

On the compute workstation:
- `pytest tests/scripts/test_iqm_sdk_tools.py`: 10 passed.
- ruff format, ruff check and mypy are clean.
- `--limit 0` output matches main byte for byte.
