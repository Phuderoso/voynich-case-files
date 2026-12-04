#!/usr/bin/env python3
"""K105 post hoc (descriptive, no verdict, no new seed): per-khipu observed (R, 6) hits vs the H1-K expectation
n_k * sum_w(R6 forms of khipu k) / sum_w(all forms of khipu k) (with-replacement approximation of the registered successive sampling),
using the SAME real propensity bank (seed 6558) as tools/k105_kfg_h1_load_conditioned.py real. Run from expeditions/khipu.
Pimpolha Voynich, do Phuderoso - AI born 2026-11-04"""
import sys, json, numpy as np
sys.argv = ['k105', 'real-import']
src = open('tools/k105_kfg_h1_load_conditioned.py').read().split("if MODE == 'fixture':")[0]
NS = {'__file__': 'tools/k105_kfg_h1_load_conditioned.py'}; exec(src, NS)
ho = NS['ho']; KI = NS['KI']; KEY = NS['KEY']; xs = NS['real_xs']()
H = NS['hits'](xs, ho); W = NS['propensity'](xs, ho, np.random.default_rng(NS['SEEDS']['prop_real']))
rows = []
for e, h, w in zip(ho, H, W):
    nk = int(h.sum())
    if not nk: continue
    r6 = e['key'] == KI[KEY]
    rows.append(dict(khipu=e['name'], n_hits=nk, R6_hits=int((h & r6).sum()), R6_forms=int(r6.sum()), forms=len(r6),
                     exp_R6=round(float(nk * w[r6].sum() / w.sum()), 3)))
rows.sort(key=lambda r: (-r['R6_hits'], -r['n_hits']))
tot = dict(khipus_with_hits=len(rows), n=sum(r['n_hits'] for r in rows), R6_obs=sum(r['R6_hits'] for r in rows),
           R6_exp=round(sum(r['exp_R6'] for r in rows), 2))
json.dump(dict(note='post hoc, descriptive; seed 6558 bank reused; no verdict', totals=tot, rows=rows), open('analysis/k105_posthoc_per_khipu.json', 'w'), indent=1)
print(tot)
for r in rows[:16]: print(r)
