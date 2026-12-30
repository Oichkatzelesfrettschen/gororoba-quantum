# Prediction: a detection in any strong line, for the three galaxies short of H-alpha

[PREDICTION-disagreeing-disks.md](PREDICTION-disagreeing-disks.md) left 10213-6102, 10215-6101 and 10217-1902 undecided:
too few spaxels hold H-alpha above three times its error. This file is written before the other lines of the three
are read by [line_cut.py](line_cut.py).

## Mechanism

The DAP fits all emission lines of a spaxel with one velocity. On 10213-1902, an open galaxy, the velocities of the 35 lines
agree to the last bit. The H-alpha cut therefore tests one line while the velocity rests on all of them. In gas
ionized by old stars or a weak nucleus, [N II] 6585 can outshine H-alpha, and [O III] 5008 lies where the stellar
continuum is easier to subtract. A spaxel now stays when H-alpha, [N II] 6585 or [O III] 5008 reaches three times its
error. Pure noise passes one of three lines in 0.4 percent of the spaxels.

The rule, its thresholds and the stellar field stay as they were. This is a different selection of the same data. It is no second
tracer and no deeper H-alpha.

## Open and unread

Open: every H-alpha reading of the three, and all maps of the 35 other galaxies. Unread: the fluxes of any other line in
the three.

## Items

| Item | Prediction | Against it |
| --- | --- | --- |
| L-1 | on the 35 open galaxies the new cut calls no galaxy T | any T: the cut lets false turns in, and no T of the three is trusted |
| L-2 | on the 35, at most 4 verdicts change | more: the verdicts rest on the cut |
| L-3 | 10217-1902 stays undecided, short of 8 beams | any verdict |
| L-4 | 10213-6102 keeps more than its 148 spaxels and is D or undecided | fewer or equal spaxels, or a T |
| L-5 | 10215-6101 is D by the gas or undecided | a T |

The strongest expectation is that at least two of the three stay undecided. The 8 beams need about 230 spaxels, half as
many again as 10213-6102 has.

Order: L-1 and L-2 were written before their run but read before this file was committed. L-3 to L-5 were committed first.

## Depth (a calculation, no test)

A cut on H-alpha at 3 / f stands for data f times deeper, at f squared the exposure of the MaNGA cube. The record gives the least
exposure at which the gas field is no longer short of data. It assumes that the faint fluxes are real, so it is a lower
limit on the exposure.
