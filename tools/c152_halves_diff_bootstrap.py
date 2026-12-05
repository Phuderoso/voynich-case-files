#!/usr/bin/env python3
"""C152 (F-SUBST step 6): registered odd-vs-even comparison of the reversed left pairing WITHOUT quire T, with a page-block
bootstrap (C147 open item). Pre-registered in case-file/C152-halves-without-T-bootstrap.md.
Statistic per half H: excess(H) = D(H) - mean of D under the C146 page-block null (p/f labels permuted inside page x top-line
blocks), D = -C = [JSD(P,ke) - JSD(P,te)] + [JSD(F,te) - JSD(F,ke)] over LEFT contexts (C145/C146/C147 verbatim, c5.Test).
Delta = excess(E) - excess(O); E = even quires minus T (B D F H J L N), O = odd quires (A C E G I M O Q S); references ke/te from
the same half. H1 (direction post hoc, from C146/C147 descriptives): Delta > 0. Inference: page bootstrap, pages resampled with
replacement inside each half (a page carries its p/f tokens with their page x top-line blocks, and its ke/te references; copies
get distinct blocks); every label-derived quantity (categories, null mean) is recomputed per bootstrap replicate.
p_up = (1 + #{Delta* <= 0}) / (B + 1); p_low = (1 + #{Delta* >= 0}) / (B + 1). Holm over 2 (ZL3b, IT2a).
Stages: precheck | gates | real   (timeout 600, OPENBLAS_NUM_THREADS=1). C152_DEBUG=1 scrambles labels and shrinks everything.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, json, time, itertools
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c145_pf_substitution as c5
import c146_pf_reversed_heldout as c6
import c147_pf_leave_quire_out as c7

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = c5.ROOT
DEBUG = os.environ.get('C152_DEBUG') == '1'
OUT = '/tmp/c152_debug' if DEBUG else os.path.join(ROOT, 'analysis')
os.makedirs(OUT, exist_ok=True)
NAMES = ['ZL3b', 'IT2a']
S_PRE, S_FPR, S_CAL, S_POW, S_REAL, S_DESC = 12036, 12037, 12038, 12039, 12040, 12041   # next free 12042
if DEBUG:
    B_REAL, R_OBS, R_E, B_GATE, N_FPR, N_POW, N_CAL, N_PRE = 99, 200, 30, 29, 12, 12, 6, 8
else:
    B_REAL, R_OBS, R_E, B_GATE, N_FPR, N_POW, N_CAL, N_PRE = 2000, 10000, 100, 149, 600, 200, 40, 60
ALPHA, HOLM1 = 0.05, 0.025
DELTA_SEEN = 0.0212        # public: ZL3b even-T excess 0.0336 (C147) minus odd-half excess 0.0124 (C146)
BAR = dict(FPR=int(0.075 * N_FPR), POW=int(0.8 * N_POW), CTRL=int(0.7 * N_POW), CTRL_RECOVER=0.7, DIR=int(0.1 * N_POW))
# G-CTRL (positive control, needed for ANY verdict): ceiling plant (phi = 1) in E rejected at 0.05 in >= 70 % AND mean recovered
# Delta >= 0.7 x ceiling gain (a sum-type recovery check, not only a count). Set after the scrambled-label precheck (disclosed).
REACH_TOL = 0.95

def half(q):
    h = c6.half_of(q)
    if h is None or q == 'T': return None
    return 'E' if h == 'even' else 'O'

class Half: pass
def build(n, RECS, qset=None):
    """per half: token arrays and page index. qset: optional dict quire->'O'/'E' (quire-split enumeration)."""
    r = RECS[n]; H = {}
    gq = (lambda q: qset.get(q)) if qset is not None else half
    for h in ('O', 'E'):
        pf = [d for d in r['pf'] if gq(d['q']) == h]; ke = [d for d in r['ke'] if gq(d['q']) == h]; te = [d for d in r['te'] if gq(d['q']) == h]
        x = Half(); x.h = h
        pages = sorted({d['page'] for d in pf} | {d['page'] for d in ke} | {d['page'] for d in te}); pix = {p: i for i, p in enumerate(pages)}
        x.pages = pages; x.npg = len(pages)
        x.ctx = [d['L'] for d in pf]; x.strata = [d['s'] for d in pf]; x.isP = np.array([d['g'] == 'p' for d in pf], bool)
        if DEBUG: x.isP = np.random.default_rng(424242).permutation(x.isP)
        x.tokpage = np.array([pix[d['page']] for d in pf], np.int64)
        x.ke = [d['L'] for d in ke]; x.te = [d['L'] for d in te]
        x.kepage = np.array([pix[d['page']] for d in ke], np.int64); x.tepage = np.array([pix[d['page']] for d in te], np.int64)
        x.bytok = [np.where(x.tokpage == i)[0] for i in range(x.npg)]
        x.byke = [np.where(x.kepage == i)[0] for i in range(x.npg)]; x.byte = [np.where(x.tepage == i)[0] for i in range(x.npg)]
        x.quires = sorted({d['q'] for d in pf} | {d['q'] for d in ke} | {d['q'] for d in te})
        H[h] = x
    return H

def excess(ctx, strata, isP, ke, te, R, rng):
    T = c5.Test(ctx, strata, ke, te); D = -T.C(isP); nul = T.null(isP, R, rng)
    return float(D + nul.mean()), D, float(-nul.mean())

def full_excess(x, ctx, isP, R, rng): return excess(ctx, x.strata, isP, x.ke, x.te, R, rng)

def boot_excess(x, ctx, isP, rng, R):
    pick = rng.integers(0, x.npg, x.npg); ti, ki, ei, st = [], [], [], []
    for c_, p in enumerate(pick):
        t = x.bytok[p]; ti.append(t); st.extend(f'{x.strata[i]}#{c_}' for i in t); ki.append(x.byke[p]); ei.append(x.byte[p])
    ti = np.concatenate(ti) if ti else np.zeros(0, np.int64); ki = np.concatenate(ki); ei = np.concatenate(ei)
    return excess([ctx[i] for i in ti], st, isP[ti], [x.ke[i] for i in ki], [x.te[i] for i in ei], R, rng)[0]

def block_scramble(x, rng):
    lab = x.isP.copy(); idx = {}
    for i, s_ in enumerate(x.strata): idx.setdefault(s_, []).append(i)
    for s_, ii in idx.items(): lab[ii] = lab[rng.permutation(ii)]
    return lab

def plant(x, isP, phi, sign, donors, rng):
    """C146 Amendment-1 plant on already-scrambled labels: a fraction phi of left contexts replaced; reversed (sign +1):
    P <- te-left donor, F <- ke-left donor; forward (-1) the opposite. Donors = quire T's ke/te left contexts (outside both halves)."""
    dk, dt = donors; n = len(x.ctx); u = rng.random(n); pick = rng.random(n); ctx = list(x.ctx)
    for i in range(n):
        if u[i] < phi:
            src = dt if bool(isP[i]) == (sign > 0) else dk
            ctx[i] = src[int(pick[i] * len(src))]
    return ctx

def boot_test(H, state, B, R_obs, R, rng):
    """state = {h: (ctx, isP)}; returns observed Delta, its parts, bootstrap p_up / p_low, se, CI"""
    eO = full_excess(H['O'], *state['O'], R_obs, rng); eE = full_excess(H['E'], *state['E'], R_obs, rng)
    d = np.empty(B)
    for b in range(B): d[b] = boot_excess(H['E'], *state['E'], rng, R) - boot_excess(H['O'], *state['O'], rng, R)
    obs = eE[0] - eO[0]
    return dict(Delta=obs, exc_E=eE[0], D_E=eE[1], nullmean_E=eE[2], exc_O=eO[0], D_O=eO[1], nullmean_O=eO[2],
                p_up=float((1 + (d <= 0).sum()) / (B + 1)), p_low=float((1 + (d >= 0).sum()) / (B + 1)),
                boot_mean=float(d.mean()), boot_se=float(d.std(ddof=1)), ci95=[float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))])

# ---------------- workers ----------------
G = {}
def _init():
    global G
    RECS = c7.records(); G['RECS'] = RECS
    for n in NAMES:
        G[n] = build(n, RECS)
        T = [d for d in RECS[n]['ke'] if d['q'] == 'T'], [d for d in RECS[n]['te'] if d['q'] == 'T']
        G[('don', n)] = ([d['L'] for d in T[0]], [d['L'] for d in T[1]])

def scr_state(H, rng): return {h: (H[h].ctx, block_scramble(H[h], rng)) for h in ('O', 'E')}

def plant_state(n, rng, target, phi, sign):
    H = G[n]; st = scr_state(H, rng)
    if phi > 0:
        ctx = plant(H[target], st[target][1], phi, sign, G[('don', n)], rng); st[target] = (ctx, st[target][1])
    return st

def gain(n, target, phi, seed, N):
    """mean gain of D(target) over phi = 0 (common random numbers), on block-scrambled labels"""
    H = G[n]; g = []
    for i in range(N):
        s1 = plant_state(n, np.random.default_rng([seed, NAMES.index(n), i]), target, phi, +1)
        s0 = plant_state(n, np.random.default_rng([seed, NAMES.index(n), i]), target, 0.0, +1)
        T1 = c5.Test(s1[target][0], H[target].strata, H[target].ke, H[target].te); T0_ = c5.Test(s0[target][0], H[target].strata, H[target].ke, H[target].te)
        g.append(-T1.C(s1[target][1]) + T0_.C(s0[target][1]))
    return float(np.mean(g))

def calibrate(n, target, delta, seed, N):
    g1 = gain(n, target, 1.0, seed, N)
    if g1 < delta: return 1.0, g1, bool(g1 >= REACH_TOL * delta), g1
    lo, hi = 0.0, 1.0
    for _ in range(10):
        mid = (lo + hi) / 2
        if gain(n, target, mid, seed, N) < delta: lo = mid
        else: hi = mid
    phi = (lo + hi) / 2; return phi, gain(n, target, phi, seed, N), True, g1

def _plant_job(a):
    n, seed, lev, target, phi, sign, rep, B = a
    rng = np.random.default_rng([seed, NAMES.index(n), lev, rep])
    st = plant_state(n, rng, target, phi, sign)
    r = boot_test(G[n], st, B, R_E, R_E, rng); return r['p_up'], r['p_low'], r['Delta']

def _fpr_job(a):
    n, world, rep = a; rng = np.random.default_rng([S_FPR, NAMES.index(n), world, rep])
    if world == 0:          # W-SCR: labels block-scrambled in both halves (no pairing anywhere)
        H = G[n]; st = scr_state(H, rng)
    else:                   # W-PAGE: real labels, pages of O u E reassigned at random to pseudo-halves of the real page counts
        H0 = G[n]; pages = H0['O'].pages + H0['E'].pages; perm = rng.permutation(len(pages))
        newO = {pages[i] for i in perm[:H0['O'].npg]}
        RECS = G['RECS']
        pq = {p: ('O' if p in newO else 'E') for p in pages}
        r = RECS[n]; sub = {}
        for key in ('pf', 'ke', 'te'): sub[key] = [dict(d, q=pq[d['page']]) for d in r[key] if d['page'] in pq]
        H = build(n, {n: sub}, qset={'O': 'O', 'E': 'E'}); st = {h: (H[h].ctx, H[h].isP) for h in ('O', 'E')}
    r = boot_test(H, st, B_GATE, R_E, R_E, rng); return r['p_up'], r['p_low'], r['Delta']

def cp95(k, n): return c6.cp95(k, n)

def stage_precheck():
    """BEFORE the freeze (C150/C151 lessons): ceiling of the plant in E with quire-T donors, and the planted power of the bootstrap
    test, on block-scrambled labels only (no real-label statistic)."""
    _init(); rep = {}
    with Pool(7, initializer=_init) as pool:
        for n in NAMES:
            g1 = gain(n, 'E', 1.0, S_PRE, 40 if not DEBUG else 6); dreg = min(DELTA_SEEN, 0.8 * g1)
            phi, gr, ok, _ = calibrate(n, 'E', dreg, S_PRE, 40 if not DEBUG else 6)
            out = dict(ceiling_gain_E=g1, delta_reg=dreg, phi_reg=phi, gain_reg=gr)
            for lev, (nm, ph) in enumerate([('reg', phi), ('ceiling', 1.0)]):
                r = pool.map(_plant_job, [(n, S_PRE, lev, 'E', ph, +1, i, B_GATE) for i in range(N_PRE)], chunksize=2)
                out[nm] = dict(n=N_PRE, rej025=sum(x[0] <= HOLM1 for x in r), rej05=sum(x[0] <= ALPHA for x in r), mean_Delta=float(np.mean([x[2] for x in r])))
            rep[n] = out; log(n, out)
    json.dump(rep, open(os.path.join(OUT, 'C152_precheck.json'), 'w'), indent=1)

def stage_gates():
    _init(); rep = {}
    with Pool(7, initializer=_init) as pool:
        for n in NAMES:
            H = G[n]; out = dict(sizes={h: dict(n_P=int(H[h].isP.sum()), n_F=int((~H[h].isP).sum()), n_ke=len(H[h].ke), n_te=len(H[h].te),
                                                 pages=H[h].npg, quires=H[h].quires) for h in ('O', 'E')})
            for w, wn in enumerate(('W_SCR', 'W_PAGE')):
                r = pool.map(_fpr_job, [(n, w, i) for i in range(N_FPR)], chunksize=4)
                ku = sum(x[0] <= ALPHA for x in r); kl = sum(x[1] <= ALPHA for x in r)
                out[wn] = dict(n=N_FPR, rej05_up=ku, cp95_up=cp95(ku, N_FPR), rej05_low=kl, cp95_low=cp95(kl, N_FPR),
                               rej025_up=sum(x[0] <= HOLM1 for x in r), mean_Delta=float(np.mean([x[2] for x in r])), sd_Delta=float(np.std([x[2] for x in r])))
                log(n, wn, out[wn])
            g1 = gain(n, 'E', 1.0, S_CAL, N_CAL); dreg = min(DELTA_SEEN, 0.8 * g1)
            phi, gr, ok, _ = calibrate(n, 'E', dreg, S_CAL, N_CAL)
            phiO, grO, okO, g1O = calibrate(n, 'O', dreg, S_CAL, N_CAL)
            out['calibration'] = dict(ceiling_gain_E=g1, delta_reg=dreg, phi_E=phi, gain_E=gr, reached=ok, phi_O=phiO, gain_O=grO, ceiling_gain_O=g1O)
            log(n, 'calib', out['calibration'])
            for lev, (nm, tgt, ph, sg) in enumerate([('POW', 'E', phi, +1), ('CTRL', 'E', 1.0, +1), ('DIR', 'O', phiO, +1)]):
                r = pool.map(_plant_job, [(n, S_POW, lev, tgt, ph, sg, i, B_GATE) for i in range(N_POW)], chunksize=2)
                out[nm] = dict(target=tgt, phi=ph, n=N_POW, rej025_up=sum(x[0] <= HOLM1 for x in r), rej05_up=sum(x[0] <= ALPHA for x in r),
                               rej05_low=sum(x[1] <= ALPHA for x in r), mean_Delta=float(np.mean([x[2] for x in r])))
                log(n, nm, out[nm])
            out['gates'] = dict(G_FPR=bool(all(out[w]['rej05_up'] <= BAR['FPR'] and out[w]['rej05_low'] <= BAR['FPR'] for w in ('W_SCR', 'W_PAGE'))),
                                G_CTRL=bool(out['CTRL']['rej05_up'] >= BAR['CTRL'] and out['CTRL']['mean_Delta'] >= BAR['CTRL_RECOVER'] * g1),
                                G_POW=bool(ok and out['POW']['rej025_up'] >= BAR['POW']), G_DIR=bool(out['DIR']['rej05_up'] <= BAR['DIR']))
            rep[n] = out; log(n, 'GATES', out['gates'])
    json.dump(rep, open(os.path.join(OUT, 'C152_gates.json'), 'w'), indent=1)

def _split_job(a):
    n, k, Equires, R = a; RECS = G['RECS']; allq = G[('allq', n)]
    qs = {q: ('E' if q in Equires else 'O') for q in allq}
    H = build(n, RECS, qset=qs); rng = np.random.default_rng([S_DESC, NAMES.index(n), 1, k])
    return k, full_excess(H['E'], H['E'].ctx, H['E'].isP, R, rng)[0] - full_excess(H['O'], H['O'].ctx, H['O'].isP, R, rng)[0]

def _init_desc():
    _init()
    for n in NAMES: G[('allq', n)] = sorted(set(G[n]['O'].quires) | set(G[n]['E'].quires))

def stage_real():
    _init_desc(); rep = {}; ps = {}
    for ni, n in enumerate(NAMES):
        H = G[n]; st = {h: (H[h].ctx, H[h].isP) for h in ('O', 'E')}
        r = boot_test(H, st, B_REAL, R_OBS, 200 if not DEBUG else R_E, np.random.default_rng([S_REAL, ni]))
        rep[n] = r; ps[n] = r['p_up']; log(n, r)
    Hm = c5.holm(ps); rep['holm'] = Hm; log('Holm(2)', Hm)
    Gt = json.load(open(os.path.join(OUT, 'C152_gates.json'))); lab = {}
    for n in NAMES:
        g = Gt[n]['gates']
        if not (g['G_FPR'] and g['G_CTRL']): lab[n] = 'NOT TESTABLE'
        elif Hm[n] <= ALPHA and rep[n]['Delta'] > 0: lab[n] = 'CONFIRMED'
        elif g['G_POW'] and g['G_DIR']: lab[n] = 'EXCLUDED'
        else: lab[n] = 'NOT TESTABLE'
        if rep[n]['p_low'] <= HOLM1: lab[n] += ' +REVERSED'
    t = [lab[n].split(' +')[0] for n in NAMES]; tt = [x for x in t if x != 'NOT TESTABLE']
    rep['labels'] = lab
    rep['overall'] = ('NOT TESTABLE' if not tt else tt[0] if all(x == tt[0] for x in tt) else 'UNRESOLVED')
    log('LABELS', lab, 'OVERALL', rep['overall'])
    # registered secondary (seed S_DESC): exact quire-split enumeration, and leave-one-quire-out of Delta (descriptive)
    with Pool(7, initializer=_init_desc) as pool:
        for ni, n in enumerate(NAMES):
            allq = G[('allq', n)]; Eq = G[n]['E'].quires; kE = len(Eq)
            combos = list(itertools.combinations(allq, kE))
            if DEBUG: combos = combos[:40] + [tuple(Eq)]
            res = dict(pool.map(_split_job, [(n, k, set(c), R_E * 2) for k, c in enumerate(combos)], chunksize=20))
            vals = np.array([res[k] for k in range(len(combos))]); kr = combos.index(tuple(Eq))
            rank_p = float((vals >= vals[kr] - 1e-12).sum() / len(vals))
            rep[f'quire_split_{n}'] = dict(n_quires=len(allq), quires=allq, k_E=kE, n_splits=len(combos), Delta_real_split=float(vals[kr]),
                                          rank_p_up=rank_p, rank_p_two=float((np.abs(vals - vals.mean()) >= abs(vals[kr] - vals.mean()) - 1e-12).mean()),
                                          splits_mean=float(vals.mean()), splits_sd=float(vals.std()), q05=float(np.quantile(vals, 0.05)), q95=float(np.quantile(vals, 0.95)))
            log(n, 'quire-split', rep[f'quire_split_{n}'])
            lo = {}
            for qi, q in enumerate(allq):
                qs = {qq: ('E' if qq in Eq else 'O') for qq in allq if qq != q}
                H = build(n, G['RECS'], qset=qs); rng = np.random.default_rng([S_DESC, ni, 2, qi])
                eE = full_excess(H['E'], H['E'].ctx, H['E'].isP, 2000, rng)[0]; eO = full_excess(H['O'], H['O'].ctx, H['O'].isP, 2000, rng)[0]
                lo[q] = dict(half='E' if q in Eq else 'O', Delta_without=eE - eO, exc_E=eE, exc_O=eO)
            rep[f'loqo_{n}'] = lo; log(n, 'LOQO', {q: round(v['Delta_without'], 4) for q, v in lo.items()})
    json.dump(rep, open(os.path.join(OUT, 'C152_real.json'), 'w'), indent=1, default=float)

if __name__ == '__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
    {'precheck': stage_precheck, 'gates': stage_gates, 'real': stage_real}[sys.argv[1]]()
