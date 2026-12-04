#!/usr/bin/env python3
"""K104 POST HOC (descriptive, after the registered run): shape of the null maximum behind the stage-1 bar.
Regenerates the two registered 1 000-corpus reference blocks exactly (seed 6554: first 1 000 draws of the KFG stream,
which come first in the registered order; seed 6557: the replicate block) and prints quantiles of the per-corpus
maximum W, the mass at the floor pair and the share above the named control's W. No new seed; no verdict.
Usage: OPENBLAS_NUM_THREADS=1 timeout 600 python3 tools/k104_posthoc_nullmax.py data/khipu.db"""
import sys, json, runpy, numpy as np
sys.argv = [sys.argv[0].replace('posthoc_nullmax', 'kfg_k020_family_1000'), sys.argv[1] if len(sys.argv) > 1 else 'data/khipu.db', '--a0-only']
# load the registered tool's functions and corpus without running any stage: execute up to the KFG parse
src = open('tools/k104_kfg_k020_family_1000.py').read()
cut = src.index("# ---------------- step-down max-T (K086) ----------------")
src = src[:cut].replace("if '--a0-only' in sys.argv: print('A0 only, no KFG statistic'); sys.exit(0)", "")
src = src.replace("OUT = 'analysis/k104_a0.json'", "OUT = '/tmp/k104_posthoc_scratch.json'")
g = {'__file__': 'tools/k104_kfg_k020_family_1000.py', '__name__': 'k104ph'}; exec(compile(src, 'k104', 'exec'), g)
P = g['Pipe'](g['kkh'], g['kgr']); out = {}
for lab, seed in (('block_6554', 6554), ('block_6557', 6557)):
    r = np.random.default_rng(seed); m = np.array([P.allW(P.nullc(r)).max() for _ in range(1000)], np.float64)
    floor = float(m.min())
    out[lab] = dict(q=dict((f'q{int(q*100)}', float(np.percentile(m, q * 100))) for q in (0.5, 0.9, 0.93, 0.94, 0.95, 0.96, 0.97, 0.99)),
                    floor=floor, share_at_floor=float(np.mean(np.isclose(m, floor))), share_above_81_222=float(np.mean(m > 81.2222)),
                    share_above_78=float(np.mean(m > 78.0)), n_distinct_above_floor=int(len(np.unique(np.round(m[m > floor + 1e-6], 3)))))
    print(lab, json.dumps(out[lab]), flush=True)
json.dump(dict(note='POST HOC descriptive; regenerates the registered reference blocks (seeds 6554, 6557); no verdict', **out), open('analysis/k104_posthoc_nullmax.json', 'w'), indent=1)
