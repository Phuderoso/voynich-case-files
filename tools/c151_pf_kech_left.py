#!/usr/bin/env python3
"""C151 (F-SUBST step 5): Pelling's ech-avoidance reading, planted kech->pch test on the LEFT side of the bench subset.
Pre-registered in case-file/C151-kech-pch-bench-left.md. Reading (Pelling, Cipher Mysteries 2026-12-02): p is written
instead of 'ke' where 'ke' would precede a bench (ch/sh), to avoid EVA 'ech' (kech -> pch; by the same logic tech -> fch).
If so, a p that is followed by ch/sh stands where a k-of-'ke' stood, and its LEFT neighbour should look like the left
neighbour of the k of 'ke' (and an f before ch/sh like the t of 'te'). C145-C147 found the opposite pairing on the left
for ALL p/f (p~t, f~k); this cycle asks the bench subset only, where the reading says the substitution happens.
C_L^B = [JSD(P_B,te) - JSD(P_B,ke)] + [JSD(F_B,ke) - JSD(F_B,te)] over LEFT contexts of p/f tokens whose next unit is
ch or sh; references = left neighbour of the k / t of ke / te (C145 records, unchanged). H1: C_L^B > 0.
Null PAGE-BLOCK (C146/C147): p/f labels permuted inside page x top-line blocks of the bench subset. Holm over 2.
Plant 'kech->pch' (on a null draw): a fraction phi of P_B left contexts replaced by left contexts of real k-of-ke tokens
(what a rewritten kech would carry), F_B by those of t-of-te. Size capped: DELTA = min(0.0356, 0.8 x gain(phi = 1)).
Stages: prep (sizes + ceiling on scrambled labels) | gates | real   (timeout 600, OPENBLAS_NUM_THREADS=1).
C151_DEBUG=1 scrambles labels, shrinks R, writes to /tmp.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, json, time
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c145_pf_substitution as c5

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = c5.ROOT
DEBUG = os.environ.get('C151_DEBUG') == '1'
OUT = '/tmp/c151_debug' if DEBUG else os.path.join(ROOT, 'analysis')
os.makedirs(OUT, exist_ok=True)
NAMES = ['ZL3b', 'IT2a']
S_CEIL, S_FPR, S_CAL, S_POW, S_REAL, S_DESC = 12030, 12031, 12032, 12033, 12034, 12035   # next free 12036
R_REAL, R_GATE, R_DESC, N_FPR, N_POW, N_CAL = (200, 99, 99, 20, 10, 6) if DEBUG else (10000, 399, 2000, 1000, 200, 40)
KAPPA = 2.0; ALPHA = 0.05; HOLM1 = 0.025
DELTA_REF = 0.0356          # C145 whole-manuscript LEFT effect |C - null mean|
CAP = 0.8                   # C150 lesson: plant size <= 0.8 x gain(phi = 1)
REACH_TOL = 0.95
BENCH = ('ch', 'sh')
BAR = dict(FPR=75, POW=160, DIR=20)
DELTA = json.load(open(os.path.join(OUT, 'C151_prep.json')))['delta'] if os.path.exists(os.path.join(OUT, 'C151_prep.json')) else None

def cp95(k, n):
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1)); hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return [round(lo, 4), round(hi, 4)]

class Cell: pass
def make(n, subset='bench', lang=None, refs='all'):
    """subset: 'bench' (next unit ch/sh) | 'other' (any other next unit, incl. word end)"""
    R, info = c5.records(n)
    ok = lambda d: lang is None or d['lang'] == lang
    keep = (lambda d: d['R'] in BENCH) if subset == 'bench' else (lambda d: d['R'] not in BENCH)
    c = Cell(); c.name = n; c.info = info
    c.pf = [d for d in R['pf'] if ok(d) and keep(d)]
    rk = R['ke'] if refs == 'all' else [d for d in R['ke'] if d['R'] in BENCH]
    rt = R['te'] if refs == 'all' else [d for d in R['te'] if d['R'] in BENCH]
    c.ke = [d['L'] for d in rk if ok(d)]; c.te = [d['L'] for d in rt if ok(d)]
    c.ctx = [d['L'] for d in c.pf]
    c.strata = [f"{d['page']}|{d['s'].split('|')[2]}" for d in c.pf]
    c.pages = sorted({d['page'] for d in c.pf})
    c.isP = np.array([d['g'] == 'p' for d in c.pf], dtype=bool)
    if DEBUG: c.isP = np.random.default_rng(424242).permutation(c.isP)
    c.T = c5.Test(c.ctx, c.strata, c.ke, c.te)
    return c

def informative(c):
    blk = {}
    for s_, p in zip(c.strata, c.isP): blk.setdefault(s_, [0, 0])[0 if p else 1] += 1
    mixed = [k for k, (a, b) in blk.items() if a and b]; ntok = sum(sum(blk[k]) for k in mixed)
    return dict(blocks=len(blk), mixed_blocks=len(mixed), tokens_in_mixed=ntok, informative_frac=round(ntok / max(1, len(c.pf)), 4))

def counts(c): return dict(n_P=int(c.isP.sum()), n_F=int((~c.isP).sum()), n_ke=len(c.ke), n_te=len(c.te), pages=len(c.pages),
                           K=c.T.K, **informative(c))

def block_scramble(c, rng):
    lab = c.isP.copy(); idx = {}
    for i, s_ in enumerate(c.strata): idx.setdefault(s_, []).append(i)
    for s_, ii in idx.items(): lab[ii] = lab[rng.permutation(ii)]
    return lab

CD = {}
def plant(n, phi, sign, rng):
    """kech->pch plant on a null draw: labels block-scrambled; a fraction phi of LEFT contexts replaced by donors drawn
    with replacement from the left contexts of real k-of-ke (P, sign +1) / t-of-te (F); sign -1 = reversed (P <- te)."""
    c = CD[n]; isP = block_scramble(c, rng)
    m = len(c.ctx); u = rng.random(m); pick = rng.random(m); ctx = list(c.ctx)
    for i in range(m):
        if u[i] < phi:
            src = c.ke if bool(isP[i]) == (sign > 0) else c.te
            ctx[i] = src[int(pick[i] * len(src))]
    return c5.Test(ctx, c.strata, c.ke, c.te), isP

def gain(n, phi, seed):
    g = []
    for i in range(N_CAL):
        T1, l1 = plant(n, phi, +1, np.random.default_rng([seed, NAMES.index(n), i]))
        T0_, l0 = plant(n, 0.0, +1, np.random.default_rng([seed, NAMES.index(n), i]))
        g.append(T1.C(l1) - T0_.C(l0))
    return float(np.mean(g))

def calibrate(n, delta):
    g1 = gain(n, 1.0, S_CAL)
    if g1 < delta: return 1.0, g1, bool(g1 >= REACH_TOL * delta), g1
    lo, hi = 0.0, 1.0
    for _ in range(12):
        mid = (lo + hi) / 2
        if gain(n, mid, S_CAL) < delta: lo = mid
        else: hi = mid
    phi = (lo + hi) / 2; return phi, gain(n, phi, S_CAL), True, g1

def _init():
    for n in NAMES: CD[n] = make(n)

def _fpr_job(a):
    ni, rep = a; c = CD[NAMES[ni]]; rng = np.random.default_rng([S_FPR, ni, rep])
    m = float(c.isP.mean()); pi = dict(zip(c.pages, rng.beta(m * KAPPA, (1 - m) * KAPPA, len(c.pages))))
    isP = np.array([rng.random() < pi[d['page']] for d in c.pf])
    obs = c.T.C(isP); nul = c.T.null(isP, R_GATE, np.random.default_rng([S_FPR, ni, rep, 1]))
    return c5.pval(obs, nul), c5.pval_low(obs, nul)

def _pow_job(a):
    ni, lev, phi, sign, rep = a
    T, isP = plant(NAMES[ni], phi, sign, np.random.default_rng([S_POW, ni, lev, rep]))
    obs = T.C(isP); nul = T.null(isP, R_GATE, np.random.default_rng([S_POW, ni, lev, rep, 1]))
    return c5.pval(obs, nul), c5.pval_low(obs, nul)

def stage_prep():
    """sizes and the plant ceiling gain(phi = 1) on block-scrambled labels (no statistic of the real labels)"""
    if not DEBUG:
        for n in NAMES: assert c5.sha(c5.FILES[n]) == c5.SHA[n], n
    _init(); rep = {}
    for n in NAMES:
        r = dict(**counts(CD[n]), **CD[n].info)
        r['gain_phi1_scrambled'] = gain(n, 1.0, S_CEIL); r['cap'] = CAP * r['gain_phi1_scrambled']
        ob = make(n, 'other'); r['other_subset'] = counts(ob)
        rb = make(n, 'bench', refs='bench'); r['bench_refs'] = dict(n_ke_bench=len(rb.ke), n_te_bench=len(rb.te))
        rep[n] = r
    rep['delta'] = float(min([DELTA_REF] + [rep[n]['cap'] for n in NAMES]))
    rep['delta_rule'] = 'min(0.0356, 0.8 x gain(phi=1) in each transcription), one common size'
    log(json.dumps(rep, indent=0)); json.dump(rep, open(os.path.join(OUT, 'C151_prep.json'), 'w'), indent=1)

def stage_gates():
    assert DELTA is not None
    _init(); rep = dict(delta=DELTA)
    with Pool(7, initializer=_init) as pool:
        for ni, n in enumerate(NAMES):
            out = dict(counts=counts(CD[n]))
            fp = pool.map(_fpr_job, [(ni, r) for r in range(N_FPR)], chunksize=10)
            k = sum(x[0] <= ALPHA for x in fp); ka = sum(x[1] <= ALPHA for x in fp)
            out['fpr_page'] = dict(n=N_FPR, rej05_upper=k, cp95_upper=cp95(k, N_FPR), rej05_lower=ka, cp95_lower=cp95(ka, N_FPR),
                                   rej025_upper=sum(x[0] <= HOLM1 for x in fp))
            log(n, 'FPR', out['fpr_page'])
            pf, gf, okf, g1 = calibrate(n, DELTA); ph, gh, okh, _ = calibrate(n, DELTA / 2)
            out['calibration'] = dict(delta=DELTA, phi_full=pf, gain_full=gf, reached_full=okf, gain_phi1=g1,
                                      phi_half=ph, gain_half=gh, reached_half=okh, reach_tol=REACH_TOL)
            log(n, 'calib', out['calibration'])
            for lev, (name, phi, sign) in enumerate([('pow_full', pf, +1), ('pow_half', ph, +1), ('reversed', pf, -1)]):
                r = pool.map(_pow_job, [(ni, lev, phi, sign, i) for i in range(N_POW)], chunksize=5)
                out[name] = dict(phi=phi, n=N_POW, rej05=sum(x[0] <= ALPHA for x in r), rej025=sum(x[0] <= HOLM1 for x in r),
                                 lower_rej05=sum(x[1] <= ALPHA for x in r))
                log(n, name, out[name])
            out['gates'] = dict(G_FPR_PAGE=bool(k <= BAR['FPR'] and ka <= BAR['FPR']),
                                G_POW=bool(out['pow_full']['rej025'] >= BAR['POW'] and okf),
                                G_DIR=bool(out['reversed']['rej05'] <= BAR['DIR']))
            rep[n] = out; log(n, 'gates', out['gates'])
    json.dump(rep, open(os.path.join(OUT, 'C151_gates.json'), 'w'), indent=1)

def test(c, R, rng):
    obs = c.T.C(c.isP); nul = c.T.null(c.isP, R, rng)
    return dict(C=obs, p_up=c5.pval(obs, nul), p_low=c5.pval_low(obs, nul), null_mean=float(nul.mean()), null_sd=float(nul.std()),
                z=float((obs - nul.mean()) / nul.std()), excess=float(obs - nul.mean()), parts=c.T.parts(c.isP), **counts(c))

def stage_real():
    _init(); rep = {}; ps = {}
    G = json.load(open(os.path.join(OUT, 'C151_gates.json')))
    for ni, n in enumerate(NAMES):
        r = test(CD[n], R_REAL, np.random.default_rng([S_REAL, ni])); ps[n] = r['p_up']; rep[n] = r; log(n, r)
    H = c5.holm(ps); rep['holm'] = H; log('Holm(2)', H); lab = {}
    for n in NAMES:
        g = G[n]['gates']
        lab[n] = ('NOT TESTABLE' if not g['G_FPR_PAGE'] else 'CONFIRMED' if H[n] <= ALPHA and rep[n]['C'] > 0
                  else 'EXCLUDED' if (g['G_POW'] and g['G_DIR']) else 'NOT TESTABLE (not detected, low power)')
        if g['G_FPR_PAGE'] and rep[n]['p_low'] <= HOLM1: lab[n] += ' +ANTI-ALIGNED'
    t = [lab[n].split(' +')[0] for n in NAMES]; t = [x for x in t if not x.startswith('NOT TESTABLE')]
    rep['labels'] = lab
    rep['overall'] = ('NOT TESTABLE' if not t else 'CONFIRMED' if len(t) == 2 and all(x == 'CONFIRMED' for x in t)
                      else 'EXCLUDED' if len(t) == 2 and all(x == 'EXCLUDED' for x in t) else 'UNRESOLVED')
    log('LABELS', lab, 'OVERALL', rep['overall'])
    desc = {}
    strip = lambda d: {k: v for k, v in d.items() if k != 'parts'}
    for ni, n in enumerate(NAMES):
        d = {}; c = CD[n]
        d['other_subset'] = strip(test(make(n, 'other'), R_DESC, np.random.default_rng([S_DESC, ni, 0])))
        d['bench_minus_other_C'] = rep[n]['C'] - d['other_subset']['C']
        cb = make(n, 'bench', refs='bench')
        d['bench_refs'] = (strip(test(cb, R_DESC, np.random.default_rng([S_DESC, ni, 1]))) if len(cb.ke) >= 20 and len(cb.te) >= 20
                           else dict(note='fewer than 20 kech/kesh or tech/tesh', n_ke=len(cb.ke), n_te=len(cb.te)))
        for li, lang in enumerate(('A', 'B')):
            cl = make(n, 'bench', lang=lang)
            d[f'lang_{lang}'] = (strip(test(cl, R_DESC, np.random.default_rng([S_DESC, ni, 2, li])))
                                 if cl.isP.sum() >= 20 and (~cl.isP).sum() >= 20 else dict(note='fewer than 20 p or f', **counts(cl)))
        cp, cf = c.T.counts(c.isP); top = lambda v: {c.T.cats[i]: int(v[i]) for i in np.argsort(-v)[:8]}
        d['top8_left'] = dict(P_bench=top(cp[0]), F_bench=top(cf[0]), ke=top(c.T.ke), te=top(c.T.te))
        desc[n] = d; log(n, 'desc', json.dumps(d, default=float))
    rep['descriptive'] = desc
    json.dump(rep, open(os.path.join(OUT, 'C151_real.json'), 'w'), indent=1, default=float)

if __name__ == '__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
    {'prep': stage_prep, 'gates': stage_gates, 'real': stage_real}[sys.argv[1]]()
