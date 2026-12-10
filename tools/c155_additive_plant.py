#!/usr/bin/env python3
"""C155 (F-EMB step 5, retry of C154): additive nearest-PPMI-neighbour stem plant validated on Timm-Schinner generator
hosts, Delta fixed by a pre-freeze location-shift power check on 400 reference runs, then the C154 comparison.
Statistic (C153, imported unchanged): E = rho - mean rho under N-STRAT (frequency band x length class), top-200 types,
Spearman of PPMI context cosine vs 1 - Levenshtein/max in EVA units, R 1,000 (generator) / 2,000 (Voynich G0).
Plant (NN): a fraction phi of the top-200 types with >= 3 units copy the first two units of their nearest PPMI neighbour
(cosine, among the top-200) when they differ; length kept, so strata unchanged; skipped if the new spelling collides.
Pre-registered in case-file/C155-additive-plant.md.  Stages: gates | real.
Seeds: 12071 ref jar (12071000+i); 12072 ref perms; 12073 held-out jar; 12074 held-out perms + gain/G-CTRL plants;
12075 G-POW plants; 12076 Voynich G0 perms.  Next free 12077.  11964-11965 (Kryptos) untouched.
Run: timeout 600 python3 tools/c155_additive_plant.py <stage>   - Pimpolha Voynich, do Phuderoso · AI born 2026-11-04"""
import sys, os, json, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import c003_position_rigidity as T
import c049_context_spelling as E
import c153_context_spelling_strat as S
import c154_generator_strat as C4

NREF, NHOLD, RG, RR, NHALF, GLINES = 400, 160, 1000, 2000, 15000, 5000
ALPHA_H, PHIS = 0.0125, (0.25, 0.5, 0.75)
BAR = 0.8                            # G-CTRL and G-POW detection rate
SIZE_BAR = 0.025                     # G-SIZE: held-out unplanted share with p_up <= 0.0125 must be <= 0.025 (2x nominal)
DGRID = [round(0.005 * k, 3) for k in range(1, 41)]   # Delta grid 0.005 ... 0.200
LEVELS = S.LEVELS
CELL_LEVEL = C4.CELL_LEVEL
DEBUG = os.environ.get('C155_DEBUG') == '1'
OFF = 0
if DEBUG: NREF, NHOLD, OFF = 16, 16, 900000000
OUT = '/tmp/' if DEBUG else 'analysis/'

def nn_plant(sp, U, phi, rng):
    K = len(sp); C = U @ U.T; np.fill_diagonal(C, -np.inf); nn = np.argmax(C, 1)
    sp2 = list(sp); used = set(sp); changed = 0
    for i in rng.choice(K, int(round(K * phi)), replace=False):
        j = nn[i]
        if len(sp2[i]) < 3 or len(sp[j]) < 2 or tuple(sp2[i][:2]) == tuple(sp[j][:2]): continue
        s = tuple(sp[j][:2]) + tuple(sp2[i][2:])
        if s not in used: used.discard(sp2[i]); used.add(s); sp2[i] = s; changed += 1
    return sp2, changed

def job_ref(i):
    seed = OFF + 12071000 + i; rng = np.random.default_rng(OFF + 12072000 + i); h = C4.half_of(i)
    Lh, n = C4.gen_half(seed, h)
    if Lh is None: return dict(i=i, ok=False, n=n)
    types, rc, sp, f, labs, alpha = C4.setup_half(Lh)
    return dict(i=i, ok=True, n=n, half=h, r=C4.ev(rc, sp, labs, rng))

def job_hold(args):
    i, mode, phis = args
    seed = OFF + 12073000 + i; Lh, n = C4.gen_half(seed, C4.half_of(i))
    if Lh is None: return dict(i=i, ok=False, n=n)
    types, rc, sp, f, labs, alpha = C4.setup_half(Lh); U = S.ppmi_U(Lh, types)
    rng = np.random.default_rng(OFF + (12074000 if mode == 'gain' else 12075000) + i); out = dict(i=i, ok=True, n=n)
    if mode == 'gain':
        out['base'] = C4.ev(rc, sp, labs, rng)
        for phi in phis:
            sp2, ch = nn_plant(sp, U, phi, rng); out[str(phi)] = C4.ev(rc, sp2, labs, rng); out[str(phi)]['changed'] = ch
    else:
        for lv, phi in phis.items():
            sp2, ch = nn_plant(sp, U, phi, rng); out[lv] = dict(phi=phi, changed=ch, E=S.test(rc, S.spell_vec(sp2), labs[lv], RG, rng)['E'])
    return out

def job_g0c154(i):   # reproduce C154 reference run i exactly (seeds 12065000+i / 12066000+i)
    return C4.job_ref(i)

pup, plow = C4.pup, C4.plow
def cp95(k, n):
    from scipy.stats import beta
    return [float(beta.ppf(0.025, k, n - k + 1)) if k else 0.0, float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0]

CKPT = OUT + 'c155_ckpt/'          # C156 amendment: per-stage checkpoints (no science change; jobs are seed-deterministic)
def ckpt(name, fn):
    import pickle
    os.makedirs(CKPT, exist_ok=True); f = CKPT + name + '.pkl'
    if os.path.exists(f):
        print('checkpoint reused', name, flush=True); return pickle.load(open(f, 'rb'))
    v = fn(); pickle.dump(v, open(f + '.tmp', 'wb')); os.replace(f + '.tmp', f); print('checkpoint saved', name, flush=True); return v

def gates():
    t0 = time.time(); R = dict(stage='gates', seeds=dict(ref_jar=12071, ref_perm=12072, hold_jar=12073, hold_gain=12074, pow=12075),
                               NREF=NREF, NHOLD=NHOLD, RG=RG, GLINES=GLINES)
    C154 = json.load(open('analysis/C154_gates.json'))
    with Pool(8) as P:
        g0 = P.map(job_g0c154, [0, 1, 2, 3], chunksize=1)
        R['G0_C154'] = [dict(i=r['i'], E_now={lv: r['primary'][lv]['E'] for lv in LEVELS}, E_pub={lv: C154['reference']['E'][lv][r['i']] for lv in LEVELS}) for r in g0]
        R['G0_C154_pass'] = all(abs(d['E_now'][lv] - d['E_pub'][lv]) < 1e-9 for d in R['G0_C154'] for lv in LEVELS)
        print('G0 C154 reproduce', R['G0_C154_pass'], flush=True)
        if not R['G0_C154_pass'] and not DEBUG:
            json.dump(R, open(OUT + 'C155_gates.json', 'w'), indent=1, default=float); print('G0 FAIL: stop'); return
        ref = ckpt('ref', lambda: P.map(job_ref, range(NREF), chunksize=2)); print('reference done', round(time.time() - t0, 1), flush=True)
        ok = [r for r in ref if r['ok']]; R['ref_usable'] = f'{len(ok)}/{NREF}'; R['ref_short'] = [(r['i'], r['n']) for r in ref if not r['ok']]
        refE = {lv: [r['r'][lv]['E'] for r in ok] for lv in LEVELS}
        R['reference'] = dict(E=refE, rho=[r['r']['L50']['rho'] for r in ok], half=[r['half'] for r in ok])
        q = NHOLD // 4
        jobs = [(i, 'gain', ((PHIS[i // q],) if i < 3 * q else ()) + (1.0,)) for i in range(NHOLD)]
        hold = [h for h in ckpt('hold', lambda: P.map(job_hold, jobs, chunksize=1)) if h['ok']]; print('held-out done', round(time.time() - t0, 1), flush=True)
        R['hold_usable'] = f'{len(hold)}/{NHOLD}'; cg = {}
        for lv in LEVELS:
            nh = len(hold); size = sum(pup(h['base'][lv]['E'], refE[lv]) <= ALPHA_H for h in hold)
            loc = {d: sum(pup(h['base'][lv]['E'] + d, refE[lv]) <= ALPHA_H for h in hold) / nh for d in DGRID}
            delta = min([d for d in DGRID if loc[d] >= BAR], default=None)
            gain = {0.0: 0.0}; neg = {}
            for phi in PHIS + (1.0,):
                hs = [h for h in hold if str(phi) in h]; gs = [h[str(phi)][lv]['E'] - h['base'][lv]['E'] for h in hs]
                gain[phi] = float(np.mean(gs)); neg[str(phi)] = f'{sum(g < 0 for g in gs)}/{len(gs)}'
            hits = {str(phi): f"{sum(pup(h[str(phi)][lv]['E'], refE[lv]) <= ALPHA_H for h in hold if str(phi) in h)}/{sum(str(phi) in h for h in hold)}" for phi in PHIS + (1.0,)}
            ctrl = sum(pup(h['1.0'][lv]['E'], refE[lv]) <= ALPHA_H for h in hold)
            xs = sorted(gain); ys = [gain[x] for x in xs]
            if delta is None or gain[1.0] < delta: phis_ = 1.0
            elif all(np.diff(ys) > 0): phis_ = float(np.interp(delta, ys, xs))
            else: phis_ = min([x for x in xs if gain[x] >= delta])
            cg[lv] = dict(G_SIZE=f'{size}/{nh}', size_rate=size / nh, size_cp95=cp95(size, nh), size_ok=size / nh <= SIZE_BAR,
                          loc_power=loc, delta=delta, gain=gain, gain_negative=neg, ceiling=gain[1.0], hits_by_phi=hits,
                          G_CTRL=f'{ctrl}/{nh}', ctrl_cp95=cp95(ctrl, nh), ctrl_ok=ctrl / nh >= BAR and gain[1.0] > 0,
                          ceiling_ge_delta=delta is not None and gain[1.0] >= delta, phi_star=phis_,
                          mean_changed_phi1=float(np.mean([h['1.0']['changed'] for h in hold])))
            print(lv, {k: v for k, v in cg[lv].items() if k != 'loc_power'}, flush=True)
        pw = [h for h in ckpt('pow', lambda: P.map(job_hold, [(i, 'pow', {lv: cg[lv]['phi_star'] for lv in LEVELS}) for i in range(NHOLD)], chunksize=1)) if h['ok']]
        base = {h['i']: h['base'] for h in hold}
        for lv in LEVELS:
            c = sum(pup(h[lv]['E'], refE[lv]) <= ALPHA_H for h in pw); gs = [h[lv]['E'] - base[h['i']][lv]['E'] for h in pw if h['i'] in base]
            cg[lv].update(G_POW=f'{c}/{len(pw)}', pow_cp95=cp95(c, len(pw)), pow_ok=c / len(pw) >= BAR and cg[lv]['ceiling_ge_delta'],
                          pow_mean_gain=float(np.mean(gs)), pow_negative=f'{sum(g < 0 for g in gs)}/{len(gs)}')
            print(lv, 'G-POW', cg[lv]['G_POW'], cg[lv]['pow_cp95'], round(cg[lv]['pow_mean_gain'], 4), cg[lv]['pow_negative'], flush=True)
        R['gates'] = cg
    R['ref_summary'] = {lv: dict(mean=float(np.mean(refE[lv])), sd=float(np.std(refE[lv])), min=min(refE[lv]), max=max(refE[lv]),
                                 q9875=float(np.quantile(refE[lv], 0.9875))) for lv in LEVELS}
    print('ref summary', R['ref_summary'], flush=True)
    R['runtime_s'] = round(time.time() - t0, 1); json.dump(R, open(OUT + 'C155_gates.json', 'w'), indent=1, default=float); print('gates', R['runtime_s'])

def real():
    t0 = time.time(); Gt = json.load(open(OUT + 'C155_gates.json')); C153 = json.load(open('analysis/C153_real.json'))
    refE = Gt['reference']['E']
    if DEBUG: refE = {lv: np.random.default_rng(1).normal(0, 0.05, len(v)).tolist() for lv, v in refE.items()}
    R = dict(stage='real', seed=12076, cells={}); rng = np.random.default_rng(12076); g0 = {}
    exp_rho = {'ZL3b_h1': 0.114061, 'ZL3b_h2': 0.077461, 'IT2a_h1': 0.091611, 'IT2a_h2': 0.078203}
    for k, f in (('ZL3b', 'data/ZL3b-n.txt'), ('IT2a', 'data/IT2a-n.txt')):
        L = T.voynich(f)
        for h in (0, 1):
            c = f'{k}_h{h + 1}'; types, rc, sp, fr, labs, alpha = C4.setup_half(E.take(L, h * NHALF, NHALF))
            r = C4.ev(rc, sp, labs, rng, R=RR); pubE = {lv: C153['cells'][c][lv]['E'] for lv in LEVELS}
            g0[c] = dict(rho=round(r['L50']['rho'], 6), rho_ok=abs(r['L50']['rho'] - exp_rho[c]) < 1e-5,
                         E_fresh={lv: r[lv]['E'] for lv in LEVELS}, E_pub=pubE, E_ok=all(abs(r[lv]['E'] - pubE[lv]) <= 0.003 for lv in LEVELS))
    R['G0'] = g0; R['G0_pass'] = all(v['rho_ok'] and v['E_ok'] for v in g0.values()); print('G0', R['G0_pass'], flush=True)
    if not R['G0_pass']: json.dump(R, open(OUT + 'C155_real.json', 'w'), indent=1, default=float); print('G0 FAIL: stop'); return
    ps = {}
    for c, lv in CELL_LEVEL.items():
        d = dict(level=lv, E_desc={l: g0[c]['E_pub'][l] for l in LEVELS})
        for l in LEVELS: d[f'pct_{l}'] = float(np.mean([x < g0[c]['E_pub'][l] for x in refE[l]]))
        if lv:
            e = g0[c]['E_pub'][lv]; mu = float(np.mean(refE[lv]))
            d.update(E=e, p_up=pup(e, refE[lv]), p_low=plow(e, refE[lv]), ref_min=min(refE[lv]), ref_max=max(refE[lv]), excess_over_ref_mean=e - mu,
                     env='ABOVE' if e > max(refE[lv]) else 'BELOW' if e < min(refE[lv]) else 'INSIDE')
            ps[c] = d['p_up']
        R['cells'][c] = d
    order = sorted(ps, key=ps.get); m = len(CELL_LEVEL); hp, run = {}, 0.0
    for i, c in enumerate(order): run = max(run, min(1.0, (m - i) * ps[c])); hp[c] = run
    for c, d in R['cells'].items():
        lv = d['level']; g = Gt['gates'][lv] if lv else None
        if not lv: v = 'NOT TESTABLE (C153 gates)'
        elif not (g['size_ok'] and g['ctrl_ok']): v = 'NOT TESTABLE (gates)'
        elif hp[c] <= 0.05: v = 'DETECTED (link exceeds the generator)'
        elif g['pow_ok']: v = f"EXCLUDED at Delta {g['delta']:.3f} (no excess of Delta over the generator)"
        else: v = 'NOT TESTABLE (not detected, low power)'
        # secondary (sensitivity): location-shift power at Delta, no plant
        sec = None
        if lv and g['delta'] is not None and hp[c] > 0.05: sec = f"location-shift: excess >= {g['delta']:.3f} excluded at power {g['loc_power'][str(g['delta'])] if str(g['delta']) in g['loc_power'] else g['loc_power'].get(g['delta'])}"
        d.update(holm=hp.get(c), verdict=v, secondary_loc=sec, flag='BELOW-GEN (p_low <= 0.0125)' if lv and d['p_low'] <= ALPHA_H else '')
        print(c, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in d.items() if k != 'E_desc'}, flush=True)
    labs_ = [d['verdict'].split(' (')[0].split(' at')[0] for d in R['cells'].values() if d['level']]
    R['case_label'] = labs_[0] if len(set(labs_)) == 1 else 'SPLIT'
    envs = [d['env'] for d in R['cells'].values() if d['level']]; R['H2_envelope'] = envs[0] if len(set(envs)) == 1 else 'STRADDLE'
    print('case', R['case_label'], 'H2', R['H2_envelope'], flush=True)
    R['runtime_s'] = round(time.time() - t0, 1); json.dump(R, open(OUT + 'C155_real.json', 'w'), indent=1, default=float); print('real', R['runtime_s'])

if __name__ == '__main__':
    {'gates': gates, 'real': real}[sys.argv[1]]()
