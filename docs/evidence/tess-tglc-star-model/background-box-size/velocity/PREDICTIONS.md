# Blind recovery versus residual motion

Reuse the sector 19 five-pixel background, trajectory bank, retained
reversed maximum per detector and zero-rate grid on camera 1 CCD 4 and
camera 3 CCD 2. Freeze those maxima before the new search. The comparison
measures conditional sensitivity at those cuts. The single reversal
cannot set the requested 5% probability of any false detection over
all shells, widths, banks, statistics and search choices.

At raw detector coordinates from grid7, let c = 8j + i and m = 0 to 3
in the order of the four offsets. Use index (floor(c/16) + m) modulo 4
in the sequence -18, -6, 6, 18 arcseconds per day. At the midpoint the
residual velocity points along local ICRF east, positive for increasing
right ascension. Multiply the angular rate in radians per day by the
trial distance in au before adding observer motion. The search bank
and the injected distances and fluxes remain unchanged. Each rate
gets one site in each core and four of each flux-distance pair.
The retained zero controls occupy the same sites. The four rates
occupy different sites. Hold the integer midpoint phase fixed.

Count a hit when the highest listed SNR within two pixels of the
planted midpoint strictly exceeds the retained whole-detector reversed
maximum. Count absent and unsupported trials in the denominator of
256 per field. Count a second, stricter outcome requiring the winning
path to stay within two pixels at all eligible epochs of the original
path test. Measure shell errors separately. Compare each site to the
unplanted forward run and its own zero-rate control. Expect fewer
path hits at absolute rate 18 than at 6 in each detector. Test whether
midpoint hits overstate path recovery more at 18 than at 6. Equality
or reversal refutes each strict prediction. Rates can exceed the
bank at the injected distance. A neighboring distance can compensate
the apparent speed over a short arc.

Before the new pass, reproduce the zero-rate list on core (0, 0)
of each field. Require exact agreement of the scored rows. Check the
pinned inputs. Fail on any missing core. For a background diagnostic,
compare the whole-detector maxima of all four retained diagnostic
tracks against the conditional draws, inclusive of ties. Validate
each detector separately. Inspect tail and spatial dispersion failures
even if track maxima appear typical. These diagnostics cannot replace
full search maxima. Reproduce the sector 20 mask and its three
registered injection series with their existing protocol unchanged.
The source pixels and predictions have already been examined.
