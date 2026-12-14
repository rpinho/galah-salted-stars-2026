"""Build the phase-C sample table (Tier A + Tier B) with the frozen columns, then twin predictions per element.
Writes work/sample.parquet (params, flags, tier) and work/twins.parquet (d, sigma, z, pred, measured per element).
Run AFTER the freeze commit."""
import sys, numpy as np, pandas as pd
from astropy.io import fits
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from pcore import ELEMS, twin_predict

CAT = '../galah/data/cat/galah_dr4_allstar_240705.fits'
FATAL = 8 | 512 | 2048 | 8192 | 16384
VET = ['ruwe', 'parallax', 'parallax_error', 'phot_g_mean_mag', 'bp_rp', 'ebv', 'rv_comp_1', 'rv_comp_2',
       'rv_gaia_dr3', 'e_rv_gaia_dr3', 'sb2_rv_50', 'vsini', 'chi2_sp']
BASE = ['sobject_id', 'gaiadr3_source_id', 'ra', 'dec', 'teff', 'logg', 'fe_h', 'snr_px_ccd2', 'snr_px_ccd3', 'flag_sp']


def load():
    d = fits.open(CAT, memmap=True)[1].data
    t, g, fe = d['teff'], d['logg'], d['fe_h']
    base = (g >= 3.8) & (t >= 4600) & (t <= 6000) & (d['snr_px_ccd2'] >= 30) & (d['snr_px_ccd3'] >= 30) \
        & np.isfinite(fe) & (fe >= -2.0)
    fs = d['flag_sp']
    tierA = base & (fs == 0)
    tierB = base & (fs != 0) & ((fs & FATAL) == 0)
    idx = np.flatnonzero(tierA | tierB)
    cols = BASE + VET + sum([[f'{x}_fe', f'e_{x}_fe', f'flag_{x}_fe'] for x in ELEMS], [])
    df = pd.DataFrame({c: np.asarray(d[c][idx]).astype(np.asarray(d[c][idx]).dtype.newbyteorder('=')) for c in cols})
    df['tier'] = np.where(df.flag_sp == 0, 'A', 'B')
    df['gaiadr3_source_id'] = df['gaiadr3_source_id'].astype('Int64')
    # one row per Gaia source: highest snr_px_ccd2 (Tier A preferred on ties via sort)
    df = df.sort_values(['snr_px_ccd2'], ascending=False)
    has = df.gaiadr3_source_id.notna() & (df.gaiadr3_source_id > 0)
    df = pd.concat([df[has].drop_duplicates('gaiadr3_source_id'), df[~has]]).sort_values('sobject_id').reset_index(drop=True)
    return df


def twins(df, control_sids):
    out = {}
    isctl = df.sobject_id.isin(control_sids).values
    A = (df.tier == 'A').values
    for x in ELEMS:
        v = df[f'{x}_fe'].values.astype(float); e = df[f'e_{x}_fe'].values.astype(float)
        meas = (df[f'flag_{x}_fe'].values == 0) & np.isfinite(v) & np.isfinite(e) & (e > 0)
        pool = meas & A & ~isctl
        pred, spread, sig, z = twin_predict(df.teff.values.astype(float), df.logg.values.astype(float),
                                            df.fe_h.values.astype(float), np.where(meas, v, np.nan),
                                            np.where(meas, e, np.nan), meas, pool)
        out[f'm_{x}'] = meas; out[f'pred_{x}'] = pred; out[f'sig_{x}'] = sig
        out[f'd_{x}'] = np.where(meas, v - pred, np.nan); out[f'z_{x}'] = z
    return pd.DataFrame(out)


if __name__ == '__main__':
    df = load()
    ctl = pd.read_csv('controls/galah_matches.csv')
    df.to_parquet('work/sample.parquet')
    tw = twins(df, set(ctl.sobject_id))
    tw.insert(0, 'sobject_id', df.sobject_id.values)
    tw.to_parquet('work/twins.parquet')
    print(df.tier.value_counts().to_dict())
