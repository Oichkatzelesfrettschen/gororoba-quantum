# Review record: null operands at every level, doubling formulas, sedenion norms

One brief of six claims: the theorem at every level; the table in odd characteristic; the doubling formulas; the norms and the Laplacian; the strength of the verifiers; the
wording of the rows. DeepSeek v4.1 flash (effort high) read commit 6b139b16d and Iceman contributor (default effort) read 9e237fc5b, both through `opencode` with programs of their own. GLM 5.3
through `vibe` reached its time limit and left no report. The Advisor read the plan and the first computations; on the finished commits it timed out twice, so it has not read them. The `agy` seat was empty: its quota returns on 2026-12-26.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| The verifier of the doubling formulas accepts changed maps | DeepSeek | survives | the maps are compared; a test changes one |
| The verifier of the norms accepts changed counts of failing cases | DeepSeek | survives | the counts 672 and 10,080 are compared; a test changes one |
| The verifier of the levels accepts shifted counts and changed pairs at n = 5 | DeepSeek | survives in part | the counts over three elements are compared and the row at n = 4 modulo 17 is replayed in a test; the other rows rest on `--check`, which compares the whole file |
| The count over three elements never tests the generator rank that row A5-798 cites | DeepSeek | survives | the run now takes the rank at all 7,176,640 operands; it agrees |
| The row of A5-797 leaves open whether 2,772 counts elements or comparisons | DeepSeek | survives | "each modulo two primes" |
| The case a' = b' = 0 is empty too without a square root of -1 | DeepSeek | survives | stated |
| A test of the partners passes on an empty map | DeepSeek | survives | the number 168 is required |
| The transpose of B C is not C B, since B B^T and B^T B can differ in rank | Iceman | refuted | the form pairs V+ with V-, which are isotropic, so <B C u, v> = -<C u, B v> = <u, C B v>; the proof now shows this line |
| The verifiers compare with fixed values and do not recompute | Iceman | boundary: `--check` recomputes every record | none |
| Three tests replay retained records inside the nightly test selection | Codex, on c385bc796 | survives | they carry the `audit` marker, which that selection leaves out; bounded tests stay |
| The record of the doubling formulas loops over independent items in one process | Codex, on c385bc796 | survives | it took 558 ms and now runs through `parallel.py`; the record of the norms takes 76 ms, stated in its docstring |

Both local readers confirm claims 1 to 4 by samples and enumeration; DeepSeek counted the null operands over three elements with a program of its own and found the same numbers.
