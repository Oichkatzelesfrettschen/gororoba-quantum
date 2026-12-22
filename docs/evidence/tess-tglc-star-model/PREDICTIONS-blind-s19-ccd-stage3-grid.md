# Prediction record: crossed flux-by-distance grid, stage 3 detector

Written before any grid pass runs. The stage 3 detector is fixed by
`PREDICTIONS-blind-s19-ccd-stage3.md` (`BACKGROUND3 = "V2k30"`, empirical random-path null, peaks on snr, threshold
R3 = the largest reversed snr peak over the 64 cores).

## Why a grid

`flux_injections` picks a core offset's distance as `FLUX_DISTANCES[k % 4]` with `k = 4 * core + m`, so
`k % 4 == m`: every 2x track runs at 40 au, every 1x track at 60 or 80 au and every 0.5x track at 33 au. The stage 2
completeness rows (IN-2a to IN-2c) and S3-2 of the stage 3 record therefore measure one distance per factor. S3-2 keeps
that set, so its comparison with stage 2's 54 percent stays like for like.

## Inputs

- Mode `grid` of `blind_search_ccd.py search3`: the four `FLUX_OFFSETS` positions and factors (2, 1, 1, 0.5) of
  `WD81_FLUX = 1.43` e/s in every core, with offset m of core c = 8 j + i at `GRID_DISTANCES[(m + c) % 4]`, distances
  33, 45, 60 and 80 au, zero velocity about the reflex track. Each (factor, distance) cell holds 16 tracks (32 for 1x).
- Flux unit: 1.43 e/s is the flux whose injected copies score as 2010 WD81 does on its own track in the stage 2 cube;
  photometry of the body gives 0.81 +- 0.08 e/s (Han et al. 2026, arXiv 2611.18452, Table 2) and 0.932 +- 0.047 e/s
  (`gls-flux-results.md`). A grid factor is a multiple of WD81's score-equivalent flux, not of its photometric flux.
- Recovery: a forward-pass snr peak above R3 within 2 px of the track's position at t0, as for `flux`.

## Predictions

- G-1: at each factor, recovery at 80 au is at most recovery at 33 au. Mechanism: 30 temporal modes absorb more of a
  slow track's flux, since a slow track stays on a pixel for more bins.
- G-2: 2x recovers at least 80 percent in every distance cell.
- G-3: 1x recovers between 40 and 90 percent over its 128 tracks.
- G-4: 0.5x recovers at most 30 percent over its 64 tracks.

## Falsifiers

- If recovery at each factor differs by under 10 percentage points between 33 and 80 au, distance does not set
  completeness at these fluxes, and the stage 2 rows stand as a flux table.
- If 80 au recovers more than 33 au by 10 points or more at two factors, the temporal-mode mechanism of G-1 is wrong.
