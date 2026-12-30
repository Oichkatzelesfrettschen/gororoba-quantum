# Review record: the span of L_a^T L_a in every Cayley-Dickson algebra

Tier T2. Two readers read dad386a1 with one brief of nine claims: `agy` on
gemini-4-neon-low, and the free `opencode-go/subq-savant-1.4-free` reader,
which reads files and cannot run the script. On the signs, the rows of the
double, the block forms, the determinant and the sum, agy returned "no
finding" and Savant "no finding" with one or two sentences of reason; neither
wrote out a derivation. Neither knows a published source for the formula or
the class law.

## Findings and dispositions

1. agy, the survey row credits Theorem 11 of arXiv 0704.0112 with both copies
   of the emanation table, and the theorem states the copy at the same
   positions alone: fixed. The row credits that copy, and gives the sign
   condition from which both copies follow for every strut. The condition
   was compared with a search over the two signs of each pair on every cell
   at N = 4, 5 and 6.
2. Savant, the check of the zero rows adds three rows, so they could cancel:
   refuted. The rows were lists, which `+` concatenates, and the loop over
   the class covers each pair (i, G + i). The line now checks the three rows
   one by one.

## Advisor

3. The block forms were asserted, and checked by computer through dimension
   64 alone; the listed rules do not give them, since the off-diagonal block
   needs that the commutator is skew: fixed. The note derives every entry:
   the generic ones from the doubling rules and that skewness, all others
   from one statement on octonion subalgebras.
4. No pinned bytes were ruled out: checked. The digests of the four edited
   notes stand in no tracked file of the three repositories.
5. The sentence that objected claims are judged as the conversation states
   them was wrong for some rows: fixed, it names the mixture and what
   depends on it.
6. The sample of 100 had no tally: recounted from the seeded sample. Six
   claims, not four, concern a point set, a product on it or a table.

The survey sentence on both emanation copies and the derivation in the note
are later than the two readers.

## Hosted Codex round

7. On b03ac919, the classes run in a serial loop, which the rule on CPU-bound
   independent items rejects: fixed. The ranks and the proof steps of the
   classes go through `parallel.ordered_map`; the record is unchanged.

## Further reader on the written proof

The owner asked for one more reader of the derivation before the merge.
The paid `opencode-go/deepseek-v4.1-flash` failed twice and the free
`opencode/deepseek-v4.1-flash-free` and `opencode/hy4-flash-free` once each
with "Model unavailable", a fault of the local reader tool, so the first
entry of the fallback list read it: `agy` on claude-sonnet-5-5-high, on
f5afcc65. It rederived all twelve items with signs, checked the block forms
at G = 8, 16 and 32 with its own script, and found no error for general t.

8. It lists six statements that are true and lacked a reason: why two units
   generate a quaternion algebra; that (F) is a polarization; why z lies
   outside the quaternion algebra in (O), and the step (zz')z = z'; the
   sign of the oriented upper pair; that (F) holds for the doubling unit of
   every level; and the integrality of B, the skew matrices and the
   invariance of the two subspaces: all fixed in the text.
