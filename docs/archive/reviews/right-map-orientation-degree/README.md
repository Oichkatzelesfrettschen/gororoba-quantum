# Review of the orientation degree and the seed sweep of the right-multiplication map

The change adds `scripts/right_map_orientation_degree.py`, its record
`docs/evidence/annihilator-geometry/right-map-orientation.json`, its predictions and a paragraph of
[the annihilator-geometry program](../../../design/annihilator-geometry-program.md) (pull request 1111).

The owner selected `codex` on gpt-daybreak-blue-latest at high effort as reviewer and `agy` on gemini-4-neon-high as
red-teamer. Both read head 2d081bfce on the briefs [brief-review.md](brief-review.md) and
[brief-redteam.md](brief-redteam.md), MCP servers off (codex kept arxiv and zbmath), and left the tree clean. Codex
could not import Qiskit in its read-only sandbox; the red-teamer replayed the record. Fixes are in 1b3980ba1.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| codex 1 (fatal) and Neon 1: the sweep seeds 56794 to 56812 were consecutive integers, not QRNG values, against the seed rule of AGENTS.md | fixed: 20 values of a new ANU draw (`draw-2026-11-30T214535Z.json`, indices 0 to 19) in the literal `SWEEP_SEEDS`, each with an allocation row; the retained seed is read from the case record; `ci/seed_provenance.py --check` accounts 499 literals |
| codex 1 and Neon 1: `ci/seed_provenance.py` does not expand a `range()` of seeds | boundary: expanding it flags `SEEDS = range(16)` in `scripts/qi_zero_divisor_cases.py` and `scripts/qi_cancellation_cases.py`, whose retained records bind those values; closing the hole needs their classification as reproduction seeds, an owner decision, reported with this round |
| codex 2 and Neon 4: the gate was fail-open on O1, O2 and S1, and S1 was weaker than the prose | fixed: `main` refuses a record in which a verdict fails; S1 requires a lower count on every seed for the five operands and a higher one on every seed for e2 + e27, as the program text states |
| codex 3 and Neon 4: the record omitted the compiler, basis, patch, inputs and seed source | fixed: qiskit version, basis, arm, patch, patch edges, input digests and both seed sources are in the record |
| codex 4 and Neon 2: "the orientation diagonals explain part of the compression" stated causation without an ablation | fixed: the record compiles the 2 x 2 ablation of SELECT and orientation under all 21 seeds; orientation alone raises the median on four of six operands; both switches together beat either alone on four operands, SELECT alone gives the whole drop on e1 + e26, and the SELECT-only variant is lowest on e2 + e27; the mechanism of the interaction is a hypothesis |
| codex and Neon 3: the odd left weight, marked unproved, has a proof for every n >= 3 from S2 (half-cube parity of the flip sets) and fails at n = 2 | adopted: the program text gives the proof and credits it; the census now covers n = 2 (4 of 6 even, recorded as the counterexample) and n = 3 |
| Neon 5: the self-test had no control on the right parity or on S1 | fixed: a right orientation with one extra flip, a tie on e2 + e27 and an even left weight each fail |
| Neon 5: the parameter `plus_right` held the minus-arm orientation | fixed: renamed |
| Neon 6: O1 needs i > 0 (at i = 0 the two orientations differ at 2^(n-1) - 1 points) | noted in the program text ("for 0 < i < j"); the predictions file keeps its committed bytes |

| Hosted Codex round on head 99590f03b | clean, no thread |

## Advisor verdict

The Advisor confirmed the dispositions above except the first wording of the ablation: "the drop needs both"
contradicted the table on e1 + e26, where the SELECT switch alone gives the whole drop, and on e2 + e27, where the
SELECT-only variant is lowest. The program text and this record now state the ablation operand by operand, every
number read from the record (e2 + e27: 99 on all 21 seeds for the left map, 100 on all 21 for the right map). It also
found that the heavy runs of this round (the sweep, the census and the test suites) ran on the build host against the
owner's standing order; later runs moved to the compute workstation.

## Open

- The interaction mechanism of SELECT and orientation (Walsh spectrum against the patch) is a hypothesis.
- The `range()` hole of the seed scanner, above.
