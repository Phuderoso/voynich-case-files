# C152 POST HOC descriptive (not registered): Kryptos rule-7 bootstrap guard -- half-sample interval without replacement.
# Each replicate keeps a random half of the pages of each half (no replacement); Delta_half quantiles approximate the full-sample
# sampling spread (var of an n/2-without-replacement mean ~ sigma^2/n). Seed 12042. -- Pimpolha Voynich
import sys, os, json, numpy as np
sys.path.insert(0, 'tools'); import c152_halves_diff_bootstrap as c
from multiprocessing import Pool
def sub_exc(x, rng):
    pick = rng.permutation(x.npg)[: x.npg // 2]
    ti = np.concatenate([x.bytok[p] for p in pick]); ki = np.concatenate([x.byke[p] for p in pick]); ei = np.concatenate([x.byte[p] for p in pick])
    return c.excess([x.ctx[i] for i in ti], [x.strata[i] for i in ti], x.isP[ti], [x.ke[i] for i in ki], [x.te[i] for i in ei], 200, rng)[0]
def job(a):
    n, i = a; rng = np.random.default_rng([12042, c.NAMES.index(n), i]); H = c.G[n]
    return sub_exc(H['E'], rng) - sub_exc(H['O'], rng)
if __name__ == '__main__':
    c._init(); out = {}
    with Pool(7, initializer=c._init) as p:
        for n in c.NAMES:
            v = np.array(p.map(job, [(n, i) for i in range(1000)], chunksize=20))
            out[n] = dict(n=1000, mean=float(v.mean()), sd=float(v.std(ddof=1)), q025=float(np.quantile(v, .025)), q975=float(np.quantile(v, .975)), share_le0=float((v <= 0).mean()))
            print(n, out[n], flush=True)
    json.dump(out, open('analysis/C152_halfsample_posthoc.json', 'w'), indent=1)
