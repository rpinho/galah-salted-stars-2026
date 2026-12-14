"""Stages: null | inject | controls | survey. One process (lane cap). See FREEZE_PATTERN.md.
usage: p30_run.py STAGE"""
import sys, json, time, numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from pcore import ELEMS
from pscore import load_templates, arrays, score, shuffle, strata_of, inject_delta, FIS_TEMPLATES

S_FLOOR, L_FLOOR = 5.0, 16.0
NR_S, NR_L = 100, 20


def load():
    df = pd.read_parquet('work/sample.parquet'); tw = pd.read_parquet('work/twins.parquet')
    assert (df.sobject_id.values == tw.sobject_id.values).all()
    return df, tw


def threshold(vals_list, floor, nreal, step=0.05):
    allv = np.concatenate([v for v in vals_list if len(v)]) if any(len(v) for v in vals_list) else np.array([])
    t = floor
    while (allv >= t).sum() / nreal > 0.1:
        t += step
    return round(t, 3), int((allv >= floor).sum())


def stage_null():
    df, tw = load(); Ffis, Fnat = load_templates()
    res = {}
    for tier in ['A', 'B']:
        sel = (df.tier == tier).values
        D, Sg, B, M = arrays(tw[sel], df.fe_h.values[sel])
        st = strata_of(df.teff.values[sel], df.fe_h.values[sel], df.logg.values[sel])
        s_vals, l_vals, pre_counts = [], [], []
        for k in range(NR_S):
            rng = np.random.default_rng(1214 + k)
            D2, S2, B2, M2 = shuffle(D, Sg, B, M, st, rng)
            from pcore import s_score
            S, n, n3, n3h = s_score(D2 / S2)
            ok = (n >= 3) & (n3 >= 3) & (n3h >= 2)
            s_vals.append(S[ok])
            if k < NR_L:
                t0 = time.time()
                o = score(D2, S2, B2, M2, Ffis, Fnat, 99, 99, chunk=4000)
                l_vals.append(o.Lam.values[o.pre.values]); pre_counts.append(int(o.pre.sum()))
                print(tier, k, 'pre', int(o.pre.sum()), f'{time.time()-t0:.0f}s', flush=True)
        Sstar, nS = threshold(s_vals, S_FLOOR, NR_S)
        Lstar, nL = threshold(l_vals, L_FLOOR, NR_L, step=0.5)
        res[tier] = dict(N=int(sel.sum()), Sstar=Sstar, Lstar=Lstar, null_S_pass_at_floor=nS / NR_S,
                         null_L_pass_at_floor=nL / NR_L, null_prefilter_mean=float(np.mean(pre_counts)),
                         null_S_tail=np.sort(np.concatenate(s_vals))[-20:].round(2).tolist(),
                         null_L_tail=np.sort(np.concatenate(l_vals))[-20:].round(2).tolist() if nL or any(len(v) for v in l_vals) else [])
        print(tier, res[tier], flush=True)
    json.dump(res, open('work/null.json', 'w'), indent=1)


def target_loga(F, B, M, target):
    """Per-star log a so that median Delta over measured elements = target (bisection)."""
    lo = np.full(len(B), -6.0); hi = np.full(len(B), 6.0)
    for _ in range(50):
        mid = (lo + hi) / 2
        dl = inject_delta(F, mid[:, None], B, M)
        med = np.array([np.median(r[m]) for r, m in zip(dl, M)])
        big = med > target
        hi = np.where(big, mid, hi); lo = np.where(big, lo, mid)
    return (lo + hi) / 2


def stage_inject():
    df, tw = load(); Ffis, Fnat = load_templates(); thr = json.load(open('work/null.json'))
    sel = np.flatnonzero((df.tier == 'A').values)
    D, Sg, B, M = arrays(tw.iloc[sel], df.fe_h.values[sel])
    ok = M.sum(1) >= 5
    rng = np.random.default_rng(1214)
    pick = rng.choice(np.flatnonzero(ok), 2000, replace=False)
    D, Sg, B, M = D[pick], Sg[pick], B[pick], M[pick]
    temps = {T: Ffis[i] for i, T in enumerate(FIS_TEMPLATES)}
    temps['s_solar'] = Fnat[0] + Fnat[1]; temps['s_hs'] = Fnat[1]; temps['r_solar'] = Fnat[2]
    pz = pd.read_csv('templates/przybylski_dex.csv')  # element, dex (= [X/Fe] of HD 101065 rel. solar)
    pz['element'] = pz.element.str.lower()
    pzv = np.array([pz.set_index('element').dex.get(x, np.nan) for x in ELEMS], float)
    rows = []
    for name, F in temps.items():
        for tgt in [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5]:
            la = target_loga(F, B, M, tgt)
            Dj = D + inject_delta(F, la[:, None], B, M)
            o = score(Dj, Sg, B, M, Ffis, Fnat, thr['A']['Sstar'], thr['A']['Lstar'], chunk=2000)
            rows.append(dict(template=name, target=tgt, s_rec=o.s_cand.mean(), fis_rec=o.fis_cand.mean(),
                             pre=o.pre.mean(), med_Lam=float(np.nanmedian(o.Lam))))
            print(rows[-1], flush=True)
    for fac in [0.05, 0.1, 0.2, 0.3, 0.5, 1.0]:
        Dj = D + np.where(M & np.isfinite(pzv)[None, :], fac * np.nan_to_num(pzv)[None, :], 0.0)
        o = score(Dj, Sg, B, M, Ffis, Fnat, thr['A']['Sstar'], thr['A']['Lstar'], chunk=2000)
        rows.append(dict(template='przybylski', target=fac, s_rec=o.s_cand.mean(), fis_rec=o.fis_cand.mean(),
                         pre=o.pre.mean(), med_Lam=float(np.nanmedian(o.Lam))))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv('work/inject.csv', index=False)


def stage_subset(name, mask_fn):
    df, tw = load(); Ffis, Fnat = load_templates(); thr = json.load(open('work/null.json'))
    out = []
    for tier in ['A', 'B']:
        sel = np.flatnonzero((df.tier == tier).values & mask_fn(df))
        if not len(sel):
            continue
        D, Sg, B, M = arrays(tw.iloc[sel], df.fe_h.values[sel])
        o = score(D, Sg, B, M, Ffis, Fnat, thr[tier]['Sstar'], thr[tier]['Lstar'], chunk=4000)
        o.insert(0, 'sobject_id', df.sobject_id.values[sel]); o.insert(1, 'tier', tier)
        for x in ELEMS:
            o[f'z_{x}'] = tw[f'z_{x}'].values[sel]; o[f'd_{x}'] = tw[f'd_{x}'].values[sel]
        # natural fit for s/r classification of every S-candidate too
        from pcore import fit_natural
        need = np.flatnonzero(o.s_cand.values & ~np.isfinite(o.chi_nat.values))
        for i in need:
            c, a = fit_natural(D[i], Sg[i], B[i], Fnat)
            o.loc[o.index[i], ['chi_nat', 'a_ls', 'a_hs', 'a_r']] = [c, *a]
        out.append(o)
    o = pd.concat(out)
    o.to_parquet(f'work/{name}_scores.parquet')
    print(name, len(o), 's_cand', int(o.s_cand.sum()), 'fis_cand', int(o.fis_cand.sum()))


if __name__ == '__main__':
    st = sys.argv[1]
    if st == 'null':
        stage_null()
    elif st == 'inject':
        stage_inject()
    elif st == 'controls':
        ctl = pd.read_csv('controls/galah_matches.csv')
        stage_subset('controls', lambda df: df.sobject_id.isin(set(ctl.sobject_id)).values)
    elif st == 'survey':
        stage_subset('survey', lambda df: np.ones(len(df), bool))
