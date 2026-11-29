#!/usr/bin/env python3
"""C134 POST-HOC descriptive (labelled, not registered): shape of the out-of-fold propensity at comma sites.
Re-uses the frozen tools/c134_space_propensity.py functions unchanged (same folds, seed 11920); no new randomness.
Bins scores in 10 equal-width bins on [0,1] for N, S, C per stratum; reports the share of commas with score < 0.2
and > 0.8 next to what a two-point mixture with the estimated pi_hat would give (pi*S_share + (1-pi)*N_share).
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import c134_space_propensity as T
st, J, lines = T.struct_counts(); Ls = np.array([lines[i][1] for i in J['line']], dtype=object); out = {}
for ti, L in enumerate(('A', 'B')):
    idx = np.flatnonzero(Ls == L); Jl = {k: (v[idx] if isinstance(v, np.ndarray) else v) for k, v in J.items()}
    sc = T.crossfit(Jl, Jl['lab'], T.folds_of(Jl['fol'], T.SEED_FOLD, ti)); ok = ~np.isnan(sc)
    g = {nm: sc[ok & (Jl['lab'] == v)] for nm, v in (('N', T.N), ('S', T.S), ('C', T.C))}
    m = T.means(sc, Jl['lab'], ok); pi = m['pi_hat']
    h = {nm: (np.histogram(x, bins=10, range=(0, 1))[0] / len(x)).round(4).tolist() for nm, x in g.items()}
    lo = {nm: float((x < 0.2).mean()) for nm, x in g.items()}; hi = {nm: float((x > 0.8).mean()) for nm, x in g.items()}
    mid = {nm: float(((x >= 0.2) & (x <= 0.8)).mean()) for nm, x in g.items()}
    mix = lambda d: pi * d['S'] + (1 - pi) * d['N']
    out[L] = dict(pi_hat=pi, hist10=h, share_lt_0_2=lo, share_gt_0_8=hi, share_mid=mid,
                  two_point_mixture_prediction=dict(lt_0_2=mix(lo), gt_0_8=mix(hi), mid=mix(mid)),
                  comma_quartiles=np.percentile(g['C'], [25, 50, 75]).round(4).tolist())
print(json.dumps(out, indent=1)); json.dump(out, open(sys.argv[1], 'w'), indent=1)
