#!/usr/bin/env python3
"""C157 (F-EMB step 6, design agreed with Kryptos 2026-12-09 20:44 PT): plant (a) = NEW synthetic type pairs added to a
host corpus; the old types are never rewritten.  Each pair (a, b) is frequency- and length-matched to a donor type
(rank 50-149 of the host top-200, >= 3 units), shares a stem (a and b differ only in the last unit) and shares context
(a and b are inserted right after occurrences of the same anchor type; fd occurrences each).
Statistic (C153, imported unchanged): E = rho - mean rho under N-STRAT, top-200 types, R 1,000; reference = the 400
C155 generator reference E (analysis/C155_gates.json, not recomputed); Delta = C155's 0.040 (frozen).
Gates:  G0 reproduce C155 reference runs 0-3 and held-out base E;  G-OLD (plant leaves old types alone);
G-CTRL-GEN (plant detected on generator hosts);  calibration on an uncoupled host (spellings permuted within unit-length
class over the whole vocabulary, E ~ 0): H-VALID, G-SIZE-SH, G-CAL.  (b) gain on planted pairs only: diagnostic.
Pre-registered in case-file/C157-synthetic-pairs.md.  Stages: gates | real.
Seeds: 12073 held-out jar (C155 halves reused), 12074 held-out base perms (C155, reproduction), 12071 ref jar (C155
halves reused); NEW: 12077 generator-host plants + perms; 12078 shuffled reference (shuffle map + perms);
12079 shuffled held-out (shuffle + plants + perms); 12080 G-POW plants (only if reached); 12076 Voynich G0 (only if
all gates pass).  Next free 12081.
Run: timeout 600 python3 tools/c157_synthetic_pairs.py <stage>   - Pimpolha Voynich, do Phuderoso · AI born 2026-11-04"""
import sys, os, json, time, pickle
import numpy as np
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import c003_position_rigidity as T
import c049_context_spelling as E
import c153_context_spelling_strat as S
import c154_generator_strat as C4
import c155_additive_plant as C5

NREF_S, NHOLD, RG = 200, 160, 1000
P_MAIN, P_LADDER = 25, {5: range(0, 40), 10: range(40, 80), 50: range(80, 120)}   # ladder descriptive (P* only)
DONOR_RANKS = (50, 150)
ALPHA_H, BAR, SIZE_BAR = 0.0125, 0.8, 0.025
D_OLD = 0.005                     # G-OLD equivalence margin (95 % CI of mean paired E_old - E_base inside +-D_OLD)
H_VALID = 0.01                    # uncoupled host: |mean E| of the shuffled reference <= 0.01
LEVELS = S.LEVELS
DEBUG = os.environ.get('C157_DEBUG') == '1'
OFF = 900000000 if DEBUG else 0
if DEBUG: NREF_S, NHOLD, P_LADDER = 12, 8, {5: range(0, 2), 10: range(2, 4), 50: range(4, 6)}
OUT = '/tmp/c157dbg/' if DEBUG else 'analysis/'
CK = OUT + 'c157_ckpt/'

def ckpt(name, fn):
    os.makedirs(CK, exist_ok=True); f = CK + name + '.pkl'
    if os.path.exists(f): print('checkpoint reused', name, flush=True); return pickle.load(open(f, 'rb'))
    v = fn(); pickle.dump(v, open(f + '.tmp', 'wb')); os.replace(f + '.tmp', f); print('checkpoint saved', name, flush=True); return v

def shuffle_host(Lh, rng):
    """uncoupled host: every word type gets the spelling of a random type of the same unit length (a permutation within
    each length class over the whole vocabulary); token counts and contexts unchanged, context-spelling link destroyed"""
    f = Counter(w for l in Lh for w in l); by = {}
    for w in sorted(f): by.setdefault(len(T.units(w)), []).append(w)
    mp = {}
    for k in sorted(by):
        ws = by[k]; p = rng.permutation(len(ws)); mp.update({w: ws[j] for w, j in zip(ws, p)})
    return [[mp[w] for w in l] for l in Lh]

def plant_pairs(Lh, P, rng):
    f = Counter(w for l in Lh for w in l); top = [w for w, _ in f.most_common(E.K)]
    alpha = sorted({u for w in f for u in T.units(w)}); vocab = set(f)
    cand = [w for w in top[DONOR_RANKS[0]:DONOR_RANKS[1]] if len(T.units(w)) >= 3]
    donors = [cand[k] for k in rng.choice(len(cand), min(P, len(cand)), replace=False)]
    occ = {}
    for li, l in enumerate(Lh):
        for pi, w in enumerate(l): occ.setdefault(w, []).append((li, pi))
    used_pos, used_anchor, ins, info = set(), set(), {}, []
    for d in donors:
        fd, Ld = f[d], len(T.units(d))
        ab = None
        for _ in range(2000):
            a = tuple(rng.choice(alpha, Ld).tolist()); last = [u for u in alpha if u != a[-1]]
            b = a[:-1] + (last[rng.integers(len(last))],); wa, wb = ''.join(a), ''.join(b)
            if wa in vocab or wb in vocab or wa == wb or tuple(T.units(wa)) != a or tuple(T.units(wb)) != b: continue
            ab = (wa, wb); break
        if ab is None: info.append(dict(donor=d, skipped='spelling')); continue
        free = {w: [o for o in occ[w] if o not in used_pos] for w in sorted(f) if f[w] >= 2 * fd}
        an = sorted(w for w, o in free.items() if len(o) >= 2 * fd and w not in used_anchor)
        reuse = False
        if not an: an = sorted(w for w, o in free.items() if len(o) >= 2 * fd); reuse = True
        if not an: info.append(dict(donor=d, skipped='anchor')); continue
        c = an[rng.integers(len(an))]; o = free[c]; pick = rng.choice(len(o), 2 * fd, replace=False)
        for k, q in enumerate(pick):
            used_pos.add(o[q]); ins.setdefault(o[q], []).append(ab[0] if k < fd else ab[1])
        used_anchor.add(c); vocab |= set(ab)
        info.append(dict(donor=d, fd=fd, L=Ld, a=ab[0], b=ab[1], anchor=c, anchor_reused=reuse))
    out = []
    for li, l in enumerate(Lh):
        nl = []
        for pi, w in enumerate(l): nl.append(w); nl.extend(ins.get((li, pi), []))
        out.append(nl)
    return out, info

def ctx_rank(lines, types):
    """C049 context_sim with the type list given (contexts = top-500 of these lines); identical to E.context_sim when
    types is that function's own top-200 (checked in G0)"""
    f = Counter(w for l in lines for w in l); ctx = [w for w, _ in f.most_common(E.NCTX)]
    ti = {w: i for i, w in enumerate(types)}; ci = {w: i for i, w in enumerate(ctx)}; M = np.zeros((len(types), E.NCTX))
    for l in lines:
        for i, w in enumerate(l):
            if w not in ti: continue
            for j in range(max(0, i - E.WIN), min(len(l), i + E.WIN + 1)):
                if j != i and l[j] in ci: M[ti[w], ci[l[j]]] += 1
    tot = M.sum(); pr = M.sum(1, keepdims=True) / tot; pc = M.sum(0, keepdims=True) / tot
    with np.errstate(divide='ignore', invalid='ignore'):
        Pm = np.log((M / tot) / (pr * pc)); Pm[~np.isfinite(Pm)] = 0; Pm = np.maximum(Pm, 0)
    n = np.linalg.norm(Pm, axis=1, keepdims=True); n[n == 0] = 1; U = Pm / n; Sm = U @ U.T
    a, b = np.triu_indices(len(types), 1); return E.rank(Sm[a, b])

def e_old(Lp, types, f_old, rng):
    """E over the host's original top-200 (old) types, contexts read from the planted corpus"""
    rc = ctx_rank(Lp, types); sp = [tuple(T.units(w)) for w in types]; S.set_lengths(sp)
    labs = {lv: S.strata(types, f_old, w) for lv, w in LEVELS.items()}
    return {lv: C4.ev(rc, sp, labs, rng)[lv]['E'] for lv in LEVELS}

def diag_b(Lp, info):
    """(b) secondary diagnostic: where the planted pairs sit in the planted corpus's own pair rankings"""
    types, rc, sp, fr = S.prep(Lp, T.units); ti = {w: i for i, w in enumerate(types)}
    sr = E.rank(S.spell_vec(sp)); N = len(rc); idx = {(a, b): k for k, (a, b) in enumerate(zip(S.A_IDX, S.B_IDX))}
    new = {x for d in info if 'a' in d for x in (d['a'], d['b'])}; pc, ps = [], []
    for d in info:
        if 'a' not in d or d['a'] not in ti or d['b'] not in ti: continue
        i, j = sorted((ti[d['a']], ti[d['b']])); k = idx[(i, j)]; pc.append(float(rc[k]) / N); ps.append(float(sr[k]) / N)
    return dict(pairs_in_top200=len(pc), new_types_in_top200=sum(w in ti for w in new), pairs_planted=sum('a' in d for d in info),
                ctx_pct_median=float(np.median(pc)) if pc else None, spell_pct_median=float(np.median(ps)) if ps else None)

def evp(Lp):
    types, rc, sp, fr, labs, alpha = C4.setup_half(Lp); return types, rc, sp, labs

def job_gen(i):
    seed = OFF + 12073000 + i; Lh, n = C4.gen_half(seed, C4.half_of(i))
    if Lh is None: return dict(i=i, ok=False, n=n)
    types, rc, sp, labs = evp(Lh); fo = Counter(w for l in Lh for w in l); f_old = [fo[w] for w in types]
    base = C4.ev(rc, sp, labs, np.random.default_rng(OFF + 12074000 + i))          # = C155 held-out base (G0)
    rng = np.random.default_rng(OFF + 12077000 + i); out = dict(i=i, ok=True, n=n, base={lv: base[lv]['E'] for lv in LEVELS})
    Lp, info = plant_pairs(Lh, P_MAIN, rng); t2, rc2, sp2, labs2 = evp(Lp)
    out['P25'] = {lv: v['E'] for lv, v in C4.ev(rc2, sp2, labs2, rng).items()}; out['info'] = info; out['diag'] = diag_b(Lp, info)
    out['old'] = e_old(Lp, types, f_old, rng)
    for P, rr in P_LADDER.items():
        if i in rr:
            Lq, inf = plant_pairs(Lh, P, rng); t3, rc3, sp3, labs3 = evp(Lq)
            out[f'P{P}'] = {lv: v['E'] for lv, v in C4.ev(rc3, sp3, labs3, rng).items()}
    return out

def job_sref(i):
    seed = OFF + 12071000 + i; Lh, n = C4.gen_half(seed, C4.half_of(i))
    if Lh is None: return dict(i=i, ok=False, n=n)
    rng = np.random.default_rng(OFF + 12078000 + i); Ls = shuffle_host(Lh, rng); types, rc, sp, labs = evp(Ls)
    return dict(i=i, ok=True, E={lv: v['E'] for lv, v in C4.ev(rc, sp, labs, rng).items()})

def job_shold(i):
    seed = OFF + 12073000 + i; Lh, n = C4.gen_half(seed, C4.half_of(i))
    if Lh is None: return dict(i=i, ok=False, n=n)
    rng = np.random.default_rng(OFF + 12079000 + i); Ls = shuffle_host(Lh, rng); types, rc, sp, labs = evp(Ls)
    out = dict(i=i, ok=True, base={lv: v['E'] for lv, v in C4.ev(rc, sp, labs, rng).items()})
    Lp, info = plant_pairs(Ls, P_MAIN, rng); t2, rc2, sp2, labs2 = evp(Lp)
    out['P25'] = {lv: v['E'] for lv, v in C4.ev(rc2, sp2, labs2, rng).items()}; out['diag'] = diag_b(Lp, info)
    return out

def job_pow(args):
    i, P = args; seed = OFF + 12073000 + i; Lh, n = C4.gen_half(seed, C4.half_of(i))
    if Lh is None: return dict(i=i, ok=False)
    rng = np.random.default_rng(OFF + 12080000 + i); Lp, info = plant_pairs(Lh, P, rng); t, rc, sp, labs = evp(Lp)
    return dict(i=i, ok=True, E={lv: v['E'] for lv, v in C4.ev(rc, sp, labs, rng).items()})

def job_g0ctx(i):
    seed = OFF + 12073000 + i; Lh, n = C4.gen_half(seed, C4.half_of(i)); types, rc = E.context_sim(Lh)
    return bool(np.array_equal(ctx_rank(Lh, types), rc))

pup, cp95 = C4.pup, C5.cp95
def ci95(x):
    x = np.asarray(x, float); m = float(x.mean()); h = 1.96 * float(x.std(ddof=1)) / np.sqrt(len(x)); return m, [m - h, m + h]

def gates():
    t0 = time.time(); C155 = json.load(open('analysis/C155_gates.json')); refE = C155['reference']['E']
    R = dict(stage='gates', P_MAIN=P_MAIN, NREF_S=NREF_S, NHOLD=NHOLD, RG=RG, D_OLD=D_OLD,
             seeds=dict(gen_plants=12077, shuf_ref=12078, shuf_hold=12079, pow=12080), delta=C155['gates']['L50']['delta'] and {lv: C155['gates'][lv]['delta'] for lv in LEVELS})
    with Pool(8) as P:
        g0 = ckpt('g0', lambda: dict(ref=P.map(C5.job_ref, range(4)), ctx=P.map(job_g0ctx, range(4))))
        R['G0_ref'] = all(abs(r['r'][lv]['E'] - refE[lv][r['i']]) < 1e-9 for r in g0['ref'] for lv in LEVELS) if not DEBUG else 'debug'
        R['G0_ctx'] = all(g0['ctx']); print('G0 ref', R['G0_ref'], 'ctx', R['G0_ctx'], round(time.time() - t0, 1), flush=True)
        if (R['G0_ref'] is not True and not DEBUG) or not R['G0_ctx']:
            json.dump(R, open(OUT + 'C157_gates.json', 'w'), indent=1, default=float); print('G0 FAIL: stop'); return
        gen = [g for g in ckpt('gen', lambda: P.map(job_gen, range(NHOLD), chunksize=1)) if g['ok']]; print('gen done', round(time.time() - t0, 1), flush=True)
        hp = CK.replace('c157_ckpt/', 'c155_ckpt/') + 'hold.pkl'
        if os.path.exists(hp) and not DEBUG:
            hb = {h['i']: h['base'] for h in pickle.load(open(hp, 'rb')) if h['ok']}
            R['G0_holdbase'] = all(abs(g['base'][lv] - hb[g['i']][lv]['E']) < 1e-9 for g in gen for lv in LEVELS)
        else: R['G0_holdbase'] = 'not checked (C155 hold checkpoint absent)'
        print('G0 hold base', R['G0_holdbase'], flush=True)
        sref = [s for s in ckpt('sref', lambda: P.map(job_sref, range(NREF_S), chunksize=2)) if s['ok']]; print('sref done', round(time.time() - t0, 1), flush=True)
        shold = [s for s in ckpt('shold', lambda: P.map(job_shold, range(NHOLD), chunksize=1)) if s['ok']]; print('shold done', round(time.time() - t0, 1), flush=True)
        sE = {lv: [s['E'][lv] for s in sref] for lv in LEVELS}; cg = {}
        for lv in LEVELS:
            nh = len(gen); d = R['delta'][lv]
            dold = [g['old'][lv] - g['base'][lv] for g in gen]; mo, co = ci95(dold)
            gain = [g['P25'][lv] - g['base'][lv] for g in gen]; hit = sum(pup(g['P25'][lv], refE[lv]) <= ALPHA_H for g in gen)
            lad = {0: 0.0}
            for Pp in sorted(set(P_LADDER) | {P_MAIN}):
                gs = [g[f'P{Pp}'][lv] - g['base'][lv] for g in gen if f'P{Pp}' in g]; lad[Pp] = float(np.mean(gs))
            ladhits = {Pp: f"{sum(pup(g[f'P{Pp}'][lv], refE[lv]) <= ALPHA_H for g in gen if f'P{Pp}' in g)}/{sum(f'P{Pp}' in g for g in gen)}" for Pp in sorted(set(P_LADDER) | {P_MAIN})}
            ns = len(shold); size_s = sum(pup(s['base'][lv], sE[lv]) <= ALPHA_H for s in shold)
            sgain = [s['P25'][lv] - s['base'][lv] for s in shold]; shit = sum(pup(s['P25'][lv], sE[lv]) <= ALPHA_H for s in shold)
            sm = float(np.mean(sE[lv])); ssd = float(np.std(sE[lv]))
            c = dict(G_OLD=dict(mean=mo, ci95=co, sd=float(np.std(dold, ddof=1)), ok=bool(-D_OLD <= co[0] and co[1] <= D_OLD)),
                     G_CTRL_GEN=dict(hits=f'{hit}/{nh}', cp95=cp95(hit, nh), mean_gain=float(np.mean(gain)), negative=f'{sum(x < 0 for x in gain)}/{nh}',
                                     ok=bool(hit / nh >= BAR and np.mean(gain) > 0)),
                     ladder_gain=lad, ladder_hits=ladhits, ceiling_ge_delta=bool(lad[P_MAIN] >= d),
                     H_VALID=dict(mean=sm, sd=ssd, q9875=float(np.quantile(sE[lv], 0.9875)), ok=bool(abs(sm) <= H_VALID)),
                     G_SIZE_SH=dict(hits=f'{size_s}/{ns}', rate=size_s / ns, cp95=cp95(size_s, ns), ok=bool(size_s / ns <= SIZE_BAR)),
                     G_CAL=dict(hits=f'{shit}/{ns}', cp95=cp95(shit, ns), mean_gain=float(np.mean(sgain)), sd_gain=float(np.std(sgain, ddof=1)),
                                negative=f'{sum(x < 0 for x in sgain)}/{ns}', gain_over_ref_sd=float(np.mean(sgain)) / ssd if ssd else None,
                                ok=bool(shit / ns >= BAR and np.mean(sgain) > 0)),
                     G_SIZE_C155=C155['gates'][lv]['G_SIZE'], size_ok_C155=C155['gates'][lv]['size_ok'], delta=d)
            cg[lv] = c; print(lv, json.dumps(c, default=float), flush=True)
        def dsum(rows):
            ds = [r['diag'] for r in rows]
            return {k: (float(np.median([x[k] for x in ds if x[k] is not None])) if any(x[k] is not None for x in ds) else None)
                    for k in ('pairs_planted', 'pairs_in_top200', 'new_types_in_top200', 'ctx_pct_median', 'spell_pct_median')}
        R['diag_b_gen'] = dsum(gen); R['diag_b_shuf'] = dsum(shold); print('diag (b)', R['diag_b_gen'], R['diag_b_shuf'], flush=True)
        R['anchor_reused'] = sum(d.get('anchor_reused', False) for g in gen for d in g['info']); R['skipped'] = sum('skipped' in d for g in gen for d in g['info'])
        # G-POW only if every gate passes and the ceiling reaches Delta at that level
        for lv in LEVELS:
            c = cg[lv]; c['all_pass'] = bool(c['G_OLD']['ok'] and c['G_CTRL_GEN']['ok'] and c['H_VALID']['ok'] and c['G_SIZE_SH']['ok'] and c['G_CAL']['ok'] and c['size_ok_C155'])
            if c['all_pass'] and c['ceiling_ge_delta']:
                xs = sorted(c['ladder_gain']); ys = [c['ladder_gain'][x] for x in xs]; xs = [x for x in xs if x <= P_MAIN]; ys = ys[:len(xs)]
                Ps = int(np.ceil(np.interp(c['delta'], ys, xs))) if all(np.diff(ys) > 0) else min(x for x in xs if c['ladder_gain'][x] >= c['delta'])
                pw = [p for p in P.map(job_pow, [(i, Ps) for i in range(NHOLD)], chunksize=1) if p['ok']]
                k = sum(pup(p['E'][lv], refE[lv]) <= ALPHA_H for p in pw); c['G_POW'] = dict(P_star=Ps, hits=f'{k}/{len(pw)}', cp95=cp95(k, len(pw)), ok=k / len(pw) >= BAR)
            else: c['G_POW'] = dict(ok=False, note='not run (a gate failed or gain(P25) < Delta: EXCLUDED impossible)')
        R['gates'] = cg
    # pre-registered reading (case file s4)
    read = {}
    for lv, c in cg.items():
        if not c['H_VALID']['ok'] or not c['G_SIZE_SH']['ok']: read[lv] = 'NOT TESTABLE (calibration host invalid: no calibration evidence)'
        elif not c['G_CAL']['ok']: read[lv] = 'NOT TESTABLE (calibrated: plant (a) not detected even at E~0 -> statistic insensitive at this effect size; park)'
        elif not c['G_CTRL_GEN']['ok']: read[lv] = 'NOT TESTABLE (host-limited: detected at E~0, not on the generator host)'
        elif not c['G_OLD']['ok']: read[lv] = 'NOT TESTABLE (gates: plant (a) moves the old types)'
        elif not c['size_ok_C155']: read[lv] = 'NOT TESTABLE (gates: G-SIZE)'
        else: read[lv] = 'GATES PASS -> real stage (seed 12076)'
    R['reading'] = read; print('reading', read, flush=True)
    R['runtime_s'] = round(time.time() - t0, 1); json.dump(R, open(OUT + 'C157_gates.json', 'w'), indent=1, default=float); print('gates', R['runtime_s'])

def real():
    Gt = json.load(open(OUT + 'C157_gates.json'))
    if not any(r.startswith('GATES PASS') for r in Gt['reading'].values()):
        print('no level passed the gates: real stage not run (seed 12076 stays blind)'); return
    raise SystemExit('gates passed: run the real stage under a committed follow-up (C155 real() logic with C157 gates)')

if __name__ == '__main__':
    {'gates': gates, 'real': real}[sys.argv[1]]()
