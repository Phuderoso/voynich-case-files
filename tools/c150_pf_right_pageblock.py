#!/usr/bin/env python3
"""C150 (F-SUBST step 4): the RIGHT-context crossed alignment of EVA p/f with ke/te (C145's T_R) under the PAGE-BLOCK null.
Pre-registered in case-file/C150-pf-right-pageblock.md. C145 left T_R NOT TESTABLE in ZL3b (PF-SWAP neutral FPR 81/1000) and
listed 'a page-block null for the right side' as open. Parser, records, contexts and statistic are C145's (tools/c145_pf_substitution.py);
the null and the plant mechanics are C146/C147's (labels permuted inside page x top-line blocks; plants start from a null draw).
C_R = [JSD(P,te) - JSD(P,ke)] + [JSD(F,ke) - JSD(F,te)] over RIGHT contexts (unit after p/f; unit after the e of ke/te).
H1 (Stolfi; Fagin Davis 2022; Pelling 2026): C_R > 0. One-sided upper p; lower tail = ANTI-ALIGNED flag. Holm over 2 (ZL3b, IT2a).
Stages: prep | gates | real   (timeout 600, OPENBLAS_NUM_THREADS=1). C150_DEBUG=1 scrambles labels, shrinks R, writes to /tmp.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, json, time
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c145_pf_substitution as c5

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = c5.ROOT
DEBUG = os.environ.get('C150_DEBUG') == '1'
OUT = '/tmp/c150_debug' if DEBUG else os.path.join(ROOT, 'analysis')
os.makedirs(OUT, exist_ok=True)
NAMES = ['ZL3b', 'IT2a']
S_FPR, S_CAL, S_POW, S_REAL, S_DESC = 12025, 12026, 12027, 12028, 12029   # next free 12030
R_REAL, R_GATE, R_DESC, N_FPR, N_POW, N_CAL = (200, 99, 99, 20, 10, 6) if DEBUG else (10000, 399, 2000, 1000, 200, 40)
KAPPA = 2.0; ALPHA = 0.05; HOLM1 = 0.025       # Holm over 2: first step 0.025
DELTA, DELTA_HALF = 0.0356, 0.0178             # realistic size: C145 whole-manuscript LEFT effect (|C - null mean|), and half
REACH_TOL = 0.95
BAR = dict(FPR=75, POW=160, DIR=20)

def cp95(k, n):
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1)); hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return [round(lo, 4), round(hi, 4)]

class Cell: pass
def make(n, lang=None):
    R, info = c5.records(n)
    ok = lambda d: lang is None or d['lang'] == lang
    c = Cell(); c.name = n; c.info = info
    c.pf = [d for d in R['pf'] if ok(d)]
    c.ke = [d['R'] for d in R['ke'] if ok(d)]; c.te = [d['R'] for d in R['te'] if ok(d)]
    c.ctx = [d['R'] for d in c.pf]
    c.strata = [f"{d['page']}|{d['s'].split('|')[2]}" for d in c.pf]          # page x top-line block
    c.pswap = [d['s'] for d in c.pf]                                           # C145 PF-SWAP strata (descriptive only)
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
    """labels block-scrambled first (a null draw); then a fraction phi of RIGHT contexts replaced by donors drawn with replacement
    from this transcription's reference sets: aligned (sign +1, Stolfi): P <- ke-right, F <- te-right; reversed (-1): the opposite.
    Donors = the references themselves (declared); phi is calibrated on the gain in C_R, so the planted effect has the stated size."""
    c = CD[n]; isP = block_scramble(c, rng)
    m = len(c.ctx); u = rng.random(m); pick = rng.random(m); ctx = list(c.ctx)
    for i in range(m):
        if u[i] < phi:
            src = c.ke if bool(isP[i]) == (sign > 0) else c.te
            ctx[i] = src[int(pick[i] * len(src))]
    return c5.Test(ctx, c.strata, c.ke, c.te), isP

def calibrate(n, delta):
    def gain(phi):
        g = []
        for i in range(N_CAL):
            T1, l1 = plant(n, phi, +1, np.random.default_rng([S_CAL, NAMES.index(n), i]))
            T0_, l0 = plant(n, 0.0, +1, np.random.default_rng([S_CAL, NAMES.index(n), i]))
            g.append(T1.C(l1) - T0_.C(l0))
        return float(np.mean(g))
    g1 = gain(1.0)
    if g1 < delta: return 1.0, g1, bool(g1 >= REACH_TOL * delta)
    lo, hi = 0.0, 1.0
    for _ in range(12):
        mid = (lo + hi) / 2
        if gain(mid) < delta: lo = mid
        else: hi = mid
    phi = (lo + hi) / 2; return phi, gain(phi), True

def _init():
    global CD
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
    """sizes only (no statistic of the labels against ke/te)"""
    if not DEBUG:
        for n in NAMES: assert c5.sha(c5.FILES[n]) == c5.SHA[n], n
    _init(); rep = {n: dict(**counts(CD[n]), **CD[n].info) for n in NAMES}
    log(json.dumps(rep, indent=0)); json.dump(rep, open(os.path.join(OUT, 'C150_prep.json'), 'w'), indent=1)

def stage_gates():
    _init(); rep = {}
    with Pool(7, initializer=_init) as pool:
        for ni, n in enumerate(NAMES):
            out = dict(counts=counts(CD[n]))
            fp = pool.map(_fpr_job, [(ni, r) for r in range(N_FPR)], chunksize=10)
            k = sum(x[0] <= ALPHA for x in fp); ka = sum(x[1] <= ALPHA for x in fp)
            out['fpr_page'] = dict(n=N_FPR, rej05_upper=k, cp95_upper=cp95(k, N_FPR), rej05_lower=ka, cp95_lower=cp95(ka, N_FPR),
                                   rej025_upper=sum(x[0] <= HOLM1 for x in fp))
            log(n, 'FPR', out['fpr_page'])
            pf, gf, okf = calibrate(n, DELTA); ph, gh, okh = calibrate(n, DELTA_HALF)
            out['calibration'] = dict(phi_full=pf, gain_full=gf, reached_full=okf, phi_half=ph, gain_half=gh, reached_half=okh, reach_tol=REACH_TOL)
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
    json.dump(rep, open(os.path.join(OUT, 'C150_gates.json'), 'w'), indent=1)

def test(c, R, rng, strata=None):
    T = c.T if strata is None else c5.Test(c.ctx, strata, c.ke, c.te)
    obs = T.C(c.isP); nul = T.null(c.isP, R, rng)
    return dict(C=obs, p_up=c5.pval(obs, nul), p_low=c5.pval_low(obs, nul), null_mean=float(nul.mean()), null_sd=float(nul.std()),
                z=float((obs - nul.mean()) / nul.std()), excess=float(obs - nul.mean()), parts=T.parts(c.isP), **counts(c))

def stage_real():
    _init(); rep = {}; ps = {}
    G = json.load(open(os.path.join(OUT, 'C150_gates.json')))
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
    for ni, n in enumerate(NAMES):
        d = {}; c = CD[n]
        d['pfswap_C145_null'] = {k: v for k, v in test(c, R_DESC, np.random.default_rng([S_DESC, ni, 0]), strata=c.pswap).items() if k != 'parts'}
        for li, lang in enumerate(('A', 'B')):
            cl = make(n, lang)
            d[f'lang_{lang}'] = ({k: v for k, v in test(cl, R_DESC, np.random.default_rng([S_DESC, ni, 1, li])).items() if k != 'parts'}
                                 if cl.isP.sum() >= 20 and (~cl.isP).sum() >= 20 else dict(note='fewer than 20 p or f', **counts(cl)))
        cp, cf = c.T.counts(c.isP); top = lambda v: {c.T.cats[i]: int(v[i]) for i in np.argsort(-v)[:8]}
        d['top8'] = dict(P=top(cp[0]), F=top(cf[0]), ke=top(c.T.ke), te=top(c.T.te))
        desc[n] = d; log(n, 'desc', json.dumps(d, default=float))
    rep['descriptive'] = desc
    json.dump(rep, open(os.path.join(OUT, 'C150_real.json'), 'w'), indent=1, default=float)

if __name__ == '__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
    {'prep': stage_prep, 'gates': stage_gates, 'real': stage_real}[sys.argv[1]]()
