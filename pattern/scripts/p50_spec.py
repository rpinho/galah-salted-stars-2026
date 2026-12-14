"""V2 spectrum check (FREEZE_PATTERN.md): for each candidate, compare its GALAH allstar spectrum with the median of
its 10 nearest Tier A spectral twins (teff/100, logg/0.1, fe_h/0.05; controls excluded) and with the GALAH model,
line by line. usage: p50_spec.py IDFILE OUTDIR"""
import sys, io, os, json, time, numpy as np, pandas as pd, requests
from astropy.io import fits
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

BASE = "https://cloud.datacentral.org.au/teamdata/GALAH/public/GALAH_DR4/analysis_products_allstar"
LINES = {'Y': [4854.86, 4883.68, 5728.89], 'Zr': [4739.48, 4772.31, 4805.87, 4828.05], 'Mo': [5858.27, 6619.13],
         'Ba': [5853.67, 6141.71, 6496.90], 'La': [4748.73, 4804.04, 5805.77, 6390.48], 'Ce': [4773.94],
         'Nd': [4811.34, 5811.57], 'Sm': [4719.84, 4848.32, 4854.37], 'Eu': [6645.06], 'Sr': [6550.24],
         'Rb': [7800.26]}
CACHE = 'work/spec_cache'


def get(sid):
    os.makedirs(CACHE, exist_ok=True)
    f = f'{CACHE}/{sid}.npz'
    if os.path.exists(f):
        z = np.load(f); return z['w'], z['s'], z['u'], z['m']
    s = str(int(sid)); url = f"{BASE}/{s[:6]}/{s}/{s}_allstar_fit_spectrum.fits"
    for a in range(5):
        try:
            r = requests.get(url, timeout=120)
            if r.status_code == 404:
                return None
            r.raise_for_status(); break
        except Exception:
            time.sleep(3 * (a + 1))
    else:
        return None
    with fits.open(io.BytesIO(r.content)) as h:
        d = h[1].data
        w, sp, u, m = (np.asarray(d[c], float) for c in ['wave', 'sob', 'uob', 'smod'])
    np.savez(f, w=w, s=sp, u=u, m=m)
    return w, sp, u, m


def main():
    ids = [int(x) for x in open(sys.argv[1]).read().split()]
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    df = pd.read_parquet('work/sample.parquet')
    ctl = set(pd.read_csv('controls/galah_matches.csv').sobject_id)
    A = df[(df.tier == 'A') & ~df.sobject_id.isin(ctl)].reset_index(drop=True)
    sc = np.array([100., .1, .05, 2.0])  # A11: vsini (km/s) added to the twin metric
    tree = cKDTree(A[['teff', 'logg', 'fe_h', 'vsini']].fillna(0).values / sc)
    res = []
    for sid in ids:
        row = df[df.sobject_id == sid].iloc[0]
        _, nn = tree.query(np.nan_to_num(row[['teff', 'logg', 'fe_h', 'vsini']].values.astype(float)) / sc, k=11)
        tw = [t for t in A.sobject_id.values[nn] if t != sid][:10]
        st = get(sid)
        if st is None:
            res.append(dict(sobject_id=sid, error='no spectrum')); continue
        w, s, u, m = st
        T = [get(t) for t in tw]; T = [t for t in T if t is not None]
        F = np.array([np.interp(w, t[0], t[1], left=np.nan, right=np.nan) for t in T]); med = np.nanmedian(F, 0); mad = 1.4826 * np.nanmedian(np.abs(F - med), 0)
        rec = dict(sobject_id=sid, n_twins=len(T))
        fig, axs = plt.subplots(4, 6, figsize=(22, 12)); axs = axs.ravel(); k = 0
        for el, ls in LINES.items():
            zs = []
            for l0 in ls:
                c = np.abs(w - l0) < 0.15
                if c.sum() < 2 or not np.isfinite(s[c]).any():
                    continue
                ex = np.nanmean(med[c] - s[c]); exm = np.nanmean(m[c] - s[c])
                err = np.sqrt(np.nanmean(u[c] ** 2) / c.sum() + np.nanmean(mad[c] ** 2) / c.sum())
                zs.append(ex / err)
                rec[f'{el}{l0:.0f}_depth_excess'] = round(float(ex), 4); rec[f'{el}{l0:.0f}_z'] = round(float(ex / err), 2)
                rec[f'{el}{l0:.0f}_vs_model'] = round(float(exm), 4)
                if k < len(axs):
                    win = np.abs(w - l0) < 1.5; ax = axs[k]; k += 1
                    ax.plot(w[win], s[win], 'k', lw=1, label='star'); ax.plot(w[win], med[win], 'b', lw=1, label='twins')
                    ax.plot(w[win], m[win], 'r--', lw=.8, label='GALAH model'); ax.axvline(l0, color='g', lw=.5)
                    ax.set_title(f'{el} {l0:.2f}  z={ex / err:.1f}', fontsize=9)
            rec[f'{el}_zmed'] = float(np.median(zs)) if zs else np.nan
        axs[0].legend(fontsize=7); fig.suptitle(f'{sid}  Teff {row.teff:.0f} logg {row.logg:.2f} [Fe/H] {row.fe_h:.2f}')
        fig.tight_layout(); fig.savefig(f'{out}/{sid}.png', dpi=70); plt.close(fig)
        res.append(rec); print(rec.get('sobject_id'), {k: v for k, v in rec.items() if k.endswith('_zmed')}, flush=True)
    pd.DataFrame(res).to_csv(f'{out}/spec_check.csv', index=False)


if __name__ == '__main__':
    main()
