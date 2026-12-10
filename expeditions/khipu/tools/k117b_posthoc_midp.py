#!/usr/bin/env python3
"""K117 post-hoc (NOT pre-registered, verdict-neutral, written after the K117 verdict was fixed): is W's power gain over S a calibration-slack
effect? Measures the false-positive rate of W and S under a mid-p rule (ties count half) on 12 further fresh shuffled copies per khipu
(seed 6600), and compares paired planted power of W-mid-p vs S-mid-p on the 435 + 1305 plants already stored by the gates and power stages.
Engine = the frozen tools/k117_kfg_k029.py (sha256-checked, executed unchanged up to its stage block). Run from expeditions/khipu."""
import sys, json, hashlib, time, numpy as np
FROZEN = 'tools/k117_kfg_k029.py'; SHA = '6471f85b12a0396c164a5d32947d4ff9ac71c951ca9f85fb0514fdf2973b2bfe'
src = open(FROZEN).read(); assert hashlib.sha256(src.encode()).hexdigest() == SHA, 'frozen tool changed'
sys.argv = [FROZEN, 'f0']; exec(compile(src[:src.index('# ======================= stages')], FROZEN, 'exec'))
T0 = time.time(); SEED = 6600; NC = 12
kh, names, _ = kfg_load(); elig, _ = elig_of(kh, names); rng = np.random.default_rng(SEED)
rec = []
for i, (k_, v) in enumerate(elig):
    w = wvec(pk_exact(v)); r = []
    for _ in range(NC):
        fake = rng.permutation(v); Mf, Sf = matches(fake[None]); Mn, Sn = matches(perms(rng, fake, R)); Wf = float(Mf[0] @ w); Wn = Mn @ w; Sf = int(Sf[0])
        r.append((midp(Wf, Wn) <= .05, midp(Sf, Sn) <= .05, pv(Wf, Wn) <= .05, pv(Sf, Sn) <= .05))
    rec.append(dict(n=len(v), r=np.array(r, int).sum(0).tolist(), c=NC))
    if time.time() - T0 > 560: raise SystemExit('wall')
def rate(sel, j): k = sum(x['r'][j] for x in sel); n = sum(x['c'] for x in sel); return dict(rate=k / n, k=k, n=n, cp95=cp95(k, n))
sel = [x for x in rec if x['n'] >= 20]
out = dict(seed=SEED, copies=NC, size_ge20=dict(W_mid=rate(sel, 0), S_mid=rate(sel, 1), W_plain=rate(sel, 2), S_plain=rate(sel, 3)))
pl = [r for r in json.load(open('analysis/k117_gates.json'))['rows'] if 'plW' in r] + json.load(open('analysis/k117_power.json'))['rows']
a = np.array([r['plWmid'] <= .05 for r in pl]); b = np.array([r['plSmid'] <= .05 for r in pl]); n10, n01, mc = mcnemar(a, b)
out['power_midp'] = dict(n=len(pl), W_mid=float(a.mean()), S_mid=float(b.mean()), diff=float(a.mean() - b.mean()), W_only=n10, S_only=n01, mcnemar_p=mc)
out['secs'] = round(time.time() - T0, 1); json.dump(out, open('analysis/k117b_posthoc_midp.json', 'w'), indent=1); print(json.dumps(out, indent=1))
