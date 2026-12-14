"""Core of phase C (heavy-element pattern search in GALAH DR4). See FREEZE_PATTERN.md.

Everything that touches abundances lives here so the survey, the shuffled null and the injections run
identical code.
"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import minimize

ELEMS = ["rb", "sr", "y", "zr", "mo", "ru", "ba", "la", "ce", "nd", "sm", "eu"]
LS = ["rb", "sr", "y", "zr", "mo", "ru"]            # first peak (and Rb)
HS = ["ba", "la", "ce", "nd", "sm", "eu"]            # Z >= 56
LANTH = ["la", "ce", "nd", "sm"]
K_TWIN = 100
ZCLIP = 5.0
CHI_CAP = 25.0
SCALE = np.array([100.0, 0.1, 0.05])                 # teff, logg, fe_h twin metric


def twin_predict(teff, logg, feh, x, e, measured, pool, k=K_TWIN):
    """Per element. For every star return (pred, spread, sigma, z) from its k nearest pool twins that
    have the element measured, excluding the star itself.
    pool: boolean mask of stars allowed as twins (measured and not a control)."""
    P = np.c_[teff, logg, feh] / SCALE
    idx_pool = np.flatnonzero(pool)
    tree = cKDTree(P[idx_pool])
    _, nn = tree.query(P, k=k + 1, workers=1)
    nn = idx_pool[nn]                                   # global indices, shape (N, k+1)
    self_hit = nn == np.arange(len(teff))[:, None]
    # drop self where present, else drop the farthest
    keep = np.ones_like(nn, dtype=bool)
    has_self = self_hit.any(1)
    keep[has_self] = ~self_hit[has_self]
    keep[~has_self, -1] = False
    nn = nn[keep].reshape(len(teff), k)
    xv = x[nn]
    pred = np.median(xv, axis=1)
    spread = 1.4826 * np.median(np.abs(xv - pred[:, None]), axis=1)
    e2nb = np.median(e[nn] ** 2, axis=1)
    extra = np.clip(e ** 2 - e2nb, 0, None)
    sigma = np.sqrt(spread ** 2 + extra)
    sigma = np.where(sigma > 0, sigma, np.nan)
    d = x - pred
    z = np.where(measured, d / sigma, np.nan)
    return pred, spread, sigma, z


def s_score(Z):
    """Z: (N, nE) element z (nan = not measured). Returns S, n_meas, n3, n3_heavy."""
    m = np.isfinite(Z)
    n = m.sum(1)
    zc = np.clip(np.where(m, Z, 0.0), -ZCLIP, ZCLIP)
    S = np.where(n > 0, zc.sum(1) / np.sqrt(np.maximum(n, 1)), np.nan)
    n3 = (np.where(m, Z, -np.inf) >= 3).sum(1)
    hs_idx = [ELEMS.index(h) for h in HS]
    n3h = (np.where(m[:, hs_idx], Z[:, hs_idx], -np.inf) >= 3).sum(1)
    return S, n, n3, n3h


def s_rule(S, n, n3, n3h, Sstar):
    return (n >= 3) & (S >= Sstar) & (n3 >= 3) & (n3h >= 2)


# ---------------- pattern fits ----------------

def model_delta(amps, F, b):
    """amps: (..., C) amplitudes >= 0; F: (C, nE) pollutant-to-solar ratios; b: (nE,) baseline [X/H].
    Delta_X = log10(1 + sum_c a_c F_cX 10^-b_X)."""
    add = np.tensordot(amps, F, axes=([-1], [0])) * 10.0 ** (-b)
    return np.log10(1.0 + add)


def chi2(delta, d, s):
    r = ((d - delta) / s) ** 2
    return np.nansum(np.minimum(r, CHI_CAP), axis=-1)


LOGA_FIS = np.arange(-4.0, 3.0001, 0.05)


def fit_fission(d, s, b, Ftemps):
    """Best single-template fission fit over templates (rows of Ftemps) and a grid of log a.
    d, s, b: (N, nE) with nan where not measured. Returns chi2_0, chi2_fis, best template index, best log a."""
    N = d.shape[0]
    chi0 = np.nansum(np.minimum((d / s) ** 2, CHI_CAP), axis=1)
    best = np.full(N, np.inf); bt = np.zeros(N, int); ba = np.zeros(N)
    A = 10.0 ** LOGA_FIS
    for ti, F in enumerate(Ftemps):
        # (N, nA, nE)
        add = A[None, :, None] * F[None, None, :] * 10.0 ** (-b[:, None, :])
        delta = np.log10(1.0 + add)
        r = np.minimum(((d[:, None, :] - delta) / s[:, None, :]) ** 2, CHI_CAP)
        c = np.nansum(r, axis=2)
        j = np.argmin(c, axis=1)
        cj = c[np.arange(N), j]
        upd = cj < best
        best[upd] = cj[upd]; bt[upd] = ti; ba[upd] = LOGA_FIS[j[upd]]
    best = np.minimum(best, chi0)       # a -> 0 is always allowed
    return chi0, best, bt, ba


LOGA_NAT = np.r_[-np.inf, np.arange(-4.0, 3.0001, 0.25)]


def fit_natural(d1, s1, b1, Fnat):
    """One star. Natural mixture: nonnegative amplitudes on the components of Fnat (C, nE).
    3-D grid then L-BFGS-B refine in log a. Returns chi2_nat, amplitudes."""
    m = np.isfinite(d1) & np.isfinite(s1)
    d, s, b, F = d1[m], s1[m], b1[m], Fnat[:, m]
    A = 10.0 ** LOGA_NAT
    C = F.shape[0]
    grids = np.meshgrid(*([A] * C), indexing="ij")
    amps = np.stack([g.ravel() for g in grids], 1)
    delta = model_delta(amps, F, b)
    c = np.sum(np.minimum(((d - delta) / s) ** 2, CHI_CAP), axis=1)
    i = int(np.argmin(c))
    best_c, best_a = float(c[i]), amps[i].copy()

    def f(la):
        a = 10.0 ** la
        dl = model_delta(a, F, b)
        return float(np.sum(np.minimum(((d - dl) / s) ** 2, CHI_CAP)))
    start = np.log10(np.where(best_a > 0, best_a, 1e-4))
    r = minimize(f, start, method="L-BFGS-B", bounds=[(-6, 4)] * C)
    if r.fun < best_c:
        best_c, best_a = float(r.fun), 10.0 ** r.x
    return best_c, best_a
