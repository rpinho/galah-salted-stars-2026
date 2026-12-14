import sys, numpy as np
sys.path.insert(0, 'scripts')
from pcore import ELEMS, twin_predict, s_score, fit_fission, fit_natural
from pscore import shuffle, strata_of, inject_delta

rng = np.random.default_rng(0)

def test_twin_self_excluded():
    N = 2000
    t = rng.uniform(4600, 6000, N); g = rng.uniform(3.8, 4.6, N); f = rng.uniform(-1, .4, N)
    x = rng.normal(0, .1, N); x[5] = 2.0
    e = np.full(N, .05); m = np.ones(N, bool)
    pred, spr, sig, z = twin_predict(t, g, f, x, e, m, m.copy(), k=50)
    assert z[5] > 10                       # outlier not absorbed by its own twin set
    assert abs(np.median(z)) < .1 and 0.8 < 1.4826*np.median(np.abs(z)) < 1.25

def test_fission_beats_natural_on_fission_injection():
    nE = len(ELEMS)
    Ffis = np.array([np.r_[.1, .05, .3, 1., 4., 2.5, 1., 6., 4., 9., 5., .7]])
    s = np.r_[.7, .9, .7, .8, .5, .3, .85, .75, .8, .55, .3, .06]; r = 1 - s
    LS = np.r_[np.ones(6), np.zeros(6)]
    Fnat = np.vstack([s*LS, s*(1-LS), r])
    B = np.zeros((1, nE)); M = np.ones((1, nE), bool)
    d = inject_delta(Ffis[0], -0.3, B, M); sg = np.full((1, nE), .08)
    c0, cf, t, a = fit_fission(d, sg, B, Ffis)
    cn, an = fit_natural(d[0], sg[0], B[0], Fnat)
    assert c0[0] - cf[0] > 25 and cn - cf[0] > 16
    # s injection must not prefer fission
    d2 = inject_delta(s, 0.0, B, M)
    c0, cf, t, a = fit_fission(d2, sg, B, Ffis)
    cn, an = fit_natural(d2[0], sg[0], B[0], Fnat)
    assert cn < cf[0]

def test_shuffle_preserves_columns():
    N = 500; D = rng.normal(size=(N, 3)); S = np.ones((N, 3)); B = np.zeros((N, 3)); M = rng.random((N, 3)) > .3
    st = np.zeros(N, int)
    D2, S2, B2, M2 = shuffle(D, S, B, M, st, np.random.default_rng(1))
    for j in range(3):
        assert np.allclose(np.sort(D[:, j]), np.sort(D2[:, j])) and M[:, j].sum() == M2[:, j].sum()

def test_s_score_rule():
    Z = np.full((2, 12), np.nan); Z[0, :4] = [3, 3, 0, 0]; Z[0, 6:9] = [4, 4, 4]
    S, n, n3, n3h = s_score(Z)
    assert n[0] == 7 and n3[0] == 5 and n3h[0] == 3 and n[1] == 0
