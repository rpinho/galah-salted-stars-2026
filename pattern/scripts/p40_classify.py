"""s-only vs r-only fits (FREEZE: V3/V4, C1/C3) and the control report. usage: p40_classify.py {controls|survey}"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from pcore import ELEMS, fit_natural
from pscore import load_templates, arrays

name = sys.argv[1]
df = pd.read_parquet('work/sample.parquet'); tw = pd.read_parquet('work/twins.parquet')
sc = pd.read_parquet(f'work/{name}_scores.parquet')
Ffis, Fnat = load_templates()
pos = pd.Series(np.arange(len(df)), index=df.sobject_id.values)


def classify(rows):
    idx = pos.loc[rows.sobject_id.values].values
    D, Sg, B, M = arrays(tw.iloc[idx], df.fe_h.values[idx])
    cs, cr = [], []
    for i in range(len(idx)):
        c1, _ = fit_natural(D[i], Sg[i], B[i], Fnat[:2]); c2, _ = fit_natural(D[i], Sg[i], B[i], Fnat[2:])
        cs.append(c1); cr.append(c2)
    rows = rows.copy(); rows['chi_s'] = cs; rows['chi_r'] = cr
    rows['proc'] = np.where(rows.chi_s < rows.chi_r, 's', 'r')
    rows['dchi_sr'] = rows.chi_r - rows.chi_s
    return rows


if name == 'controls':
    ctl = pd.read_csv('controls/galah_matches.csv').drop_duplicates(['sobject_id', 'list'])
    ctl['circular'] = ctl.reference.str.contains('circular', case=False, na=False)
    x = sc.merge(ctl[['sobject_id', 'name', 'class', 'list', 'circular']], on='sobject_id', how='inner')
    x = classify(x)
    x = x.merge(df[['sobject_id', 'teff', 'logg', 'fe_h', 'bp_rp', 'ebv']], on='sobject_id')
    x['bprp0'] = x.bp_rp - 1.339 * x.ebv
    x.to_csv('work/controls_classified.csv', index=False)
    rep = {}
    for lst in 'ABCD':
        allm = ctl[ctl.list == lst]
        for circ in [True, False]:
            g = x[(x.list == lst) & (x.circular == circ)]
            sco = g[g.n >= 3]
            r = dict(matched=int((allm.circular == circ).sum()), in_cuts=len(g), tierA=int((g.tier == 'A').sum()),
                     scorable=len(sco), S_ge3=int((sco.S >= 3).sum()), s_cand=int(g.s_cand.sum()),
                     fis_cand=int(g.fis_cand.sum()), prefilter=int(g.pre.sum()))
            big = sco[sco.S >= 3]
            r['S_ge3_s_dominated'] = int((big.proc == 's').sum())
            r['S_ge3_r_dominated'] = int((big.proc == 'r').sum())
            eu = big[np.isfinite(big.z_eu)]
            r['S_ge3_Eu_meas'] = len(eu); r['S_ge3_Eu_meas_r_dominated'] = int((eu.proc == 'r').sum())
            if lst in 'BD':
                r['V1_colour_vetoed'] = int((g.bprp0 < 0.65).sum())
            rep[f'{lst}_{"circular" if circ else "independent"}'] = r
    json.dump(rep, open('work/controls_report.json', 'w'), indent=1)
    print(json.dumps(rep, indent=1))
else:
    c = sc[sc.s_cand | sc.fis_cand]
    c = classify(c)
    # survivor rule for S-candidates (FREEZE "Survivor"): neither s- nor r-dominated (|chi2_r - chi2_s| < 4) and the
    # 3-amplitude natural fit rejected at p < 0.001, with chi2 = the capped chi2_nat and dof = max(n - 3, 1)
    from scipy.stats import chi2 as _chi2
    c['p_nat'] = _chi2.sf(c.chi_nat, np.maximum(c.n - 3, 1))
    c['surv_S'] = c.s_cand & (c.dchi_sr.abs() < 4) & (c.p_nat < 1e-3)
    c.to_parquet(f'work/{name}_cands_classified.parquet')
    print(len(c), c.proc.value_counts().to_dict(), 'fis', int(c.fis_cand.sum()))
