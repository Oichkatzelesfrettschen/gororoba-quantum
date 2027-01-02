# Where the images come from, and which tool fetches them

Measured once on 2027-01-01 unless a row says otherwise, from one host and without a retained log. "Open" means that no account and no form stands before the bytes.

| Data | Route | Open | Measured |
|---|---|---|---|
| TESS full-frame cubes, any box | byte ranges of `stpubdata.s3.amazonaws.com/tess/public/mast/tess-sSSSS-C-D-cube.fits` | yes | 32 rows of 96 pixels over all 1,188 times of sector 20 (29 MB) in 1.9 s, 16 requests side by side; a pixel's times lie together, 9,504 bytes each |
| TESS boxes up to 10,000 pixels | TESScut of MAST | yes | the cap refused a box of 155 by 211 on 2026-12-25; the ranges above have no cap |
| Pan-STARRS single exposures (warps) | list by `ps1filenames.py` with `type=warp` and up to 100 places a request, then the file itself | yes | 161 files, 3.4 GB; the cutout service `fitscut.cgi` refused a warp with status 400 |
| ZTF single, difference and reference images | IRSA `ibe/search` for the list, `ibe/data` for the file | yes, public data | a file of 5.8 kB in 0.25 s; a list query took 90 s to over 170 s, and the table service did not answer in 170 s, so a list query is asked again |
| A list of ZTF images over a long track | the same search, asked once for a season with `SIZE` as wide as the track, then sorted by the corners of each image | yes, public data | 44 s for a window of 0.02 degrees, 115 s for one of 3 degrees and a year with 100 times the rows; 8 questions in 3.7 minutes, where 128 small ones were unfinished after 24 |
| Every archive at once, by the name of a body | CADC's Solar System Object Image Search, `ssosclf.pl` with `search=bynameCADC` | yes | 766 images of 17 instruments for (2015 AB309); its ZTF list ends in 2019, while the archive goes on to this month |
| Palomar Transient Factory, by the name of a body | IRSA `MOST/nph-most`, catalog `ptf` | yes | 147 images of 2010 to 2016 for the same body |
| Published places of a body | `data.minorplanetcenter.net/api/get-obs` | yes | 22 lines, two of them one place 67 s apart; the small-body database of JPL counts 32 observations over the same dates |
| ZTF in the cloud | bucket `ipac-irsa-ztf` | yes | enhanced products; the single images asked for are not there (404) |
| Subaru HSC raw frames | SMOKA | account | registrations of the holiday are handled after 2027-01-03; CADC lists the exposures and holds none of the files; the VO registry names no HSC image service |
| Subaru HSC processed | HSC Legacy Archive | account of its own | by its own pages, release HSCLA2020 of April 2026 holds programs of 2014 to 2020, single calibrated CCD images (`CORR`) among them, from observations under good conditions; its search form takes a place and a time range and answers with a list of files. 21 CCD images, 1.2 GB, in 137 s one after another on a signed-in session; a byte range gives a header alone, so the CCD of a place is found before its image is fetched |
| INT Wide Field Camera | the archive's request form | form with an address | mails a link |

## Tools

| Need | Use | Why |
|---|---|---|
| Many whole files | `aria2c -j8 -x4 -i LIST` | 8 warps of 137 MB in 30 s, against 57 s for `curl --parallel` and 85 s one after another |
| A box out of a large remote file | byte ranges from Python | no file is stored whole; astrocut's `cube_cut` does the same for TESS cubes and was not tried |
| A list by place | the archive's own query, asked again after a timeout | ztfquery and astroquery wrap the same services, so neither avoids a slow one |

The Pan-STARRS fetch sends a browser's agent string, the older ones a library's. None sends a name or an address. The HSC Legacy Archive alone asks for a login; the code here reads files that its user has fetched.
