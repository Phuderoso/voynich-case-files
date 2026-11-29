#!/usr/bin/env python3
"""C134 - F-SPACE step 1: are ZL3b's uncertain spaces (',') placed where the certain word boundaries ('.') of the
same glyph contexts predict?  Cross-fitted boundary-propensity model (trained on '.' vs no-gap junctions of OTHER
folios only; ',' sites never in training), within-line relabelling null with exact finite-population moments,
gates priced first on Latin / Italian controls with planted uncertain marks.

Usage:
  python3 tools/c134_space_propensity.py struct OUT.json   counts only (no score, no statistic) on the manuscript
  python3 tools/c134_space_propensity.py unit              synthetic unit test of the z test (no manuscript, no corpora)
  python3 tools/c134_space_propensity.py gates OUTDIR      controls only (gates priced before the freeze; no manuscript statistic)
  python3 tools/c134_space_propensity.py run OUTDIR        gates on controls FIRST, then the manuscript, one frozen run
  python3 tools/c134_space_propensity.py smoke OUTDIR      code-path test, 3 sims, manuscript labels destroyed by a shuffle
Seeds 11920 (folds), 11921 (Latin plants), 11922 (Italian plants), 11923 (MC permutation check), 11924 (page bootstrap),
11925 (unit test); 11926-11927 reserved.  Next free 11928.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, os, re, json, math, time, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from c003_position_rigidity import gutenberg          # unchanged C003 Gutenberg reader (credited)

ZL = os.path.join(ROOT, 'data', 'ZL3b-n.txt'); IT = os.path.join(ROOT, 'data', 'IT2a-n.txt')
CORP = os.path.join(ROOT, 'data', 'corpora')
CONTROLS = [('latin_caesar', 'pg218.txt', 11921), ('italian_dante', 'pg1012.txt', 11922)]
SEED_FOLD, SEED_MC, SEED_BOOT, SEED_UNIT = 11920, 11923, 11924, 11925
K_FOLDS, KAPPA = 5, 4.0
ALPHA = 0.05
LADDER = [(0.0, 250), (0.05, 100), (0.10, 250), (0.25, 100), (0.50, 100), (0.60, 200), (0.75, 200), (0.90, 250), (0.95, 100), (1.0, 250)]
N_WORKERS = 4       # the 4 (stratum size x control) blocks run in parallel processes; each block has its own seed stream
B_T3 = 200          # page-bootstrap replicates for the T3 standard error inside control simulations
R_MC, B_BOOT, CTRL_LINES_PER_PAGE = 2000, 1000, 30
N, S, C = 0, 1, 2                                       # junction labels: no gap, certain space, uncertain space
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z#]|[.,]')
T0 = time.time(); SMOKE = False; GATES_ONLY = False
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

# ------------------------------------------------------------------ manuscript parsing (frozen)
def headers(path):
    meta = {}
    for raw in open(path, encoding='utf-8', errors='replace'):
        h = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if h: meta[h.group(1)] = dict(re.findall(r'\$(\w)=(\S+)', h.group(2)))
    return meta

def clean(t):
    t = t.replace('<->', '|')                       # drawing interruption = segment break, no junction across it
    t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'@\d+;', '#', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t).replace('{', '').replace('}', '').replace("'", '')
    return re.sub(r'[^a-z.,|#]', '#', t)            # '?', stray capitals -> '#' (uncertain glyph)

def ms_lines(path):
    """[(page, L, folio, segments)], segment = (glyphs, seps) with len(seps) = len(glyphs) - 1, sep in {N,S,C}."""
    meta = headers(path); out = []
    for raw in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r'<(f\w+)\.(\d+),([@+=*&~/!-])(\w+)>\s*(.*)', raw.rstrip('\n'))
        if not m or not m.group(4).startswith('P'): continue
        page = m.group(1); segs = []; off = 0
        for part in clean(m.group(5)).split('|'):
            seg_off = off; off += len(re.sub(r'[.,]', '', part))
            toks = GLYPH.findall(part); g, s, pend = [], [], N
            for tk in toks:
                if tk in '.,':
                    if g: pend = S if tk == '.' else C
                    continue
                if g: s.append(pend)
                g.append(tk); pend = N
            if len(g) >= 2: segs.append((g, s, seg_off))
        if segs:
            fol = re.match(r'f(\d+)', page)
            out.append((page, meta.get(page, {}).get('L'), int(fol.group(1)) if fol else -1, segs, m.group(2)))
    return out

def ctrl_lines(fname):
    """control: each text line -> one segment; words joined, S between words, N inside words; pages of 30 lines."""
    out = []
    for i, ws in enumerate(gutenberg(os.path.join(CORP, fname))):
        g, s = [], []
        for w in ws:
            if g: s.append(S)
            for j, ch in enumerate(w):
                if j: s.append(N)
                g.append(ch)
        if len(g) >= 2: out.append((f'p{i // CTRL_LINES_PER_PAGE}', 'X', i // (2 * CTRL_LINES_PER_PAGE), [(g, s, 0)], str(i)))
    return out

# ------------------------------------------------------------------ junction table
def junctions(lines, vocab=None):
    """arrays: lab, line id, folio, page index, ctx keys (l2,l1,r1,r2 glyph ids), excl ('#' at l1 or r1)."""
    vocab = dict(vocab or {'^': 0, '$': 1}); rows = []; pages = {}
    def gid(x):
        if x not in vocab: vocab[x] = len(vocab)
        return vocab[x]
    for li, (page, L, fol, segs, _) in enumerate(lines):
        pi = pages.setdefault(page, len(pages))
        for g, s, off in segs:
            ids = [gid(x) for x in g]; cp = off
            for j, lab in enumerate(s):
                cp += len(g[j])
                l2 = ids[j - 1] if j >= 1 else 0; r2 = ids[j + 2] if j + 2 < len(ids) else 1
                rows.append((lab, li, fol, pi, l2, ids[j], ids[j + 1], r2, int(g[j] == '#' or g[j + 1] == '#'), cp))
    a = np.array(rows, np.int64)
    return dict(lab=a[:, 0], line=a[:, 1], fol=a[:, 2], page=a[:, 3], ctx=a[:, 4:8], excl=a[:, 8].astype(bool), cpos=a[:, 9],
                G=len(vocab), npages=len(pages))

def folds_of(fol, seed, tag):
    u = np.unique(fol); rng = np.random.default_rng([seed, tag]); perm = rng.permutation(u)
    f = {v: i % K_FOLDS for i, v in enumerate(perm)}
    return np.array([f[v] for v in fol])

def crossfit(J, lab, fold):
    """out-of-fold P(space | context): interpolated (l1,r1) -> (l2,l1,r1,r2), kappa 4; trained on S vs N only."""
    G = J['G']; c = J['ctx']; k1 = c[:, 1] * G + c[:, 2]; k2 = ((c[:, 0] * G + c[:, 1]) * G + c[:, 2]) * G + c[:, 3]
    _, k2 = np.unique(k2, return_inverse=True); n2 = k2.max() + 1
    score = np.full(len(lab), np.nan); ok = ~J['excl']
    for f in range(K_FOLDS):
        tr = ok & (fold != f) & (lab != C); te = ok & (fold == f)
        isS = (lab[tr] == S).astype(float)
        p0 = (isS.sum() + 0.5) / (tr.sum() + 1.0)
        s1 = np.bincount(k1[tr], isS, G * G); n1 = np.bincount(k1[tr], None, G * G); p1 = (s1 + KAPPA * p0) / (n1 + KAPPA)
        s2 = np.bincount(k2[tr], isS, n2); n2c = np.bincount(k2[tr], None, n2)
        score[te] = (s2[k2[te]] + KAPPA * p1[k1[te]]) / (n2c[k2[te]] + KAPPA)
    return score

# ------------------------------------------------------------------ within-line relabelling null, exact moments
def zstat(score, lab, line, other, sel):
    """marks = C; eligible per line = C or `other` (N for T1, S for T2), restricted to sel.  Returns obs mean, null
    mean, null sd, z, number of marks.  Exact finite-population moments of the sum under uniform relabelling."""
    el = sel & ((lab == C) | (lab == other)); x = score[el]; ln = line[el]; m = (lab[el] == C).astype(float)
    _, ln = np.unique(ln, return_inverse=True); L = ln.max() + 1 if len(ln) else 0
    n = np.bincount(ln, None, L); k = np.bincount(ln, m, L); sx = np.bincount(ln, x, L); sxx = np.bincount(ln, x * x, L)
    K = k.sum()
    if K == 0: return dict(obs=None, mean=None, sd=None, z=None, K=0)
    mu = sx / n; var = np.maximum(sxx / n - mu * mu, 0.0)
    E = (k * mu).sum(); V = np.where(n > 1, k * (n - k) / np.maximum(n - 1, 1) * var, 0.0).sum()
    obs = (x * m).sum(); sd = math.sqrt(V)
    return dict(obs=obs / K, mean=E / K, sd=sd / K, z=(obs - E) / sd if sd > 0 else 0.0, K=int(K))

def Phi(z): return 0.5 * math.erfc(-z / math.sqrt(2))
def p_T1(r): return 1 - Phi(r['z'])          # commas MORE boundary-like than random no-gap junctions of their line
def p_T2(r): return Phi(r['z'])              # commas LESS boundary-like than certain spaces of their line

def means(score, lab, sel):
    ok = sel & ~np.isnan(score)
    m = {nm: float(score[ok & (lab == v)].mean()) if (ok & (lab == v)).any() else None for nm, v in (('N', N), ('S', S), ('C', C))}
    m['pi_hat'] = (m['C'] - m['N']) / (m['S'] - m['N']) if None not in (m['C'], m['N'], m['S']) else None
    return m

def pi_boot(score, lab, page, rng, B):
    """page-cluster bootstrap of pi_hat (no refit): returns (pi_hat, sd, [2.5, 97.5] percentiles)."""
    ok = ~np.isnan(score); _, pg = np.unique(page, return_inverse=True); P = pg.max() + 1
    sm = {v: (np.bincount(pg, np.where(ok & (lab == v), score, 0.0), P), np.bincount(pg, (ok & (lab == v)).astype(float), P)) for v in (N, S, C)}
    def est(w):
        mv = {v: (w * sm[v][0]).sum() / max((w * sm[v][1]).sum(), 1e-12) for v in (N, S, C)}
        return (mv[C] - mv[N]) / (mv[S] - mv[N])
    full = est(np.ones(P)); bs = np.array([est(np.bincount(rng.integers(0, P, P), None, P)) for _ in range(B)])
    return float(full), float(bs.std(ddof=1)), [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]

def mc_perm(score, lab, line, other, sel, R, rng):
    """Monte Carlo check of the moment z: relabel marks uniformly within line among eligible junctions."""
    el = np.flatnonzero(sel & ((lab == C) | (lab == other))); x = score[el]; ln = line[el]; m = lab[el] == C
    order = np.argsort(ln, kind='stable'); x, ln, m = x[order], ln[order], m[order]
    _, start, cnt = np.unique(ln, return_index=True, return_counts=True); kk = np.add.reduceat(m.astype(int), start)
    keep = kk > 0; start, cnt, kk = start[keep], cnt[keep], kk[keep]
    W = cnt.max(); X = np.full((len(cnt), W), np.nan)
    for i, (s0, c0) in enumerate(zip(start, cnt)): X[i, :c0] = x[s0:s0 + c0]
    obs = x[m].mean(); K = kk.sum(); sims = np.empty(R); colmask = np.arange(W)[None, :] < kk[:, None]
    for r in range(R):
        u = rng.random(X.shape); u[np.isnan(X)] = 2.0
        idx = np.argsort(u, axis=1); vals = np.take_along_axis(X, idx, 1)
        sims[r] = np.where(colmask, vals, 0.0).sum() / K
    return float(obs), sims

def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); out = [None] * len(ps); run = 0.0
    for r, i in enumerate(order): run = max(run, min(1.0, (len(ps) - r) * ps[i])); out[i] = run
    return out

# ------------------------------------------------------------------ controls
def plant(lab0, M, pi, rng):
    lab = lab0.copy(); iS = np.flatnonzero(lab0 == S); iN = np.flatnonzero(lab0 == N)
    kS = int(round(pi * M)); lab[rng.choice(iS, kS, replace=False)] = C; lab[rng.choice(iN, M - kS, replace=False)] = C
    return lab

def control_block(name, fname, seed, J_target, M, tag):
    lines = ctrl_lines(fname); J = junctions(lines)
    cum = np.cumsum([sum(len(sg[1]) for sg in l[3]) for l in lines]); nl = int(np.searchsorted(cum, J_target) + 1)
    J = junctions(lines[:nl]); fold = folds_of(J['fol'], SEED_FOLD, 100 + tag); sel = np.ones(len(J['lab']), bool)
    rng = np.random.default_rng([seed, tag]); out = dict(control=name, file=fname, sha256=sha(os.path.join(CORP, fname)),
        lines=nl, junctions=int(len(J['lab'])), spaces=int((J['lab'] == S).sum()), marks=M, ladder=[])
    for pi, nsim in LADDER:
        r1 = r2 = 0; ph = []; pb = []
        for _ in range(nsim):
            lab = plant(J['lab'], M, pi, rng); sc = crossfit(J, lab, fold)
            a = zstat(sc, lab, J['line'], N, sel); b = zstat(sc, lab, J['line'], S, sel)
            r1 += p_T1(a) <= ALPHA; r2 += p_T2(b) <= ALPHA; ph.append(means(sc, lab, sel)['pi_hat'])
            if pi in (0.60, 0.75): pb.append(pi_boot(sc, lab, J['page'], rng, B_T3)[:2])
        out['ladder'].append(dict(pi=pi, nsim=nsim, rej_T1=r1 / nsim, rej_T2=r2 / nsim, pi_hat_mean=float(np.mean(ph)),
                                  pi_hat_sd=float(np.std(ph)), boot=pb if pb else None))
        log(f'  {name} M={M} pi={pi:.2f} n={nsim}: rej T1 {r1/nsim:.3f} T2 {r2/nsim:.3f} pi_hat {np.mean(ph):.3f}')
    L = {d['pi']: d for d in out['ladder']}
    out['gates'] = {'G-FPR1 (T1 rej at pi 0 <= 0.10)': L[0.0]['rej_T1'] <= 0.10,
                    'G-FPR2 (T2 rej at pi 1 <= 0.10)': L[1.0]['rej_T2'] <= 0.10,
                    'G-POW1 (T1 rej at pi 0.10 >= 0.80)': L[0.10]['rej_T1'] >= 0.80,
                    'G-POW2 (T2 rej at pi 0.90 >= 0.80)': L[0.90]['rej_T2'] >= 0.80,
                    'G-CAL (|mean pi_hat - pi| <= 0.05 at every ladder point)': all(abs(d['pi_hat_mean'] - d['pi']) <= 0.05 for d in out['ladder'])}
    return out

# ------------------------------------------------------------------ IT2a descriptive concordance
def it2a_sep_at_commas(zl_lines):
    """for ZL lines whose separator-free glyph string equals IT2a's (same locus), does IT2a write a separator at each
    ZL ',' position?  Returns {(page,lineno-in-file-order index): [bool per comma junction in order]}."""
    def raw(path):
        d = {}
        for r in open(path, encoding='utf-8', errors='replace'):
            m = re.match(r'<(f\w+)\.(\d+),([@+=*&~/!-])(\w+)>\s*(.*)', r.rstrip('\n'))
            if m and m.group(4).startswith('P'): d[(m.group(1), m.group(2))] = clean(m.group(5)).replace('|', '.')
        return d
    zr, ir = raw(ZL), raw(IT); res = {}
    for key, zt in zr.items():
        it = ir.get(key)
        if it is None: continue
        zg = re.sub(r'[.,]', '', zt); ig = re.sub(r'[.,]', '', it)
        if zg != ig or '#' in zg: continue
        def sepset(t):
            s, pos = {}, 0
            for ch in t:
                if ch in '.,': s[pos] = ch
                else: pos += 1
            return s
        zs, iset = sepset(zt), sepset(it)
        res[key] = {p: (p in iset) for p, ch in zs.items() if ch == ','}
    return res

# ------------------------------------------------------------------ modes
def struct_counts():
    lines = ms_lines(ZL); J = junctions(lines); meta = headers(ZL); out = {}
    Ls = np.array([lines[i][1] for i in J['line']], dtype=object)
    for L in ('A', 'B', None):
        sel = (Ls == L) if L else np.array([x not in ('A', 'B') for x in Ls])
        tag = L or 'no $L (EXCLUDED)'
        out[tag] = dict(lines=int(len(np.unique(J['line'][sel]))), pages=int(len(np.unique(J['page'][sel]))),
            N=int(((J['lab'] == N) & sel & ~J['excl']).sum()), S=int(((J['lab'] == S) & sel & ~J['excl']).sum()),
            C=int(((J['lab'] == C) & sel & ~J['excl']).sum()), excluded_hash_context=int((sel & J['excl']).sum()),
            excluded_C_hash=int((sel & J['excl'] & (J['lab'] == C)).sum()),
            lines_with_C=int(len(np.unique(J['line'][sel & (J['lab'] == C) & ~J['excl']]))))
    return out, J, lines

def unit():
    rng = np.random.default_rng(SEED_UNIT); rej = 0; nrep = 400
    for _ in range(nrep):
        nl = 800; n = rng.integers(10, 50, nl); line = np.repeat(np.arange(nl), n); x = rng.beta(0.5, 3, len(line))
        lab = np.zeros(len(line), int); lab[rng.random(len(line)) < 0.03] = C
        rej += p_T1(zstat(x, lab, line, N, np.ones(len(line), bool))) <= ALPHA
    print(json.dumps(dict(unit='moment-z T1 under exchangeable labels', nrep=nrep, rej=rej / nrep)))

def run(outdir):
    os.makedirs(outdir, exist_ok=True); R = dict(cycle='C134', tool_sha256=sha(__file__), zl3b_sha256=sha(ZL), it2a_sha256=sha(IT),
        started=time.strftime('%Y-%m-%d %H:%M:%S %Z'))
    st, J, lines = struct_counts(); R['counts'] = st; log('counts', json.dumps(st))
    if SMOKE:   # code-path smoke test only: manuscript labels destroyed by a global shuffle (seed 0), output discarded
        J['lab'] = np.random.default_rng(0).permutation(J['lab'])
    Ls = np.array([lines[i][1] for i in J['line']], dtype=object)
    # --- gates FIRST (controls sized to each stratum: eligible junctions and marks)
    R['controls'] = {}
    jobs = [(nm, f, sd, st[L]['N'] + st[L]['S'] + st[L]['C'], st[L]['C'], 10 * ti + ci)
            for ti, L in enumerate(('A', 'B')) for ci, (nm, f, sd) in enumerate(CONTROLS)]
    import multiprocessing as mp
    with mp.get_context('fork').Pool(N_WORKERS) as pool: blocks = pool.starmap(control_block, jobs)
    R['controls'] = {'A': blocks[:len(CONTROLS)], 'B': blocks[len(CONTROLS):]}
    gate = {L: all(all(b['gates'].values()) for b in R['controls'][L]) for L in ('A', 'B')}
    gate1 = {L: all(b['gates']['G-FPR1 (T1 rej at pi 0 <= 0.10)'] and b['gates']['G-POW1 (T1 rej at pi 0.10 >= 0.80)'] and
                    b['gates']['G-CAL (|mean pi_hat - pi| <= 0.05 at every ladder point)'] for b in R['controls'][L]) for L in ('A', 'B')}
    gate2 = {L: all(b['gates']['G-FPR2 (T2 rej at pi 1 <= 0.10)'] and b['gates']['G-POW2 (T2 rej at pi 0.90 >= 0.80)'] and
                    b['gates']['G-CAL (|mean pi_hat - pi| <= 0.05 at every ladder point)'] for b in R['controls'][L]) for L in ('A', 'B')}
    # T3 gate: pi_A = pi_B ?  sims pair the A-sized and B-sized blocks of the same control
    g3 = []
    for ci in range(len(CONTROLS)):
        LA = {d['pi']: d for d in R['controls']['A'][ci]['ladder']}; LB = {d['pi']: d for d in R['controls']['B'][ci]['ladder']}
        def rej(xa, xb):
            return float(np.mean([2 * (1 - Phi(abs(a[0] - b[0]) / math.sqrt(a[1] ** 2 + b[1] ** 2))) <= ALPHA for a, b in zip(xa, xb)]))
        fpr = rej(LA[0.75]['boot'], LB[0.75]['boot']); pw = (rej(LA[0.75]['boot'], LB[0.60]['boot']) + rej(LA[0.60]['boot'], LB[0.75]['boot'])) / 2
        g3.append(dict(control=CONTROLS[ci][0], fpr_075_075=fpr, power_delta_015=pw, pass_=fpr <= 0.10 and pw >= 0.80))
        log(f'  T3 gate {CONTROLS[ci][0]}: FPR {fpr:.3f} power {pw:.3f}')
    R['T3_gate'] = g3; gate3 = all(d['pass_'] for d in g3)
    R['gates_pass'] = dict(T1=gate1, T2=gate2, T3=gate3, all=gate); log('gates', json.dumps(R['gates_pass']))
    if GATES_ONLY:   # controls only (no manuscript statistic): pricing the gates before the freeze
        R['finished'] = time.strftime('%Y-%m-%d %H:%M:%S %Z')
        json.dump(R, open(os.path.join(outdir, 'C134_gates_prefreeze.json'), 'w'), indent=1, default=float); return
    # --- manuscript (fit within stratum, folds by folio)
    R['manuscript'] = {}; tests = []; itc = it2a_sep_at_commas(lines)
    for ti, L in enumerate(('A', 'B')):
        sel = (Ls == L); idx = np.flatnonzero(sel); Jl = {k: (v[idx] if isinstance(v, np.ndarray) else v) for k, v in J.items()}
        fold = folds_of(Jl['fol'], SEED_FOLD, ti); sc = crossfit(Jl, Jl['lab'], fold); s1 = ~np.isnan(sc)   # '#'-context junctions EXCLUDED
        a = zstat(sc, Jl['lab'], Jl['line'], N, s1); b = zstat(sc, Jl['lab'], Jl['line'], S, s1); mm = means(sc, Jl['lab'], s1)
        rng = np.random.default_rng([SEED_MC, ti])
        o1, n1 = mc_perm(sc, Jl['lab'], Jl['line'], N, s1 & ~np.isnan(sc), R_MC, rng)
        o2, n2 = mc_perm(sc, Jl['lab'], Jl['line'], S, s1 & ~np.isnan(sc), R_MC, rng)
        mc = dict(T1_p=float((1 + (n1 >= o1).sum()) / (R_MC + 1)), T2_p=float((1 + (n2 <= o2).sum()) / (R_MC + 1)), R=R_MC)
        rb = np.random.default_rng([SEED_BOOT, ti]); ok = ~np.isnan(sc)
        pih, pisd, pici = pi_boot(sc, Jl['lab'], Jl['page'], rb, B_BOOT)
        # AUCs (descriptive scale)
        def auc(x, y):
            v = np.concatenate([x, y])
            # midranks
            o = np.argsort(v, kind='stable'); vs = v[o]; rk = np.empty(len(v)); i = 0
            while i < len(vs):
                j = i
                while j + 1 < len(vs) and vs[j + 1] == vs[i]: j += 1
                rk[o[i:j + 1]] = (i + j) / 2 + 1; i = j + 1
            return float((rk[:len(x)].sum() - len(x) * (len(x) + 1) / 2) / (len(x) * len(y)))
        g = lambda v: sc[ok & (Jl['lab'] == v)]
        # IT2a descriptive: score at ZL commas that IT2a writes a separator at vs not (identical-glyph lines only)
        yes, no = [], []
        for jj in np.flatnonzero(ok & (Jl['lab'] == C)):
            ln = lines[Jl['line'][jj]]; d = itc.get((ln[0], ln[4]))
            if d is None or int(Jl['cpos'][jj]) not in d: continue
            (yes if d[int(Jl['cpos'][jj])] else no).append(sc[jj])
        itd = dict(n_commas_matched=len(yes) + len(no), IT2a_separator=len(yes),
                   share=len(yes) / max(len(yes) + len(no), 1),
                   mean_score_IT2a_sep=float(np.mean(yes)) if yes else None, mean_score_IT2a_join=float(np.mean(no)) if no else None,
                   auc_sep_vs_join=auc(np.array(yes), np.array(no)) if yes and no else None)
        R['manuscript'][L] = dict(T1=dict(a, p=p_T1(a)), T2=dict(b, p=p_T2(b)), means=mm, mc_check=mc,
            pi_hat=pih, pi_hat_boot_sd=pisd, pi_hat_boot_ci95=pici,
            auc=dict(C_vs_N=auc(g(C), g(N)), S_vs_N=auc(g(S), g(N)), S_vs_C=auc(g(S), g(C))), it2a_descriptive=itd)
        tests += [(f'T1_{L}', p_T1(a)), (f'T2_{L}', p_T2(b))]
        log(L, json.dumps(R['manuscript'][L]))
    mA, mB = R['manuscript']['A'], R['manuscript']['B']
    z3 = (mA['pi_hat'] - mB['pi_hat']) / math.sqrt(mA['pi_hat_boot_sd'] ** 2 + mB['pi_hat_boot_sd'] ** 2)
    R['T3'] = dict(delta=mA['pi_hat'] - mB['pi_hat'], z=z3, p=2 * (1 - Phi(abs(z3)))); tests.append(('T3', R['T3']['p']))
    hp = holm([p for _, p in tests]); R['holm'] = {nm: h for (nm, _), h in zip(tests, hp)}
    # IT2a concordance (descriptive): pooled over lines with identical glyph strings
    R['it2a'] = it2a_block(lines, J, Ls, itc)
    R['verdict'] = verdicts(R); R['finished'] = time.strftime('%Y-%m-%d %H:%M:%S %Z')
    json.dump(R, open(os.path.join(outdir, 'C134_results.json'), 'w'), indent=1, default=float); log('verdict', json.dumps(R['verdict']))

def it2a_block(lines, J, Ls, itc):
    return dict(status='NOT TESTABLE in IT2a (IT2a encodes no uncertain-space mark: 0 commas in paragraph text)',
                lines_with_identical_glyphs_and_ZL_commas=len([k for k, v in itc.items() if v]),
                ZL_commas_on_those_lines=sum(len(v) for v in itc.values()),
                IT2a_separator_at_ZL_comma=sum(sum(v.values()) for v in itc.values()))

def verdicts(R):
    out = {}
    for L in ('A', 'B'):
        g1, g2 = R['gates_pass']['T1'][L], R['gates_pass']['T2'][L]
        r1 = R['holm'][f'T1_{L}'] <= ALPHA; r2 = R['holm'][f'T2_{L}'] <= ALPHA
        if not g1 and not g2: v = 'NOT TESTABLE (gates)'
        elif not g1: v = 'T1 NOT TESTABLE; T2 ' + ('rejects' if r2 else 'does not reject')
        elif not g2: v = ('T1 rejects (commas above random junctions)' if r1 else 'T1 does not reject') + '; T2 NOT TESTABLE'
        elif r1 and r2: v = 'HALF-BOUNDARY (commas above random no-gap junctions AND below certain spaces of the same lines)'
        elif r1: v = 'SPACE-LIKE (commas above random junctions; not distinguishable from certain spaces)'
        elif r2: v = 'NON-BOUNDARY (commas below spaces; not above random junctions)'
        else: v = 'UNRESOLVED'
        out[L] = v
    out['T3 (pi_A = pi_B)'] = 'NOT TESTABLE (gates)' if not R['gates_pass']['T3'] else (
        'DIFFERENT (Holm p <= 0.05)' if R['holm']['T3'] <= ALPHA else 'NO DIFFERENCE DETECTED')
    return out

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'struct':
        st, _, _ = struct_counts(); json.dump(st, open(sys.argv[2], 'w'), indent=1); print(json.dumps(st, indent=1))
    elif mode == 'unit': unit()
    elif mode == 'run': run(sys.argv[2])
    elif mode == 'gates':
        GATES_ONLY = True; run(sys.argv[2])
    elif mode == 'smoke':
        SMOKE = True; LADDER = [(pi, 3) for pi, _ in LADDER]; R_MC, B_BOOT, B_T3 = 20, 10, 10; run(sys.argv[2])
