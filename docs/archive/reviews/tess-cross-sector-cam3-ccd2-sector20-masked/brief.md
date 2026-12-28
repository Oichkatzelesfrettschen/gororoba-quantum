# Review brief: the masked read of the sector 20 cutout

The change adds a second, masked read of the sector 20 cutout at the place of the camera 3 CCD 2 peak: a
prediction record fixed before the read, the tool that writes the mask and the test places, the read's tables
and a results record.

## Claims put to the readers

- The record was fixed before any masked score: three commits (first text, a revision after one outside read
  that computed the mask and no score, a type repair) precede the read.
- Every number of the results record follows from the tracked tables.
- M-1 to M-4 are scored by the rules the record wrote.
- The readings attached to the counts claim no more than the tables carry.
- The new code (`mask`, `clear`, `inject1 --places`) does what its docstrings say, and the registered path of
  the first read is unchanged.

## Readers

- Design read of the first record text: agy on its default model, on `4eaa62c26`.
- Results, first reader: agy on `gemini-4-neon-high`, on `ffd0ac9ec`, with a CPU replay of both cubes.
- Results, second reader: `opencode-go/deepseek-v4.1-flash` at high effort, answering the tier's reader list,
  on `a8f958713`, with the first reader's dispositions in its brief.
- Last reviewer and the hosted round: named in the reconciliation.
