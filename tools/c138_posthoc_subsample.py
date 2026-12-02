#!/usr/bin/env python3
"""C138 POST-HOC (written after the run, descriptive only; not part of the registered verdict).
Why: the registered paragraph-block bootstrap intervals for R_line did not cover their own point estimates (e.g. ZL3b
R_line 0.0065, interval [0.114, 0.288]). Resampling with replacement duplicates pairs; duplicated (last, first) pairs
inflate the plug-in MI of the small line class more than the within-class permutation baseline removes, so the interval
is biased UPWARD (toward M_line, i.e. against H1). Check: half-sample subsampling of paragraphs WITHOUT replacement
(no duplicates), 1000 draws, 50 permutations each; raw half-sample percentile interval (wider than a full-sample one,
so conservative), Currier B, collapsed glyphs, per file and hands 2/3. Seed 11946; next free 11947.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import json, numpy as np
from c138_osf_line_reset import FILES, meta, parse, pairs, Cls
from collections import defaultdict
rng = np.random.default_rng(11946); M, st = meta(); out = {}
def half(pr):
    syms = sorted({s for c in ('space', 'line') for a, b, _ in pr[c] for s in (a, b)}); enc = {s: i for i, s in enumerate(syms)}
    C = {c: Cls(pr[c], enc) for c in ('space', 'line')}; G = np.unique(np.concatenate([C[c].g for c in C]))
    byg = {c: defaultdict(list) for c in C}
    for c in C:
        for i, g in enumerate(C[c].g): byg[c][g].append(i)
    R = []
    for _ in range(1000):
        gs = rng.choice(G, len(G) // 2, replace=False)
        ix = {c: np.array([i for g in gs for i in byg[c].get(g, [])], int) for c in C}
        R.append(C['line'].excess(rng, 50, ix['line']) / C['space'].excess(rng, 50, ix['space']))
    return [float(np.percentile(R, 2.5)), float(np.median(R)), float(np.percentile(R, 97.5))]
for n in FILES:
    Bp = [p for p in parse(n, M, st) if p['lang'] == 'B']; out[n] = {'B': half(pairs(Bp)[0])}
    for h in ('2', '3'): out[n]['hand' + h] = half(pairs([p for p in Bp if p['hand'] == h])[0])
    print(n, {k: [round(x, 4) for x in v] for k, v in out[n].items()}, flush=True)
json.dump(out, open('analysis/C138_posthoc_subsample.json', 'w'), indent=1)
