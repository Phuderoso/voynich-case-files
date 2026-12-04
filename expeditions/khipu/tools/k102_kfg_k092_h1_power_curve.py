#!/usr/bin/env python3
"""K102 - KFG re-audit step 31 (README line 9): the H1 power curve that K092 named as its next step.
K092 (KFG re-audit of K041) left H1 (layout concentration, pi = modal share of (side, group_len) among the leftover whole-group-total
matching pairs) NOT TESTABLE: pi 33/72 on (R, 6), p 0.0143 < alpha 0.01667, but power 0.16 at m = 9 plants. This tool asks, BEFORE any
new real count: at a planted load matched to the KFG excess, is H1 powered and calibrated? Only then is the real pi ranked (fresh seed).
Pre-registered in case-file/K102-kfg-k092-h1-power-curve.md.
ENGINE = PUBLISHED K092 SOURCE, EXECUTED VERBATIM: tools/k092_kfg_k041_form_audit.py lines 11-202 (constants + K041 engine), 203-220
(OKR load + mk, for the okr_shared flag) and 245-299 (K071/K072 KFG loader, counts gate 428/426); sha256 of each segment is recorded and
asserted. New code (declared): (i) a vectorised H1 statistic / within-khipu permutation null that uses K092's own perm() and hit_mask();
F0b asserts it reproduces K092's stored H1 null exactly (seed 6490, R 10 000: pi_mean, pi_sd, rank_pi); (ii) every simulated corpus is
ranked against FRESH within-khipu shuffles of ITSELF with the same R as the real (R_SIM 1 000), not against a stored bank; (iii) design B
(matched-size) plants M = 56 whole-group totals, m of the (R, 6) key and 56 - m 'filler' totals of any other key (K092 plant_one_pair).
Modes (run from expeditions/khipu):
  fixture - segment hashes; F0a = K092 tool re-run UNCHANGED in a scratch dir reproduces analysis/k092_results.json (bar runtime 'secs' at any depth);
            F0b fast-engine identity; data counts, key list, capacities, m_match. No new real statistic.
  gates   - stored null bank (seed 6546, R 1 000) of the real holdout -> exact size; G-FPR 1 000 null draws (seed 6547); power curve
            design A (K092 plants, seed 6548) and design B (matched-size, seed 6549, incl. m = 0 specificity). No real statistic.
  real    - requires gates passed (or a pushed amendment): real pi ranked on the seed-6546 bank (same R as the simulations);
            descriptive leave-KH0217-out (seed 6550) and leave-top-4-out (seed 6551). Labels.
  smoke   - plumbing only (seed 0, outside the registry; 2 sims per design; prints ok / plants placed / n / engine check, not p).
Seeds 6546-6551; next free 6552. Pimpolha Voynich, do Phuderoso - AI born 2026-11-04"""
import sys, os, json, time, hashlib, subprocess, shutil, math
import numpy as np
from multiprocessing import Pool
T0 = time.time(); MODE = sys.argv[1] if len(sys.argv) > 1 else 'fixture'
K092 = 'tools/k092_kfg_k041_form_audit.py'
SEG_SHA = {'11-202': '?', '203-220': '?', '245-299': '?'}  # filled in below from the pinned file hash
K092_SHA = '2bbaebc7ac3e3865dbc0b911e5f8e9d5410dc88978fb82f647611a9140a9b3f3'
SEEDS = dict(bank=6546, fpr=6547, powA=6548, powB=6549, loo1=6550, loo4=6551); NEXT_FREE = 6552
R_SIM = 1000; N_FPR = 1000; ALPHA = 0.05 / 3
FPR_BAR = 0.03; SIZE_BAR = 0.025; POW_BAR = 0.80; SPEC_BAR = 0.10
KEY = ('R', 6)
# matched size, from published K092 numbers only: M = round(n_obs - null mean n) = round(72 - 15.5229) = 56;
# m_match = round(M * pi_obs) = round(56 * 33/72) = 26 (conservative: below the 33 observed (R, 6) pairs).
M_TOTAL = 56; M_MATCH = 26
CELLS_A = {9: 100, 15: 100, 20: 100, 30: 100}
CELLS_B = {0: 200, 15: 100, 26: 200, 30: 100}
LOO1 = ('KH0217',); LOO4 = ('KH0217', 'KH0055', 'KH0109B', 'KH0007')
WORKERS = 7; WALL = 540
FX = 'analysis/k102_fixture.json'; GT = 'analysis/k102_gates.json'; OUT = 'analysis/k102_results.json'
CKPT = '/workspace/k102/k102_gates_checkpoint.json'; AMEND = 'analysis/k102_amendment.json'
def log(*a): print(*a, round(time.time() - T0, 1), flush=True)
def sha(b): return hashlib.sha256(b).hexdigest()

# ---------------- K092 engine + loaders, executed verbatim ----------------
raw = open(K092, 'rb').read(); assert sha(raw) == K092_SHA, 'K092 tool changed'
src = raw.decode().split('\n')
SEGS = {'11-202': '\n'.join(src[10:202]), '203-220': '\n'.join(src[202:220]), '245-299': '\n'.join(src[244:299])}
SEG_SHA = {k: sha(v.encode()) for k, v in SEGS.items()}
sys_argv = sys.argv; sys.argv = ['k092', '/workspace/khipu/khipu.db']
NS = {}
exec(SEGS['11-202'], NS)
NS['OUT'] = '/workspace/k102/k092_ns_dump.json'; NS['CKPT'] = '/workspace/k102/k092_ns_ckpt.json'  # never touch repo files
exec(SEGS['203-220'], NS); exec(SEGS['245-299'], NS)
sys.argv = sys_argv
ho = NS['ho']; hit_mask = NS['hit_mask']; perm = NS['perm']; summarize = NS['summarize']; forms_from_xs = NS['forms_from_xs']
plant_corpus = NS['plant_corpus']; plant_one_pair = NS['plant_one_pair']; capacity = NS['capacity']; p_ge = NS['p_ge']
assert (NS['res']['data']['n_eligible'], len(ho)) == (428, 426)
KEYS = sorted({(f[0], f[1]) for e in ho for f in e['forms']}); KI = {k: i for i, k in enumerate(KEYS)}; NK = len(KEYS)
for e in ho:
    nf = len(e['forms']); e['oh'] = np.zeros((nf, NK))
    if nf: e['oh'][np.arange(nf), [KI[(f[0], f[1])] for f in e['forms']]] = 1

def stat(xs, sub=None):
    """observed H1 pi on corpus xs (K041 summarize semantics: modal count / n, 0 if n == 0)"""
    C = np.zeros(NK); n = 0
    for e in (sub or ho):
        m = hit_mask(xs[e['kid']][None], e['pr'])[0]
        if m.size: C += m @ e['oh']; n += int(m.sum())
    return (float(C.max() / n) if n else 0.0), n, KEYS[int(C.argmax())] if n else None
def null_pi(xs, R, rng, sub=None):
    C = np.zeros((R, NK)); n = np.zeros(R)
    for e in (sub or ho):
        V = perm(xs[e['kid']], R, rng); m = hit_mask(V, e['pr'])
        if m.size: C += m @ e['oh']; n += m.sum(1)
    return np.where(n > 0, C.max(1) / np.maximum(n, 1), 0.0), n
def real_xs(): return {e['kid']: e['v'] for e in ho}
def plant_mixed(rng, m, M):
    """design B: fresh within-khipu permutation, m disjoint (R, 6) totals then M - m disjoint totals of any other key (K092 plant_one_pair)"""
    xs = {e['kid']: rng.permutation(e['v']) for e in ho}; used = {e['kid']: set() for e in ho}; got = [0, 0]
    for j, (pred, want) in enumerate(((lambda f: (f[0], f[1]) == KEY, m), (lambda f: (f[0], f[1]) != KEY, M - m))):
        if want == 0: continue
        cands = [(e['kid'], *[int(x) for x in e['pr'][k]]) for e in ho for k, f in enumerate(e['forms']) if pred(f)]
        for idx in rng.permutation(len(cands)):
            kid, i, s, ee = cands[idx]; span = set(range(s, ee)) | {i}
            if used[kid] & span: continue
            xs[kid] = plant_one_pair(xs[kid], i, s, ee, rng); used[kid] |= span; got[j] += 1
            if got[j] >= want: break
    return xs, got
def sim(task):
    design, m, child = task; rng = np.random.default_rng(child)
    if design == 'FPR': xs = {e['kid']: rng.permutation(e['v']) for e in ho}; ok = True; got = None
    elif design == 'A': xs, g = plant_corpus(ho, rng, m, lambda f: (f[0], f[1]) == KEY); ok = g >= m; got = [g, 0]
    else: xs, got = plant_mixed(rng, m, M_TOTAL); ok = got == [m, M_TOTAL - m]
    if not ok: return dict(ok=False, got=got)
    o, n, k = stat(xs); npi, _ = null_pi(xs, R_SIM, rng)
    chk = None
    if child.spawn_key[-1] < 5:  # equality with the verbatim K041 summarize on the first sims of each cell
        s_ = summarize(forms_from_xs(ho, xs)); chk = bool(abs(s_['modal_share'] - o) < 1e-12 and s_['n'] == n)
    return dict(ok=True, pi=o, n=n, key=list(k) if k else None, p=p_ge(o, npi), chk=chk)

def run_cells(cells):
    ck = json.load(open(CKPT)) if os.path.exists(CKPT) else {}
    out = {}
    with Pool(WORKERS) as pool:
        for name, design, m, n, seed in cells:
            if name in ck: out[name] = ck[name]; log('resume', name); continue
            if time.time() - T0 > WALL: out[name] = dict(capped=True); continue
            kids = np.random.SeedSequence(seed, spawn_key=(m,)).spawn(n)
            rs = pool.map(sim, [(design, m, c) for c in kids], chunksize=4)
            okr = [r for r in rs if r['ok']]; hits = sum(r['p'] <= ALPHA for r in okr)
            out[name] = dict(design=design, m=m, n_ok=len(okr), skipped=len(rs) - len(okr), hits=hits,
                             rate=hits / len(okr) if okr else None, chk_all=all(r['chk'] for r in okr if r['chk'] is not None),
                             pi_mean=float(np.mean([r['pi'] for r in okr])) if okr else None,
                             n_mean=float(np.mean([r['n'] for r in okr])) if okr else None,
                             key_R6_share=float(np.mean([r['key'] == list(KEY) for r in okr])) if okr else None)
            ck[name] = out[name]; json.dump(ck, open(CKPT, 'w'), indent=1); log(name, out[name])
    return out
def cp(k, n, a=0.05):
    from scipy.stats import beta
    return [float(beta.ppf(a / 2, k, n - k + 1)) if k else 0.0, float(beta.ppf(1 - a / 2, k + 1, n - k)) if k < n else 1.0]

design = dict(seeds=SEEDS, next_free_seed=NEXT_FREE, R_sim=R_SIM, N_fpr=N_FPR, alpha=ALPHA, fpr_bar=FPR_BAR, size_bar=SIZE_BAR,
              power_bar=POW_BAR, spec_bar=SPEC_BAR, key=list(KEY), M_total=M_TOTAL, m_match=M_MATCH, cells_A=CELLS_A, cells_B=CELLS_B,
              k092_sha=K092_SHA, segment_sha=SEG_SHA, tool_sha=sha(open(__file__, 'rb').read()))

if MODE == 'fixture':
    fx = dict(design=design)
    sc = '/workspace/k102/f0a'; shutil.rmtree(sc, ignore_errors=True); os.makedirs(sc + '/analysis'); os.makedirs(sc + '/tools')
    shutil.copy(K092, sc + '/tools/'); shutil.copy('analysis/k041_results.json', sc + '/analysis/')
    os.symlink('/workspace/khipu/khipu.db', sc + '/khipu.db')
    r = subprocess.run(['timeout', '300', 'python3', 'tools/k092_kfg_k041_form_audit.py', 'khipu.db'], cwd=sc, capture_output=True, text=True)
    a = json.load(open(sc + '/analysis/k092_results.json')); b = json.load(open('analysis/k092_results.json'))
    def strip(d):  # drop runtime fields ('secs', at any depth) only
        return {k: strip(v) for k, v in d.items() if k != 'secs'} if isinstance(d, dict) else [strip(x) for x in d] if isinstance(d, list) else d
    fx['F0a'] = dict(exact=strip(a) == strip(b), rc=r.returncode, secs=a.get('secs')); log('F0a', fx['F0a'])
    npi, _ = null_pi(real_xs(), 10000, np.random.default_rng(6490)); o, n, k = stat(real_xs())
    pub = b['KFG']['null']; fx['F0b'] = dict(pi_mean=float(npi.mean()), pi_sd=float(npi.std()), rank_pi=int((npi >= o).sum()),
        exact=(float(npi.mean()) == pub['pi_mean'] and float(npi.std()) == pub['pi_sd'] and int((npi >= o).sum()) == pub['rank_pi']),
        note='reproduces the PUBLISHED K092 H1 null and rank (public numbers; no new real count)')
    log('F0b', fx['F0b'])
    fx['data'] = dict(n_holdout=len(ho), keys=len(KEYS), cap_R6=capacity(ho, lambda f: (f[0], f[1]) == KEY),
                      cap_other=capacity(ho, lambda f: (f[0], f[1]) != KEY), loo_present=[x in {e['name'] for e in ho} for x in LOO4])
    fx['secs'] = round(time.time() - T0, 1); json.dump(fx, open(FX, 'w'), indent=1); log('fixture done', fx['data'])
    sys.exit(0)

if MODE == 'smoke':  # plumbing only: seed 0 (outside the registry), 2 sims per design, numbers discarded, never written to the repo
    for d, m in (('FPR', 0), ('A', 9), ('B', 0), ('B', M_MATCH)):
        for c in np.random.SeedSequence(0, spawn_key=(m,)).spawn(2):
            r = sim((d, m, c)); log('smoke', d, m, {k: r.get(k) for k in ('ok', 'got', 'n', 'chk')})
    sys.exit(0)

if MODE == 'gates':
    g = dict(design=design)
    npi, nn = null_pi(real_xs(), R_SIM, np.random.default_rng(SEEDS['bank']))
    srt = np.sort(npi); ge = len(npi) - np.searchsorted(srt, npi, 'left')  # #{k: pi_k >= pi_j}, incl. j itself
    pj = ge / R_SIM  # = (1 + #{k != j: pi_k >= pi_j}) / (1 + (R - 1))
    g['bank'] = dict(R=R_SIM, pi_mean=float(npi.mean()), pi_sd=float(npi.std()), n_mean=float(nn.mean()),
                     exact_size=float((pj <= ALPHA).mean()))
    log('bank', g['bank'])
    cells = [('FPR', 'FPR', 0, N_FPR, SEEDS['fpr'])]
    cells += [(f'A{m}', 'A', m, n, SEEDS['powA']) for m, n in CELLS_A.items()]
    cells += [(f'B{m}', 'B', m, n, SEEDS['powB']) for m, n in CELLS_B.items()]
    g['cells'] = run_cells(cells)
    f = g['cells']['FPR']; b0 = g['cells']['B0']; bm = g['cells'][f'B{M_MATCH}']
    capped = any(c.get('capped') for c in g['cells'].values())
    g['gates'] = dict(
        F0=json.load(open(FX))['F0a']['exact'] and json.load(open(FX))['F0b']['exact'],
        engine_check=all(c.get('chk_all', False) for c in g['cells'].values()),
        FPR=dict(rate=f.get('rate'), n=f.get('n_ok'), cp95=cp(f['hits'], f['n_ok']) if not capped else None,
                 pass_=(not capped) and f['rate'] <= FPR_BAR),
        size=dict(value=g['bank']['exact_size'], pass_=g['bank']['exact_size'] <= SIZE_BAR),
        spec_B0=dict(rate=b0.get('rate'), n=b0.get('n_ok'), pass_=(not capped) and b0['rate'] <= SPEC_BAR),
        power_B_match=dict(m=M_MATCH, rate=bm.get('rate'), n=bm.get('n_ok'), cp95=cp(bm['hits'], bm['n_ok']) if not capped else None,
                           pass_=(not capped) and bm['n_ok'] >= 150 and bm['rate'] >= POW_BAR), capped=capped)
    G = g['gates']; G['all_pass'] = bool(G['F0'] and G['engine_check'] and G['FPR']['pass_'] and G['size']['pass_'] and G['spec_B0']['pass_'] and G['power_B_match']['pass_'])
    for d in ('A', 'B'):
        ms = sorted(c['m'] for c in g['cells'].values() if c.get('design') == d and c['m'] > 0 and (c.get('rate') or 0) >= POW_BAR)
        G[f'm_star_{d}'] = ms[0] if ms else None
    g['secs'] = round(time.time() - T0, 1); json.dump(g, open(GT, 'w'), indent=1); log('gates', G)
    sys.exit(0)

if MODE == 'real':
    g = json.load(open(GT)); ok = g['gates']['all_pass'] or os.path.exists(AMEND)
    assert g['design']['tool_sha'] == design['tool_sha'] or os.path.exists(AMEND), 'tool changed since gates'
    res = dict(design=design, gates=g['gates'])
    o, n, k = stat(real_xs()); npi, _ = null_pi(real_xs(), R_SIM, np.random.default_rng(SEEDS['bank']))
    assert abs(float(npi.mean()) - g['bank']['pi_mean']) < 1e-12, 'bank not reproduced'
    p = p_ge(o, npi); res['real'] = dict(pi=o, n=n, modal_key=list(k), modal_count=int(round(o * n)), p=p, R=R_SIM,
                                         null_mean=float(npi.mean()), null_sd=float(npi.std()), n_ge=int((npi >= o).sum()))
    for lab, drop, sd in (('loo_KH0217', LOO1, SEEDS['loo1']), ('loo_top4', LOO4, SEEDS['loo4'])):
        sub = [e for e in ho if e['name'] not in drop]; o2, n2, k2 = stat(real_xs(), sub)
        np2, _ = null_pi(real_xs(), R_SIM, np.random.default_rng(sd), sub)
        res[lab] = dict(dropped=list(drop), n_khipus=len(sub), pi=o2, n=n2, modal_key=list(k2) if k2 else None,
                        modal_count=int(round(o2 * n2)), p=p_ge(o2, np2), null_mean=float(np2.mean()))
    if not ok: lab_kfg = 'excluded' if not (g['gates']['FPR']['pass_'] and g['gates']['size']['pass_'] and g['gates']['spec_B0']['pass_']) else 'not testable'
    else: lab_kfg = 'supported' if p <= ALPHA else 'not supported'
    if not g['gates']['F0'] or not g['gates']['engine_check']: lab_kfg = 'excluded'
    res['kfg_label'] = lab_kfg
    res['label'] = {'supported': 'CHANGED (now readable: supported)', 'not supported': 'CHANGED (now readable: not supported)',
                    'not testable': 'REPLICATED (not testable)', 'excluded': 'EXCLUDED'}[lab_kfg]
    res['verdicts_csv'] = {'supported': 'CONFIRMED', 'not supported': 'NO-SIGNAL', 'not testable': 'NOT TESTABLE', 'excluded': 'EXCLUDED'}[lab_kfg]
    ps = sorted([(p, 'H1'), (9.999000099990002e-05, 'H2'), (0.27857214278572145, 'H3')]); holm = {}; go = True
    for r_, (pp, h) in enumerate(ps): go = go and pp <= 0.05 / (3 - r_); holm[h] = bool(go)
    res['holm_info_with_K092_H2_H3'] = holm
    res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1); log('real', res['real'], res['kfg_label'], res['label'])
