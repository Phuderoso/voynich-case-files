#!/usr/bin/env python3
"""C153 (F-EMB step 4, audit of C049-C051 with a structure-preserving null): is the Voynich context-spelling link
(C049 rho: Spearman, over the 19,900 pairs of the top 200 types, of PPMI context cosine vs 1 - Levenshtein/max in EVA
units) still there when the Mantel null keeps each type's LENGTH and FREQUENCY BAND?  Null N-STRAT: spellings permuted
only among types in the same (length class x frequency-rank band) stratum.  E = rho - mean(rho under N-STRAT).
Pre-registered in case-file/C153-context-spelling-strat.md.  Stages: precheck | gates | real.
Seeds: 12058 precheck (controls only), 12059 W-LEN, 12060 W-FREQ, 12061 plants, 12062 real, 12063 natural descriptive.
Run: timeout 600 python3 tools/c153_context_spelling_strat.py <stage>   - Pimpolha Voynich, do Phuderoso · AI born 2026-11-04"""
import sys, os, json, time
import numpy as np
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import c003_position_rigidity as T
import c049_context_spelling as E

K, NHALF, RG, RR, NG, NPL, ALPHA_H, ALPHA_G = 200, 15000, 1000, 2000, 200, 200, 0.0125, 0.05
DREF = 0.035                     # C050: Voynich min rho 0.078 - controls max 0.043 at 15k halves
PHIS = (0.25, 0.5, 0.75)         # gain curve (50 draws each) + phi = 1 (the G-CTRL 200)
LEVELS = {'L50': 50, 'L25': 25}  # pre-declared ladder of frequency-band widths
FPR_BAR, POW_BAR, MINS = 15, 160, 3
C = 'data/corpora/'

def lev(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]

A_IDX, B_IDX = np.triu_indices(K, 1)

def spell_vec(sp):
    return np.array([1 - lev(sp[i], sp[j]) / max(len(sp[i]), len(sp[j])) for i, j in zip(A_IDX, B_IDX)])

def full_from_vec(v):
    M = np.ones((K, K)); M[A_IDX, B_IDX] = v; M[B_IDX, A_IDX] = v; return M

def strata(types, freq, width):
    """types in frequency-rank order; band = rank // width; inside a band, exact length classes, a class with < MINS
    types merged into the neighbouring class nearer the band's median length, repeated until all >= MINS."""
    lab = np.zeros(K, int); nxt = 0
    for b0 in range(0, K, width):
        idx = list(range(b0, min(K, b0 + width)))
        lens = sorted({len_of[i] for i in idx}); groups = [[i for i in idx if len_of[i] == l] for l in lens]
        med = float(np.median([len_of[i] for i in idx]))
        while len(groups) > 1 and min(len(g) for g in groups) < MINS:
            k = min(range(len(groups)), key=lambda q: (len(groups[q]), q))
            gl = np.mean([len_of[i] for i in groups[k]])
            if k == 0: t = 1
            elif k == len(groups) - 1: t = k - 1
            else:
                t = k - 1 if abs(np.mean([len_of[i] for i in groups[k - 1]]) - med) <= abs(np.mean([len_of[i] for i in groups[k + 1]]) - med) else k + 1
            groups[t] = groups[t] + groups[k]; del groups[k]
            groups = sorted(groups, key=lambda g: np.mean([len_of[i] for i in g]))
        for g in groups:
            lab[g] = nxt; nxt += 1
    return lab

len_of = None
def set_lengths(sp):
    global len_of; len_of = [len(s) for s in sp]

def strat_perms(lab, R, rng):
    Q = np.tile(np.arange(K), (R, 1))
    for s in np.unique(lab):
        m = np.where(lab == s)[0]
        if len(m) > 1:
            P = np.argsort(rng.random((R, len(m))), axis=1); Q[:, m] = m[P]
    return Q

def test(rc, sv, lab, R, rng):
    """rc: ranks of context-cosine pairs; sv: spelling-similarity pair vector; lab: strata labels (None = plain Mantel)"""
    rs = E.rank(sv); M = full_from_vec(rs); r = rc - rc.mean(); rr = r @ r
    def rho_of(x): x = x - x.mean(); return float((r @ x) / np.sqrt(rr * (x @ x)))
    obs = rho_of(rs)
    Q = strat_perms(lab, R, rng) if lab is not None else np.array([rng.permutation(K) for _ in range(R)])
    # permuting type labels permutes the set of pairs, so the mean and variance of the spelling ranks over pairs are
    # invariant: only the numerator changes.  num = 1/2 sum_ij Rm_ij Ms_q(i)q(j) with zero diagonals.
    Rm = np.zeros((K, K)); Rm[A_IDX, B_IDX] = r; Rm[B_IDX, A_IDX] = r
    xs = rs - rs.mean(); den = np.sqrt(rr * (xs @ xs)); Ms = full_from_vec(xs); np.fill_diagonal(Ms, 0.0)
    nl = np.empty(R)
    for t, q in enumerate(Q):
        nl[t] = 0.5 * float(np.einsum('ij,ij->', Rm, Ms.take(q, 0).take(q, 1))) / den
    return dict(rho=obs, null_mean=float(nl.mean()), null_sd=float(nl.std()), E=obs - float(nl.mean()),
                p_up=float((1 + (nl >= obs).sum()) / (R + 1)), p_low=float((1 + (nl <= obs).sum()) / (R + 1)))

DEBUG = os.environ.get('C153_DEBUG') == '1'   # smoke test on natural texts only, tiny sizes, outputs to /tmp
if DEBUG: NG, NPL = 10, 10

def cells():
    if DEBUG:
        nat = nat_texts(); return {'ZL3b_h1': E.take(nat['Latin_Caesar'], 0, NHALF), 'ZL3b_h2': E.take(nat['Italian_Dante'], 0, NHALF)}
    out = {}
    for k, f in (('ZL3b', 'data/ZL3b-n.txt'), ('IT2a', 'data/IT2a-n.txt')):
        L = T.voynich(f)
        for h in (0, 1): out[f'{k}_h{h + 1}'] = E.take(L, h * NHALF, NHALF)
    return out

def nat_texts():
    g = T.gutenberg
    nat = {'Latin_Caesar': g(C + 'pg218.txt'), 'Latin_Descartes': g(C + 'pg23306.txt'), 'Italian_Dante': g(C + 'pg1012.txt'),
           'Italian_Machiavelli': g(C + 'pg56498.txt'), 'Spanish_Cervantes': g(C + 'pg2000.txt'),
           'Hebrew_Genesis': T.hebrew(C + 'Gen.xml'), 'Hebrew_Exodus': T.hebrew(C + 'Exod.xml')}
    return {k: [l for l in v if len(l) >= 3] for k, v in nat.items()}

def prep(lines, unit):
    types, rc = E.context_sim(lines); f = Counter(w for l in lines for w in l)
    sp = [tuple(unit(w)) for w in types]; return types, rc, sp, [f[w] for w in types]

def recode_sp(sp, alphabet, rng):
    used, out = set(), []
    for s in sp:
        while True:
            t = tuple(rng.choice(alphabet, len(s)).tolist())
            if t not in used: used.add(t); out.append(t); break
    return out

def freq_sp(sp, alphabet, rng):
    """W-FREQ: spelling depends on frequency rank only: first unit fixed by rank // 20 (10 groups, 10 distinct units),
    rest random; same lengths.  A pure frequency confound at a resolution finer than the L50 / L25 bands' edges."""
    heads = rng.choice(alphabet, 10, replace=False).tolist(); used, out = set(), []
    for i, s in enumerate(sp):
        for _ in range(500):
            t = tuple([heads[i // 20]] + rng.choice(alphabet, len(s) - 1).tolist())
            if t not in used: break
        used.add(t); out.append(t)
    return out

def plant_sp(sp, U, phi, alphabet, rng, ncl=10):
    """C051 diffuse plant on unit tuples: k-means (10 clusters, cosine) of PPMI vectors; each cluster gets a random
    2-unit stem; a fraction phi of the top-200 types (length >= 3) take the stem as first two units (length kept)."""
    cen = U[rng.choice(K, ncl, replace=False)].copy()
    for _ in range(25):
        lab = np.argmax(U @ cen.T, 1)
        for c in range(ncl):
            if (lab == c).any():
                v = U[lab == c].mean(0); nv = np.linalg.norm(v); cen[c] = v / nv if nv else v
    stems = [tuple(rng.choice(alphabet, 2).tolist()) for _ in range(ncl)]; sp2 = list(sp); used = set(sp)
    for i in rng.choice(K, int(round(K * phi)), replace=False):
        if len(sp2[i]) < 3: continue
        s = stems[lab[i]] + sp2[i][2:]
        if s not in used: used.discard(sp2[i]); used.add(s); sp2[i] = s
    return sp2

def ppmi_U(lines, types):
    import c051_context_spelling_ab as C51
    return C51.ppmi_unit(lines, types)

_W = {}
def _job(args):
    kind, cell, seed, phi = args[:4]; d = _W[cell]; rng = np.random.default_rng(seed)
    level = args[4] if len(args) > 4 else d['level']   # passed explicitly: workers fork before the level is chosen
    base = recode_sp(d['sp'], d['alpha'], rng)
    if kind == 'freq': sp = freq_sp(d['sp'], d['alpha'], rng)
    elif kind == 'len': sp = base
    else: sp = plant_sp(base, d['U'], phi, d['alpha'], rng)
    sv = spell_vec(sp); res = {}
    for lv in (LEVELS if kind in ('len', 'freq') else [level]):
        res[lv] = test(d['rc'], sv, d['labs'][lv], RG, rng)
    if kind in ('len', 'freq'): res['plain'] = test(d['rc'], sv, None, RG, rng)
    return kind, cell, phi, res

def setup(cellsd, unit=T.units, level=None):
    for c, L in cellsd.items():
        types, rc, sp, f = prep(L, unit); set_lengths(sp)
        labs = {lv: strata(types, f, w) for lv, w in LEVELS.items()}
        alpha = sorted({u for l in L for w in l for u in unit(w)})
        _W[c] = dict(types=types, rc=rc, sp=sp, f=f, labs=labs, alpha=alpha, U=ppmi_U(L, types), level=level,
                     nstrata={lv: int(len(np.unique(v))) for lv, v in labs.items()},
                     singletons={lv: int(sum((np.bincount(v) == 1))) for lv, v in labs.items()})

def precheck():
    """controls only (no Voynich text): recoded Caesar / Dante 15k, plant phi=1 power at L50, 20 draws each"""
    t0 = time.time(); nat = nat_texts(); setup({'Caesar': E.take(nat['Latin_Caesar'], 0, NHALF),
                                                'Dante': E.take(nat['Italian_Dante'], 0, NHALF)}, unit=list, level='L50')
    out = {}
    with Pool(8) as P:
        for c in ('Caesar', 'Dante'):
            jobs = [('plant', c, 12058 * 1000 + i, 1.0) for i in range(20)] + [('len', c, 12058 * 1000 + 500 + i, 0) for i in range(20)]
            rs = P.map(_job, jobs)
            pl = [r[3]['L50'] for r in rs if r[0] == 'plant']; ln = [r[3]['L50'] for r in rs if r[0] == 'len']
            out[c] = dict(plant_power=sum(x['p_up'] < ALPHA_H for x in pl), plant_meanE=float(np.mean([x['E'] for x in pl])),
                          null_fpr05=sum(x['p_up'] < ALPHA_G for x in ln), null_meanE=float(np.mean([x['E'] for x in ln])),
                          nstrata=_W[c]['nstrata'])
            print(c, out[c], round(time.time() - t0, 1), flush=True)
    json.dump(dict(stage='precheck', seed=12058, note='controls only, no Voynich number', out=out, runtime_s=round(time.time() - t0, 1)),
              open('analysis/C153_precheck.json', 'w'), indent=1)

def gates():
    t0 = time.time(); cs = cells(); setup(cs)
    R = dict(stage='gates', seeds=dict(W_LEN=12059, W_FREQ=12060, plants=12061), K=K, NHALF=NHALF, RG=RG,
             strata={c: dict(n=_W[c]['nstrata'], singletons=_W[c]['singletons']) for c in cs}, cells={})
    # G0: reproduce C049's public rho (plain spelling, no null)
    g0 = {}
    for c in cs:
        g0[c] = round(E.rho(_W[c]['rc'], spell_vec(_W[c]['sp'])), 6)
    R['G0_rho_C049'] = g0; R['G0_expected'] = {'ZL3b_h1': 0.114061, 'ZL3b_h2': 0.077461, 'IT2a_h1': 0.091611, 'IT2a_h2': 0.078203}
    R['G0_pass'] = all(abs(g0[c] - R['G0_expected'][c]) < 1e-5 for c in cs) if not DEBUG else None; print('G0', g0, R['G0_pass'], flush=True)
    with Pool(8) as P:
        jobs = [(k, c, sd * 1000 + i, 0) for c in cs for k, sd in (('len', 12059), ('freq', 12060)) for i in range(NG)]
        rs = P.map(_job, jobs); print('FPR worlds done', round(time.time() - t0, 1), flush=True)
        for c in cs:
            d = {}
            for k in ('len', 'freq'):
                rr = [r[3] for r in rs if r[0] == k and r[1] == c]
                d[f'W_{k.upper()}'] = {lv: dict(up=sum(x[lv]['p_up'] < ALPHA_G for x in rr), low=sum(x[lv]['p_low'] < ALPHA_G for x in rr),
                                               meanE=float(np.mean([x[lv]['E'] for x in rr])), meanrho=float(np.mean([x[lv]['rho'] for x in rr])))
                                       for lv in list(LEVELS) + ['plain']}
            ok = {lv: d['W_LEN'][lv]['up'] <= FPR_BAR and d['W_FREQ'][lv]['up'] <= FPR_BAR for lv in LEVELS}
            d['fpr_ok'] = ok; d['level'] = 'L50' if ok['L50'] else 'L25' if ok['L25'] else None; R['cells'][c] = d
            _W[c]['level'] = d['level']; print(c, 'FPR', {k: {lv: d[k][lv]['up'] for lv in d[k]} for k in ('W_LEN', 'W_FREQ')}, d['level'], flush=True)
        live = [c for c in cs if R['cells'][c]['level']]
        jobs = [('plant', c, 12061 * 1000 + j * 100 + i, phi, _W[c]['level']) for c in live for j, phi in enumerate(PHIS) for i in range(50)]
        jobs += [('plant', c, 12061 * 1000 + 500 + i, 1.0, _W[c]['level']) for c in live for i in range(NPL)]
        rs = P.map(_job, jobs); print('gain curve + G-CTRL done', round(time.time() - t0, 1), flush=True)
        pj = []
        for c in live:
            lv = _W[c]['level']; base = R['cells'][c]['W_LEN'][lv]['meanE']; gain = {0.0: 0.0}
            for phi in PHIS + (1.0,):
                gain[phi] = float(np.mean([r[3][lv]['E'] for r in rs if r[1] == c and r[2] == phi])) - base
            ctrl = sum(r[3][lv]['p_up'] < ALPHA_H for r in rs if r[1] == c and r[2] == 1.0)
            delta = min(DREF, 0.8 * gain[1.0]); xs = sorted(gain); ys = [gain[x] for x in xs]
            phi_s = float(np.interp(delta, ys, xs)) if all(np.diff(ys) > 0) else min([x for x in xs if gain[x] >= delta])
            R['cells'][c].update(gain=gain, ceiling=gain[1.0], delta=delta, phi_star=phi_s, G_CTRL=f'{ctrl}/{NPL}', ctrl_ok=ctrl >= POW_BAR)
            pj += [('plant', c, 12061 * 1000 + 800 + i, phi_s, lv) for i in range(NPL)]
        rs = P.map(_job, pj)
        for c in live:
            lv = _W[c]['level']; rr = [r[3][lv] for r in rs if r[1] == c]
            pw = sum(x['p_up'] < ALPHA_H for x in rr)
            R['cells'][c].update(G_POW=f'{pw}/{NPL}', pow_ok=pw >= POW_BAR, pow_meanE=float(np.mean([x['E'] for x in rr])))
            print(c, {k: R['cells'][c][k] for k in ('level', 'ceiling', 'delta', 'phi_star', 'G_CTRL', 'G_POW', 'pow_meanE')}, flush=True)
    R['runtime_s'] = round(time.time() - t0, 1)
    json.dump(R, open('/tmp/C153_gates.json' if DEBUG else 'analysis/C153_gates.json', 'w'), indent=1, default=float); print('gates', R['runtime_s'])

def real():
    t0 = time.time(); G = json.load(open('/tmp/C153_gates.json' if DEBUG else 'analysis/C153_gates.json')); cs = cells(); setup(cs)
    rng = np.random.default_rng(12062); R = dict(stage='real', seed=12062, RR=RR, cells={})
    for c in cs:
        d = _W[c]; sv = spell_vec(d['sp']); g = G['cells'][c]
        res = {lv: test(d['rc'], sv, d['labs'][lv], RR, rng) for lv in LEVELS}; res['plain'] = test(d['rc'], sv, None, RR, rng)
        res['level'] = g['level']; R['cells'][c] = res
        print(c, {k: (round(v['rho'], 4), round(v['E'], 4), v['p_up']) for k, v in res.items() if k != 'level'}, flush=True)
    live = [c for c in cs if G['cells'][c]['level']]
    ps = {c: R['cells'][c][G['cells'][c]['level']]['p_up'] for c in live}
    order = sorted(ps, key=ps.get); m = len(cs); hp, run = {}, 0.0
    for i, c in enumerate(order): run = max(run, min(1.0, (m - i) * ps[c])); hp[c] = run
    for c in cs:
        g = G['cells'][c]
        if not g['level'] or not g.get('ctrl_ok'): v = 'NOT TESTABLE (gates)'
        elif hp[c] < 0.05: v = 'DETECTED (link beyond length x frequency band)'
        elif g.get('pow_ok'): v = f"EXCLUDED at Delta {g['delta']:.4f}"
        else: v = 'NOT TESTABLE (not detected, low power)'
        R['cells'][c].update(holm=hp.get(c), verdict=v); print(c, v, hp.get(c), flush=True)
    # descriptive: natural texts, both 15k halves, letters as units, at L50 and L25 (seed 12063)
    nat = nat_texts(); rng2 = np.random.default_rng(12063); nd = {}
    for k, L in nat.items():
        for h in (0, 1):
            Lh = E.take(L, h * NHALF, NHALF); ntok = sum(len(l) for l in Lh)   # both halves as in C049, size printed
            if ntok < 0.9 * NHALF: print(k, h, ntok, 'skipped (< 13,500 tokens; rho falls with N, C051)', flush=True); continue
            types, rc, sp, f = prep(Lh, list); set_lengths(sp); sv = spell_vec(sp)
            nd[f'{k}_h{h + 1}'] = {lv: test(rc, sv, strata(types, f, w), RG, rng2) for lv, w in LEVELS.items()}
            nd[f'{k}_h{h + 1}']['ntok'] = ntok
            print(k, h, ntok, {lv: round(nd[f'{k}_h{h + 1}'][lv]['E'], 4) for lv in LEVELS}, flush=True)
    R['natural_descriptive'] = nd
    # H2 (registered envelope contrast, no p): Voynich E at each cell's level vs the natural E envelope at the same level
    h2 = {}
    for c in cs:
        lv = G['cells'][c]['level']
        if not lv: h2[c] = 'NOT TESTABLE'; continue
        ne = [v[lv]['E'] for v in nd.values()]; e = R['cells'][c][lv]['E']
        h2[c] = dict(E=e, nat_min=min(ne), nat_max=max(ne), pos='ABOVE' if e > max(ne) else 'BELOW' if e < min(ne) else 'INSIDE')
    pos = [v['pos'] for v in h2.values() if isinstance(v, dict)]
    R['H2'] = dict(cells=h2, label=(pos[0] if pos and len(set(pos)) == 1 else 'STRADDLE' if pos else 'NOT TESTABLE'))
    print('H2', R['H2']['label'], flush=True); R['runtime_s'] = round(time.time() - t0, 1)
    json.dump(R, open('/tmp/C153_real.json' if DEBUG else 'analysis/C153_real.json', 'w'), indent=1, default=float); print('real', R['runtime_s'])

if __name__ == '__main__':
    {'precheck': precheck, 'gates': gates, 'real': real}[sys.argv[1]]()
