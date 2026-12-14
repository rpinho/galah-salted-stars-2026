"""Candidate vetting table (V1, V3 support, V4 context) and sensitivity numbers for RESULT.md."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from pcore import ELEMS
from pscore import load_templates
c = pd.read_parquet('work/survey_cands_classified.parquet'); df = pd.read_parquet('work/sample.parquet')
ctl = pd.read_csv('controls/galah_matches.csv')
c = c.merge(df[['sobject_id', 'gaiadr3_source_id', 'ra', 'dec', 'teff', 'logg', 'fe_h', 'bp_rp', 'ebv', 'ruwe', 'rv_comp_1',
                'rv_gaia_dr3', 'e_rv_gaia_dr3', 'vsini', 'flag_sp', 'phot_g_mean_mag']], on='sobject_id')
c['bprp0'] = c.bp_rp - 1.339 * c.ebv
c['V1_cp'] = c.bprp0 < 0.65
c['ruwe_gt_1p4'] = c.ruwe > 1.4
c['rv_mismatch'] = (c.rv_comp_1 - c.rv_gaia_dr3).abs() > 3 * c.e_rv_gaia_dr3 + 1
c['in_escorza2026'] = c.sobject_id.isin(ctl[ctl.reference.str.contains('Escorza\\+2026', na=False)].sobject_id)
spec = pd.read_csv('results/spec_check_vsini.csv')  # A11: twins matched in vsini too
c = c.merge(spec[['sobject_id'] + [k for k in spec.columns if k.endswith('_zmed')]], on='sobject_id', how='left')

LINE_EL = {'y': 'Y', 'zr': 'Zr', 'mo': 'Mo', 'ba': 'Ba', 'la': 'La', 'ce': 'Ce', 'nd': 'Nd', 'sm': 'Sm', 'eu': 'Eu', 'sr': 'Sr', 'rb': 'Rb'}


def v2(r):
    """FREEZE V2: the claimed enhancement (catalogue z >= 3) must show as deeper lines than the twins' (median line
    z > 2 over the claimed elements, A11). Returns 'pass', 'fail' or 'untestable'."""
    zs = [r.get(f'{LINE_EL[x]}_zmed') for x in LINE_EL if np.isfinite(r.get(f'z_{x}', np.nan)) and r[f'z_{x}'] >= 3]
    zs = [z for z in zs if z is not None and np.isfinite(z)]
    if not zs: return 'untestable'
    return 'pass' if np.median(zs) > 2 else 'fail'          # A11: the majority of claimed elements, not just one


def label(r):
    if r.V1_cp: return 'V1 CP colour'
    if r.V2 == 'fail': return 'V2 artefact (spectrum)'
    if r.fis_cand: return 'FISSION survivor'
    if r.surv_S: return 'S survivor'
    return 'V3 s-process (Ba/CH class)' if r.proc == 's' else 'V4 r-dominated fit'
c['V2'] = c.apply(v2, axis=1)
c['verdict'] = c.apply(label, axis=1)
cols = ['sobject_id', 'gaiadr3_source_id', 'ra', 'dec', 'tier', 'flag_sp', 'teff', 'logg', 'fe_h', 'S', 'n', 'n3', 'n3h',
        'proc', 'dchi_sr', 'Lam', 'fis_cand', 'surv_S', 'bprp0', 'ruwe', 'ruwe_gt_1p4', 'rv_mismatch', 'e_rv_gaia_dr3',
        'in_escorza2026', 'V2', 'p_nat', 'verdict'] + [f'z_{x}' for x in ELEMS]
c[cols].sort_values('S', ascending=False).to_csv('results/candidates.csv', index=False, float_format='%.3f')
open('work/vet_all_ids.txt', 'w').write('\n'.join(map(str, c.sobject_id)) + '\n')
print(c.verdict.value_counts().to_dict()); print(pd.crosstab(c.verdict, c.tier)); print(pd.crosstab(c.V2, c.tier))
print('ruwe>1.4', int(c.ruwe_gt_1p4.sum()), 'rv mismatch', int(c.rv_mismatch.sum()), 'escorza', int(c.in_escorza2026.sum()),
      'V1', int(c.V1_cp.sum()))

# sensitivity: solar-baseline star, median Delta over the typical measured set (Y, Ba, Nd, La, Zr)
Ffis, _ = load_templates()
fis = pd.read_csv('templates/fission.csv')
idx = [ELEMS.index(x) for x in ['y', 'ba', 'nd', 'la', 'zr']]
out = {}
for i, T in enumerate(['U235_10y', 'U235_1000y', 'Pu239_10y', 'Pu239_1000y']):
    for tgt in [0.3, 0.5, 1.0]:
        lo, hi = -6, 6
        for _ in range(60):
            mid = (lo + hi) / 2; dl = np.log10(1 + 10 ** mid * Ffis[i][idx])
            lo, hi = (lo, mid) if np.median(dl) > tgt else (mid, hi)
        a = 10 ** mid
        # Zr atoms in a 0.02 Msun solar envelope: H atoms * 10^(2.58-12)
        nH = 0.02 * 1.989e30 * 0.74 / 1.6726e-27
        nZr = nH * 10 ** (2.58 - 12)
        out[f'{T}_med{tgt}'] = dict(a=a, added_Zr_atoms=a * nZr)
json.dump(out, open('work/sens_raw.json', 'w'), indent=1, default=float)
print(json.dumps({k: f"a={v['a']:.3g} addZr={v['added_Zr_atoms']:.3g}" for k, v in out.items()}, indent=0))
