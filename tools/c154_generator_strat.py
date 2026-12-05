#!/usr/bin/env python3
"""C154 (F-EMB step 5): does the Voynich context-spelling link under N-STRAT (C153 statistic E = rho - mean rho under
the (frequency band x length class) stratified Mantel null; rho = Spearman of PPMI context cosine vs 1 - Levenshtein/max
in EVA units over the top-200 types) EXCEED what the Timm-Schinner self-citation generator produces at matched size?
Reference: 120 generator runs (default conf.properties, 5,000 lines), one 15k-token half each (even run -> tokens 0-15k,
odd run -> 15k-30k), E at L50 and L25 (C153 code, imported unchanged, R 1,000).  Per Voynich cell (C153 level), rank
p_up = (1 + #{ref E >= Voynich E}) / (n_ref + 1); Holm over the 4 C153 cells, alpha 0.05.
Gates on 120 held-out generator runs: G-SIZE (unplanted held-out vs reference), G-CTRL (C051 diffuse plant phi = 1),
gain curve, Delta = min(0.035, 0.8 x ceiling), G-POW (fresh plants at phi*).  Secondary descriptive: the C083 65-cell
generator grid, 2 runs per cell (stage grid).  Pre-registered in case-file/C154-generator-strat.md.  Stages: gates | grid | real.
Seeds: 12064 Voynich E re-check perms; 12065 reference jar seeds (12065000+i); 12066 reference perms; 12067 held-out jar
seeds; 12068 held-out perms + gain/G-CTRL plants; 12069 G-POW plants; 12070 grid jar seeds + perms.  Next free 12071.
Run: timeout 600 python3 tools/c154_generator_strat.py <stage>   - Pimpolha Voynich, do Phuderoso · AI born 2026-11-04"""
import sys, os, json, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import c003_position_rigidity as T
import c049_context_spelling as E
import c153_context_spelling_strat as S
import c004_generator_sweep as G

NREF, NHOLD, RG, RR, NHALF, GLINES = 120, 120, 1000, 2000, 15000, 5000
ALPHA_H, DREF, PHIS, BAR = 0.0125, 0.035, (0.25, 0.5, 0.75), 96   # BAR = 0.8 x 120
NGS = 2                             # grid runs per cell (secondary, descriptive)
SIZE_BAR = 5                        # G-SIZE: held-out unplanted with p_up <= 0.0125, mean 1.5 if exchangeable
LEVELS = S.LEVELS
CELL_LEVEL = {'ZL3b_h1': 'L50', 'ZL3b_h2': 'L50', 'IT2a_h1': None, 'IT2a_h2': 'L25'}   # C153 gates (frozen)
DEBUG = os.environ.get('C154_DEBUG') == '1'
OFF = 0
if DEBUG: NREF, NHOLD, OFF = 16, 16, 900000000   # smoke test: jar seeds and perms OUTSIDE the registered blocks
OUT = '/tmp/' if DEBUG else 'analysis/'

def half_of(i): return i % 2

def gen_half(seed, h, cfg=None, need=2 * NHALF):
    L = G.generate(cfg or {'text.lines_to_create': GLINES}, seed); n = sum(map(len, L)) if L else 0
    if n < need: return None, n
    return E.take(L, h * NHALF, NHALF), n

def setup_half(Lh):
    types, rc, sp, f = S.prep(Lh, T.units); S.set_lengths(sp)
    labs = {lv: S.strata(types, f, w) for lv, w in LEVELS.items()}
    alpha = sorted({u for l in Lh for w in l for u in T.units(w)})
    return types, rc, sp, f, labs, alpha

def ev(rc, sp, labs, rng, R=RG, plain=False):
    sv = S.spell_vec(sp); out = {lv: S.test(rc, sv, labs[lv], R, rng) for lv in LEVELS}
    if plain: out['plain_rho'] = out['L50']['rho']
    return {lv: (dict(E=v['E'], rho=v['rho'], null_mean=v['null_mean']) if isinstance(v, dict) else v) for lv, v in out.items()}

def job_ref(i):
    seed = OFF + 12065000 + i; rng = np.random.default_rng(OFF + 12066000 + i); res = dict(i=i, seed=seed, half=half_of(i))
    L = G.generate({'text.lines_to_create': GLINES}, seed); n = sum(map(len, L)) if L else 0; res['n'] = n
    if n < 2 * NHALF: res['ok'] = False; return res
    for h in (0, 1):   # primary half = half_of(i); the other half is descriptive only
        types, rc, sp, f, labs, alpha = setup_half(E.take(L, h * NHALF, NHALF)); res[f'h{h + 1}'] = ev(rc, sp, labs, rng)
    res['ok'] = True; res['primary'] = res[f'h{half_of(i) + 1}']; return res

def job_hold(args):
    i, mode, phis = args          # mode 'gain' (unplanted + phi plants) or 'pow' (fresh plants at phi*)
    seed = OFF + 12067000 + i; Lh, n = gen_half(seed, half_of(i))
    if Lh is None: return dict(i=i, ok=False, n=n)
    types, rc, sp, f, labs, alpha = setup_half(Lh); U = S.ppmi_U(Lh, types)
    rng = np.random.default_rng(OFF + (12068000 if mode == 'gain' else 12069000) + i); out = dict(i=i, ok=True, n=n)
    if mode == 'gain':
        out['base'] = ev(rc, sp, labs, rng)
        for phi in phis: out[str(phi)] = ev(rc, S.plant_sp(sp, U, phi, alpha, rng), labs, rng)
    else:
        for lv, phi in phis.items(): out[lv] = dict(phi=phi, E=S.test(rc, S.spell_vec(S.plant_sp(sp, U, phi, alpha, rng)), labs[lv], RG, rng)['E'])
    return out

def job_grid(args):
    ci, cell, s = args; import c083_generator_grid as C83
    cfg = C83.tocfg(cell); seed = OFF + 12070000 + ci * 10 + s
    Lh, n = gen_half(seed, 0, cfg, need=NHALF)
    if Lh is None: return dict(ci=ci, s=s, ok=False, n=n)
    types, rc, sp, f, labs, alpha = setup_half(Lh)
    return dict(ci=ci, s=s, ok=True, n=n, r=ev(rc, sp, labs, np.random.default_rng(seed)))

def pup(x, ref): return (1 + sum(r >= x for r in ref)) / (len(ref) + 1)
def plow(x, ref): return (1 + sum(r <= x for r in ref)) / (len(ref) + 1)

def gates():
    t0 = time.time(); R = dict(stage='gates', seeds=dict(ref_jar=12065, ref_perm=12066, hold_jar=12067, hold_gain=12068, pow=12069, grid=12070),
                               NREF=NREF, NHOLD=NHOLD, RG=RG, GLINES=GLINES)
    with Pool(8) as P:
        ref = P.map(job_ref, range(NREF), chunksize=1); print('reference done', round(time.time() - t0, 1), flush=True)
        ok = [r for r in ref if r['ok']]; R['ref_usable'] = f'{len(ok)}/{NREF}'; R['ref_short'] = [(r['seed'], r['n']) for r in ref if not r['ok']]
        refE = {lv: [r['primary'][lv]['E'] for r in ok] for lv in LEVELS}
        R['reference'] = dict(E=refE, rho=[r['primary']['L50']['rho'] for r in ok], half=[r['half'] for r in ok],
                              other_half_E={lv: [r[f"h{2 - r['half']}"][lv]['E'] for r in ok] for lv in LEVELS},
                              null_mean={lv: [r['primary'][lv]['null_mean'] for r in ok] for lv in LEVELS})
        jobs = [(i, 'gain', ((PHIS[i // 30],) if i < 90 else ()) + (1.0,)) for i in range(NHOLD)]
        hold = [h for h in P.map(job_hold, jobs, chunksize=1) if h['ok']]; print('held-out done', round(time.time() - t0, 1), flush=True)
        R['hold_usable'] = f'{len(hold)}/{NHOLD}'; cg = {}
        for lv in LEVELS:
            size = sum(pup(h['base'][lv]['E'], refE[lv]) <= ALPHA_H for h in hold)
            gain = {0.0: 0.0}
            for phi in PHIS + (1.0,):
                hs = [h for h in hold if str(phi) in h]
                gain[phi] = float(np.mean([h[str(phi)][lv]['E'] - h['base'][lv]['E'] for h in hs]))
            hits = {str(phi): f"{sum(pup(h[str(phi)][lv]['E'], refE[lv]) <= ALPHA_H for h in hold if str(phi) in h)}/{sum(str(phi) in h for h in hold)}" for phi in PHIS + (1.0,)}
            ctrl = sum(pup(h['1.0'][lv]['E'], refE[lv]) <= ALPHA_H for h in hold)
            delta = min(DREF, 0.8 * gain[1.0]); xs = sorted(gain); ys = [gain[x] for x in xs]
            phis_ = float(np.interp(delta, ys, xs)) if all(np.diff(ys) > 0) else min([x for x in xs if gain[x] >= delta])
            cg[lv] = dict(G_SIZE=f'{size}/{len(hold)}', size_ok=size <= SIZE_BAR, gain=gain, ceiling=gain[1.0], hits_by_phi=hits,
                          G_CTRL=f'{ctrl}/{len(hold)}', ctrl_ok=ctrl >= BAR, delta=delta, phi_star=phis_)
            print(lv, cg[lv], flush=True)
        pw = [h for h in P.map(job_hold, [(i, 'pow', {lv: cg[lv]['phi_star'] for lv in LEVELS}) for i in range(NHOLD)], chunksize=1) if h['ok']]
        base = {h['i']: h['base'] for h in hold}
        for lv in LEVELS:
            c = sum(pup(h[lv]['E'], refE[lv]) <= ALPHA_H for h in pw)
            cg[lv].update(G_POW=f'{c}/{len(pw)}', pow_ok=c >= BAR, pow_mean_gain=float(np.mean([h[lv]['E'] - base[h['i']][lv]['E'] for h in pw if h['i'] in base])))
            print(lv, 'G-POW', cg[lv]['G_POW'], round(cg[lv]['pow_mean_gain'], 4), flush=True)
        R['gates'] = cg; print('gates done', round(time.time() - t0, 1), flush=True)
    R['ref_summary'] = {lv: dict(mean=float(np.mean(refE[lv])), sd=float(np.std(refE[lv])), min=min(refE[lv]), max=max(refE[lv]),
                                 q99=float(np.quantile(refE[lv], 0.99))) for lv in LEVELS}
    print('ref summary', R['ref_summary'], flush=True)
    R['runtime_s'] = round(time.time() - t0, 1); json.dump(R, open(OUT + 'C154_gates.json', 'w'), indent=1, default=float); print('gates', R['runtime_s'])

def grid():
    t0 = time.time(); R = json.load(open(OUT + 'C154_gates.json'))
    with Pool(8) as P:
        import c083_generator_grid as C83
        cells = C83.grid() if not DEBUG else C83.grid()[-2:]
        gr = P.map(job_grid, [(ci, c, s) for ci, c in enumerate(cells) for s in range(NGS)], chunksize=1)
        gd = {}
        for g in gr:
            d = gd.setdefault(g['ci'], dict(E={lv: [] for lv in LEVELS}, short=0))
            if g['ok']:
                for lv in LEVELS: d['E'][lv].append(g['r'][lv]['E'])
            else: d['short'] += 1
    R['grid'] = {ci: dict(meanE={lv: (float(np.mean(v['E'][lv])) if v['E'][lv] else None) for lv in LEVELS}, runs=len(v['E']['L50']), short=v['short']) for ci, v in gd.items()}
    print('grid done', round(time.time() - t0, 1), flush=True); R['grid_runtime_s'] = round(time.time() - t0, 1)
    json.dump(R, open(OUT + 'C154_gates.json', 'w'), indent=1, default=float)

def real():
    t0 = time.time(); Gt = json.load(open(OUT + 'C154_gates.json')); C153 = json.load(open('analysis/C153_real.json'))
    refE = Gt['reference']['E']
    if DEBUG: refE = {lv: np.random.default_rng(1).normal(0, 0.05, len(v)).tolist() for lv, v in refE.items()}   # smoke: noise, no information
    R = dict(stage='real', seed=12064, cells={})
    rng = np.random.default_rng(12064); g0 = {}
    exp_rho = {'ZL3b_h1': 0.114061, 'ZL3b_h2': 0.077461, 'IT2a_h1': 0.091611, 'IT2a_h2': 0.078203}
    for k, f in (('ZL3b', 'data/ZL3b-n.txt'), ('IT2a', 'data/IT2a-n.txt')):
        L = T.voynich(f)
        for h in (0, 1):
            c = f'{k}_h{h + 1}'; types, rc, sp, fr, labs, alpha = setup_half(E.take(L, h * NHALF, NHALF))
            r = ev(rc, sp, labs, rng, R=RR); pubE = {lv: C153['cells'][c][lv]['E'] for lv in LEVELS}
            g0[c] = dict(rho=round(r['L50']['rho'], 6), rho_ok=abs(r['L50']['rho'] - exp_rho[c]) < 1e-5,
                         E_fresh={lv: r[lv]['E'] for lv in LEVELS}, E_pub=pubE, E_ok=all(abs(r[lv]['E'] - pubE[lv]) <= 0.003 for lv in LEVELS))
    R['G0'] = g0; R['G0_pass'] = all(v['rho_ok'] and v['E_ok'] for v in g0.values()); print('G0', R['G0_pass'], g0, flush=True)
    if not R['G0_pass']: json.dump(R, open(OUT + 'C154_real.json', 'w'), indent=1, default=float); print('G0 FAIL: stop'); return
    ps = {}
    for c, lv in CELL_LEVEL.items():
        d = dict(level=lv, E_desc={l: g0[c]['E_pub'][l] for l in LEVELS})
        for l in LEVELS: d[f'pct_{l}'] = float(np.mean([x < g0[c]['E_pub'][l] for x in refE[l]]))
        if lv:
            e = g0[c]['E_pub'][lv]; d.update(E=e, p_up=pup(e, refE[lv]), p_low=plow(e, refE[lv]), ref_min=min(refE[lv]), ref_max=max(refE[lv]),
                                             env='ABOVE' if e > max(refE[lv]) else 'BELOW' if e < min(refE[lv]) else 'INSIDE',
                                             rho=g0[c]['rho'], rho_pct=float(np.mean([x < g0[c]['rho'] for x in Gt['reference']['rho']])))
            ps[c] = d['p_up']
        R['cells'][c] = d
    order = sorted(ps, key=ps.get); m = len(CELL_LEVEL); hp, run = {}, 0.0
    for i, c in enumerate(order): run = max(run, min(1.0, (m - i) * ps[c])); hp[c] = run
    for c, d in R['cells'].items():
        lv = d['level']; g = Gt['gates'][lv] if lv else None
        if not lv: v = 'NOT TESTABLE (C153 gates)'
        elif not (g['size_ok'] and g['ctrl_ok']): v = 'NOT TESTABLE (gates)'
        elif hp[c] <= 0.05: v = 'DETECTED (link exceeds the generator)'
        elif g['pow_ok']: v = f"EXCLUDED at Delta {g['delta']:.4f} (no excess of Delta over the generator)"
        else: v = 'NOT TESTABLE (not detected, low power)'
        d.update(holm=hp.get(c), verdict=v, flag='BELOW-GEN (p_low <= 0.0125)' if lv and d['p_low'] <= ALPHA_H else '')
        print(c, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in d.items() if k not in ('E_desc',)}, flush=True)
    labs_ = [d['verdict'].split(' (')[0] for d in R['cells'].values() if d['level']]
    R['case_label'] = labs_[0] if len(set(labs_)) == 1 else 'SPLIT'
    envs = [d['env'] for d in R['cells'].values() if d['level']]
    R['H2_envelope'] = envs[0] if len(set(envs)) == 1 else 'STRADDLE'
    grid = Gt['grid']; R['grid_desc'] = {}
    for c, d in R['cells'].items():
        if not d['level']: continue
        lv = d['level']; ms = [v['meanE'][lv] for v in grid.values() if v['meanE'][lv] is not None]
        R['grid_desc'][c] = dict(cells_with_meanE_ge_voynich=sum(x >= d['E'] for x in ms), cells=len(ms), grid_max=max(ms), grid_min=min(ms))
    print('case', R['case_label'], 'H2', R['H2_envelope'], R['grid_desc'], flush=True)
    R['runtime_s'] = round(time.time() - t0, 1); json.dump(R, open(OUT + 'C154_real.json', 'w'), indent=1, default=float); print('real', R['runtime_s'])

if __name__ == '__main__':
    {'gates': gates, 'grid': grid, 'real': real}[sys.argv[1]]()
