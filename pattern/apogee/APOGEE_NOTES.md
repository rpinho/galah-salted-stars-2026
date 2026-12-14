# APOGEE DR17 ASPCAP: heavy-element notes for the GALAH DR4 cross-check

Written 2026-12-14, before anyone looked at abundance values (we are blind until the pre-registration).
Sources:
- [A] https://www.sdss4.org/dr17/irspec/abundances/
- [B] https://www.sdss4.org/dr17/irspec/apogee-bitmasks/
- [C] Abdurro'uf et al. 2022, ApJS 259, 35 (arXiv:2112.02026), Sec. IV (APOGEE). Only the abstract was read verbatim; the Sec. IV points come from a summary and should be re-checked before they are cited.

## Data provenance (see raw/QUERY.txt, raw/COUNTS.txt)
- allStarLite-dr17-synspec_rev1.fits is 1,834,963,200 bytes (HEAD, last modified 2021-11-22). That is over the 1.5 GB cap, so it was not downloaded.
- Instead I used SkyServer DR17 SQL (https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch): `apogeeStar` joined to `aspcapStar` on `apstar_id`, fetched in six 60-degree RA chunks because of the server's 500k-row limit, plus `chunk_ra_neg.csv`: one row, VESTA, the APO-1m solar reference, which has a placeholder RA < 0. Total 733,901 rows, which equals the count of apogeeStar and of the join. There are 657,135 unique APOGEE_ID, because some stars appear in more than one field or telescope.
- SkyServer DR17's aspcapStar holds the final DR17 allStar, which is synspec_rev1. Its row count matches the allStar row count (733,901). Before publishing, confirm that SkyServer is rev1 rather than the original synspec.
- Column names on the server are lower case. The parquet keeps upper-case names to match the FITS convention.

## Heavy (neutron-capture) elements in DR17 ASPCAP
- DR17 reports 20 species: C, C I, N, O, Na, Mg, Al, Si, S, K, Ca, Ti, Ti II, V, Cr, Mn, Fe, Co, Ni, Ce [A]. **Ce is the only neutron-capture element with a named tag** (`CE_FE`, `CE_FE_ERR`, `CE_FE_FLAG`).
- **Ce**: "Reliable" for giants [A]. For dwarfs it is listed as "Unsuccessful in DR17" [A], so the named `CE_FE` should be empty for dwarfs. DR17 added extra Ce windows and is described as significantly improved over DR16 [C, summary]. [A] gives no Ce-specific Teff range, line list or precision.
- **Nd**: "attempted but judged to be unsuccessful" for giants and dwarfs [A]. There is **no `ND_FE` column**. Only the raw FERRE value is available, as `FELEM_ND_H` and `FELEM_ND_H_ERR`. These are saved in the parquet for completeness, but they are not a validated abundance.
- **Yb**: "not attempted" in DR17, along with Ge and Rb [A]. In DR16 it was dropped because of poor results for extremely weak lines [C, summary]. There is **no `YB_FE`**. `FELEM_YB_H` exists in the schema and is expected to be empty or sentinel. It is saved only to confirm that.
- No other heavy element is reported (Cu, Ge and Rb are unsuccessful or not attempted).

## Recommended selection for "good Ce"
- Use the named tags (`CE_FE`, `CE_FE_ERR`). [A] calls them "the most conservative in how they are populated". Stars with suspect abundances, or with the per-element TEFF_CUT set, get no named-tag value. The raw FELEM_* errors are underestimated, so use `CE_FE_ERR` [A].
- Proposed cuts (to pre-register): `CE_FE` not null/-9999; `CE_FE_FLAG == 0`; `ASPCAPFLAG` bit 23 (STAR_BAD) unset; optionally `SNR >= 70` [A: most elements well measured down to S/N 70] and `LOGG < 3.8` (giants). Also STARFLAG and EXTRATARG to drop duplicates and commissioning data (EXTRATARG bit 4 = duplicate, keep the highest S/N). Check MULTIPLE_SUSPECT (ASPCAPFLAG bit 41) and VSCATTER for binaries.
- Calibration is a zero-point only: median [X/M]=0 for solar-neighbourhood stars, with separate offsets for giants (logg < 3.8) and dwarfs [A]. Above 7000 K nothing is populated. Below 4000 K, and especially below 3500 K, results are hard to trust [A].
- Missing values are `-9999` (from the SkyServer test rows). Convert them to NaN at analysis time; the parquet keeps them raw.

## X_FE_FLAG bits (= ELEMFLAG format, same as PARAMFLAG) [B]
| bit | name | meaning |
|---|---|---|
| 0 | GRIDEDGE_BAD | within 1/8 grid spacing of grid edge |
| 1 | CALRANGE_BAD | outside valid calibration range |
| 2 | OTHER_BAD | other error |
| 3 | FERRE_FAIL | FERRE failed |
| 4 | PARAM_MISMATCH_BAD | window abundance differs strongly from parameter abundance |
| 5 | FERRE_ERR_USED | FERRE uncertainty used |
| 6 | TEFF_CUT | star in Teff region where this element is not valid (named tag not populated) |
| 8 | GRIDEDGE_WARN | within 1 grid spacing of edge |
| 9 | CALRANGE_WARN | possibly unreliable calibration range |
| 10 | OTHER_WARN | |
| 11 | FERRE_WARN | |
| 12 | PARAM_MISMATCH_WARN | |
| 13 | OPTICAL_WARN | optical comparison suggests a problem |
| 14 | ERR_WARN | large expected error or upper limit (from Teff, [M/H], S/N) |
| 15 | FAINT_WARN | faint star/RV combination |
| 16 | PARAM_FIXED | fixed, not fit |
| 17 | RV_WARN | RV puts an important line off chip |
| 24/25 | SPEC_RC / SPEC_RGB | spectroscopic RC / RGB |
| 26/27 | LOGG_CAL_MS / LOGG_CAL_RGB_MS | gravity calibration branch |

Bits 24 to 27 are classification bits, not quality bits. A strict "== 0" cut would therefore drop RC and RGB stars when those bits are set. **Cut on the bad and warn bits (0 to 17) instead of requiring the whole flag to be 0.** Check this against the real distribution of flag values. Looking at flags is allowed under the blind; looking at values is not.

## ASPCAPFLAG key bits [B]
0 to 6 are warnings on TEFF, LOGG, VMICRO, M_H, ALPHA_M, C_M and N_M. The other key bits:
- 7 STAR_WARN
- 8 CHI2_WARN
- 11 SN_WARN (S/N < 70)
- 16 to 22: the BAD versions of bits 0 to 6
- **23 STAR_BAD**: set if the TEFF, LOGG, CHI2, COLORTE, ROTATION or SN error bit is set, or if any GRIDEDGE_BAD is set
- 24 CHI2_BAD
- 27 SN_BAD (S/N < 50)
- 31 NO_ASPCAP_RESULT
- 33 NO_GRID
- 40 PROBLEM_TARGET
- 41 MULTIPLE_SUSPECT

## STARFLAG key bits [B]
STARFLAG is the OR over visits. ANDFLAG is the AND over visits.
- 0 BAD_PIXELS
- 2 and 3: BRIGHT_NEIGHBOR and VERY_BRIGHT_NEIGHBOR
- 4 LOW_SNR
- 9 to 13: persistence flags
- 16 SUSPECT_RV_COMBINATION
- 18 BAD_RV_COMBINATION
- 19 to 22: RV_REJECT, RV_SUSPECT and RV_FAIL
- 23 SUSPECT_ROTATION
- 24 and 25: MTPFLUX_LT_75 and MTPFLUX_LT_50

## Implication for the GALAH DR4 cross-check
APOGEE can cross-check **Ce only**, in giants. There is no APOGEE check for Nd, Yb or any other GALAH heavy element (Ba, La, Eu, Y, Zr, ...). Match on GAIAEDR3_SOURCE_ID (GALAH DR4 uses Gaia DR3 ids, which are the same as EDR3 ids).
