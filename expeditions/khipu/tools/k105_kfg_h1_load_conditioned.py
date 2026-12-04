#!/usr/bin/env python3
"""K105 - KFG re-audit step 34 (README line 9): the load-conditioned H1 null that K102 named as the honest next design.
K092/K102 left K041 H1 (layout concentration: pi = modal share of the (side, group_len) key among the leftover whole-group-total
matching pairs) NOT TESTABLE on KFG: pi 33/72 on (R, 6), but the within-khipu shuffle null compares a 72-pair corpus with ~15-pair
null corpora, so pi is not load-invariant (K102: power 0.01 at a matched load of 26 / 56 plants).
K105 conditions on the load. Given the forms that ARE hits, are they concentrated on one layout beyond what (a) the number of hits and
(b) each form's own chance-hit propensity predict?
  propensity w_f = (h_f + 0.5) / (R_W + 1), h_f = # of R_W fresh within-khipu shuffles of THIS corpus in which form f is a hit.
  H1-K (khipu-stratified): keep each khipu's hit count n_k; draw n_k distinct forms of that khipu with prob. proportional to w
        (successive sampling without replacement, Gumbel top-k).
  H1-C (corpus-level): keep only the total n; draw n distinct forms from all 10 259 forms, same weighting.
  Statistic: modal count of (side, group_len) over the drawn forms (n fixed, so = pi * n). p = (1 + #null >= obs) / (1 + R).
Every corpus (real and simulated) gets its OWN propensity bank and its own conditional null; same R_W and R for all.
ENGINE = PUBLISHED K092 SOURCE, EXECUTED VERBATIM (segments hashed, as in K102): tools/k092_kfg_k041_form_audit.py lines 11-202,
203-220, 245-299; plant_mixed and the vectorised statistic are K102's declared code (copied unchanged).
Modes (run from expeditions/khipu):
  fixture - segment hashes; F0: real stat() = K092 published (33/72, (R, 6)); data counts; no new statistic.
  smoke   - plumbing only (seed 0, outside the registry, 2 sims per cell; prints ok / n / engine check, never p).
  gates   - G-FPR (1 000 fresh within-khipu shuffles of the real holdout, seed 6559), design B (seed 6560) m = 0 (spec),
            15, 26 (power gate), 30. No real statistic.
  real    - requires gates.all_pass for that hypothesis or a pushed amendment: real propensity bank (seed 6558), conditional nulls
            (seed 6561), descriptive R 10 000 and leave-top-4-out (seed 6562). Labels.
Seeds 6558-6562; next free 6563. Pimpolha Voynich, do Phuderoso - AI born 2026-11-04"""
import sys, os, json, time, hashlib
import numpy as np
from multiprocessing import Pool
T0 = time.time(); MODE = sys.argv[1] if len(sys.argv) > 1 else 'fixture'
K092 = 'tools/k092_kfg_k041_form_audit.py'
K092_SHA = '2bbaebc7ac3e3865dbc0b911e5f8e9d5410dc88978fb82f647611a9140a9b3f3'
SEEDS = dict(prop_real=6558, fpr=6559, powB=6560, null_real=6561, loo4=6562); NEXT_FREE = 6563
R_W = 1000; R = 1000; R_DESC = 10000; N_FPR = 1000; ALPHA = 0.05 / 3   # Holm over {H1-K, H1-C} at the inherited 0.05/3
FPR_BAR = 0.03; SPEC_BAR = 0.10; POW_BAR = 0.80; MIN_N_POW = 150
KEY = ('R', 6); M_TOTAL = 56; M_MATCH = 26          # K102 design B, unchanged (from K092 published numbers only)
CELLS_B = {0: 200, 15: 100, 26: 200, 30: 100}
LOO4 = ('KH0217', 'KH0055', 'KH0109B', 'KH0007')
WORKERS = 6; WALL = 560
FX = 'analysis/k105_fixture.json'; GT = 'analysis/k105_gates.json'; OUT = 'analysis/k105_results.json'
CKPT = '/workspace/k105/k105_gates_checkpoint.json'; AMEND = 'analysis/k105_amendment.json'
HYP = ('K', 'C')
def log(*a): print(*a, round(time.time() - T0, 1), flush=True)
def sha(b): return hashlib.sha256(b).hexdigest()

# ---------------- K092 engine + loaders, executed verbatim (as in K102) ----------------
raw = open(K092, 'rb').read(); assert sha(raw) == K092_SHA, 'K092 tool changed'
src = raw.decode().split('\n')
SEGS = {'11-202': '\n'.join(src[10:202]), '203-220': '\n'.join(src[202:220]), '245-299': '\n'.join(src[244:299])}
SEG_SHA = {k: sha(v.encode()) for k, v in SEGS.items()}
sys_argv = sys.argv; sys.argv = ['k092', '/workspace/khipu/khipu.db']
NS = {}
exec(SEGS['11-202'], NS)
os.makedirs('/workspace/k105', exist_ok=True)
NS['OUT'] = '/workspace/k105/k092_ns_dump.json'; NS['CKPT'] = '/workspace/k105/k092_ns_ckpt.json'  # never touch repo files
exec(SEGS['203-220'], NS); exec(SEGS['245-299'], NS)
sys.argv = sys_argv
ho = NS['ho']; hit_mask = NS['hit_mask']; perm = NS['perm']; summarize = NS['summarize']; forms_from_xs = NS['forms_from_xs']
plant_one_pair = NS['plant_one_pair']
assert (NS['res']['data']['n_eligible'], len(ho)) == (428, 426)
KEYS = sorted({(f[0], f[1]) for e in ho for f in e['forms']}); KI = {k: i for i, k in enumerate(KEYS)}; NK = len(KEYS)
for e in ho: e['key'] = np.array([KI[(f[0], f[1])] for f in e['forms']], np.int64)
ALLKEY = np.concatenate([e['key'] for e in ho]); OFF = np.cumsum([0] + [len(e['forms']) for e in ho])

def real_xs(): return {e['kid']: e['v'] for e in ho}
def plant_mixed(rng, m, M):  # K102 declared code, unchanged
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

def hits(xs, sub):
    """per-khipu boolean hit vectors (K041 hit_mask on the corpus itself)"""
    return [hit_mask(xs[e['kid']][None], e['pr'])[0] if len(e['forms']) else np.zeros(0, bool) for e in sub]
def obs_stat(H, sub):
    C = np.zeros(NK, np.int64)
    for e, h in zip(sub, H):
        if h.size: C += np.bincount(e['key'][h], minlength=NK)
    n = int(C.sum()); return int(C.max()) if n else 0, n, (KEYS[int(C.argmax())] if n else None)
def propensity(xs, sub, rng):
    W = []
    for e in sub:
        if not len(e['forms']): W.append(np.zeros(0)); continue
        h = hit_mask(perm(xs[e['kid']], R_W, rng), e['pr']).sum(0)
        W.append((h + 0.5) / (R_W + 1))
    return W
def cond_null(H, W, sub, Rn, rng):
    """returns (max-count arrays) for H1-K and H1-C, each length Rn"""
    CK = np.zeros((Rn, NK), np.int64)
    for e, h, w in zip(sub, H, W):
        nk = int(h.sum())
        if nk == 0: continue
        g = np.log(w)[None] + rng.gumbel(size=(Rn, len(w)))
        top = np.argpartition(-g, nk - 1, axis=1)[:, :nk] if nk < len(w) else np.tile(np.arange(len(w)), (Rn, 1))
        kk = e['key'][top]
        CK += np.apply_along_axis(np.bincount, 1, kk, minlength=NK) if nk > 1 else np.eye(NK, dtype=np.int64)[kk[:, 0]]
    n = int(sum(int(h.sum()) for h in H))
    keys = np.concatenate([e['key'] for e in sub]); lw = np.log(np.concatenate(W))
    CC = np.zeros((Rn, NK), np.int64)
    if n:
        for r0 in range(0, Rn, 100):
            r1 = min(Rn, r0 + 100); g = lw[None] + rng.gumbel(size=(r1 - r0, len(lw)))
            top = np.argpartition(-g, n - 1, axis=1)[:, :n]; kk = keys[top] + NK * np.arange(r1 - r0)[:, None]
            CC[r0:r1] = np.bincount(kk.ravel(), minlength=(r1 - r0) * NK).reshape(r1 - r0, NK)
    return dict(K=CK.max(1), C=CC.max(1)), n
def pval(o, nl): return float((1 + (np.asarray(nl) >= o).sum()) / (1 + len(nl)))

def test_corpus(xs, rng, sub=None, Rn=R):
    sub = sub or ho; H = hits(xs, sub); mc, n, k = obs_stat(H, sub)
    W = propensity(xs, sub, rng); nl, _ = cond_null(H, W, sub, Rn, rng)
    return dict(mc=mc, n=n, key=list(k) if k else None, pi=mc / n if n else 0.0,
                p={h: pval(mc, nl[h]) for h in HYP}, null_mean={h: float(nl[h].mean()) for h in HYP},
                null_sd={h: float(nl[h].std()) for h in HYP})

def sim(task):
    design, m, child = task; rng = np.random.default_rng(child)
    if design == 'FPR': xs = {e['kid']: rng.permutation(e['v']) for e in ho}; ok = True; got = None
    else: xs, got = plant_mixed(rng, m, M_TOTAL); ok = got == [m, M_TOTAL - m]
    if not ok: return dict(ok=False, got=got)
    r = test_corpus(xs, rng); chk = None
    if child.spawn_key[-1] < 5:
        s_ = summarize(forms_from_xs(ho, xs)); chk = bool(s_['n'] == r['n'] and s_['modal_count'] == r['mc'])
    r.update(ok=True, chk=chk); return r

def run_cells(cells):
    ck = json.load(open(CKPT)) if os.path.exists(CKPT) else {}
    out = {}
    with Pool(WORKERS) as pool:
        for name, design, m, n, seed in cells:
            if name in ck: out[name] = ck[name]; log('resume', name); continue
            if time.time() - T0 > WALL: out[name] = dict(capped=True); continue
            kids = np.random.SeedSequence(seed, spawn_key=(m,)).spawn(n)
            rs = pool.map(sim, [(design, m, c) for c in kids], chunksize=4)
            okr = [r for r in rs if r['ok']]
            c = dict(design=design, m=m, n_ok=len(okr), skipped=len(rs) - len(okr),
                     chk_all=all(r['chk'] for r in okr if r['chk'] is not None),
                     pi_mean=float(np.mean([r['pi'] for r in okr])) if okr else None,
                     n_mean=float(np.mean([r['n'] for r in okr])) if okr else None,
                     key_R6_share=float(np.mean([r['key'] == list(KEY) for r in okr])) if okr else None)
            for h in HYP:
                k_ = sum(r['p'][h] <= ALPHA for r in okr); c[f'hits_{h}'] = int(k_); c[f'rate_{h}'] = k_ / len(okr) if okr else None
            out[name] = c; ck[name] = c; json.dump(ck, open(CKPT, 'w'), indent=1); log(name, c)
    return out
def cp(k, n, a=0.05):
    from scipy.stats import beta
    return [float(beta.ppf(a / 2, k, n - k + 1)) if k else 0.0, float(beta.ppf(1 - a / 2, k + 1, n - k)) if k < n else 1.0]

design = dict(seeds=SEEDS, next_free_seed=NEXT_FREE, R_W=R_W, R=R, R_desc=R_DESC, N_fpr=N_FPR, alpha=ALPHA, fpr_bar=FPR_BAR,
              spec_bar=SPEC_BAR, power_bar=POW_BAR, key=list(KEY), M_total=M_TOTAL, m_match=M_MATCH, cells_B=CELLS_B,
              k092_sha=K092_SHA, segment_sha=SEG_SHA, tool_sha=sha(open(__file__, 'rb').read()))

if MODE == 'fixture':
    b = json.load(open('analysis/k092_results.json'))['KFG']['observed']
    H = hits(real_xs(), ho); mc, n, k = obs_stat(H, ho); s_ = summarize(forms_from_xs(ho, real_xs()))
    fx = dict(design=design, F0=dict(n=n, modal_count=mc, key=list(k), exact=(n, mc, list(k)) == (b['n'], b['modal_count'], b['modal_key'])
              and (s_['n'], s_['modal_count']) == (n, mc), note='reproduces the PUBLISHED K092 observed H1 (no new statistic)'),
              data=dict(n_holdout=len(ho), keys=NK, n_forms=int(len(ALLKEY)), n_forms_R6=int((ALLKEY == KI[KEY]).sum()),
                        khipus_with_R6=int(sum(1 for e in ho if (e['key'] == KI[KEY]).any())), loo_present=[x in {e['name'] for e in ho} for x in LOO4]))
    fx['secs'] = round(time.time() - T0, 1); json.dump(fx, open(FX, 'w'), indent=1); log('fixture', fx['F0'], fx['data']); sys.exit(0)

if MODE == 'smoke':
    for d, m in (('FPR', 0), ('B', 0), ('B', M_MATCH)):
        for c in np.random.SeedSequence(0, spawn_key=(m,)).spawn(2):
            r = sim((d, m, c)); log('smoke', d, m, {k: r.get(k) for k in ('ok', 'n', 'chk')})
    sys.exit(0)

if MODE == 'gates':
    g = dict(design=design)
    cells = [('FPR', 'FPR', 0, N_FPR, SEEDS['fpr'])] + [(f'B{m}', 'B', m, n, SEEDS['powB']) for m, n in CELLS_B.items()]
    g['cells'] = run_cells(cells); capped = any(c.get('capped') for c in g['cells'].values())
    f = g['cells']['FPR']; b0 = g['cells']['B0']; bm = g['cells'][f'B{M_MATCH}']
    G = dict(F0=json.load(open(FX))['F0']['exact'], engine_check=all(c.get('chk_all', False) for c in g['cells'].values()), capped=capped)
    for h in HYP:
        G[h] = dict(FPR=dict(rate=f.get(f'rate_{h}'), cp95=None if capped else cp(f[f'hits_{h}'], f['n_ok']),
                             pass_=(not capped) and f[f'rate_{h}'] <= FPR_BAR),
                    spec_B0=dict(rate=b0.get(f'rate_{h}'), pass_=(not capped) and b0[f'rate_{h}'] <= SPEC_BAR),
                    power_B_match=dict(m=M_MATCH, rate=bm.get(f'rate_{h}'), n=bm.get('n_ok'),
                                       cp95=None if capped else cp(bm[f'hits_{h}'], bm['n_ok']),
                                       pass_=(not capped) and bm['n_ok'] >= MIN_N_POW and bm[f'rate_{h}'] >= POW_BAR))
        G[h]['calibrated'] = bool(G['F0'] and G['engine_check'] and G[h]['FPR']['pass_'] and G[h]['spec_B0']['pass_'])
        G[h]['all_pass'] = bool(G[h]['calibrated'] and G[h]['power_B_match']['pass_'])
        ms = sorted(c['m'] for c in g['cells'].values() if c.get('design') == 'B' and c['m'] > 0 and (c.get(f'rate_{h}') or 0) >= POW_BAR)
        G[h]['m_star_B'] = ms[0] if ms else None
    g['gates'] = G; g['secs'] = round(time.time() - T0, 1); json.dump(g, open(GT, 'w'), indent=1); log('gates', G); sys.exit(0)

if MODE == 'real':
    g = json.load(open(GT)); amend = os.path.exists(AMEND)
    assert g['design']['tool_sha'] == design['tool_sha'] or amend, 'tool changed since gates'
    res = dict(design=design, gates=g['gates'])
    H = hits(real_xs(), ho); mc, n, k = obs_stat(H, ho)
    W = propensity(real_xs(), ho, np.random.default_rng(SEEDS['prop_real']))
    rng = np.random.default_rng(SEEDS['null_real']); nl, _ = cond_null(H, W, ho, R, rng); nl10, _ = cond_null(H, W, ho, R_DESC, rng)
    res['real'] = dict(modal_count=mc, n=n, pi=mc / n, key=list(k), w_R6_mean=float(np.mean(np.concatenate(W)[ALLKEY == KI[KEY]])),
                       w_other_mean=float(np.mean(np.concatenate(W)[ALLKEY != KI[KEY]])),
                       p={h: pval(mc, nl[h]) for h in HYP}, null_mean={h: float(nl[h].mean()) for h in HYP},
                       null_sd={h: float(nl[h].std()) for h in HYP}, n_ge={h: int((nl[h] >= mc).sum()) for h in HYP},
                       p_R10000_desc={h: pval(mc, nl10[h]) for h in HYP})
    # Holm over {H1-K, H1-C} at ALPHA, among the hypotheses whose gates are all passed
    ps = sorted((res['real']['p'][h], h) for h in HYP); rej = {}; go = True
    for r_, (pp, h) in enumerate(ps): go = go and pp <= ALPHA / (2 - r_); rej[h] = bool(go)
    lab = {}
    for h in HYP:
        Gh = g['gates'][h]
        if not Gh['calibrated']: lab[h] = 'excluded'
        elif not Gh['power_B_match']['pass_'] and not amend: lab[h] = 'not testable'
        else: lab[h] = 'supported' if rej[h] else 'not supported'
    res['holm_reject'] = rej; res['kfg_label'] = lab
    res['label'] = {h: {'supported': 'CHANGED (now readable: supported)', 'not supported': 'CHANGED (now readable: not supported)',
                        'not testable': 'REPLICATED (not testable)', 'excluded': 'EXCLUDED'}[lab[h]] for h in HYP}
    res['verdicts_csv'] = {h: {'supported': 'CONFIRMED', 'not supported': 'NO-SIGNAL', 'not testable': 'NOT TESTABLE', 'excluded': 'EXCLUDED'}[lab[h]] for h in HYP}
    sub = [e for e in ho if e['name'] not in LOO4]; r4 = test_corpus(real_xs(), np.random.default_rng(SEEDS['loo4']), sub)
    res['loo_top4_desc'] = dict(dropped=list(LOO4), n_khipus=len(sub), **r4)
    res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1)
    log('real', res['real'], res['holm_reject'], res['label'], res['loo_top4_desc'])
