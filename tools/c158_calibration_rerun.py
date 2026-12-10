"""C158 — calibration-block rerun of C157 with a 400-run shuffled reference (forward amendment; Kryptos conditions
2026-12-10 04:55 PT). Imports the FROZEN C157 tool (sha256 53a95cfa..., checked at start) and reuses unchanged its
shuffle_host, plant_pairs, evp, diag_b, C4.gen_half, C4.half_of, C4.ev, pup, cp95 and constants (ALPHA_H 0.0125,
BAR 0.8, SIZE_BAR 0.025, H_VALID 0.01, P_MAIN 25). Only changes: shuffled-reference depth 200 -> 400 and seeds:
  12081: shuffled reference shuffle map + permutations (12081000 + i, i = 0..399) on jar halves 12071000 + i (C155 halves)
  12082: shuffled held-out shuffle + plants + permutations (12082000 + i, i = 0..159) on jar halves 12073000 + i (C157 halves)
Generator-side gates (G-OLD, G-CTRL-GEN, C155 G-SIZE) are read from analysis/C157_gates.json, not recomputed.
Reading = C157 case file s4, same order. Seed 12076 (Voynich) is never touched by this tool."""
import os, sys, json, time, pickle, hashlib
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
C7_PATH = os.path.join(os.path.dirname(__file__), 'c157_synthetic_pairs.py')
C7_SHA = '53a95cfaae3d37dd034459e18d1a2b06a7f1cdc171d7eededc1b1d156fe46226'
assert hashlib.sha256(open(C7_PATH, 'rb').read()).hexdigest() == C7_SHA, 'C157 tool changed'
os.environ.pop('C157_DEBUG', None)
import c157_synthetic_pairs as C7
C4, C5, LEVELS = C7.C4, C7.C5, C7.LEVELS
DEBUG = os.environ.get('C158_DEBUG') == '1'
OFF = 900000000 if DEBUG else 0                     # smoke: jar and shuffle seeds outside every registered block
NREF_S, NHOLD = (6, 3) if DEBUG else (400, 160)
OUT = '/tmp/c158dbg/' if DEBUG else 'analysis/'
CK = OUT + 'c158_ckpt/'
SEED_SREF, SEED_SHOLD = 12081000, 12082000

def ckpt(name, fn):
    os.makedirs(CK, exist_ok=True); f = CK + name + '.pkl'
    if os.path.exists(f): print('checkpoint reused', name, flush=True); return pickle.load(open(f, 'rb'))
    v = fn(); pickle.dump(v, open(f + '.tmp', 'wb')); os.replace(f + '.tmp', f); print('checkpoint saved', name, flush=True); return v

def job_sref(i):   # = C157 job_sref with the shuffle seed block 12078 -> 12081
    seed = OFF + 12071000 + i; Lh, n = C4.gen_half(seed, C4.half_of(i))
    if Lh is None: return dict(i=i, ok=False, n=n)
    rng = np.random.default_rng(OFF + SEED_SREF + i); Ls = C7.shuffle_host(Lh, rng); types, rc, sp, labs = C7.evp(Ls)
    return dict(i=i, ok=True, E={lv: v['E'] for lv, v in C4.ev(rc, sp, labs, rng).items()})

def job_shold(i):  # = C157 job_shold with the seed block 12079 -> 12082
    seed = OFF + 12073000 + i; Lh, n = C4.gen_half(seed, C4.half_of(i))
    if Lh is None: return dict(i=i, ok=False, n=n)
    rng = np.random.default_rng(OFF + SEED_SHOLD + i); Ls = C7.shuffle_host(Lh, rng); types, rc, sp, labs = C7.evp(Ls)
    out = dict(i=i, ok=True, base={lv: v['E'] for lv, v in C4.ev(rc, sp, labs, rng).items()})
    Lp, info = C7.plant_pairs(Ls, C7.P_MAIN, rng); t2, rc2, sp2, labs2 = C7.evp(Lp)
    out['P25'] = {lv: v['E'] for lv, v in C4.ev(rc2, sp2, labs2, rng).items()}; out['diag'] = C7.diag_b(Lp, info)
    return out

def reading(c, g7):
    """C157 case file s4, rules in the same order; generator-side gates from C157 (unchanged)"""
    if not c['H_VALID']['ok'] or not c['G_SIZE_SH']['ok']: return 'NOT TESTABLE (calibration host invalid: no calibration evidence)'
    if not c['G_CAL']['ok']: return 'NOT TESTABLE (calibrated: plant (a) not detected even at E~0 -> statistic insensitive at this effect size; park)'
    if not g7['G_CTRL_GEN']['ok']: return 'NOT TESTABLE (host-limited: detected at E~0, not on the generator host)'
    if not g7['G_OLD']['ok']: return 'NOT TESTABLE (gates: plant (a) moves the old types)'
    return 'GATES PASS -> real stage (seed 12076) under a committed follow-up'

def run():
    t0 = time.time(); R = dict(stage='calibration', tool_C157=C7_SHA, NREF_S=NREF_S, NHOLD=NHOLD, debug=DEBUG,
                               seeds=dict(shuf_ref=12081, shuf_hold=12082, jar_ref=12071, jar_hold=12073))
    with Pool(8) as P:
        if not DEBUG:   # G0: the frozen C157 job reproduces C157's own shuffled reference runs 0-3 (environment unchanged)
            s7 = {s['i']: s for s in pickle.load(open('analysis/c157_ckpt/sref.pkl', 'rb')) if s['ok']}
            g0 = ckpt('g0', lambda: P.map(C7.job_sref, range(4)))
            R['G0_c157_sref_reproduced'] = all(abs(g['E'][lv] - s7[g['i']]['E'][lv]) < 1e-9 for g in g0 for lv in LEVELS)
            print('G0', R['G0_c157_sref_reproduced'], round(time.time() - t0, 1), flush=True)
            if not R['G0_c157_sref_reproduced']:
                json.dump(R, open(OUT + 'C158_calibration.json', 'w'), indent=1); print('G0 FAIL: stop'); return
        half = NREF_S // 2
        sa = ckpt('sref_a', lambda: P.map(job_sref, range(half), chunksize=2)); print('sref_a done', round(time.time() - t0, 1), flush=True)
        sb = ckpt('sref_b', lambda: P.map(job_sref, range(half, NREF_S), chunksize=2)); print('sref_b done', round(time.time() - t0, 1), flush=True)
        sh = ckpt('shold', lambda: P.map(job_shold, range(NHOLD), chunksize=1)); print('shold done', round(time.time() - t0, 1), flush=True)
    sref = [s for s in sa + sb if s['ok']]; shold = [s for s in sh if s['ok']]
    R['n_ok'] = dict(sref=f'{len(sref)}/{NREF_S}', shold=f'{len(shold)}/{NHOLD}')
    if DEBUG:   # smoke prints shape only, never a gate value
        print('smoke shape', R['n_ok'], 'keys', sorted(shold[0]) if shold else None, round(time.time() - t0, 1)); return
    G7 = json.load(open('analysis/C157_gates.json'))['gates']; sE = {lv: [s['E'][lv] for s in sref] for lv in LEVELS}; cg = {}
    for lv in LEVELS:
        ns = len(shold); size_s = sum(C7.pup(s['base'][lv], sE[lv]) <= C7.ALPHA_H for s in shold)
        sgain = [s['P25'][lv] - s['base'][lv] for s in shold]; shit = sum(C7.pup(s['P25'][lv], sE[lv]) <= C7.ALPHA_H for s in shold)
        ssd = float(np.std(sE[lv], ddof=1))
        c = dict(H_VALID=dict(mean=float(np.mean(sE[lv])), sd=ssd, ok=bool(abs(np.mean(sE[lv])) <= C7.H_VALID)),
                 G_SIZE_SH=dict(hits=f'{size_s}/{ns}', rate=size_s / ns, cp95=C7.cp95(size_s, ns), ok=bool(size_s / ns <= C7.SIZE_BAR)),
                 G_CAL=dict(hits=f'{shit}/{ns}', cp95=C7.cp95(shit, ns), mean_gain=float(np.mean(sgain)), sd_gain=float(np.std(sgain, ddof=1)),
                            negative=f'{sum(x < 0 for x in sgain)}/{ns}', gain_over_ref_sd=float(np.mean(sgain)) / ssd if ssd else None,
                            ok=bool(shit / ns >= C7.BAR and np.mean(sgain) > 0)),
                 from_C157=dict(G_OLD_ok=G7[lv]['G_OLD']['ok'], G_CTRL_GEN_ok=G7[lv]['G_CTRL_GEN']['ok'], G_CTRL_GEN_hits=G7[lv]['G_CTRL_GEN']['hits'],
                                size_ok_C155=G7[lv]['size_ok_C155']))
        c['reading'] = reading(c, G7[lv]); cg[lv] = c; print(lv, json.dumps(c, default=float), flush=True)
    ds = [s['diag'] for s in shold]
    R['diag_b_shuf'] = {k: (float(np.median([x[k] for x in ds if x[k] is not None])) if any(x[k] is not None for x in ds) else None)
                        for k in ('pairs_planted', 'pairs_in_top200', 'new_types_in_top200', 'ctx_pct_median', 'spell_pct_median')}
    R['gates'] = cg; R['reading'] = {lv: cg[lv]['reading'] for lv in LEVELS}
    R['runtime_s'] = round(time.time() - t0, 1); json.dump(R, open(OUT + 'C158_calibration.json', 'w'), indent=1, default=float)
    print('reading', R['reading'], 'runtime', R['runtime_s'], flush=True)

if __name__ == '__main__':
    {'run': run}[sys.argv[1]]()
