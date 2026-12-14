"""A10 above-limit stars: V1/V2 on the censored scoring (same rules as p60)."""
import numpy as np, pandas as pd
o = pd.read_csv('results/abovelimit_scores.csv'); df = pd.read_parquet('work/sample.parquet')
sp = pd.read_csv('results/spec_check_vsini.csv')
o = o.merge(df[['sobject_id', 'teff', 'logg', 'fe_h', 'bp_rp', 'ebv', 'vsini', 'flag_sp', 'ruwe']], on='sobject_id')
o = o.merge(sp[['sobject_id'] + [k for k in sp.columns if k.endswith('_zmed')]], on='sobject_id', how='left')
L = {'y': 'Y', 'zr': 'Zr', 'ba': 'Ba', 'la': 'La', 'ce': 'Ce', 'nd': 'Nd', 'sm': 'Sm', 'eu': 'Eu'}
def v2(r):
    zs = [r[f'{L[x]}_zmed'] for x in L if np.isfinite(r.get(f'z_{x}', np.nan)) and r[f'z_{x}'] >= 3 and np.isfinite(r[f'{L[x]}_zmed'])]
    return 'untestable' if not zs else ('pass' if np.median(zs) > 2 else 'fail')
o['V1_cp'] = (o.bp_rp - 1.339 * o.ebv) < 0.65
o['V2'] = o.apply(v2, axis=1)
o['cens_line_z'] = o.apply(lambda r: np.nanmax([r[f'{L[x]}_zmed'] for x in str(r.censored).split(',')]), axis=1)
o.to_csv('results/abovelimit_vetted.csv', index=False, float_format='%.3f')
print('fission candidates', int(o.fis_cand.sum()), '| max Lambda by tier', o.groupby('tier').Lam.max().round(1).to_dict())
print(pd.crosstab([o.s_cand, o.proc], [o.V1_cp, o.V2]))
print('censored element line deeper than twins (z>2):', int((o.cens_line_z > 2).sum()), 'of', len(o))
print('of those, Ba line also deeper (z>2):', int(((o.cens_line_z > 2) & (o.Ba_zmed > 2)).sum()))
x = o[(o.cens_line_z > 2) & ~(o.Ba_zmed > 2)]
print(x[['sobject_id', 'tier', 'censored', 'teff', 'fe_h', 'vsini', 'flag_sp', 'n', 'S', 'proc', 'Lam', 'Y_zmed', 'Ba_zmed', 'La_zmed', 'Ce_zmed', 'Nd_zmed', 'Zr_zmed', 'Sm_zmed', 'Eu_zmed']].round(1).to_string())
