#!/usr/bin/env python3
"""C146 (F-SUBST step 2): registered held-out test of the REVERSED left-neighbour pairing seen POST HOC in C145
(left neighbours of p look like those of the t of 'te'; of f like those of the k of 'ke').
Pre-registered in case-file/C146-reversed-pairing-heldout.md. Reuses the C145 parser/statistics (tools/c145_pf_substitution.py).
D = -C = [JSD(P,ke) - JSD(P,te)] + [JSD(F,te) - JSD(F,ke)] over LEFT contexts; H1: D > 0, in each half of a quire split
fixed by an external rule (quire number = alphabetical position of the ZL3b $Q letter, A=1 ... T=20; odd vs even).
Null PAGE-BLOCK: p/f labels permuted inside each page x top-line block (page counts of p and f fixed). Holm over 4 cells.
Stages: prep | gates | real   (timeout 600, OPENBLAS_NUM_THREADS=1). C146_DEBUG=1 scrambles labels and shrinks R (pipeline test only).
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, re, json, time, hashlib
from collections import Counter
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c145_pf_substitution as c5

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = c5.ROOT
DEBUG = os.environ.get('C146_DEBUG') == '1'
OUT = '/tmp/c146_debug' if DEBUG else os.path.join(ROOT, 'analysis')
os.makedirs(OUT, exist_ok=True)
NAMES = ['ZL3b', 'IT2a']; HALVES = ['odd', 'even']
CELLS = [(n, h) for n in NAMES for h in HALVES]
S_CAL, S_FPR, S_POW, S_REAL, S_DESC = 11997, 11998, 11999, 12000, 12001   # next free 12002
R_REAL, R_GATE, R_DESC, N_FPR, N_POW, N_CAL = (200, 99, 99, 20, 10, 6) if DEBUG else (10000, 399, 2000, 1000, 200, 40)
KAPPA = 2.0; ALPHA = 0.05; HOLM1 = 0.0125
DELTA_FULL, DELTA_HALF = 0.0356, 0.0178   # C145 left effect: observed C -0.0313 minus null mean +0.0043 (ZL3b; IT2a 0.0354), and half of it
BAR = dict(FPR=75, POW=160, DIR=20)

def meta():
    M = {}
    for raw in open(os.path.join(ROOT, c5.FILES['ZL3b']), encoding='latin-1'):
        m = re.match(r'<(f\w+)>\s*<!(.*)>', raw)
        if m:
            d = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); M[m.group(1)] = (d.get('L', '?'), d.get('I', '?'), d.get('Q', '?'))
    return M

def half_of(q):
    if not (len(q) == 1 and 'A' <= q <= 'T'): return None
    return 'odd' if (ord(q) - 64) % 2 == 1 else 'even'

class Cell: pass

def build_cells():
    M = meta(); cells = {}; info = {}
    for n in NAMES:
        ws, dropped = c5.parse(n); acc = {h: dict(pf=[], ke=[], te=[]) for h in HALVES}; noq = 0
        for u, page, top, first in ws:
            lang, sec, q = M.get(page, ('?', '?', '?')); h = half_of(q)
            for i, x in enumerate(u):
                if x not in ('p', 'f', 'k', 't') or first: continue
                if h is None: noq += 1; continue
                left = u[i - 1] if i > 0 else '^'
                if x in ('p', 'f'): acc[h]['pf'].append(dict(g=x, L=left, page=page, q=q, lang=lang, s=f'{page}|{int(top)}'))
                elif i + 1 < len(u) and u[i + 1] == 'e': acc[h][x + 'e'].append(dict(L=left, page=page, q=q, lang=lang))
        for h in HALVES:
            c = Cell(); a = acc[h]
            c.name, c.half = n, h; c.pf = a['pf']; c.ke = [d['L'] for d in a['ke']]; c.te = [d['L'] for d in a['te']]
            c.pfL = [d['L'] for d in c.pf]; c.strata = [d['s'] for d in c.pf]; c.pages = sorted({d['page'] for d in c.pf})
            c.isP = np.array([d['g'] == 'p' for d in c.pf])
            if DEBUG: c.isP = np.random.default_rng(424242).permutation(c.isP)
            c.T = c5.Test(c.pfL, c.strata, c.ke, c.te); c.recs = a; cells[(n, h)] = c
        info[n] = dict(no_quire_tokens=noq)
    return cells, info

CELLDATA = {}
def Dstat(T, isP): return -T.C(isP)

def block_scramble(c, rng):
    """AMENDMENT 1: labels of a plant start as a NULL draw (permuted inside each page x top-line block), so the planted data carry
    no real effect before planting; the real labels would already contain the effect under test."""
    lab = c.isP.copy(); idx = {}
    for i, s_ in enumerate(c.strata): idx.setdefault(s_, []).append(i)
    for s_, ii in idx.items(): lab[ii] = lab[rng.permutation(ii)]
    return lab

def plant(c, phi, sign, rng):
    """reversed (sign +1): P gets te-left donors, F gets ke-left donors; forward (-1) the opposite. Page counts, pages and strata
    are the real ones; the labels are first block-scrambled (Amendment 1). Donors come from the OTHER quire half of the same
    transcription (no leakage); the references are this cell's full ke/te sets. Returns (Test, labels)."""
    o = CELLDATA[(c.name, 'even' if c.half == 'odd' else 'odd')]; dk, dt = o.ke, o.te
    isP = block_scramble(c, rng)
    n = len(c.pfL); u = rng.random(n); pick = rng.random(n); ctx = list(c.pfL)
    for i in range(n):
        if u[i] < phi:
            src = dt if bool(isP[i]) == (sign > 0) else dk
            ctx[i] = src[int(pick[i] * len(src))]
    return c5.Test(ctx, c.strata, c.ke, c.te), isP

def calibrate(ci, level, delta):
    c = CELLDATA[CELLS[ci]]
    def gain(phi):
        g = []
        for i in range(N_CAL):
            r0 = np.random.default_rng([S_CAL, ci, i]); r1 = np.random.default_rng([S_CAL, ci, i])
            T1, l1 = plant(c, phi, +1, r1); T0, l0 = plant(c, 0.0, +1, r0)
            g.append(Dstat(T1, l1) - Dstat(T0, l0))
        return float(np.mean(g))
    lo, hi = 0.0, 1.0
    if gain(1.0) < delta: return 1.0, gain(1.0), False
    for _ in range(12):
        mid = (lo + hi) / 2
        if gain(mid) < delta: lo = mid
        else: hi = mid
    phi = (lo + hi) / 2; return phi, gain(phi), True

def _fpr_job(a):
    ci, rep = a; c = CELLDATA[CELLS[ci]]; rng = np.random.default_rng([S_FPR, ci, rep])
    m = float(c.isP.mean()); pi = dict(zip(c.pages, rng.beta(m * KAPPA, (1 - m) * KAPPA, len(c.pages))))
    isP = np.array([rng.random() < pi[d['page']] for d in c.pf])
    T = c5.Test(c.pfL, c.strata, c.ke, c.te)        # rebuilt: everything derived from labels is recomputed from isP
    obs = T.C(isP); nul = T.null(isP, R_GATE, np.random.default_rng([S_FPR, ci, rep, 1]))
    return c5.pval_low(obs, nul), c5.pval(obs, nul)          # (D tail, anti tail)

def _pow_job(a):
    ci, lev, phi, sign, rep = a; c = CELLDATA[CELLS[ci]]
    T, isP = plant(c, phi, sign, np.random.default_rng([S_POW, ci, lev, rep]))
    obs = T.C(isP); nul = T.null(isP, R_GATE, np.random.default_rng([S_POW, ci, lev, rep, 1]))
    return c5.pval_low(obs, nul), c5.pval(obs, nul)

def cp95(k, n):
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1)); hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return [round(lo, 4), round(hi, 4)]

def stage_prep():
    rep = {}
    for n in NAMES:
        h = c5.sha(c5.FILES[n]); assert h == c5.SHA[n], (n, h)
    M = meta(); pages = {h: sorted(p for p, v in M.items() if half_of(v[2]) == h) for h in HALVES}
    q = {h: sorted({M[p][2] for p in pages[h]}) for h in HALVES}
    rep = {h: dict(pages=len(pages[h]), quires=q[h]) for h in HALVES}
    rep['no_valid_quire_pages'] = sorted(p for p, v in M.items() if half_of(v[2]) is None)
    log(rep); json.dump(rep, open(os.path.join(OUT, 'C146_prep.json'), 'w'), indent=1)

def stage_gates():
    global CELLDATA
    CELLDATA, _ = build_cells(); rep = {}
    with Pool(7) as pool:
        for ci, cell in enumerate(CELLS):
            c = CELLDATA[cell]; out = {}
            fp = pool.map(_fpr_job, [(ci, r) for r in range(N_FPR)], chunksize=10)
            k = sum(x[0] <= ALPHA for x in fp); ka = sum(x[1] <= ALPHA for x in fp)
            out['fpr_page'] = dict(n=N_FPR, rej05_Dtail=k, cp95_Dtail=cp95(k, N_FPR), rej05_anti_tail=ka, cp95_anti=cp95(ka, N_FPR), rej0125_Dtail=sum(x[0] <= HOLM1 for x in fp))
            log(cell, 'FPR', out['fpr_page'])
            pf, gf, okf = calibrate(ci, 0, DELTA_FULL); ph, gh, okh = calibrate(ci, 1, DELTA_HALF)
            out['calibration'] = dict(phi_full=pf, gain_full=gf, reached_full=okf, phi_half=ph, gain_half=gh, reached_half=okh)
            log(cell, 'calib', out['calibration'])
            for lev, (name, phi, sign) in enumerate([('full', pf, +1), ('half', ph, +1), ('forward', pf, -1)]):
                r = pool.map(_pow_job, [(ci, lev, phi, sign, i) for i in range(N_POW)], chunksize=5)
                out[name] = dict(phi=phi, n=N_POW, rej05=sum(x[0] <= ALPHA for x in r), rej0125=sum(x[0] <= HOLM1 for x in r), anti_rej05=sum(x[1] <= ALPHA for x in r))
                log(cell, name, out[name])
            out['gates'] = dict(G_FPR_PAGE=bool(out['fpr_page']['rej05_Dtail'] <= BAR['FPR'] and out['fpr_page']['rej05_anti_tail'] <= BAR['FPR']),
                                G_POW=bool(out['full']['rej0125'] >= BAR['POW'] and okf), G_DIR=bool(out['forward']['rej05'] <= BAR['DIR']))
            out['n_P'] = int(c.isP.sum()); out['n_F'] = int((~c.isP).sum()); out['n_ke'] = len(c.ke); out['n_te'] = len(c.te); out['pages'] = len(c.pages)
            rep['|'.join(cell)] = out; log(cell, 'gates', out['gates'])
    json.dump(rep, open(os.path.join(OUT, 'C146_gates.json'), 'w'), indent=1)

def stage_real():
    global CELLDATA
    CELLDATA, info = build_cells(); rep = dict(info=info); ps = {}
    for ci, cell in enumerate(CELLS):
        c = CELLDATA[cell]; obs = c.T.C(c.isP); nul = c.T.null(c.isP, R_REAL, np.random.default_rng([S_REAL, ci]))
        r = dict(D=-obs, C=obs, p_D=c5.pval_low(obs, nul), p_anti=c5.pval(obs, nul), null_mean_D=float(-nul.mean()), null_sd=float(nul.std()),
                 z_D=float((-obs + nul.mean()) / nul.std()), n_P=int(c.isP.sum()), n_F=int((~c.isP).sum()), n_ke=len(c.ke), n_te=len(c.te), pages=len(c.pages),
                 parts=c.T.parts(c.isP))
        ps['|'.join(cell)] = r['p_D']; d = {}
        for li, lang in enumerate(('A', 'B')):
            sel = [i for i, x in enumerate(c.pf) if x['lang'] == lang]; iP = c.isP[sel]
            if iP.sum() >= 20 and (~iP).sum() >= 20:
                kel = [x['L'] for x in c.recs['ke'] if x['lang'] == lang]; tel = [x['L'] for x in c.recs['te'] if x['lang'] == lang]
                T = c5.Test([c.pfL[i] for i in sel], [c.strata[i] for i in sel], kel, tel); o = T.C(iP)
                nl = T.null(iP, R_DESC, np.random.default_rng([S_DESC, ci, li]))
                d[f'lang_{lang}'] = dict(D=-o, p_D=c5.pval_low(o, nl), n_P=int(iP.sum()), n_F=int((~iP).sum()))
        qd = {}
        for q in sorted({x['q'] for x in c.pf}):
            sel = [i for i, x in enumerate(c.pf) if x['q'] == q]; iP = c.isP[sel]
            if iP.sum() >= 10 and (~iP).sum() >= 10:
                kel = [x['L'] for x in c.recs['ke'] if x['q'] == q]; tel = [x['L'] for x in c.recs['te'] if x['q'] == q]
                T = c5.Test([c.pfL[i] for i in sel], [c.strata[i] for i in sel], kel, tel); qd[q] = dict(D=-T.C(iP), n_P=int(iP.sum()), n_F=int((~iP).sum()), note='point estimate, plug-in, no p')
            else: qd[q] = dict(note='fewer than 10 of p or f; not computed')
        d['per_quire_point_estimates'] = qd; r['descriptive'] = d; rep['|'.join(cell)] = r
        log(cell, {k: v for k, v in r.items() if k not in ('descriptive',)}); log(cell, 'desc', d)
    H = c5.holm(ps); rep['holm'] = H; log('Holm(4)', H)
    # reference (not a test): whole manuscript, both halves pooled, same statistic; seed S_DESC stream 7
    for ni, n in enumerate(NAMES):
        a, b = CELLDATA[(n, 'odd')], CELLDATA[(n, 'even')]
        ctx = a.pfL + b.pfL; st = a.strata + b.strata; isP = np.concatenate([a.isP, b.isP])
        T = c5.Test(ctx, st, a.ke + b.ke, a.te + b.te); o = T.C(isP); nl = T.null(isP, R_DESC, np.random.default_rng([S_DESC, 7, ni]))
        rep[f'whole_{n}'] = dict(D=-o, p_D=c5.pval_low(o, nl), null_mean_D=float(-nl.mean()), note='reference only: the C145 data pooled, direction post hoc, not a test')
        log('whole', n, rep[f'whole_{n}'])
    G = json.load(open(os.path.join(OUT, 'C146_gates.json'))); lab = {}
    for cell in CELLS:
        k = '|'.join(cell); g = G[k]['gates']; hp = H[k]
        lab[k] = ('NOT TESTABLE' if not g['G_FPR_PAGE'] else 'REPLICATED' if hp <= ALPHA and rep[k]['D'] > 0
                  else 'NOT REPLICATED' if (g['G_POW'] and g['G_DIR']) else 'NOT TESTABLE')
        if rep[k]['p_anti'] <= HOLM1: lab[k] += ' +ANTI-ALIGNED'
    def half_ok(h): return [lab[f'{n}|{h}'].split(' +')[0] for n in NAMES if lab[f'{n}|{h}'].split(' +')[0] != 'NOT TESTABLE']
    ho, he = half_ok('odd'), half_ok('even'); allc = ho + he
    overall = ('NOT TESTABLE' if not ho or not he else 'REPLICATED' if all(x == 'REPLICATED' for x in allc)
               else 'NOT REPLICATED' if all(x == 'NOT REPLICATED' for x in allc) else 'UNRESOLVED')
    rep['cell_labels'] = lab; rep['overall'] = overall; log('LABELS', lab, 'OVERALL', overall)
    json.dump(rep, open(os.path.join(OUT, 'C146_real.json'), 'w'), indent=1, default=float)

if __name__ == '__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
    {'prep': stage_prep, 'gates': stage_gates, 'real': stage_real}[sys.argv[1]]()
