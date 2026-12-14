"""Scoring shared by survey, null and injection (FREEZE_PATTERN.md steps 2-3)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from pcore import ELEMS, LANTH, s_score, s_rule, fit_fission, fit_natural

FIS_TEMPLATES = ['U235_10y', 'U235_1000y', 'Pu239_10y', 'Pu239_1000y']
LS_SET = ['rb', 'sr', 'y', 'zr', 'mo', 'ru']


def load_templates(path='templates/f_ratios.csv'):
    t = pd.read_csv(path)
    t['element'] = t['element'].str.lower()
    piv = t.set_index('element')
    Ffis = np.array([[piv.loc[x, T] for x in ELEMS] for T in FIS_TEMPLATES], float)
    s = np.array([piv.loc[x, 's'] for x in ELEMS], float)
    r = np.array([piv.loc[x, 'r'] for x in ELEMS], float)
    ls = np.array([s[i] if x in LS_SET else 0.0 for i, x in enumerate(ELEMS)])
    hs = np.array([s[i] if x not in LS_SET else 0.0 for i, x in enumerate(ELEMS)])
    Fnat = np.vstack([ls, hs, r])
    return Ffis, Fnat


def arrays(tw, fe_h):
    D = np.column_stack([tw[f'd_{x}'].values for x in ELEMS]).astype(float)
    Sg = np.column_stack([tw[f'sig_{x}'].values for x in ELEMS]).astype(float)
    P = np.column_stack([tw[f'pred_{x}'].values for x in ELEMS]).astype(float)
    M = np.column_stack([tw[f'm_{x}'].values for x in ELEMS]).astype(bool) & np.isfinite(D) & np.isfinite(Sg)
    D[~M] = np.nan; Sg[~M] = np.nan
    B = np.asarray(fe_h, float)[:, None] + P
    return D, Sg, B, M


def score(D, Sg, B, M, Ffis, Fnat, Sstar, Lstar, chunk=20000, do_nat=True):
    """Returns DataFrame of S-score quantities and fission/natural fits (natural only where prefilter passes)."""
    Z = D / Sg
    S, n, n3, n3h = s_score(Z)
    N = len(S)
    chi0 = np.full(N, np.nan); chif = np.full(N, np.nan); bt = np.zeros(N, int); ba = np.full(N, np.nan)
    for i in range(0, N, chunk):
        sl = slice(i, i + chunk)
        c0, cf, t, a = fit_fission(D[sl], Sg[sl], np.where(M[sl], B[sl], 0.0), Ffis)
        chi0[sl], chif[sl], bt[sl], ba[sl] = c0, cf, t, a
    lan = M[:, [ELEMS.index(x) for x in LANTH]].sum(1)
    pre = (n >= 5) & (lan >= 2) & (chi0 - chif >= 25)
    chin = np.full(N, np.nan); an = np.full((N, 3), np.nan)
    if do_nat:
        for i in np.flatnonzero(pre):
            chin[i], an[i] = fit_natural(D[i], Sg[i], B[i], Fnat)
    Lam = chin - chif
    out = pd.DataFrame(dict(S=S, n=n, n3=n3, n3h=n3h, n_lanth=lan, chi0=chi0, chi_fis=chif, fis_t=bt, fis_loga=ba,
                            chi_nat=chin, a_ls=an[:, 0], a_hs=an[:, 1], a_r=an[:, 2], Lam=Lam, pre=pre))
    out['s_cand'] = s_rule(S, n, n3, n3h, Sstar)
    out['fis_cand'] = pre & (Lam >= Lstar)
    return out


def shuffle(D, Sg, B, M, strata, rng):
    """Permute each element column (d, sigma, baseline, measured) independently within strata."""
    D2, S2, B2, M2 = D.copy(), Sg.copy(), B.copy(), M.copy()
    for s in np.unique(strata):
        idx = np.flatnonzero(strata == s)
        if len(idx) < 2:
            continue
        for j in range(D.shape[1]):
            p = rng.permutation(idx)
            D2[idx, j] = D[p, j]; S2[idx, j] = Sg[p, j]; B2[idx, j] = B[p, j]; M2[idx, j] = M[p, j]
    return D2, S2, B2, M2


def strata_of(teff, feh, logg):
    tb = np.floor((teff - 4600) / 250).astype(int)
    fb = np.floor((feh + 2.0) / 0.25).astype(int)
    gb = np.digitize(logg, [4.2, 4.5])
    return tb * 10000 + fb * 10 + gb


def inject_delta(F, loga, B, M):
    """Delta_X for a pollutant with ratios F (nE,) at amplitude 10**loga, measured elements only."""
    dl = np.log10(1.0 + 10.0 ** loga * F[None, :] * 10.0 ** (-B))
    return np.where(M, dl, 0.0)
