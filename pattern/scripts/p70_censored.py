"""Amendment A10 (after referee round 1): GALAH DR4 analysis limits.
DR4 sets flag bit 8 when [X/Fe] is above the grid edge (1.5 dex for Y, Ba, La, Ce, Nd; 1.0 dex for Rb, Sr, Zr, Mo, Ru,
Sm, Eu; docs/GALAH_DR4_FLAGS.md) and gives no value. The frozen pipeline treats such elements as not measured, so the
most enhanced stars lose exactly the elements that matter. Here an above-limit element is a LOWER LIMIT at the grid edge
(censored): it adds chi2 only when the model is below the limit. Same S*, Lambda*, rules and templates as frozen.
usage: p70_censored.py {survey|inject}"""
import sys, json, numpy as np, pandas as pd
from scipy.optimize import minimize
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from pcore import ELEMS, LANTH, CHI_CAP, ZCLIP, LOGA_FIS, LOGA_NAT
from pscore import load_templates, arrays, inject_delta, FIS_TEMPLATES, LS_SET
LIM = np.array([1.5 if x in ['y', 'ba', 'la', 'ce', 'nd'] else 1.0 for x in ELEMS])


def terms(delta, d, s, C):
    r = (d - delta) / s
    r = np.where(C & (delta >= d), 0.0, r)          # censored: no penalty once the model reaches the limit
    return np.minimum(r ** 2, CHI_CAP)


def fit_fis(d, s, b, C, F):
    best, bt, ba = np.inf, 0, 0.0
    chi0 = float(np.nansum(terms(0.0, d, s, C)))
    A = 10.0 ** LOGA_FIS
    for ti, f in enumerate(F):
        dl = np.log10(1.0 + A[:, None] * f[None, :] * 10.0 ** (-b[None, :]))
        c = np.nansum(terms(dl, d[None, :], s[None, :], C[None, :]), 1)
        j = int(np.argmin(c))
        if c[j] < best: best, bt, ba = float(c[j]), ti, LOGA_FIS[j]
    return chi0, min(best, chi0), bt, ba


def fit_nat(d, s, b, C, Fn):
    A = 10.0 ** LOGA_NAT; Cn = Fn.shape[0]
    g = np.meshgrid(*([A] * Cn), indexing='ij'); amps = np.stack([x.ravel() for x in g], 1)
    dl = np.log10(1.0 + (amps @ Fn) * 10.0 ** (-b[None, :]))
    c = np.nansum(terms(dl, d[None, :], s[None, :], C[None, :]), 1); i = int(np.argmin(c))
    best, ba = float(c[i]), amps[i]
    f = lambda la: float(np.nansum(terms(np.log10(1 + (10 ** la) @ Fn * 10.0 ** (-b)), d, s, C)))
    r = minimize(f, np.log10(np.where(ba > 0, ba, 1e-4)), method='L-BFGS-B', bounds=[(-6, 4)] * Cn)
    return (float(r.fun), 10 ** r.x) if r.fun < best else (best, ba)


def score_rows(D, Sg, B, M, C, Ffis, Fnat, Sstar, Lstar):
    out = []
    for i in range(len(D)):
        m = M[i] | C[i]
        d, s, b, c = D[i][m], Sg[i][m], B[i][m], C[i][m]
        z = d / s; n = int(m.sum())
        S = float(np.clip(z, -ZCLIP, ZCLIP).sum() / np.sqrt(n)) if n else np.nan
        el = np.array(ELEMS)[m]
        n3 = int((z >= 3).sum()); n3h = int(((z >= 3) & ~np.isin(el, LS_SET)).sum())
        nl = int(np.isin(el, LANTH).sum())
        chi0, chif, bt, ba = fit_fis(d, s, b, c, Ffis[:, m])
        pre = (n >= 5) and (nl >= 2) and (chi0 - chif >= 25)
        chin, an = fit_nat(d, s, b, c, Fnat[:, m]) if pre else (np.nan, [np.nan] * 3)
        cs, _ = fit_nat(d, s, b, c, Fnat[:2][:, m]); cr, _ = fit_nat(d, s, b, c, Fnat[2:][:, m])
        out.append(dict(S=S, n=n, n_cens=int(c.sum()), n3=n3, n3h=n3h, n_lanth=nl, chi0=chi0, chi_fis=chif, fis_t=bt,
                        fis_loga=ba, chi_nat=chin, Lam=chin - chif, pre=pre, chi_s=cs, chi_r=cr,
                        s_cand=bool(n >= 3 and S >= Sstar and n3 >= 3 and n3h >= 2), fis_cand=bool(pre and chin - chif >= Lstar)))
    return pd.DataFrame(out)


def twin_spread(df, tw, idx):
    """Twin spread (1.4826 MAD of the K=100 nearest Tier A non-control twins with X measured), as in pcore.twin_predict,
    for stars whose own X has no value (sigma there is spread only)."""
    from scipy.spatial import cKDTree
    from pcore import SCALE, K_TWIN
    ctl = set(pd.read_csv('controls/galah_matches.csv').sobject_id)
    P = np.c_[df.teff, df.logg, df.fe_h].astype(float) / SCALE
    base = (df.tier == 'A').values & ~df.sobject_id.isin(ctl).values
    out = np.full((len(idx), len(ELEMS)), np.nan)
    for j, x in enumerate(ELEMS):
        pool = np.flatnonzero(base & tw[f'm_{x}'].values)
        _, nn = cKDTree(P[pool]).query(P[idx], k=K_TWIN)
        v = df[f'{x}_fe'].values.astype(float)[pool[nn]]
        out[:, j] = 1.4826 * np.median(np.abs(v - np.median(v, 1, keepdims=True)), 1)
    return out


def survey():
    df = pd.read_parquet('work/sample.parquet'); tw = pd.read_parquet('work/twins.parquet')
    Ffis, Fnat = load_templates(); thr = json.load(open('work/null.json'))
    F8 = np.column_stack([df[f'flag_{x}_fe'].values == 8 for x in ELEMS])
    F9 = np.column_stack([df[f'flag_{x}_fe'].values == 9 for x in ELEMS])
    print('stars with flag 8:', int(F8.any(1).sum()), ' flag 9 (upper limit + above edge; not used):', int(F9.any(1).sum()))
    res = []
    for tier in 'AB':
        idx = np.flatnonzero(F8.any(1) & (df.tier == tier).values)
        D, Sg, B, M = arrays(tw.iloc[idx], df.fe_h.values[idx])
        P = np.column_stack([tw[f'pred_{x}'].values[idx] for x in ELEMS])
        C = F8[idx]
        # twin spread for the censored element's sigma (no e_X is given above the edge)
        spread = twin_spread(df, tw, idx)
        D = np.where(C, LIM[None, :] - P, D); Sg = np.where(C, spread, Sg)
        bad = C & ~np.isfinite(Sg)
        C = C & ~bad
        o = score_rows(D, Sg, df.fe_h.values[idx][:, None] + P, M, C, Ffis, Fnat, thr[tier]['Sstar'], thr[tier]['Lstar'])
        o.insert(0, 'sobject_id', df.sobject_id.values[idx]); o.insert(1, 'tier', tier)
        o['censored'] = [','.join(np.array(ELEMS)[c]) for c in F8[idx]]
        for j, x in enumerate(ELEMS):
            o[f'z_{x}'] = np.where(M[:, j] | C[:, j], D[:, j] / Sg[:, j], np.nan)
        res.append(o)
    o = pd.concat(res); o['proc'] = np.where(o.chi_s < o.chi_r, 's', 'r')
    o.to_csv('results/abovelimit_scores.csv', index=False, float_format='%.3f')
    open('work/abovelimit_ids.txt', 'w').write('\n'.join(map(str, o.sobject_id)) + '\n')
    print(o.groupby('tier')[['s_cand', 'fis_cand', 'pre']].sum(), '\n', o.proc.value_counts().to_dict())
    print('max Lam', o.groupby('tier').Lam.max().to_dict())


def inject():
    df = pd.read_parquet('work/sample.parquet'); tw = pd.read_parquet('work/twins.parquet')
    Ffis, Fnat = load_templates(); thr = json.load(open('work/null.json'))
    sys.path.insert(0, 'scripts'); from p30_run import target_loga
    sel = np.flatnonzero((df.tier == 'A').values)
    D, Sg, B, M = arrays(tw.iloc[sel], df.fe_h.values[sel])
    rng = np.random.default_rng(1214); pick = rng.choice(np.flatnonzero(M.sum(1) >= 5), 2000, replace=False)
    sub = np.random.default_rng(7).choice(2000, 500, replace=False)     # 500 of the frozen 2000 (fit cost)
    pick = pick[sub]
    D, Sg, B, M = D[pick], Sg[pick], B[pick], M[pick]
    P = B - df.fe_h.values[sel][pick][:, None]
    temps = {T: Ffis[i] for i, T in enumerate(FIS_TEMPLATES)}
    temps['s_solar'] = Fnat[0] + Fnat[1]; temps['r_solar'] = Fnat[2]
    rows = []
    for name, F in temps.items():
        for tgt in [0.3, 0.5, 0.75, 1.0, 1.5, 2.0]:
            la = target_loga(F, B, M, tgt)
            Dj = D + inject_delta(F, la[:, None], B, M)
            over = M & (Dj + P > LIM[None, :])
            for mode in ['censor', 'drop']:
                if mode == 'censor':
                    D2 = np.where(over, LIM[None, :] - P, Dj); M2 = M & ~over; C2 = over
                else:
                    D2 = Dj; M2 = M & ~over; C2 = np.zeros_like(over)
                o = score_rows(D2, Sg, B, M2, C2, Ffis, Fnat, thr['A']['Sstar'], thr['A']['Lstar'])
                rows.append(dict(template=name, target=tgt, mode=mode, frac_over=float(over.sum() / M.sum()),
                                 s_rec=o.s_cand.mean(), fis_rec=o.fis_cand.mean(),
                                 s_dominated_of_scand=float((o.chi_s < o.chi_r)[o.s_cand].mean()) if o.s_cand.any() else np.nan))
                print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv('results/inject_limits.csv', index=False, float_format='%.4f')


if __name__ == '__main__':
    {'survey': survey, 'inject': inject}[sys.argv[1]]()
