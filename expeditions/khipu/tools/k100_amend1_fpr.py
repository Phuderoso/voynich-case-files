#!/usr/bin/env python3
"""K100 amendment 1 (committed BEFORE this script was run): the frozen K057 T1 primary G1 FPR gate failed at 11/200 = 0.055 > 0.05.
The frozen label (NOT TESTABLE) stands. A1 asks whether the failure is a 200-draw Monte-Carlo excursion or a real miscalibration:
 - rebuild the same masked primary null exactly (K100 tool state, seed 6521, R 20 000; must reproduce T2 211, null mean 97.29075);
 - A1-G1': 2 000 fresh structure-preserving redraws (seed 6535, K057 calibration loop verbatim), scored at alpha 0.025; bar <= 0.05;
 - exact size of the rule on the stored null (each null draw scored against the full stored null, as the real statistic is);
 - Clopper-Pearson 95% intervals for 11/200 and for the A1 count.
Descriptive context, no decision weight: 2 000-draw FPR for K057 T2 secondary (seed 6536) and K058 (seed 6537). Next free 6538.
Usage (from expeditions/khipu): python3 tools/k100_amend1_fpr.py"""
import sys, json, time, hashlib
import numpy as np
from scipy.stats import beta
T0 = time.time(); TOOL = 'tools/k100_kfg_k057_k058_mask.py'
src = open(TOOL).read(); cut = src.index('# ---------------- fixture')
sys.argv = [TOOL, 'amend1']; g = {'__name__': 'k100_amend1'}; exec(compile(src[:cut], TOOL, 'exec'), g)
ns57, ns58, np_ = g['ns57'], g['ns58'], np
N = 2000; OUT = 'analysis/k100_amend1.json'
def cp(k, n):
    lo = beta.ppf(0.025, k, n - k + 1) if k > 0 else 0.0; hi = beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return [float(lo), float(hi)]
def calib57(us, N2, seed, n):
    rng = np.random.default_rng(seed); hits = 0
    for _ in range(n):
        mk = []
        for u in us:
            if u['ne'] == 0 or u['m'] == 0: mk.append(np.zeros(u['ne'], dtype=bool))
            else: mk.append(np.isin(np.arange(u['ne']), rng.choice(u['ne'], u['m'], replace=False)))
        _a, b = ns57['stats'](us, mk); hits += ns57['pv'](b, N2) <= 0.025
    return int(hits)
def size_on_null(N2, a):
    s = np.sort(N2); ge = len(s) - np.searchsorted(s, N2, side='left')   # #null >= t for each null draw t (includes itself)
    p = (1 + ge) / (1 + len(N2)); return float(np.mean(p <= a))
res = dict(cycle='K100', amendment=1, tool_sha256=hashlib.sha256(open(__file__, 'rb').read()).hexdigest(),
           k100_tool_sha256=hashlib.sha256(src.encode()).hexdigest(), seeds=dict(a1_primary=6535, ctx_secondary=6536, ctx_k058=6537), next_free_seed=6538)
mu, _ = ns57['build_units'](True, keep_primary_even_if_empty=True)
prim = [u for u in mu if u['prim']]; sec = [u for u in mu if u['m'] > 0]
o1, o2 = ns57['stats'](prim, [u['obs'] for u in prim]); N1, N2 = ns57['null'](prim, 20000, 6521)
rep = dict(T2=o2, null_mean=float(N2.mean()), reproduces=bool(o2 == 211 and abs(N2.mean() - 97.29075) < 1e-9))
res['rebuild_primary'] = rep; print('rebuild', rep, flush=True)
if not rep['reproduces']: res['stopped'] = 'rebuild mismatch'; json.dump(res, open(OUT, 'w'), indent=1); sys.exit(1)
h = calib57(prim, N2, 6535, N)
res['A1_G1prime'] = dict(n=N, hits=h, fpr=h / N, cp95=cp(h, N), bar=0.05, pass_=bool(h / N <= 0.05))
res['frozen_G1'] = dict(n=200, hits=11, fpr=0.055, cp95=cp(11, 200))
res['size_on_stored_null_primary'] = size_on_null(N2, 0.025)
print('A1', res['A1_G1prime'], 'size', res['size_on_stored_null_primary'], flush=True)
# context: secondary
_, S2 = ns57['null'](sec, 20000, 6524); hs = calib57(sec, S2, 6536, N)
res['ctx_secondary'] = dict(n=N, hits=hs, fpr=hs / N, cp95=cp(hs, N), size_on_stored_null=size_on_null(S2, 0.025))
# context: K058 (same stored null as the frozen run: seed 6527)
m = ns58['build'](True); rng0 = np.random.default_rng(6527); A = sum(i['obs'] for i in m); NN = ns58['null_draw'](m, rng0, 20000)
rf = np.random.default_rng(6537); hk = 0
for _ in range(N):
    pick = [it['pool'][rf.integers(len(it['pool']))] for it in m]; hk += ns58['p_lo'](sum(p[2] for p in pick), NN) <= 0.05
sl = np.sort(NN); le = np.searchsorted(sl, NN + 1e-12, side='right'); pk = (1 + le) / (1 + len(NN))
res['ctx_k058'] = dict(n=N, hits=int(hk), fpr=hk / N, cp95=cp(hk, N), size_on_stored_null=float(np.mean(pk <= 0.05)), A=A)
P = res['A1_G1prime']
res['amended_label_K057_T1'] = ('REPLICATED (amendment 1; frozen label NOT TESTABLE stands beside it)' if P['pass_']
                                else 'NOT TESTABLE (A1 confirms the calibration failure)')
res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ('tool_sha256',)}), flush=True)
