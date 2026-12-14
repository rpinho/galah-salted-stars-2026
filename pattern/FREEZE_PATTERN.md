# FREEZE_PATTERN — phase C: heavy-element ("salted star") abundance patterns in GALAH DR4 dwarfs

Frozen 2026-12-14 (commit recorded in freeze_hashes.txt), before any abundance value was read.

Phase C of `alien_salted_stars_1213` (LEADS #7). Phases A (ESO line search, FREEZE.md) and B (GALAH Tc I 4853,
galah/FREEZE_GALAH.md) look for **lines** of elements that should not be there. Phase C asks a different question of the
**abundance catalogue**: do any GALAH DR4 main-sequence dwarfs show a heavy-element (n-capture) pattern that ordinary
astrophysics does not explain, and in particular one that looks like **fission products** (Whitmire & Wright 1980:
a civilisation dumping fission waste into its star)?

Read before this freeze: the column names of `galah_dr4_allstar_240705.fits`; row counts after the sample cuts (no
abundance value); the DR4 paper and site documentation (pattern/docs/GALAH_DR4_FLAGS.md); literature templates
(pattern/templates/); control identities (pattern/controls/, names and IDs only); APOGEE DR17 column names
(pattern/apogee/). **No [X/Fe], e_[X/Fe] or flag_X_fe value of any star has been read.**

## Prior art

- Escorza et al. 2026 (A&A 712, A111) selected 1059 s-process-rich stars from GALAH DR4: the natural s-rich population
  this search must recover and explain. We read only its identities (as a control list), not its conclusions per star.
- Griffith et al. 2022 (ApJ 931, 23), residual abundances in GALAH DR3 to find unusual populations.
- Norton, `seti-tools` short_lived_elements (line search, not abundance patterns); phases A and B of this lane.
- No published search of a survey abundance catalogue for a fission-product pattern was found (web search, 2026-12-14).

## Why the fission pattern is testable with GALAH's elements

Thermal-neutron fission of U-235 / Pu-239 gives two mass humps (A ≈ 90–106 and A ≈ 132–155). Per solar atom, after
decay (pattern/templates/f_ratios.csv, IAEA JEFF-3.1.1 cumulative yields with decay bookkeeping; f_Zr = 1), the
products are rich in **Mo, Ru (f ≈ 2–7), La, Ce, Nd, Sm (f ≈ 3–13)** and poor in **Sr, Y, Rb (f ≈ 0.04–0.35)**. Ba is
modest (0.5–1.3); Eu is low for U-235 (0.7–1.8) and higher for Pu-239 after Sm-151 decay (3–6.6). The solar s-process
pattern (Prantzos et al. 2020) has Sr, Y ≈ Zr ≈ Ba ≈ La ≈ Ce, with Mo, Ru, Sm lower and Eu ≈ 0.06; the r-process has
Rb, Ru, Sm, Eu high and Sr low but La, Ce, Ba ≈ 1. So **Sr and Y far below Zr together with La, Nd ≫ Ba** separates
fission from any non-negative mixture of s and r. The test below fits both.

## Data and sample

- Catalogue: GALAH DR4 `galah_dr4_allstar_240705.fits` (917,588 rows), one row per star.
- Columns used: sobject_id, gaiadr3_source_id, ra, dec, teff, logg, fe_h, snr_px_ccd2, snr_px_ccd3, flag_sp;
  for each element X in {Rb, Sr, Y, Zr, Mo, Ru, Ba, La, Ce, Nd, Sm, Eu}: x_fe, e_x_fe, flag_x_fe.
  Vetting only: ruwe, parallax, parallax_error, phot_g_mean_mag, bp_rp, ebv, rv_comp_1, rv_comp_2, rv_gaia_dr3,
  e_rv_gaia_dr3, sb2_rv_50, vsini, chi2_sp.
- **Cuts (all tiers):** logg ≥ 3.8; 4600 ≤ teff ≤ 6000 K; snr_px_ccd2 ≥ 30 and snr_px_ccd3 ≥ 30; finite fe_h ≥ −2.0.
  - teff ≤ 6000 K because DR4 resets abundances (except Li) to their initial values during the fit above 6000 K
    (paper §4.3.1): peculiar patterns there are suppressed, not measured. This also removes the Ap/Bp/Am regime.
  - teff ≥ 4600 K because DR4 n-capture abundances of cooler dwarfs carry trends of up to 0.5 dex.
  - flag_fe_h is not used (DR4 bug, ~34 % false flags).
- **Tier A (headline):** flag_sp == 0 (210,477 stars).
- **Tier B (broken-fit tier, reported separately):** flag_sp ≠ 0 with only warning bits (1, 2, 4, 16, 32, 64), no
  fatal bit (8, 512, 2048, 8192, 16384) (17,687 stars). Tier B exists because an extremely salted spectrum would
  likely fail the χ² or broadening checks; it is scored against Tier A twins, with its own null and threshold.
- Duplicates: one row per gaiadr3_source_id (highest snr_px_ccd2); rows without a Gaia id are kept as themselves.
- **Measured element:** flag_x_fe == 0 and finite x_fe, e_x_fe > 0. Anything else counts as not measured (upper
  limits are not used).

## Statistic

1. **Twins (per element X):** the K = 100 nearest Tier A stars in (teff/100 K, logg/0.1, fe_h/0.05 dex) that have X
   measured, excluding the star itself and every control star (pattern/controls). pred_X = median of their x_fe;
   spread_X = 1.4826 × MAD. σ_X = √(spread_X² + max(0, e_X² − median(e_twin²))).
   d_X = x_fe − pred_X (dex); z_X = d_X / σ_X.
2. **Enhancement score:** S = Σ clip(z_X, −5, 5) / √n over the n measured elements (n ≥ 3), with
   n3 = #(z_X ≥ 3) and n3h = #(z_X ≥ 3 among Ba, La, Ce, Nd, Sm, Eu).
   **S-candidate:** S ≥ S\*, n3 ≥ 3 and n3h ≥ 2.
3. **Pattern fits (pollution model):** baseline b_X = fe_h + pred_X (the star's expected [X/H]). A pollutant with
   per-element ratio-to-solar F_X adds Δ_X = log10(1 + a·F_X·10^(−b_X)) dex. Fit to d_X with weights σ_X;
   each element's χ² term is capped at 25 (one bad element cannot dominate).
   - **Fission (1 amplitude, 4 templates):** U-235 and Pu-239 thermal fission products after 10 yr and 1000 yr
     of decay (pattern/templates/fission.csv). χ²_fis = best over template and a ≥ 0 (grid in log a, −4 to 3, step 0.05).
   - **Natural (3 amplitudes ≥ 0):** first-peak s (solar s-fractions of Rb–Ru), second-peak s (solar s-fractions of
     Ba–Eu) and r (solar r-fractions, all elements) (pattern/templates/sr_fractions.csv, Prantzos et al. 2020).
     Free ls and hs amplitudes allow any s-process [hs/ls]. χ²_nat from a 3-D grid then L-BFGS-B refinement.
   - χ²_0 = no pollution. **Λ = χ²_nat − χ²_fis** (> 0: fission fits better than every non-negative s+r mixture,
     despite having fewer free parameters).
   - **Fission candidate:** n ≥ 5 measured, ≥ 2 of {La, Ce, Nd, Sm} measured, χ²_0 − χ²_fis ≥ 25, and Λ ≥ Λ\*.
4. **Thresholds from the shuffled-element null (C5):** S\* = the smallest value ≥ 5, and Λ\* = the smallest value ≥ 16,
   at which the null gives ≤ 0.1 expected false candidates per tier.

## Controls (run and reported before any survey candidate is looked at)

Control identities: pattern/controls/galah_matches.csv (2624 GALAH stars from four lists; Gaia-id matches). Stars from
GALAH-derived lists (Escorza+2026; Shank+2023 GALAH DR3 entries) are labelled **circular**: they test that this score
finds what a GALAH-based selection found, not that it is right. All listed controls are excluded from twin pools.
- **C1 s-process (positive, natural s):** list A in the sample cuts. Pass (on the circular Escorza+2026 stars, and
  reported separately for the independent ones): ≥ 70 % of those scorable (n ≥ 3) have S ≥ 3; their best natural fit
  is s-dominated (s-only χ² < r-only χ²) in ≥ 80 %; and **none** is a fission candidate (the non-circular part of
  this control: it tests the discriminant).
- **C2 Ap/Bp/Am (veto check):** list B (Renson & Manfroid 2009) and list D (roAp). Report how many enter the cuts and
  their scores. Every one that does is vetoed (V1) whatever it scores. Pass: the V1 colour rule alone vetoes ≥ 90 % of
  the in-cut CP stars; if none enters the cuts, the teff ≤ 6000 cut is the veto, and that is reported.
- **C3 r-process-enhanced (natural r):** list C in the cuts (independent and circular reported separately). None may
  be a fission candidate; the best natural fit should be r-dominated in ≥ 70 % of those with S ≥ 3 and Eu measured.
- **C4 planted patterns (injection):** 2000 random scorable Tier A stars (seed 1214). Add Δ_X to the measured x_fe only
  (unmeasured stay unmeasured; errors unchanged; twins unchanged) for: each fission template, solar s (ls = hs),
  hs-only s, solar r, and the **Przybylski's star pattern** (its published [X/Fe] relative to solar, scaled by a single
  factor in dex). Amplitudes: log a such that the median Δ over measured elements is 0.1, 0.2, 0.3, 0.5, 0.75, 1.0,
  1.5 dex (Przybylski: scale factors 0.05–1.0 of its full pattern).
  - Report: S-candidate recovery and fission-candidate recovery per template and amplitude.
  - **Pass:** fission templates recovered as fission candidates in ≥ 90 % of injections at median Δ = 1.0 dex (Tier A),
    **and** injected s and r patterns become fission candidates in ≤ 1 % at every amplitude.
- **C5 shuffled-element null:** within strata of teff (250 K) × fe_h (0.25 dex) × logg (3.8–4.2, 4.2–4.5, > 4.5),
  each element's (measured, d, σ, pred) column is permuted independently across stars (seed 1214 + realisation).
  This keeps every element's marginal distribution and missingness and destroys within-star coherence. 100
  realisations for S; 20 for Λ (fits are slow; with ≥ 25 prefilter). The expected false count at a threshold =
  passes / realisations. Reported with Poisson errors, per tier.

## Vetting of candidates (each check recorded; ordered)

- **V1 CP regime:** dereddened BP−RP (bp_rp − 1.339·ebv) < 0.65, or a match in the CP catalogue → vetoed (Ap/Am).
- **V2 data:** spectrum inspection. Download the allstar fit spectrum; compare the star with the median of its
  10 nearest Tier A spectral twins (same metric) and with the GALAH model at n-capture lines in the GALAH range
  (e.g. Y II 4883/5728, Zr I/II, Ba II 5853/6497, La II 4804/5806/6390, Ce II 4774, Nd II 4811/5811, Sm II 4720/4848,
  Eu II 6645, Mo I 5858/6619, Ru I). The enhancement must show as deeper lines of the claimed elements. A candidate
  whose lines are not deeper than its twins' is vetoed as a fit artefact. SB2 (rv_comp_2 finite with sb2 evidence)
  is noted.
- **V3 natural s (Ba/CH dwarf):** an S-candidate whose best natural fit is s-dominated and that is not a fission
  candidate is "Ba/CH dwarf class". Supporting evidence recorded: RUWE > 1.4, Gaia DR3 non-single-star solution,
  |rv_comp_1 − rv_gaia_dr3| > 3σ + 1 km/s, GALEX NUV/FUV excess relative to colour twins (WD companion).
- **V4 natural r:** r-dominated → "r-process-enhanced", with [Fe/H] and Gaia kinematics (halo if
  |v − v_LSR| > 180 km/s) recorded.
- **V5 APOGEE DR17:** DR17 rates ASPCAP Ce "unsuccessful" for dwarfs and gives no validated Nd, Ba, La, Eu, Y or Zr
  (pattern/apogee/APOGEE_NOTES.md), so APOGEE cannot confirm or refute a dwarf's pattern. For any survivor in APOGEE
  (matched on Gaia source_id), CE_FE (if published) is recorded as information only, without a pass/fail.
- **Survivor:** a fission candidate passing V1 and V2, or an S-candidate passing V1 and V2 that is neither s- nor
  r-dominated (Δχ² between the best single-process fits < 4 and the natural fit rejected at p < 0.001).
  Survivors go to deep vetting (SIMBAD/literature, every line by eye, independent second look) before any claim.

## Outputs

RESULT.md: sample sizes; C1–C5 with pass/fail; S\*, Λ\*; the S-candidate list with explanations by class; fission
candidates and survivors (or none); sensitivity (the fission amplitude recovered at 90 %, converted to the mass of
fission products mixed into a solar-type convective envelope of 0.02 M_⊙). Any change after the freeze is an
amendment, dated, in AMENDMENTS_PATTERN.md.
