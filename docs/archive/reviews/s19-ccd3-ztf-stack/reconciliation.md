# Review: the ZTF stack along the CCD 3 core 5,7 track

Tier T3 by the diff. Every reader was asked to refute the claims of the results note. None found an error in S, the nulls, the blinding or the identity.

| Reader | Head | Outcome |
|---|---|---|
| agy, `gemini-4-neon-high` | ce0f01ab2 | 12 findings |
| opencode, `iceman-free` (Zen free) | 7976965ea | 6 findings |
| opencode, `deepseek-v4.1-flash` (paid) | - | `not run`: the weekly allowance is spent |

## First reader

| Finding | Disposition |
|---|---|
| 1. The JPL comparison spans 97.5 days, not 99 | fixed: the query starts earlier and covers 100 days |
| 2. Six numbers have no retained file | fixed: `control.txt`, `catalogs.txt`, `mpc-observations.tsv`, `skybot.txt` |
| 3. r = 21.7 contradicts the direct photometry | fixed: 21.9 +- 0.1, from the flux on the path and the injected bodies' flux return |
| 4. `opened.txt` misses two lines | fixed from the run's own output |
| 5. Injected bodies leak into neighboring cells | measured: 64, 64, 64 and 52 of 64 exceed the bar on their own orbits with neighbors' nights left out |
| 6. The point-source stamp fails on a dropped night or an absent PSF (P1) | fixed, with a test; neither occurs in the retained runs |
| 7. The halves and the width use linear resampling | fixed: 11.14, 4.29 and 0.98; the first reading is kept |
| 8. The weight is summed on a coarser grid with its own rounding | documented in `scan`; an image that gives no map is passed over |
| 9. The amendments do not say that the control's maps had been read | fixed in the record's wording |
| 10. "V 22.0" and "from the TESS position" are loose | fixed |
| 11. The scan's test cannot see a weight, bend or group-shift error | fixed: a five-day group, bends on both axes, unequal and missing weight |
| 12. The edge-noise guard, the g images and the stamp have no test | fixed |

## Second reader

| Finding | Disposition |
|---|---|
| 1. The amendment's own rewording is not stated | fixed in the results note |
| 2. The reading on the injected orbits still holds other bodies' light | fixed: nights with another body within 8 arcsec are left out (56 becomes 52 at r = 22.2) |
| 3. Later code changes are disclosed in part | fixed: the note lists them |
| 4. One flux return stands for four | fixed: 90 to 94 percent |
| 5. The point-source stamp still uses linear resampling | fixed; the ratio stays 0.98 |
| 6. The note does not say plainly that code changed after the opening | fixed |
