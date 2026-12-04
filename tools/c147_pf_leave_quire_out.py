#!/usr/bin/env python3
"""C147 (F-SUBST step 3): registered leave-quire-T-out / leave-one-quire-out check of the C146 reversed left pairing
(p~t, f~k on LEFT contexts). Pre-registered in case-file/C147-leave-quire-T-out.md.
Statistic, parser, page-block null and plant design are C146's (tools/c146_pf_reversed_heldout.py, which imports C145's
tools/c145_pf_substitution.py); only the corpora change. D = -C = [JSD(P,ke) - JSD(P,te)] + [JSD(F,te) - JSD(F,ke)]; H1: D > 0.
Primary cells (Holm over 4): {whole manuscript minus quire T, even half minus quire T} x {ZL3b, IT2a}. References ke/te
come from the same corpus as the p/f tokens. Leave-one-quire-out, quire T alone, Currier A/B: descriptive, no verdict.
Stages: prep | gates | real   (timeout 600, OPENBLAS_NUM_THREADS=1). C147_DEBUG=1 scrambles labels and shrinks R.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, json, time
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c145_pf_substitution as c5
import c146_pf_reversed_heldout as c6

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = c5.ROOT
DEBUG = os.environ.get('C147_DEBUG') == '1'
OUT = '/tmp/c147_debug' if DEBUG else os.path.join(ROOT, 'analysis')
os.makedirs(OUT, exist_ok=True)
NAMES = ['ZL3b', 'IT2a']; SUBS = ['allmT', 'evenmT']
CELLS = [(n, s) for n in NAMES for s in SUBS]
S_CAL, S_FPR, S_POW, S_REAL, S_DESC = 12002, 12003, 12004, 12005, 12006   # next free 12007
R_REAL, R_GATE, R_DESC, N_FPR, N_POW, N_CAL = (200, 99, 99, 20, 10, 6) if DEBUG else (10000, 399, 2000, 1000, 200, 40)
KAPPA = 2.0; ALPHA = 0.05; HOLM1 = 0.0125
DELTA_C145, DELTA_ODD = 0.0356, 0.0124   # C145 whole-manuscript left effect; C146 ZL3b odd-half excess (D 0.0091 - null mean -0.0033)
REACH_TOL = 0.95                          # Delta counts as reached if gain(phi) >= 0.95 * Delta (calibration noise; declared before counting)
BAR = dict(FPR=75, POW=160, DIR=20)

def in_sub(q, s):
    if s == 'allmT': return q != 'T'
    if s == 'evenmT': return q != 'T' and c6.half_of(q) == 'even'
    if s == 'donor_allmT': return q == 'T'                     # donors for the whole-minus-T cell: quire T only
    if s == 'donor_evenmT': return c6.half_of(q) == 'odd'      # donors for the even-minus-T cell: the odd half (as in C146)
    if s == 'all': return True
    if s == 'Tonly': return q == 'T'
    if s.startswith('minus_'): return q != s[6:]
    raise ValueError(s)

RECS = {}
def records():
    M = c6.meta(); out = {}
    for n in NAMES:
        ws, _ = c5.parse(n); pf, ke, te = [], [], []; noq = 0
        for u, page, top, first in ws:
            lang, sec, q = M.get(page, ('?', '?', '?'))
            for i, x in enumerate(u):
                if x not in ('p', 'f', 'k', 't') or first: continue
                if c6.half_of(q) is None: noq += 1; continue
                left = u[i - 1] if i > 0 else '^'
                if x in ('p', 'f'): pf.append(dict(g=x, L=left, page=page, q=q, lang=lang, s=f'{page}|{int(top)}'))
                elif i + 1 < len(u) and u[i + 1] == 'e': (ke if x == 'k' else te).append(dict(L=left, page=page, q=q, lang=lang))
        out[n] = dict(pf=pf, ke=ke, te=te, noq=noq)
    return out

class Cell: pass
def make(n, s, lang=None):
    r = RECS[n]; ok = lambda d: in_sub(d['q'], s) and (lang is None or d['lang'] == lang)
    c = Cell(); c.name, c.sub = n, s
    c.pf = [d for d in r['pf'] if ok(d)]; c.ke = [d['L'] for d in r['ke'] if ok(d)]; c.te = [d['L'] for d in r['te'] if ok(d)]
    c.pfL = [d['L'] for d in c.pf]; c.strata = [d['s'] for d in c.pf]; c.pages = sorted({d['page'] for d in c.pf})
    c.isP = np.array([d['g'] == 'p' for d in c.pf], dtype=bool)
    if DEBUG: c.isP = np.random.default_rng(424242).permutation(c.isP)
    c.T = c5.Test(c.pfL, c.strata, c.ke, c.te) if len(c.pf) else None
    return c

def informative(c):
    """tokens in page x top-line blocks that hold both p and f (only these can move under the page-block null)"""
    blk = {}
    for s_, p in zip(c.strata, c.isP): blk.setdefault(s_, [0, 0])[0 if p else 1] += 1
    mixed = [k for k, (a, b) in blk.items() if a and b]
    ntok = sum(sum(blk[k]) for k in mixed)
    return dict(blocks=len(blk), mixed_blocks=len(mixed), tokens_in_mixed=ntok, informative_frac=round(ntok / max(1, len(c.pf)), 4))

def counts(c): return dict(n_P=int(c.isP.sum()), n_F=int((~c.isP).sum()), n_ke=len(c.ke), n_te=len(c.te), pages=len(c.pages), **informative(c))

CD = {}; DON = {}
def plant(ci, phi, sign, rng):
    """C146 plant (Amendment 1 form) with this cell's donors: labels block-scrambled first, then a fraction phi of left contexts
    replaced (reversed: P <- te-left donors, F <- ke-left donors; forward: the opposite). Donors are outside the cell."""
    c = CD[CELLS[ci]]; dk, dt = DON[CELLS[ci]]
    isP = c6.block_scramble(c, rng)
    n = len(c.pfL); u = rng.random(n); pick = rng.random(n); ctx = list(c.pfL)
    for i in range(n):
        if u[i] < phi:
            src = dt if bool(isP[i]) == (sign > 0) else dk
            ctx[i] = src[int(pick[i] * len(src))]
    return c5.Test(ctx, c.strata, c.ke, c.te), isP

def calibrate(ci, delta):
    def gain(phi):
        g = []
        for i in range(N_CAL):
            T1, l1 = plant(ci, phi, +1, np.random.default_rng([S_CAL, ci, i])); T0_, l0 = plant(ci, 0.0, +1, np.random.default_rng([S_CAL, ci, i]))
            g.append(-T1.C(l1) + T0_.C(l0))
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
    global RECS, CD, DON
    RECS = records()
    for cell in CELLS:
        n, s = cell; CD[cell] = make(n, s); d = make(n, 'donor_' + s); DON[cell] = (d.ke, d.te)

def _fpr_job(a):
    ci, rep = a; c = CD[CELLS[ci]]; rng = np.random.default_rng([S_FPR, ci, rep])
    m = float(c.isP.mean()); pi = dict(zip(c.pages, rng.beta(m * KAPPA, (1 - m) * KAPPA, len(c.pages))))
    isP = np.array([rng.random() < pi[d['page']] for d in c.pf])
    T = c5.Test(c.pfL, c.strata, c.ke, c.te)
    obs = T.C(isP); nul = T.null(isP, R_GATE, np.random.default_rng([S_FPR, ci, rep, 1]))
    return c5.pval_low(obs, nul), c5.pval(obs, nul)

def _pow_job(a):
    ci, lev, phi, sign, rep = a
    T, isP = plant(ci, phi, sign, np.random.default_rng([S_POW, ci, lev, rep]))
    obs = T.C(isP); nul = T.null(isP, R_GATE, np.random.default_rng([S_POW, ci, lev, rep, 1]))
    return c5.pval_low(obs, nul), c5.pval(obs, nul)

def stage_prep():
    """sizes only: token counts per corpus and per quire (no statistic of the labels against ke/te)"""
    for n in NAMES: assert c5.sha(c5.FILES[n]) == c5.SHA[n], n
    _init(); rep = {}
    for cell in CELLS: rep['|'.join(cell)] = counts(CD[cell]); rep['|'.join(cell)]['donor_ke'], rep['|'.join(cell)]['donor_te'] = map(len, DON[cell])
    for n in NAMES:
        r = RECS[n]; rep[f'per_quire_{n}'] = {q: dict(n_P=sum(1 for d in r['pf'] if d['q'] == q and d['g'] == 'p'), n_F=sum(1 for d in r['pf'] if d['q'] == q and d['g'] == 'f'),
                    n_ke=sum(1 for d in r['ke'] if d['q'] == q), n_te=sum(1 for d in r['te'] if d['q'] == q)) for q in sorted({d['q'] for d in r['pf']})}
        rep[f'no_quire_tokens_{n}'] = r['noq']
    log(json.dumps(rep, indent=0)); json.dump(rep, open(os.path.join(OUT, 'C147_prep.json'), 'w'), indent=1)

def stage_gates():
    _init(); rep = {}
    with Pool(7, initializer=_init) as pool:
        for ci, cell in enumerate(CELLS):
            c = CD[cell]; out = dict(counts=counts(c))
            fp = pool.map(_fpr_job, [(ci, r) for r in range(N_FPR)], chunksize=10)
            k = sum(x[0] <= ALPHA for x in fp); ka = sum(x[1] <= ALPHA for x in fp)
            out['fpr_page'] = dict(n=N_FPR, rej05_Dtail=k, cp95_Dtail=c6.cp95(k, N_FPR), rej05_anti_tail=ka, cp95_anti=c6.cp95(ka, N_FPR), rej0125_Dtail=sum(x[0] <= HOLM1 for x in fp))
            log(cell, 'FPR', out['fpr_page'])
            pf, gf, okf = calibrate(ci, DELTA_C145); po, go, oko = calibrate(ci, DELTA_ODD)
            out['calibration'] = dict(phi_c145=pf, gain_c145=gf, reached_c145=okf, phi_odd=po, gain_odd=go, reached_odd=oko, reach_tol=REACH_TOL)
            log(cell, 'calib', out['calibration'])
            for lev, (name, phi, sign) in enumerate([('c145', pf, +1), ('odd', po, +1), ('forward', pf, -1)]):
                r = pool.map(_pow_job, [(ci, lev, phi, sign, i) for i in range(N_POW)], chunksize=5)
                out[name] = dict(phi=phi, n=N_POW, rej05=sum(x[0] <= ALPHA for x in r), rej0125=sum(x[0] <= HOLM1 for x in r), anti_rej05=sum(x[1] <= ALPHA for x in r))
                log(cell, name, out[name])
            out['gates'] = dict(G_FPR_PAGE=bool(k <= BAR['FPR'] and ka <= BAR['FPR']),
                                G_POW=bool(out['c145']['rej0125'] >= BAR['POW'] and okf), G_DIR=bool(out['forward']['rej05'] <= BAR['DIR']))
            rep['|'.join(cell)] = out; log(cell, 'gates', out['gates'])
    json.dump(rep, open(os.path.join(OUT, 'C147_gates.json'), 'w'), indent=1)

def test(c, R, rng):
    obs = c.T.C(c.isP); nul = c.T.null(c.isP, R, rng)
    return dict(D=-obs, p_D=c5.pval_low(obs, nul), p_anti=c5.pval(obs, nul), null_mean_D=float(-nul.mean()), null_sd=float(nul.std()),
                z_D=float((-obs + nul.mean()) / nul.std()), excess=float(-obs + nul.mean()), parts=c.T.parts(c.isP), **counts(c))

def stage_real():
    _init(); rep = {}; ps = {}
    for ci, cell in enumerate(CELLS):
        r = test(CD[cell], R_REAL, np.random.default_rng([S_REAL, ci])); k = '|'.join(cell); ps[k] = r['p_D']; rep[k] = r; log(k, r)
    H = c5.holm(ps); rep['holm'] = H; log('Holm(4)', H)
    G = json.load(open(os.path.join(OUT, 'C147_gates.json'))); lab = {}
    for cell in CELLS:
        k = '|'.join(cell); g = G[k]['gates']
        lab[k] = ('NOT TESTABLE' if not g['G_FPR_PAGE'] else 'REPLICATED' if H[k] <= ALPHA and rep[k]['D'] > 0
                  else 'NOT REPLICATED' if (g['G_POW'] and g['G_DIR']) else 'NOT TESTABLE')
        if rep[k]['p_anti'] <= HOLM1: lab[k] += ' +ANTI-ALIGNED'
    def overall(sub):
        t = [lab[f'{n}|{sub}'].split(' +')[0] for n in NAMES]; t = [x for x in t if x != 'NOT TESTABLE']
        return ('NOT TESTABLE' if not t else 'REPLICATED' if all(x == 'REPLICATED' for x in t)
                else 'NOT REPLICATED' if all(x == 'NOT REPLICATED' for x in t) else 'UNRESOLVED')
    rep['cell_labels'] = lab; rep['overall_without_T'] = overall('allmT'); rep['secondary_even_without_T'] = overall('evenmT')
    log('LABELS', lab, 'OVERALL(without T)', rep['overall_without_T'], 'SECONDARY(even without T)', rep['secondary_even_without_T'])
    # registered descriptives (seed S_DESC; no verdict)
    desc = {}
    for ni, n in enumerate(NAMES):
        d = {}; full = make(n, 'all'); d['whole'] = test(full, R_DESC, np.random.default_rng([S_DESC, ni, 0]))
        Tq = make(n, 'Tonly'); d['T_only'] = test(Tq, R_DESC, np.random.default_rng([S_DESC, ni, 1]))
        for li, lang in enumerate(('A', 'B')):
            c = make(n, 'allmT', lang)
            if c.isP.sum() >= 20 and (~c.isP).sum() >= 20: d[f'allmT_lang_{lang}'] = test(c, R_DESC, np.random.default_rng([S_DESC, ni, 2, li]))
            else: d[f'allmT_lang_{lang}'] = dict(note='fewer than 20 p or f', **counts(c))
        lo = {}
        for qi, q in enumerate(sorted({x['q'] for x in RECS[n]['pf']})):
            c = make(n, 'minus_' + q); r = test(c, R_DESC, np.random.default_rng([S_DESC, ni, 3, qi]))
            sel = [x for x in RECS[n]['pf'] if x['q'] == q]
            r['quire_n_P'] = sum(1 for x in sel if x['g'] == 'p'); r['quire_n_F'] = sum(1 for x in sel if x['g'] == 'f')
            r['influence'] = d['whole']['D'] - r['D']; r['influence_excess'] = d['whole']['excess'] - r['excess']
            r.pop('parts', None); lo[q] = r
        d['leave_one_quire_out'] = lo; desc[n] = d
        log(n, 'whole', {k: v for k, v in d['whole'].items() if k != 'parts'}); log(n, 'T_only', {k: v for k, v in d['T_only'].items() if k != 'parts'})
        for q, r in lo.items(): log(n, 'LOQO', q, dict(D=round(r['D'], 4), excess=round(r['excess'], 4), z=round(r['z_D'], 2), p=r['p_D'], infl=round(r['influence'], 4), qP=r['quire_n_P'], qF=r['quire_n_F']))
    rep['descriptive'] = desc
    json.dump(rep, open(os.path.join(OUT, 'C147_real.json'), 'w'), indent=1, default=float)

if __name__ == '__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
    {'prep': stage_prep, 'gates': stage_gates, 'real': stage_real}[sys.argv[1]]()
