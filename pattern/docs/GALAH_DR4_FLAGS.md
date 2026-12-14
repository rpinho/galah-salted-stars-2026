# GALAH DR4 allstar: flag and uncertainty definitions (documentation only)

Compiled 2026-12-14 from documentation only. No catalogue rows or abundance values were read.

Sources (all fetched 2026-12-14):

- **[P]** Buder et al. 2025, PASA, "The GALAH Survey: Data Release 4", arXiv HTML: https://arxiv.org/html/2409.19858 (sections cited as §).
- **[W-flags]** https://www.galah-survey.org/dr4/flags/
- **[W-overview]** https://www.galah-survey.org/dr4/overview/
- **[W-best]** https://www.galah-survey.org/dr4/using_the_data/ (Best practices)
- **[W-caveats]** https://www.galah-survey.org/dr4/caveats/
- **[W-cats]** https://www.galah-survey.org/dr4/the_catalogues/
- **[S-sp]** https://cloud.datacentral.org.au/teamdata/GALAH/public/GALAH_DR4/catalogs/schema_galah_dr4_flag_sp
- **[S-xfe]** https://cloud.datacentral.org.au/teamdata/GALAH/public/GALAH_DR4/catalogs/schema_galah_dr4_flag_x_fe
- **[S-allstar]** https://cloud.datacentral.org.au/teamdata/GALAH/public/GALAH_DR4/catalogs/schema_galah_dr4_allstar
- **[DR3]** Buder et al. 2021, "The GALAH+ Survey: Third Data Release", arXiv HTML: https://arxiv.org/html/2011.02505 (used only for the DR3 per-line list, see item 4).

The data directory has no README. It has three schema files (above) and `galah_dr4_zeropoints_240705.fits` (8.4 KB, not opened). The catalogue version is `galah_dr4_allstar_240705`.

---

## 1. `flag_sp`: stellar-parameter bitmask

The bit values below come from [P] §6.3 Table 5, [W-flags] and [S-sp]. The counts are the allstar counts from [P] Table 5. Multiple bits can be raised at once.

| bit | value | [P] Table 5 | [W-flags] | [S-sp] schema file | allstar count |
|---|---|---|---|---|---|
| none | 0 | "No flag" | "No identified problems with stellar parameter determination" | "No flag rasied" | 663,075 |
| 0 | 1 | Emission | Emission lines | "Emission in Halpha/Hbeta detected" | 7,646 |
| 1 | 2 | CCD missing | "Data from at least one CCD is missing" | "Not all 4 CCDs available" | 44,344 |
| 2 | 4 | Spectr. Binary 1 | Single-line spectroscopic binary | "Spectroscopic Binary SB1 (RV changes beyond 2sigma)" | 25,538 |
| 3 | 8 | Spectr. Binary 2 | Double-line spectroscopic binary | "Spectroscopic Binary SB2 (Double line splitting)" | 32,566 |
| 4 | 16 | chi2 > 3 sigma | Chi squared larger than 3 sigma | "Chi2 unusually low/high by 3 sigma" | 20,544 |
| 5 | 32 | vsini warning | Warning on v sin i | "Broadening (vsini) warning" | 95,990 |
| 6 | 64 | vmic warning | Warning on v mic | "Microturbulence (vmic) warning" | 78,686 |
| 7 | 128 | "Triple Binary warning" | "Triple star warning" | "Double line splitting detected (SB2)" **(conflicts)** | 0 |
| 8 | 256 | Teff warning | Warning on T eff | "Temperature (teff) warning" | 0 |
| 9 | 512 | log g warning | Warning on log g | "Gravity (logg) warning" | 10,900 |
| 10 | 1024 | [Fe/H] warning | Warning on [Fe/H] | "[Fe/H] (fe_h) warning" | 0 |
| 11 | 2048 | S/N low | Low S/N | "Signal-to-noise indicates spectra not reliable" | 71,154 |
| 12 | 4096 | Not converged | Fit did not converge | "Not converged within 4 iterations" | 0 (allspec: 32,986) |
| 13 | 8192 | Model extrapolated | "Extrapolated model; stellar parameters outside the MARCS grid" | "Extrapolating spectrum model" | 5,953 |
| 14 | 16384 | No Results | No analysis results | "No spectroscopic analysis results available" | 10,899 |

### Which bits mean unreliable, and which only warn

What the authors say:
- [P] §6.3 makes no strict recommendation on which `flag_sp` cut to apply, because cuts "should be applied based on the specific science case".
- [P] §6.3 says the flags were built to "increase in concert". It says the low bits, with values up to 511, are "less problematic" than bit 9 (value 512) and above. The sentence is garbled ("first 8 bit masks", "2^9-1=511", "flag_sp <= 512"). Read it as: values below 512 (bits 0 to 8) are milder warnings, and values of 512 or more (log g warning, low S/N, not converged, extrapolated, no results) are serious.
- [W-caveats] says not all bits are fatal: "The bits in flag_sp do not all indicate fatal problems". Its example is that `flag_sp` of 1, 2 or 3 (emission and/or a missing CCD) is fine for abundances unaffected by chromospheric emission or a missing CCD4.
- [W-best], [W-flags] and [W-caveats] all recommend, by default, `flag_sp == 0`, `flag_X_fe == 0` and `snr_px_ccd3 > 30`.
- [P] §6.3 says the vsini (32) and vmic (64) flags "are informative for binaries" below Teff < 6000 K, although they were not designed to find binaries.
- [P] §6.3 says the SB2 bit (8) also picks up cool giants, possibly as false positives.
- [P] §8.8.3 says the turn-off binary detection was made more sensitive. This may add false positives from fast rotators that are not binaries, so the authors advise care with that flag.

Practical reading (my synthesis, not an official classification):
- **Warn-only or case-dependent:** 1 (emission), 2 (CCD missing), 16 (chi2), 32 (vsini), 64 (vmic), 4 (SB1).
- **Fatal for single-star parameters and abundances:** 8 (SB2, because the single-star fit is invalid), 512 (log g), 2048 (low S/N), 4096 (not converged), 8192 (extrapolated outside the MARCS grid), 16384 (no results).
- **Never raised in allstar:** 128, 256 and 1024 (Teff and [Fe/H] warnings), and 4096 (not converged).

Python check from [P] §6.3: `(dr4['flag_sp'] & 8) != 0`.

Other quality columns ([P] Table 7 and [S-allstar]):
- `flag_sp_fit` is the "Major fitting quality flag" ([W-flags]: "A diagnostic flag").
- `flag_red` is the "Quality bitmask flag of reduction pipeline".
- [W-overview] also recommends `flag_sp_fit == 0` and `flag_red == 0`.

## 2. `flag_X_fe`: per-element abundance bitmask

The values below come from [P] §6.4 Table 6, [W-flags] and [S-xfe]. The values are summed bits.

| value | [P] Table 6 | [W-flags] | [S-xfe] schema file |
|---|---|---|---|
| 0 | detection | "No identified problems with abundance determination" | "No flag rasied" |
| 1 | upper limit | "Value is an upper limit" | "Upper limit" |
| 2 | no measurement available | "Line is not detectable" | "No measurement available" |
| 4 | no convergence | "Fit did not converge" | "No convergence" |
| 8 | measurement above limit | "Value above the analysis limit" | A(Li) > 4; [X/Fe] > 1.5 for C,N,O,Y,Ba,La,Ce,Nd; > 1.0 for the rest |
| 16 | measurement below limit | "Value below the analysis limit" | A(Li) < 0; [X/Fe] < -0.5 for Mg,Si,Ti; < -1.0 for the rest |
| 32 | "measurement issue of CNO" | "Measurement issue with C, N, or O" | "Measurement issue of CNO" |
| 64 | "optimisation may have failed" | "Measurement issue with Li, Ca, or Ba" **(conflicts)** | "Fitting likely stuck at initial value" |

How the upper-limit (1) and no-measurement (2) bits are set ([P] §6.5):
- The pipeline compares the best-fitting synthetic spectrum with one that has element X at the network's lower-limit abundance.
- If the maximum residual difference is larger than 3 sigma, the measurement counts as a detection. Otherwise the flag is raised by 1 (upper limit).
- The flag is raised by 2 when the overall detectability test in §4.3.1 expected not even an upper limit for that element in that Teff/logg/[Fe/H] bin.

How bits 8 and 16 relate to the grid ([P] §4.3.1 and [S-xfe]):
- These thresholds equal the edges of the training range: [X/Fe] from -1.0 to 1.5 for C, N, O, Y, Ba, La, Ce and Nd, and smaller ranges for other elements ([P] Table 3).
- So bit 8 or 16 means the value sits at or beyond the edge of the neural-network grid.

Recommendation ([P] §6.4): "we recommend to only use significant detections (flag_x_fe=0)". [W-best] says the same, and adds that values with `flag_X_fe > 0` should not be used without considering the systematics they may introduce.

Upper limits: [W-caveats] carries over the DR3 warning that upper limits, "especially for neutron-capture elements", push the limits of the data, and that the spectra should be inspected. This passage is DR3 text; see the note at the end.

## 3. `flag_fe_h`

Definition:
- The bits are the same as `flag_X_fe` bits 0 to 16 ([P] Table 6 covers both; [W-flags] lists 0, 1, 2, 4, 8 and 16).
- The column description is "Quality flag fe_h" ([S-allstar]).
- `fe_h` is described as "Abundance of Fe and all other elements not fitted in GALAH (Fe: 1D-NLTE)" ([S-allstar]).

**Do not use it.** It has a known bug ([P] §8.8.1):
- The test compares the fit against the lowest [Fe/H] of the network sub-grid. For example, a star at [Fe/H] = -0.74 is compared with -0.75, which is essentially identical.
- As a result, it falsely reports non-detections for "up to 34% of stars", most of which have detectable iron lines.
- [P]: "we do not recommend the use of this flag at all".
- [P] §6.4: "we do not recommend to consider flag_fe_h for quality cuts".
- [W-flags] says the upper-limit bit has an error and the flag "should not be used in its current state". [W-best] and [W-caveats] say the same.
- Globular clusters are especially affected because of their low [Fe/H] ([P] §8.6).
- Inconsistency: [W-overview] still recommends `flag_fe_h == 0`. This contradicts the paper and the other site pages. Ignore the overview line.

## 4. Neutron-capture elements: lines and reliability

### DR4 does not use per-element lines

DR4 fits the whole spectrum at once with neural-network emulators of SME/MARCS spectra, built per Teff/logg/[Fe/H] bin ([P] §3, §4; [W-overview]: "Simultaneous fitting of all stellar parameters and elemental abundances").

- There is no per-line abundance list in DR4.
- An element is fitted only if the detectability test in §4.3.1 finds that its lines visibly change the spectrum in that bin. The test is: more than 0.007 flux change at some pixel, or more than 0.005 change over at least 25% of pixels.
- The line list is the DR3 line list (adapted from Heiter et al. 2021), with atomic lines kept for synthesis ([P] §3.2).
- [P] §8.3.2 explicitly says the DR4 networks "are not restricted to" the Eu 6645 region. Abundance information can therefore come from anywhere in the spectrum, including through correlations.
- Pipeline detail ([P] §4.3.1): if CCD4 is missing, elements whose features sit only in CCD4 are fixed to scaled-Solar. Examples: N, O, K and Rb.

### DR3 diagnostic lines (for reference only)

These are from [DR3] Tables 9/10, the per-line solar reference values. DR4 did not fit these lines one by one.

| Element | DR3 lines (Angstrom) |
|---|---|
| Rb | 7800 |
| Sr | 6550 |
| Y | 4855, 4884 (combined) |
| Zr | 4739, 4772, 4806, 4828, 5681 |
| Mo | 5858, 6619 |
| Ru | listed as 4739 twice in the HTML table (probably a rendering or typo issue) |
| Ba | "combined" (wavelengths not shown in the table) |
| La | 4749, 4804, 5806 |
| Ce | 4774 |
| Nd | 4811, 5812 |
| Sm | 4720, 4848 |
| Eu | 6645 |

I found no DR4 statement that Sr I 6550 is usable only for cool stars. That rule may come from DR3-era practice; it is not in the DR4 paper or site.

### DR4 warnings per element

- **Zero-point validation is missing for some elements.** In [P] Appendix C Table 8, Rb, Sr, Mo, Ru, Sm and Eu have no Vesta (solar) measurement ("–"). Their zero-point is simply the Grevesse et al. (2007) reference, with no correction applied. Zr has a Vesta offset of -0.458 dex; La, Ce and Nd have offsets of -0.20 to -0.32 dex relative to the reference. Y and Ba match the Sun to within about 0.05 dex.
- **Training grid (abundance range).** Only Y, Ba, La, Ce and Nd (with C, N, O) get the wider [X/Fe] grid of -1.0 to 1.5 ([P] Table 3). The other n-capture elements (Rb, Sr, Zr, Mo, Ru, Sm, Eu) have a narrower range: values of [X/Fe] > 1.0 set bit 8 ([S-xfe]).
- **Eu.** Precision is worse than in DR3 ([P] §6.2.2: "The precision of Eu, however, seems to have decreased"). [P] §8.3.2 blames by-chance correlations when n-capture lines are weak and the networks are not masked to the Eu 6645 line. It is listed in the §8.10 summary of caveats. [P] §8.6 advises against DR4 Eu for globular clusters. There is now a separate **Recomputed Eu VAC** (Kane et al. 2026; `galah_dr4_vac_europium/`: CNN-predicted [Eu/H], Eu line depths, quality flags, a "golden_sample", and a Korg-based catalogue for [Fe/H] < -1) ([W-cats]).
- **Precision improved** in DR4 for La, Ce, Nd and Sm, among others ([P] §6.2.2).
- **Extreme s-process stars.** [P] §8.3.4 gives the example of a turn-off star with very high s-process abundances. Its DR4 fits to the La and Nd lines are "significantly weaker than the observations", and networks not trained on such high abundances extrapolate poorly. In short, DR4 underestimates strongly enhanced stars.
- **Cool dwarfs.** Star clusters show systematic trends of up to 0.5 dex for some elements. Dwarfs are worst below Teff < 4600 K ([P] §6.2.2, Kos et al. 2025). Detrended abundances are promised as a VAC. Network interpolation errors also matter more for cool stars, where the mean absolute error is about 0.01 ([P] §8.3.6).
- **Elevated values near the detection limit.** This caveat is carried over from DR3 ([W-caveats], copied from [DR3] §6). It singles out V, Co, Rb, Sr, Zr, Mo, Ru, La, Nd and Sm. It cautions against "elevated abundance measurements (especially above [X/Fe] of 0.3 dex)", attributes them to blending near the detection limit, and advises inspecting spectra. It is not restated in the DR4 paper, but it is still on the DR4 caveats page.
- **Correlated sampling** ([P] §8.3.1, quoted on [W-caveats]). Training spectra used random, uncorrelated abundances, although Y and Ba follow similar trends in real stars.

## 5. Hot and chemically peculiar stars; binaries

### Hot stars (Teff above about 6000 to 6500 K)

- [P] §4.3.1 says abundances had been drifting for warm and hot stars. For Teff > 6000 K the pipeline therefore resets "all abundances except Li to their initial values" during optimisation, on the assumption that these stars are young and roughly Solar. **Consequence: for stars above 6000 K, [X/Fe] is pulled toward Solar initial values.** Enhanced or depleted patterns are suppressed, not measured freely. This matters directly for any peculiar-abundance search among hot stars.
- [P] §4.1: hot stars' starting [Fe/H] is set "close to Solar metallicity".
- [P] §6.1.2: spectroscopic log g scatters strongly above 6500 K because lines are "fewer and shallower".
- [P] §6.2.1 (vsini comparison with APOGEE): vsini above about 24 km/s is extrapolated and underestimated. The grids only include vsini = 24 for Teff >= 5000 K and 36 km/s for Teff >= 6000 K ([P] §3.2, Eq. 6).
- Bit 8192 marks parameters outside the MARCS grid.

### Chemically peculiar stars (Ap/Am)

- **The DR4 paper does not discuss Ap or Am/Fm stars.** Its only peculiar-star remark is about CEMP stars: molecular features may exceed what the networks can model ([P] §8.3.4).
- [W-caveats] has an "Abundance patterns of Am/Fm stars" section. It is DR3 text: stars with Teff > 6500 K show high [Ba/Fe] and low alpha, and the text calls this "a real astrophysical result". [DR3] §2 also mentions Am/Fm patterns. Given the DR4 hot-star abundance reset described above, do not assume DR4 preserves those patterns.

### Binaries

- `rv_comp_1` / `rv_comp_2` ([P] §6.1.1, Table 7): these come from peaks of the chi2-versus-RV-shift curve of the residuals. `rv_comp_1` is the "Radial velocity of primary source" and `rv_comp_2` the "Radial velocity of potential secondary source". `rv_comp_nr`, `rv_comp_1_p`, `rv_comp_2_h` and `rv_comp_2_p` (CCF peak count, prominence and height) are in allspec only ([W-cats]).
- `sb2_rv_16/50/84` ([P] §6.1.1; [S-allstar]): the "16th/50th/84th perc. radial velocity of fit to syn-obs residuals". These come from an automatic search for recurring residual absorption at a common RV in selected strong lines: the Balmer lines, Fe 4890/4891, Ni 6644, the O triplet at 7772–7775 and Mg 7692.
- Flags: bit 4 is SB1 (RV changes beyond 2 sigma between visits, per [S-sp]) and bit 8 is SB2 (double-line splitting). Cool giants can be SB2 false positives. Below 6000 K the vsini and vmic warnings also track binaries ([P] §6.3). In the turn-off region, fast rotators can be misflagged as binaries ([P] §8.8.3; [W-caveats]).
- [P] §6.3 and Fig. 23 suggest checking SB2 candidates by comparing the GALAH component RVs with Gaia DR3 RV, which is likely the systemic velocity.
- No binary-fitted parameters are in this release. The SB2 two-component module is "not part of this release" (Lach et al., in prep.; [P] §8.5). [W-overview]'s claim of a "new module... fitting two superposed spectra" refers to that future value-added catalogue.
- Unresolved binaries also bias photometric log g, because DR4 allstar log g is photometric and astrometric ([P] §8.4.2).

## 6. Does `e_x_fe` include systematics?

**Mostly no. It is a precision (fit) uncertainty.**

- [P] §6.2 Eq. 13 defines a total variance as accuracy² + precision².
- For abundances, [P] §6.2.1 says there is "no model-independent benchmark for absolute abundance accuracy". The paper gives accuracy terms only for stellar parameters (Table 4: Teff 66 K, log g 0.042, [Fe/H] 0.051, vmic 0.28, vsini 1.4, vrad 0.15). For abundances it gives zero-point shifts only (Table 8), which are already applied to the values.
- [P] §6.2.2 describes the reported abundance uncertainties as the square root of the diagonal of the curve_fit covariance, rescaled to match repeat-observation scatter as a function of `snr_px_ccd2` (c1 + c2·SNR + c3·exp(c4·SNR); coefficients in `precision_correction_factors*` at https://github.com/svenbuder/GALAH_DR4/tree/main/catalogs).
- The column description is just "Uncertainty of elemental abundance [X/Fe]" ([P] Table 7; [S-allstar]).
- So `e_x_fe` does **not** include: zero-point or line-data systematics; Teff-dependent trends (up to 0.5 dex in cool dwarfs, [P] §6.2.2); network interpolation error ([P] §8.3.6: "does not track uncertainty for each weight"); or local-minimum or stuck-at-initial-value failures ([P] §8.7, §8.8.2, which cannot be flagged reliably).
- Whether the stellar-parameter accuracy terms (Table 4) were added in quadrature to `e_teff` and similar columns is not stated explicitly for the catalogue columns. Treat it as unverified.

---

## Inconsistencies between sources (read before coding cuts)

1. **`flag_sp` value 128:** "Triple Binary warning" ([P]), "Triple star warning" ([W-flags]), "Double line splitting detected (SB2)" ([S-sp]). It is never raised in allstar, so this does not matter in practice.
2. **`flag_X_fe` value 64:** "optimisation may have failed" ([P]), "Measurement issue with Li, Ca, or Ba" ([W-flags]), "Fitting likely stuck at initial value" ([S-xfe]). Any cut on `flag_X_fe == 0` excludes it either way.
3. **`flag_fe_h`:** [W-overview] recommends `== 0`, but [P], [W-flags], [W-best] and [W-caveats] all say never use it. Follow the paper.
4. **[P] §6.3 bit wording:** the "511 / <=512" sentence is internally inconsistent. The [P] Fig. A40 caption lists bits "8, 9, 11" as never raised, but Table 5 shows zero counts for bits 7, 8, 10 (values 128, 256, 1024). Use Table 5.
5. **[W-caveats] mixes DR4 and DR3 text.** Everything from the Teff-accuracy paragraph onward refers to "GALAH+ DR3", SME and `nr_v_fe`/`nr_co_fe` columns that do not exist in DR4. That includes the upper-limits, Am/Fm, "High abundances of V, Co, Rb, Sr, Zr, Mo, Ru, La, Nd, and Sm" and binarity sections. Treat those as inherited warnings, not DR4 findings.
