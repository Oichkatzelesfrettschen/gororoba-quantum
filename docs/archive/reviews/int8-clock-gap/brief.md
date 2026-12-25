# Adversarial review: gororoba-quantum PR 1435, the 8-bit per-clock gap record

Read `~/Projects/gororoba-workspace/AGENTS.md` first, then this repository's `AGENTS.md`.
- The repository is the worktree of the branch tess/int8-clock-gap, and that worktree is the working directory.
- Diff to review: `git diff origin/main...HEAD`.
- Read only. Change no file, start no job on any GPU or cloud resource, and spawn no subagent.
- Allowed commands: ls, cat, rg, git log, git diff, git show, and python3 one-liners that read the JSON records.

## Target files, under docs/evidence/tess-tglc-star-model/

- `blind-s19-ccd3-int8-clock-gap-results.md`: the results record, and the main target.
- `PREDICTIONS-blind-s19-ccd3-int8-clock-gap.md`: three sections written at three times. Check each one's
  commit with `git log -p`.
- `blind-s19-ccd3-int8-clock-gap-rtx4090-{unlocked,locked1500,ncu}.json` and
  `blind-s19-ccd3-int8-clock-gap-rtx4070ti-{unlocked,locked1500,ncu}.json`: the measured records.
- `blind_s19_ccd3_gpu_alu_rates.py` (the new --sample-ms option) and `blind_s19_ccd3_int8_kernel_probe.py` (new).
- `blind-s19-ccd3-wide-geometry-units-results.md`: the added paragraph at the end of section U5.
- Comparison record: `blind-s19-ccd3-wide-u5-rtx4070ti-streamed.json`, the idle-card record.

## Claims to attack, each with its falsifier

1. Every number in the results record's tables and text equals its JSON record, within rounding. Falsifier: any number
   that the JSON files do not give. Recompute per_sm_per_clock ratios with python3.
2. The prediction record's first section was committed before any result. The revision was committed after the RTX
   4070 Ti results and before any RTX 4090 result. Falsifier: a commit order or a JSON timestamp that contradicts this.
3. The scoring of H1 to H4 follows the predictions as written. The results record states every place where it relies
   on a check that was not pre-registered. Falsifier: a hypothesis scored against a criterion the prediction record
   does not state, with no label saying so.
4. The claim that the gap is the clock each row ran at, and not a per-SM difference, follows from the locked
   1,500 MHz ratio of 1.007 and the shared kernel name. Falsifier: a row or record that contradicts it.
5. The idle-card comparison accounts for the int32_imad and bf16x2 movements. matmul_fp64 is left unexplained.
   Falsifier: a recomputation that contradicts the stated ratios.
6. The --sample-ms change keeps the default behavior: 50 ms, and the same record keys plus sample_ms. Falsifier: a
   code path whose default output changes.
7. No public file holds a private host name, IP address, local absolute path or credential. Falsifier: any such
   string in the diff. Report its category and location, never its value.
8. The mechanism section labels the L2-clock reading as one reading and states the evidence against it. Falsifier:
   a sentence that claims the mechanism as established.

## Report form

Write one numbered finding per defect:
- file and line;
- the claim it breaks;
- the evidence: a command and its output, or a recomputed value;
- severity: blocking or minor.

Then list each claim number above that you checked and found sound, with the check you ran. A finding with no file,
line or computed value behind it carries no weight.
