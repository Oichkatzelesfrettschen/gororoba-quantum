# Prediction for the compiled kernel circuits

Written on 2026-12-25 after the test of [PREDICTION.md](PREDICTION.md) and one review, and before the outcome
distributions of the compiled kernel circuits were compared with any model of this record.

## Why a second test

The review and the framed circuits changed the model, so the framed circuits no longer test it. The two jobs also hold 32 compiled kernel
circuits: four selector circuits of each operand, twice per job, as the vendor's compiler left them. They hold other pulses and
other waits than the framed ones. The reviewer read their contrast, and it favored a loss per CZ over a loss per pulse; their
distributions are unread.

## Models

Fitted by likelihood to the 64 coupler and star circuits: couplers with a loss of the center per CZ (`beside`) or per pulse
(`pulse`), each with and without an early dropout of the center and a share of scrambled shots. The revised model is
`beside, dropout, scrambled` (21 parameters: dropout 0.110, reading 1 in 0.75 of them, scrambled 0.043).

## Prediction, by the deviance summed over the eight circuits of an operand in a job (four cells)

1. The revised model lies below `beside`, `pulse` and `beside, scrambled`, the models without a dropout, by at least two errors in each cell.
2. It lies below `pulse, dropout, scrambled` in each cell.
3. It lies below `beside, dropout` in each cell.

## What counts against it

A cell where 1 fails refuses the dropout as an account of that operand. A cell where 2 or 3 has the other sign by two errors refuses
the loss per CZ or the scrambled share there; within two errors the point is undecided. The error is the spread between the eight circuits
times the root of eight. The two copies of a circuit are no independent draws, so it is an understatement.
