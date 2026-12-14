"""Prefetch candidate + twin spectra into work/spec_cache with threads (network-bound, one process)."""
import sys, numpy as np, pandas as pd, concurrent.futures as cf
from scipy.spatial import cKDTree
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from p50_spec import get
ids = [int(x) for x in open(sys.argv[1]).read().split()]
df = pd.read_parquet('work/sample.parquet'); ctl = set(pd.read_csv('controls/galah_matches.csv').sobject_id)
A = df[(df.tier == 'A') & ~df.sobject_id.isin(ctl)].reset_index(drop=True)
sc = np.array([100., .1, .05, 2.0]); tree = cKDTree(A[['teff', 'logg', 'fe_h', 'vsini']].fillna(0).values / sc)
need = set(ids)
for sid in ids:
    r = df[df.sobject_id == sid].iloc[0]
    _, nn = tree.query(np.nan_to_num(r[['teff', 'logg', 'fe_h', 'vsini']].values.astype(float)) / sc, k=11)
    need |= set(A.sobject_id.values[nn])
need = sorted(need); print(len(need), flush=True)
with cf.ThreadPoolExecutor(12) as ex:
    for i, _ in enumerate(ex.map(get, need)):
        if i % 100 == 0: print(i, flush=True)
