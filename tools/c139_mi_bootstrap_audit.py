#!/usr/bin/env python3
"""C139 (AUDIT of earlier bootstrap intervals on plug-in entropy / MI / coupling statistics, after the C138 defect).
Pre-registered in case-file/C139-bootstrap-audit.md. For each audited cycle the PUBLISHED interval (resampling WITH
replacement) is compared with a half-sampling interval WITHOUT replacement (m = floor(n/2) of the cycle's own resampling
units, deviations d = theta_m - mean(theta_m) rescaled by sqrt(m/(n-m)), basic/reflected form
[theta_hat - q97.5(d), theta_hat - q2.5(d)]); for C003 (fixed 6000-word samples) the comparator is a 6000-word sample of
distinct blocks, rescaled by sqrt(n/(n-m)) to the spread of an independent 6000-word text, centred on its own mean.
Frozen modules are imported unchanged; the cycle's own random stream is left untouched (the comparator uses its own seed),
so the published numbers must reproduce exactly in a scratch directory (reproduction check) and only decisions that
consume the interval are re-evaluated.
Subcommands: controls | c003 | c041 | c042 | c105 | published | merge.  Seeds 11947 P1, 11948 P2, 11949 P3, 11950 C003,
11951 C041, 11952 C042, 11953 C105; next free 11954.  Run each under timeout 600.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, json, time, math, shutil, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
OUT = os.path.join(REPO, 'analysis')
T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
def dump(name, obj): json.dump(obj, open(os.path.join(OUT, name), 'w'), indent=1, default=float); log('wrote', name)

def basic(theta, dev_samples, scale, lo=2.5, hi=97.5):
    d = np.asarray(dev_samples, float); d = (d - d.mean()) * scale
    return [float(theta - np.percentile(d, hi)), float(theta - np.percentile(d, lo))]

# ---------------------------------------------------------------- planted controls
def mi_plugin(x, y, A):
    c = np.bincount(x * A + y, minlength=A * A).reshape(A, A).astype(float); n = c.sum()
    pxy = c / n; px = pxy.sum(1, keepdims=True); py = pxy.sum(0, keepdims=True); nz = pxy > 0
    return float((pxy[nz] * np.log2(pxy[nz] / (px @ py)[nz])).sum())

def excess(x, y, A, rng, P=10):
    return mi_plugin(x, y, A) - float(np.mean([mi_plugin(x, rng.permutation(y), A) for _ in range(P)]))

def mi_true(pa, cond):
    pxy = pa[:, None] * cond; py = pxy.sum(0); nz = pxy > 0
    return float((pxy[nz] * np.log2(pxy[nz] / (pa[:, None] * py[None, :])[nz])).sum())

def mi_model(seed, lam, A=12):
    r = np.random.default_rng([seed, 0]); pa = r.dirichlet(np.ones(A) * 2); q = r.dirichlet(np.ones(A) * 2)
    f = r.permutation(A); cond = (1 - lam) * q[None, :] + lam * np.eye(A)[f]
    return pa, cond

def mi_sample(rng, pa, cond, U, k):
    A = len(pa); x = rng.choice(A, size=U * k, p=pa)
    cum = cond.cumsum(1); y = (rng.random(U * k)[:, None] > cum[x]).sum(1); y = np.minimum(y, A - 1)
    return x.reshape(U, k), y.reshape(U, k)

def control_mi(seed, lam, U, k, REPS=200, B=200, MC=2000):
    pa, cond = mi_model(seed, lam); A = len(pa); rng = np.random.default_rng([seed, 1])
    tm = [excess(*[z.ravel() for z in mi_sample(rng, pa, cond, U, k)], A, rng) for _ in range(MC)]
    T = float(np.mean(tm)); res = dict(true_MI=mi_true(pa, cond), target_T=T, T_mc_se=float(np.std(tm) / math.sqrt(MC)),
                                       units=U, pairs_per_unit=k, lam=lam)
    rng = np.random.default_rng([seed, 2]); cw = cs = 0; wr_w, hs_w = [], []; m = U // 2; sc = math.sqrt(m / (U - m))
    for _ in range(REPS):
        X, Y = mi_sample(rng, pa, cond, U, k); th = excess(X.ravel(), Y.ravel(), A, rng)
        wr = [excess(X[i].ravel(), Y[i].ravel(), A, rng) for i in (rng.integers(0, U, U) for _ in range(B))]
        hs = [excess(X[i].ravel(), Y[i].ravel(), A, rng) for i in (rng.choice(U, m, replace=False) for _ in range(B))]
        ci_wr = np.percentile(wr, [2.5, 97.5]); ci_hs = basic(th, hs, sc)
        cw += ci_wr[0] <= T <= ci_wr[1]; cs += ci_hs[0] <= T <= ci_hs[1]
        wr_w.append(ci_wr[1] - ci_wr[0]); hs_w.append(ci_hs[1] - ci_hs[0])
    res.update(reps=REPS, B=B, cover_with_replacement=int(cw), cover_half_sample=int(cs),
               median_width_wr=float(np.median(wr_w)), median_width_hs=float(np.median(hs_w)))
    return res

def h2_counts(a, A): return np.bincount(a[:-1] * A + a[1:], minlength=A * A)
def H(c):
    c = c[c > 0].astype(float); p = c / c.sum(); return float(-(p * np.log2(p)).sum())
def h2_from(bc, A): return H(bc) - H(bc.reshape(A, A).sum(1))

def markov(rng, Pm, n, reps):
    A = len(Pm); cum = Pm.cumsum(1); s = np.empty((reps, n), np.int64); s[:, 0] = rng.integers(0, A, reps)
    u = rng.random((reps, n))
    for t in range(1, n): s[:, t] = np.minimum((u[:, t, None] > cum[s[:, t - 1]]).sum(1), A - 1)
    return s

def control_h2(seed, A=20, n=50000, NB=20, REPS=200, B=200, MC=300):
    r = np.random.default_rng([seed, 0]); Pm = r.dirichlet(np.ones(A) * 0.3, size=A)
    w, v = np.linalg.eig(Pm.T); pi = np.real(v[:, np.argmin(abs(w - 1))]); pi = pi / pi.sum()
    hrate = float(-(pi[:, None] * Pm * np.log2(np.where(Pm > 0, Pm, 1))).sum())
    rng = np.random.default_rng([seed, 1]); S = markov(rng, Pm, n, MC)
    T = float(np.mean([h2_from(h2_counts(s, A), A) for s in S]))
    res = dict(true_entropy_rate=hrate, target_T=T, n=n, blocks=NB)
    S = markov(np.random.default_rng([seed, 2]), Pm, n, REPS); rng = np.random.default_rng([seed, 3])
    e = np.linspace(0, n, NB + 1).astype(int); cw = cs = 0; wr_w, hs_w = [], []; m = NB // 2
    for s in S:
        blk = np.array([h2_counts(s[e[b]:e[b + 1]], A) for b in range(NB)]); th = h2_from(blk.sum(0), A)
        wr = [h2_from(blk[rng.integers(0, NB, NB)].sum(0), A) for _ in range(B)]
        hs = [h2_from(blk[rng.choice(NB, m, replace=False)].sum(0), A) for _ in range(B)]
        ci_wr = np.percentile(wr, [2.5, 97.5]); ci_hs = basic(th, hs, math.sqrt(m / (NB - m)))
        cw += ci_wr[0] <= T <= ci_wr[1]; cs += ci_hs[0] <= T <= ci_hs[1]
        wr_w.append(ci_wr[1] - ci_wr[0]); hs_w.append(ci_hs[1] - ci_hs[0])
    res.update(reps=REPS, B=B, cover_with_replacement=int(cw), cover_half_sample=int(cs),
               median_width_wr=float(np.median(wr_w)), median_width_hs=float(np.median(hs_w)))
    return res

GC_MIN = 182   # of 200 (nominal 95 %; ~3 binomial sd allowance)
def cmd_controls():
    R = dict(cycle='C139', part='planted controls', gate_min=GC_MIN)
    R['P1_edge_MI'] = control_mi(11947, 0.20, 400, 12, B=100); log('P1', R['P1_edge_MI'])
    R['P2_line_null'] = control_mi(11948, 0.0, 480, 4, B=100); log('P2', R['P2_line_null'])
    R['P3_h2'] = control_h2(11949); log('P3', R['P3_h2'])
    R['GC_pass'] = all(R[k]['cover_half_sample'] >= GC_MIN for k in ('P1_edge_MI', 'P2_line_null', 'P3_h2'))
    R['elapsed_s'] = round(time.time() - T0, 1); dump('C139_controls.json', R)

# ---------------------------------------------------------------- scratch runner for frozen mains
def scratch(name):
    d = f'/tmp/c139_scratch_{name}'
    if os.path.exists(d): shutil.rmtree(d)
    os.makedirs(d); os.symlink(os.path.join(REPO, 'data'), os.path.join(d, 'data')); os.symlink(HERE, os.path.join(d, 'tools'))
    shutil.copytree(OUT, os.path.join(d, 'analysis'), ignore=shutil.ignore_patterns('*ckpt*'))
    os.chdir(d); return d

def cmp_tree(a, b, path='', diffs=None, skip=('runtime_s', 'elapsed_s')):
    if diffs is None: diffs = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k in skip: continue
            if k not in a or k not in b: diffs.append(path + '/' + str(k) + ' missing'); continue
            cmp_tree(a[k], b[k], path + '/' + str(k), diffs, skip)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): diffs.append(path + ' length')
        for i, (x, y) in enumerate(zip(a, b)): cmp_tree(x, y, f'{path}[{i}]', diffs, skip)
    elif isinstance(a, float) or isinstance(b, float):
        try:
            if not (abs(float(a) - float(b)) <= 1e-9 * max(1, abs(float(b))) or (math.isnan(float(a)) and math.isnan(float(b)))): diffs.append(path)
        except Exception: diffs.append(path)
    elif a != b: diffs.append(path)
    return diffs

class AltMap:
    """published upper bound -> half-sample upper bound; also resolves bounds divided by log2(alphabet)."""
    def __init__(self): self.rec = []; self.calls = 0; self.missing = 0
    def add(self, pub_hi, sub_hi): self.rec.append((float(pub_hi), float(sub_hi)))
    def get(self, ci_hi):
        self.calls += 1
        for p, s in reversed(self.rec):
            if p == ci_hi: return s
        for p, s in reversed(self.rec):
            if ci_hi > 0:
                r = p / ci_hi; A = 2 ** r
                if r > 1 and abs(A - round(A)) < 1e-6: return s / r
        self.missing += 1; return None

def run_entropy(cyc, seed):
    import importlib
    scratch(cyc); C41 = importlib.import_module('c041_conditional_entropy'); srng = np.random.default_rng(seed)
    alt = AltMap(); records = []
    if cyc == 'c041':
        M = C41; orig = C41.boot_ci
        def boot(a, A, rng, norm=False):
            ci = orig(a, A, rng, norm)
            e = np.linspace(0, len(a), C41.NBLK + 1).astype(int); blk = [C41.big_counts(a[e[b]:e[b + 1]], A) for b in range(C41.NBLK)]
            al = int((np.bincount(a, minlength=A) > 0).sum()); nm = math.log2(al) if norm else 1.0
            th = C41.h_from_big(sum(blk), A) / nm; m = C41.NBLK // 2
            hs = [C41.h_from_big(sum(blk[b] for b in srng.choice(C41.NBLK, m, replace=False)), A) / nm for _ in range(C41.NBOOT)]
            sub = basic(th, hs, math.sqrt(m / (C41.NBLK - m))); alt.add(ci[1], sub[1])
            records.append(dict(k=2, norm=norm, n=int(len(a)), theta_blocks=th, pub=list(ci), sub=sub)); return ci
        C41.boot_ci = boot
    else:
        M = importlib.import_module('c042_entropy_profile'); orig = M.boot_ci_profile
        def boot(a, rng, which_ks=(2, 3, 4)):
            ci = orig(a, rng, which_ks)
            blks = {k: M.block_ngram_counters(a, k) for k in M.KS}; m = M.NBLK // 2
            allb = {k: M.merge_counters(blks[k], range(M.NBLK)) for k in M.KS}
            hs = {k: [] for k in which_ks}
            for _ in range(M.NBOOT):
                idx = srng.choice(M.NBLK, m, replace=False); mg = {k: M.merge_counters(blks[k], idx) for k in M.KS}
                for k in which_ks: hs[k].append(M.hk_from_counters(mg[k], mg[k - 1] if k >= 2 else None))
            for k in which_ks:
                th = M.hk_from_counters(allb[k], allb[k - 1] if k >= 2 else None); sub = basic(th, hs[k], math.sqrt(m / (M.NBLK - m)))
                alt.add(ci[k][1], sub[1]); records.append(dict(k=k, n=int(len(a)), theta_blocks=th, pub=list(ci[k]), sub=sub))
            return ci
        M.boot_ci_profile = boot
    orig_low = M.low_call
    flips = []
    def low(h, ci_hi, nat_min):
        a = alt.get(ci_hi); o = orig_low(h, ci_hi, nat_min)
        if a is None: return o
        n_ = orig_low(h, a, nat_min)
        if n_ != o: flips.append(dict(h=h, pub_hi=ci_hi, sub_hi=a, nat_min=nat_min, published=o, half_sample=n_))
        return n_
    M.low_call = low
    if cyc == 'c041': C41.low_call = low
    pubf = os.path.join(OUT, 'C041_results.json' if cyc == 'c041' else 'C042_results.json')
    M.main()
    fresh = json.load(open('analysis/' + os.path.basename(pubf))); pub = json.load(open(pubf))
    # reproduction check on everything except decision fields
    dec = ('verdicts', 'gates', 'natural_loo_low', 'natural_loo_low_k2')
    diffs_nondec = [d for d in cmp_tree(fresh, pub) if not d.startswith(tuple('/' + x for x in dec))]
    diffs_dec = [d for d in cmp_tree(fresh, pub) if d.startswith(tuple('/' + x for x in dec))]
    R = dict(cycle='C139', audited=cyc.upper(), seed=seed, records=records, lowcall_flips=flips,
             altmap_calls=alt.calls, altmap_unresolved=alt.missing, reproduction_nondecision_diffs=diffs_nondec,
             decision_diffs=diffs_dec, published_decisions={k: pub.get(k) for k in dec if k in pub},
             half_sample_decisions={k: fresh.get(k) for k in dec if k in fresh})
    os.chdir(REPO); R['elapsed_s'] = round(time.time() - T0, 1); dump(f'C139_{cyc}.json', R)

# ---------------------------------------------------------------- C003
def cmd_c003():
    import c003_position_rigidity as c
    rng = random.Random(20261104); C = 'data/corpora/'; os.chdir(REPO)
    V = c.voynich(); Vj = c.voynich(split_commas=False)
    texts = {'V': V, "V'": Vj, 'V_A': c.voynich(lang='A'), 'V_B': c.voynich(lang='B'),
             'LA_caesar': c.gutenberg(C + 'pg218.txt'), 'LA_descartes': c.gutenberg(C + 'pg23306.txt'),
             'IT_dante': c.gutenberg(C + 'pg1012.txt'), 'ES_quijote': c.gutenberg(C + 'pg2000.txt'),
             'HE': c.hebrew(C + 'Gen.xml'), 'HEm': c.hebrew(C + 'Gen.xml', True)}
    texts['LAv'] = c.devowel(texts['LA_caesar']); texts['ITv'] = c.devowel(texts['IT_dante'])
    texts['PLANT_caesar_finals'] = c.plant_finals(texts['LA_caesar'])
    texts['NEG_V_shuffled'] = [[''.join(rng.sample(c.units(w), len(c.units(w)))) for w in l] for l in V]
    srng = random.Random(11950); pub = json.load(open(os.path.join(OUT, 'C003_results.json')))
    def sub(lines, tok=None, raw=False, nboot=c.NBOOT):
        flat = [w for l in lines for w in l]; blocks = [flat[i:i + c.BLOCK] for i in range(0, len(flat) - c.BLOCK + 1, c.BLOCK)]
        nb = len(blocks); mb = -(-c.NW // c.BLOCK); Rs = []
        for _ in range(nboot):
            s = [w for i in srng.sample(range(nb), mb) for w in blocks[i]]
            Rs.append(c.rigidity(s[:c.NW], raw, tok)[0])
        mu = float(np.mean(Rs)); sc = math.sqrt(nb / (nb - mb)); d = (np.array(Rs) - mu) * sc
        return dict(R_mean_wor=mu, lo=float(mu + np.percentile(d, c.CI[0])), hi=float(mu + np.percentile(d, c.CI[1])),
                    n_words=len(flat), blocks=nb, scale=sc)
    out = dict(cycle='C139', audited='C003', seed=11950, texts={})
    for k, L in texts.items():
        tok = (lambda w: list(w)) if not k.startswith(('V', 'NEG')) else None
        if k == 'NEG_V_shuffled': tok = None
        out['texts'][k] = dict(sub(L, tok), pub=[pub['texts'][k]['R_lo'], pub['texts'][k]['R_hi']], pub_mean=pub['texts'][k]['R_mean'])
        log(k, 'done')
    out['texts']['V_rawEVA'] = dict(sub(V, raw=True), pub=[pub['texts']['V_rawEVA']['R_lo'], pub['texts']['V_rawEVA']['R_hi']],
                                    pub_mean=pub['texts']['V_rawEVA']['R_mean'])
    dump('C139_c003.json', out)
    seed = V[:3]; G1 = []
    for s in range(10):
        g = random.Random(1000 + s); G1.append(dict(sub(c.generator(seed, g), tok=c.gen_tok, nboot=100), pub=[pub['G1'][s]['R_lo'], pub['G1'][s]['R_hi']], pub_mean=pub['G1'][s]['R_mean']))
    out['G1'] = G1; log('G1 done'); dump('C139_c003.json', out)
    # reduced D1 false-positive calibration (10 of the 40 splits per text, 50 of 200), comparator intervals
    fp, tot = 0, 0
    for k in ['LA_caesar', 'LA_descartes', 'IT_dante', 'ES_quijote', 'HE']:
        flat = [w for l in texts[k] for w in l]; blocks = [flat[i:i + c.BLOCK] for i in range(0, len(flat) - c.BLOCK + 1, c.BLOCK)]
        for r in range(10):
            gg = random.Random(r); A, B = [], []
            for b in blocks: (A if gg.random() < 0.5 else B).append(b)
            a = sub(A, tok=lambda w: list(w), nboot=60); b_ = sub(B, tok=lambda w: list(w), nboot=60)
            tot += 1; fp += (a['lo'] > b_['hi']) or (b_['lo'] > a['hi'])
    out['calibration_reduced'] = dict(splits=tot, false_positives=fp); out['elapsed_s'] = round(time.time() - T0, 1)
    dump('C139_c003.json', out)

# ---------------------------------------------------------------- C105
def cmd_c105():
    os.chdir(REPO); import c105_edge_pair_break as X
    import c104_rhythm_line_breaks as C4
    pub = json.load(open(os.path.join(OUT, 'C105_results.json'))); srng = np.random.default_rng(11953); B = 500
    out = dict(cycle='C139', audited='C105', seed=11953, B=B, RB=X.RB, subsets={})
    for k, f in X.FILES:
        pr = C4.parse_runs(f)
        for L in 'AB':
            s = f'{k}|{L}'; S = X.E(X.lens_runs(pr[L])); n = len(S.runs); m = n // 2; d = []
            for _ in range(B):
                Sb = X.E([S.runs[i] for i in srng.choice(n, m, replace=False)])
                d.append(Sb.test('E', srng, X.RB)['D'] - Sb.test('N', srng, X.RB)['D'])
            th = pub['H2'][s]['delta']; ci = basic(th, d, math.sqrt(m / (n - m)))
            rd = 'BREAK HIGHER' if ci[0] > 0 else 'BREAK LOWER' if ci[1] < 0 else 'no difference resolved'
            out['subsets'][s] = dict(runs=n, m=m, delta=th, pub=pub['H2'][s]['ci'], pub_reading=pub['H2'][s]['reading'], sub=ci, sub_reading=rd)
            log(s, out['subsets'][s]); dump('C139_c105.json', out)
    out['elapsed_s'] = round(time.time() - T0, 1); dump('C139_c105.json', out)

# ---------------------------------------------------------------- published-only COV (C081, C138, plus all audited)
def cmd_published():
    os.chdir(REPO)
    out = dict(cycle='C139', part='published-number coverage')
    def walk(o, path, acc):
        if isinstance(o, dict):
            for k, v in o.items(): walk(v, path + '/' + k, acc)
            for est, cik in (('K', 'ci'), ('R_line', 'ci'), ('delta', 'ci'), ('h2', 'ci95'), ('h2_norm', 'ci95_norm'),
                             ('h2', 'h2_ci95'), ('h3', 'h3_ci95'), ('h4', 'h4_ci95'),
                             ('h2_norm', 'h2_norm_ci95'), ('h3_norm', 'h3_norm_ci95'), ('h4_norm', 'h4_norm_ci95')):
                if est in o and cik in o and isinstance(o[cik], list) and len(o[cik]) == 2 and isinstance(o[est], (int, float)):
                    lo, hi = o[cik]; acc.append(dict(path=path, est=est, value=o[est], ci=[lo, hi], covers=bool(lo <= o[est] <= hi)))
        elif isinstance(o, list):
            for i, v in enumerate(o): walk(v, f'{path}[{i}]', acc)
    for f in ('C041_results.json', 'C042_results.json', 'C081_results.json', 'C105_results.json', 'C138_results_ZL3b.json',
              'C138_results_IT2a.json', 'C138_results_RF1b.json'):
        acc = []; walk(json.load(open('analysis/' + f)), '', acc); out[f] = acc
        log(f, f'{sum(not a["covers"] for a in acc)} of {len(acc)} intervals exclude their own estimate')
    dump('C139_published_cov.json', out)

# ---------------------------------------------------------------- merge: registered decision rules (case-file/C139 section 5)
WR_BAND, SHIFT_MAX = (0.67, 1.5), 0.5
def geo(pub, sub):
    wp, ws = pub[1] - pub[0], sub[1] - sub[0]
    return wp / ws if ws > 0 else float('inf'), ((pub[0] + pub[1]) / 2 - (sub[0] + sub[1]) / 2) / (ws / 2) if ws > 0 else float('inf')

def label(cov_fail, dec_change, ratios, shifts, reproduced=True):
    if not reproduced: return 'NOT REPRODUCED (no verdict)'
    if cov_fail or dec_change: return 'CORRECTION NEEDED'
    mr, ms = float(np.median(ratios)), float(np.median(np.abs(shifts)))
    if not (WR_BAND[0] <= mr <= WR_BAND[1]) or ms > SHIFT_MAX: return 'INTERVAL-ONLY'
    return 'CLEAN'

def cmd_merge():
    os.chdir(REPO); L = lambda f: json.load(open('analysis/' + f))
    ctl, pc = L('C139_controls.json'), L('C139_published_cov.json'); out = dict(cycle='C139', GC_pass=ctl['GC_pass'], cycles={})
    c138 = [a for f in ('C138_results_ZL3b.json', 'C138_results_IT2a.json', 'C138_results_RF1b.json') for a in pc[f]
            if a['path'].endswith('/real')]
    out['known_positive_C138'] = dict(H1_intervals=len(c138), exclude_own=sum(not a['covers'] for a in c138))
    out['COV_procedure_ok'] = out['known_positive_C138']['exclude_own'] == 3
    for f, cyc in (('C081_results.json', 'C081'), ('C138_results_ZL3b.json', 'C138')):
        acc = pc[f] if cyc == 'C081' else [a for g in ('C138_results_ZL3b.json', 'C138_results_IT2a.json', 'C138_results_RF1b.json') for a in pc[g]]
        out['cycles'][cyc] = dict(label='ALREADY CORRECTED (checked from published numbers)', intervals=len(acc),
                                  exclude_own=sum(not a['covers'] for a in acc), excluded=[a for a in acc if not a['covers']])
    if not (ctl['GC_pass'] and out['COV_procedure_ok']):
        for f, cyc in (('C041_results.json', 'C041'), ('C042_results.json', 'C042'), ('C105_results.json', 'C105')):
            acc = pc[f]; out['cycles'][cyc] = dict(label='COV-ONLY (method gate failed)', exclude_own=sum(not a['covers'] for a in acc))
        dump('C139_results.json', out); return
    for cyc in ('c041', 'c042'):
        r = L(f'C139_{cyc}.json'); acc = pc[cyc.upper() + '_results.json']; cf = [a for a in acc if not a['covers']]
        g = [geo(x['pub'], x['sub']) for x in r['records']]
        tx = L(cyc.upper() + '_results.json')['texts']
        ent = dict(reproduced=not r['reproduction_nondecision_diffs'] and r['altmap_unresolved'] == 0,
                   cov_fail=len(cf), cov_checked=len(acc), excluded=cf, decision_flips=len(r['lowcall_flips']), flips=r['lowcall_flips'],
                   decision_diffs=r['decision_diffs'], width_ratio_median=float(np.median([x[0] for x in g])),
                   width_ratio_range=[float(min(x[0] for x in g)), float(max(x[0] for x in g))],
                   abs_shift_median=float(np.median([abs(x[1]) for x in g])), intervals_compared=len(g))
        ent['label'] = label(len(cf) > 0, bool(r['lowcall_flips'] or r['decision_diffs']), [x[0] for x in g], [x[1] for x in g], ent['reproduced'])
        out['cycles'][cyc.upper()] = ent
    r = L('C139_c003.json'); T = r['texts']
    ctrls = ['LA_caesar', 'LA_descartes', 'IT_dante', 'ES_quijote', 'HE', 'HEm', 'LAv', 'ITv']
    cf = [k for k, v in T.items() if not (v['pub'][0] <= v['R_mean_wor'] <= v['pub'][1])]
    def d1(v, lo, hi): return {x: T[x][lo] > max(T[c][hi] for c in ctrls) for x in ('V', "V'")}
    pubd1 = {x: T[x]['pub'][0] > max(T[c]['pub'][1] for c in ctrls) for x in ('V', "V'")}
    subd1 = {x: T[x]['lo'] > max(T[c]['hi'] for c in ctrls) for x in ('V', "V'")}
    plant_pub = T['PLANT_caesar_finals']['pub'][0] > T['LA_caesar']['pub'][1]; plant_sub = T['PLANT_caesar_finals']['lo'] > T['LA_caesar']['hi']
    G = r['G1']; hw_p = np.mean([(x['pub'][1] - x['pub'][0]) / 2 for x in G]); hw_s = np.mean([(x['hi'] - x['lo']) / 2 for x in G])
    d2p = min(x['pub_mean'] for x in G) - hw_p <= T['V']['pub_mean'] <= max(x['pub_mean'] for x in G) + hw_p
    d2s = min(x['R_mean_wor'] for x in G) - hw_s <= T['V']['R_mean_wor'] <= max(x['R_mean_wor'] for x in G) + hw_s
    cal = r['calibration_reduced']; cal_ok = cal['false_positives'] / cal['splits'] <= 0.05
    g = [geo(v['pub'], [v['lo'], v['hi']]) for v in list(T.values()) + G]
    ch = (pubd1 != subd1) or (plant_pub != plant_sub) or (d2p != d2s) or (not cal_ok)
    ent = dict(cov_fail=len(cf), cov_checked=len(T), excluded=cf, D1_published=pubd1, D1_half=subd1, plant_published=plant_pub,
               plant_half=plant_sub, D2_reproduces_published=bool(d2p), D2_reproduces_half=bool(d2s), calibration_reduced=cal,
               calibration_ok=cal_ok, width_ratio_median=float(np.median([x[0] for x in g])),
               width_ratio_range=[float(min(x[0] for x in g)), float(max(x[0] for x in g))],
               abs_shift_median=float(np.median([abs(x[1]) for x in g])), intervals_compared=len(g))
    ent['label'] = label(len(cf) > 0, ch, [x[0] for x in g], [x[1] for x in g]); out['cycles']['C003'] = ent
    r = L('C139_c105.json'); S = r['subsets']; acc = pc['C105_results.json']; cf = [a for a in acc if not a['covers']]
    g = [geo(v['pub'], v['sub']) for v in S.values()]; ch = any(v['pub_reading'] != v['sub_reading'] for v in S.values())
    ent = dict(cov_fail=len(cf), cov_checked=len(acc), excluded=cf, readings={k: [v['pub_reading'], v['sub_reading']] for k, v in S.items()},
               width_ratio_median=float(np.median([x[0] for x in g])), width_ratio_range=[float(min(x[0] for x in g)), float(max(x[0] for x in g))],
               abs_shift_median=float(np.median([abs(x[1]) for x in g])), intervals_compared=len(g))
    ent['label'] = label(len(cf) > 0, ch, [x[0] for x in g], [x[1] for x in g]); out['cycles']['C105'] = ent
    out['elapsed_s'] = round(time.time() - T0, 1); dump('C139_results.json', out)

if __name__ == '__main__':
    c = sys.argv[1]
    {'controls': cmd_controls, 'c003': cmd_c003, 'c041': lambda: run_entropy('c041', 11951),
     'c042': lambda: run_entropy('c042', 11952), 'c105': cmd_c105, 'published': cmd_published, 'merge': cmd_merge}[c]()
