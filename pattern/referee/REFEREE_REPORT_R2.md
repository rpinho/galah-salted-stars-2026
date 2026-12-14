# Referee report, round 2: phase C (GALAH DR4 heavy-element / fission-pattern search)

VERDICT: PASS

The headline claim holds. No fission-pattern dwarf was found among the dwarfs this test can examine. I rebuilt it from the raw catalogue, re-ran every stage and reproduced the numbers. I found no bug that could hide a fission-like star. Both round-1 blocking issues are fixed in substance. The PASS comes with required edits: issues 1–4 below change the wording of specific sentences and add disclosures that the files support. Issue 1, on the "no survivor" sentence, matters most. Nothing here changes the fission conclusion.

## Round-1 issues: were they really fixed?

| R1 issue | Status | Evidence |
|---|---|---|
| 1 (BLOCKING): sensitivity ignores the DR4 analysis limit | **Fixed**, with a residual flaw (issue 5) | `p70_censored.py inject` re-run: all 72 rows of `results/inject_limits.csv` reproduce (`fis_rec`, `s_rec`, `frac_over` within 1e-3). The headline sensitivity is now the limited curve (peak 51–70 %, 51–58 % at 1 dex) instead of 73–82 %. The "only rules out stellar-scale dumps" claim is gone. The mass is a window. |
| 2 (BLOCKING): survivor code missing | **Fixed** | `p40_classify.py:50-58` now computes `p_nat` and `surv_S` (dof = max(n−3, 1), capped χ²_nat). In a clean directory, `p10`, `p30 survey`, `p40 survey`, `p60` ran end to end. My `candidates.csv` is identical to the committed one (183 × 39, `DataFrame.equals` is True). |
| 3, 5–8, 10 (wording) | Fixed | "classified as", scope in the first lines, V1 called a colour cut flagging 18.5 % of Tier A (I get 0.185), Poisson errors on C5, r/s check from the injections (I get 0.90–0.97 r-dominated for injected r, 0.99–1.00 s-dominated for injected s up to 1 dex, matching the text), misquoted line z's removed, Przybylski remark sourced and the full-strength 44 % added. |
| 4 (scope) | Fixed | The 27,097 / 13 % scope is in the Answer. |
| 9 (documentation) | Partly | GITLOG.txt is still the only history (git history is not in this checkout). The hash file still lacks p40/p50/p60. Both are minor and unchanged. |

## What I re-ran (all in `pattern/referee_work/`; nothing in `work/` or `results/` was overwritten)

- `pytest tests`: 4 passed in 0.7 s.
- `shasum -c freeze_hashes.txt`: FREEZE, p10, p30, pcore, pscore, f_ratios, przybylski_dex, galah_matches and the FITS file all OK. One line in the hash file is "improperly formatted" (the trailing line of `freeze_hashes.txt`); no entry fails.
- `p10_build.py` (41 s): Tier A 210,477, Tier B 17,687. `twins.parquet` matches the stored one in every column (atol 1e-9).
- `p30_run.py null` (198 s, full 100 realisations for S and 20 for Λ): `null.json` is identical to the committed one (S\* 7.7 and 9.3, Λ\* 17.0 and 25.5, same tails). A separate S-only re-derivation gives A: 9 of 100 at ≥ 7.7; B: 3 of 100 at ≥ 9.3.
- `p30_run.py controls` + `p40_classify.py controls`: `controls_report.json` is byte-identical.
- `p30_run.py survey` + `p40_classify.py survey`: 228,164 stars, 182 S-candidates, 1 fission candidate, 183 classified, 178 s and 5 r. These match.
- `p60_tables.py`: V3 132, V1 44, V2 6, V4 1. Table by tier matches RESULT. `candidates.csv` is identical.
- `p70_censored.py survey`: 140 stars with flag 8 (32 with flag 9 unused). 0 fission candidates. Max Λ is −5.39 (Tier A) and 22.91 (Tier B). 17 S-candidates. `p75` output is identical to the committed `abovelimit_vetted.csv`.
- `p70_censored.py inject` (about 10 min): identical to the committed table (see above).
- Regression check I wrote (`scripts_ref/ref_regress.py`): `p70.score_rows` with no censored elements reproduces the frozen scores for 60 stars (χ², Λ, S, n, χ²_nat to 1e-14, same candidate flags). The censored code is a faithful extension of the frozen code.
- Template checks: `f_ratios.csv` equals `fission.csv` ÷ solar (Asplund+2021) with Zr = 1 to 3e-4 for all four templates. The s and r columns equal Prantzos f_s and f_r divided by the Zr value (3e-4 and 5e-4). Spot checks against `fission_method.md` (Zr 36.8, Mo 24.5, Nd 20.7 per 100 U-235 fissions at 1000 yr; Sr 8.1 → 3.6 as Sr-90 decays; Ba 8.0 → 13.0 as Cs-137 decays) are sensible. The column mapping is correct. Twin z is well behaved: medians −0.05 to +0.01, robust widths 0.83–0.96, as RESULT states.
- Direct recomputation of the RESULT sample table, element fractions (Ba 99.8 %, Y 89.4 %, Nd 55.6 %, La 16.6 %, … Mo 0.1 %), RUWE base rate (0.187), V1 base rate (0.185) and C1–C3 numbers. All match.
- Three extra injection runs I wrote (`scripts_ref/ref_clip.py`; outputs in `referee_work/run/ref_clip.csv`). They use the saturation behaviour described in issue 5.
- No spectra were downloaded and no network was used. I looked at `work/vet2_png/170203002501239.png` and `230507000101138.png`.

## Code review against FREEZE_PATTERN.md

I found no bug in the following:

- twin pool and self-exclusion (also with no self in the query);
- σ definition and the sign conventions d = x − pred and b = [Fe/H] + pred;
- the S score and its clip;
- n3 / n3h;
- NaN handling (`arrays` drops elements whose σ is NaN);
- the χ² cap (the `a → 0` fit is always allowed);
- the fission grid;
- the 3-D + L-BFGS-B natural fit;
- the shuffle strata (no key collisions: tb·10⁴ + fb·10 + gb);
- the injection amplitude (bisection on the median Δ over the measured elements);
- the threshold rule.

In the new code, `p70.terms()`, the lower-limit z (limit − pred, σ = twin spread) and the censored injection bookkeeping are correct. `p40`'s `p_nat` / `surv_S` and `p60`'s V2 rule are implemented as stated. In the frozen p30, the injection picks stars with n ≥ 5 (not "scorable", n ≥ 3), but the code is hash-frozen, so this is not a post-hoc change (see issue 6).

## Issues

### Required edits (the PASS depends on these)

1. **MINOR (but the one to fix first): "No survivor of the frozen rules remains" (RESULT.md:32) rests on a post-hoc numeric V2 threshold, and one description is inaccurate.**
   - The frozen V2 text is qualitative ("lines not deeper"). A11 introduced "median line z > 2" after round 1 and applied it to both round-1 survivors.
   - Round-1 survivor 230507000101138 has a median line z of 1.77. A threshold of ≤ 1.7 would keep it as a survivor. Over all 183 candidates, the number failing V2 is 6, 11 and 22 at thresholds 1.5, 2 and 3. Only this star's status flips near the chosen value.
   - RESULT.md:157 says its claimed elements' lines "are not deeper". The figure (`work/vet2_png/230507000101138.png`) shows several claimed lines clearly deeper: Zr 4739 z = 5.9, Sm 4720 z = 4.4, Mo 6619 z = 3.7, La 4748 z = 3.6, Ce 4774 z = 3.0, Ba 5853 z = 2.4. Others are not deeper (Ba 6497, La 5806, Nd 5811), and the Rb 7800 line is offset. That pattern is consistent with the SB1 flag (flag_sp 20), vsini 18 km/s and a Gaia RV error of 8.6 km/s: a mis-aligned binary spectrum. A binary-spectrum explanation is plausible, but the file does not show it.
   - Also: 170603007701280 (Tier A, Ba line z = 6.4) is labelled "V2 artefact (spectrum)". A median over claimed elements can demote a star with a very deep Ba line. This does not affect the fission result.
   - **Fix:** say that 230507000101138 "has several deeper lines and several shallow ones; it fails the A11 median > 2 rule at 1.77, and is probably an SB1 mis-fit"; state that the threshold was chosen after seeing it; give the threshold sensitivity above. Replace "claimed lines not deeper" for the V2 class by "median claimed-element line z ≤ 2". Do not describe the survivor count as a result of a pre-registered rule.

2. **MINOR: the "6 fail V2" count (RESULT.md:31) hides 5 more.** 11 candidates fail the V2 rule (5 Tier A, 6 Tier B). Five of them are labelled V1 first, so the table shows 6. Say "11 fail, 5 of them also flagged by V1".

3. **MINOR: A10's "no rescored star came near Λ\*" (AMENDMENTS_PATTERN.md:48) is wrong, and the 140-star rescoring is a weaker test than it looks.**
   - Tier B star 200214004001306 (flag_sp 50, vsini 36.7 km/s, Teff 5674 K, [Fe/H] +0.79, Nd above the limit) has Λ = 22.9. That is above the frozen floor of 16 and the Tier A Λ\* of 17, and 2.6 below the Tier B Λ\*. It is an S-candidate that passes V2, so it is in the "s-like" group.
   - It is not fission-like. Y has z = 16, which fission products would not give, and χ²_fis = 66.5 for 9 elements. But it should be named and explained.
   - Only 13 of the 140 pass the prefilter (n ≥ 5, ≥ 2 La/Ce/Nd/Sm, Δχ² ≥ 25). Mean n is 3.7. "0 fission candidates among 140" is therefore a statement about 13 stars. Add that number to RESULT.md:164-166 and to A10.

4. **MINOR: numerical and wording corrections in RESULT.md.**
   - Line 42: "13–58 % at 1 dex" mixes the "drop" and "censor" modes. Censor is 0.51–0.58; drop is 0.12–0.15. Quote the censored range and say which mode is the headline.
   - Line 50: "1 dex about 1.6×10⁴⁷ (U-235) to 1.9×10⁴⁷ (Pu-239)" is mislabelled. From `work/sens_raw.json` and `templates/fission.csv` (Zr per fission: U-235 0.323 at 10 yr and 0.368 at 1000 yr; Pu-239 0.191 at 10 yr and 0.206 at 1000 yr), the 1 dex values are 1.9×10⁴⁷ (U-235, 10 yr), 1.6×10⁴⁷ (U-235, 1000 yr), 3.2×10⁴⁷ (Pu-239, 10 yr) and 2.3×10⁴⁷ (Pu-239, 1000 yr). The 4.5×10⁴⁶ at 0.5 dex is U-235 10 yr (3.9×10⁴⁶ for 1000 yr). The 10²²–10²³ kg window is still fine; the Pu-239 mass at 1 dex is about 9×10²²–1.3×10²³ kg.
   - Lines 142-143: "51 of the 183 had enough elements" (n ≥ 5). The number that actually entered the Λ comparison is 46 (Λ is defined only for prefilter passes; `Lam` is non-NaN for 46: 35 Tier A and 11 Tier B). State both.
   - "Ce (59), La (46), Nd (17), Ba (8), Y (5)" for the 140 sums to 135. Five stars have several elements. Say so.

### Further points (disclosures; not blocking)

5. **MINOR: A10's treatment of the narrow-grid elements does not match what the catalogue does.**
   - A10 says the 1.0 dex limit raises flag 8 for Rb, Sr, Zr, Mo, Ru, Sm and Eu. In the sample, flag 8 never occurs for these elements (flag counts: Rb 0/1/2/64/65 only; Zr, Sm, Eu likewise). Instead their values pile up at exactly 1.0 with flag 0, and no flag-0 value exceeds 1.0. 212 Rb, 29 Zr, 32 Sm, 22 Sr, 10 Eu and 9 Ru measurements are within 0.02 dex of 1.0. In total 313 stars (265 in Tier A) carry such a saturated "measurement".
   - Real saturated values are therefore scored as ordinary measurements at 1.0 (neither censored nor dropped). The injection's "censor" mode treats them as lower limits, which is too generous for Zr, Sm, Eu and Ru.
   - I re-ran the injection with narrow-grid elements saturated at 1.0 as flag-0 values, and Y/Ba/La/Ce/Nd censored (`ref_clip.csv`). Fission recovery (U-235 10 yr / Pu-239 10 yr / U-235 1000 yr):
     - at 0.5 dex 0.62 / 0.67 / 0.51 (censor: 0.62 / 0.68 / 0.51);
     - at 1.0 dex 0.50 / 0.54 / 0.47 (censor: 0.54 / 0.58 / 0.51);
     - at 1.5 dex 0.09 / 0.15 / 0.06 (censor: 0.25 / 0.30 / 0.18).
   - The text's ≤ 30 % at 1.5 dex is an upper bound. At ≤ 1 dex the effect is ≤ 4 points. Only 5 of the 206 prefilter-passing stars are affected (1 Tier A, 4 Tier B), so the survey result does not change. State the saturation and the revised curve, and fix A10's wording.
   - More fundamentally, the injection assumes the catalogue reproduces the injected abundance up to the limit. DR4's own paper (docs/GALAH_DR4_FLAGS.md §4, "DR4 underestimates strongly enhanced stars") says it does not for strong s-rich stars. The sensitivity curve is an upper bound; say so.

6. **MINOR: the injected sample is not the eligible population.** The 2000 injected stars are chosen with n ≥ 5, but the fission test also needs ≥ 2 of La/Ce/Nd/Sm. Only 86.9 % of the injected stars (87.8 % in the 500 subsample) can pass, so recovery is capped near 87 %. The frozen "FAIL vs 90 %" is partly this ceiling: Pu-239 10 yr at 1 dex is 0.82 of the sample, but 0.94 of eligible stars. Add one sentence. Reporting the failure as a failure was correct, and all numbers are conservative.

7. **MINOR: Tier B has sub-threshold fission-like stars that are not reported.**
   - Tier B stars with Λ at or above the frozen floor 16: 8 in the survey (27.2, 22.1, 21.2, 18.4, 16.8, 16.8, 16.7, 16.4), against 3.7 expected from the null at the floor. The Tier B Λ\* of 25.5 is just above the largest null value (25.44) of only 20 realisations, so the null cannot resolve a 0.1/survey rate.
   - Several look fission-like in the catalogue pattern: 190205002701352 (La +2.4σ, Ce +2.5σ, Nd +4.7σ, Sm +2.8σ, Y −0.6σ, Ba −0.4σ, Λ = 22.1) and 170203001901374 (Y −2.8σ, La +3.1σ, Nd +5.3σ). Four of the top seven are from the night 170203, which suggests a field or reduction systematic.
   - They are correctly not candidates under the frozen rule, and their spectra were not checked. One sentence should list them, give the 8-versus-3.7 comparison and say the Tier B conclusion is a threshold statement. A V2 check on these eight would close it cheaply.
   - Related: the Tier B S\* of 9.3 sits just above a pile-up of 104 null values in 9.25–9.30 (A5 discloses this). The count of 12 Tier B S-candidates depends on that cut.

8. **MINOR: V2 has not been calibrated for power, and the blue CCD is not in the cuts.**
   - V2 gives no expected z for the claimed enhancement. For the Tier B fission candidate (CCD2 S/N 33), a +0.5 dex change in weak Nd and La lines gives z of about 3 at best, so "no line deeper" is weak evidence. It is consistent with an artefact; it does not exclude an enhancement.
   - The cuts use S/N in CCD2 and CCD3 only. Most claimed lines are in CCD1 (Y, Zr, La 4804, Ce 4774, Nd 4811, Sm), and `snr_px_ccd1` is not cut or reported. The 13 unresolved stars all have their excess mostly in the blue CCD, which points to CCD1 normalisation problems.
   - The expected line depth can be computed from the GALAH model (`smod`) by injecting the claimed abundance. This is a suggestion, not a requirement.

9. **MINOR: C1 passes at S ≥ 3, but the survey cut is S\* = 7.7.** In the controls, 19 of the 83 Escorza dwarfs are S-candidates (`controls_report.json`, `s_cand`: 19). Recall of known s-rich dwarfs at the survey threshold is 23 %. The text says "19 of the 183 are in their list" but not the recall. Add it. It supports the statement that the S-route is not a complete census, and it bears on the 164 "extra" S-candidates (RESULT.md:144-148), which are not confirmed s-rich.

10. **MINOR: reproducibility.**
    - `work/abovelimit_ids.txt` (140) and `work/vet_all_ids.txt` (182) are not generated by any script. They are consistent with the pipeline: all 183 candidates and all 140 above-limit stars are in `spec_check_vsini.csv`, and `abovelimit_ids` equals the `p70` output IDs. But the Reproduce block requires them to exist.
    - `p70`/`p75` have no unit test (only my regression run above). The `p10` Reproduce time (43 s) matches.
    - The commit order in GITLOG.txt has the A10/A11 fix commit (15:54:23) 13 s before the round-1 report commit (15:54:36). That is probably an artefact of committing; the freeze-before-results order (freeze 14:53:58, null and controls 15:04, results 15:22) holds in the log. I cannot verify the timeline from git because the history is not in this checkout.

## Are the claims in RESULT.md supported?

| Claim | Verdict |
|---|---|
| 0 Tier A fission candidates; max Λ 14.4 < 16 < 17 | **Supported.** Reproduced (150828004201117, Λ = 14.43; Y/Zr z = 3.8, La 9.4, Ba 1.4: an s-like Y/La star, not fission-like). |
| 1 Tier B fission candidate, V2 artefact | **Supported** with the caveat in issue 8. The star's lines match its twins in the plot. Its CCD2 S/N is 33 against 371 in CCD3. |
| 183 candidates: 132 s (Ba lines deeper in all 132), 44 V1, 6 V2, 1 r | **Supported as counts.** Ba median line z ≥ 3.3 for all 132. See issues 1 and 2 on labels. |
| 27,097 / 2,259 testable; 126,500 / 8,126 scorable | **Supported.** |
| C1 PASS (circular), C2 and C3 as stated | **Supported.** Matches `controls_report.json`. C3 correctly "not testable". |
| C4 specificity PASS; sensitivity FAIL against the frozen bar | **Supported and honestly reported** (frozen run 0.72–0.82 at 1 dex). See issue 6 for the ceiling. |
| Limited sensitivity table | **Supported** (reproduced), with issue 5. |
| Mass: 8×10²¹ / 2×10²² / 7×10²² kg | **Supported** for U-235 10 yr. Pu-239 wording wrong (issue 4). No energy claim remains. |
| Przybylski: 44 % / 81 % / 44 % flagged fission-like | **Supported** (`inject.csv`). "Cannot tell" is a fair reading at these rates. |
| "Every candidate has an ordinary explanation" | **Gone.** The text now says "classified as". Good. |
| "No prior search" | **Acceptable.** It is hedged as a search limit. |

## Could a real fission-like star have been missed because of a bug?

I found no code bug that would hide one. The ways one could be missed are the design limits, now mostly disclosed:

- 87 % of Tier A dwarfs lack the elements for the fission test.
- Mo, Ru and Eu are rare.
- Above-limit and saturated elements.
- Peak recovery only 50–70 % even for eligible stars.
- Tier B thresholds are high and the null is too small to resolve them (issue 7).
- DR4 likely under-reports strongly enriched stars.
- The Teff ≤ 6000 K window excludes the A/F stars where Whitmire & Wright's idea was set.

## Summary

Reproduction is exact at every stage I re-ran (build, null, controls, survey, classification, tables, censored rescoring, censored injections, with identical committed outputs). The fission result stands on the frozen pipeline. The post-referee amendments (A10, A11) reduce the claimed sensitivity (A10) or remove candidates (A11). A11's numeric threshold is post-hoc and decides one survivor, which is the main honesty point above (issue 1). The edits above are all wording and disclosure.
