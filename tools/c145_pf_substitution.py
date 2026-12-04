#!/usr/bin/env python3
"""C145 (NEW FAMILY F-SUBST step 1; external claim test): do EVA p and f stand for ke and te (Stolfi; Fagin Davis 2022
plenary pp. 7-9; Pelling, Cipher Mysteries 2026-11-29 and 2026-12-02)? Pre-registered in case-file/C145-pf-substitution.md.
Crossed-alignment statistic: C = [JSD(P,te) - JSD(P,ke)] + [JSD(F,ke) - JSD(F,te)] over context distributions.
  T_L: left neighbour of p / f versus left neighbour of the k of 'ke' / the t of 'te'.
  T_R: right neighbour of p / f versus the unit after the e of 'ke' / 'te'.
Null PF-SWAP: the p/f labels are permuted within strata (Currier language x section x paragraph-top-line flag); the ke/te
reference distributions stay fixed. One-sided p = (1 + #{C* >= C}) / (R + 1). Holm over 4 (T_L, T_R x ZL3b, IT2a).
Stages: prep | gates | real (each run under timeout 600, OPENBLAS_NUM_THREADS=1).
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, re, json, time, hashlib
from collections import Counter
from multiprocessing import Pool
import numpy as np

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'analysis')
FILES = {'ZL3b': 'data/ZL3b-n.txt', 'IT2a': 'data/IT2a-n.txt'}
SHA = {'ZL3b': 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'IT2a': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
S_FPR = {'ZL3b': 11990, 'IT2a': 11991}    # G-FPR-PAGE neutral plants
S_POW = {'ZL3b': 11992, 'IT2a': 11993}    # G-POW, G-SPEC, power curve
S_REAL = {'ZL3b': 11994, 'IT2a': 11995}   # primary null, R 10,000
S_DESC = 11996                            # registered descriptives; next free 11997
R_REAL, R_GATE, R_DESC = 10000, 399, 2000
N_FPR, N_POW = 1000, 200
ALPHA, HOLM1 = 0.05, 0.0125
KAPPA = 2.0          # page-clustering concentration of the neutral plants
MINCAT = 20          # context categories with < 20 tokens over the four sets -> 'other'
BAR = dict(FPR=75, POW=160, SPEC=20)
LEVELS = [('pow100', 1.00), ('spec50', 0.50), ('cur75', 0.75), ('cur60', 0.60)]
GLY = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')
LOC = re.compile(r'<(f\w+)\.(\d+),([@+=*&~-])(\w+)>\s*(.*)')
MARK = 'zzpara'

def sha(p): return hashlib.sha256(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()

def meta():
    M = {}
    for raw in open(os.path.join(ROOT, FILES['ZL3b']), encoding='latin-1'):
        m = re.match(r'<(f\w+)>\s*<!(.*)>', raw)
        if m:
            d = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); M[m.group(1)] = (d.get('L', '?'), d.get('I', '?'))
    return M

def parse(name):
    """paragraph text only (locus type P*); returns list of (units, page, top, first) per kept word"""
    out, dropped = [], 0
    for raw in open(os.path.join(ROOT, FILES[name]), encoding='latin-1'):
        m = LOC.match(raw.rstrip('\n'))
        if not m or not m.group(4).startswith('P'): continue
        page, t = m.group(1), m.group(5)
        top = '<%>' in t
        t = t.replace('<%>', '.' + MARK + '.')
        t = re.sub(r'<!.*?>', '', t); t = t.replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'@\d+;', '?', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = t.replace('{', '').replace('}', '').replace("'", '').replace('!', '')
        nxt_first = False
        for w in re.split(r'[.,\s]+', t):
            if not w: continue
            if w == MARK: nxt_first = True; continue
            first = nxt_first; nxt_first = False
            if re.fullmatch(r'[a-z]+', w): out.append((GLY.findall(w), page, top, first))
            else: dropped += 1
    return out, dropped

def records(name):
    ws, dropped = parse(name); M = meta()
    R = dict(pf=[], ke=[], te=[], k_all=[], t_all=[]); excl = Counter()
    for u, page, top, first in ws:
        lang, sec = M.get(page, ('?', '?')); st = f'{lang}|{sec}|{int(top)}'
        for i, x in enumerate(u):
            if x not in ('p', 'f', 'k', 't'): continue
            if first: excl[x] += 1; continue
            left = u[i - 1] if i > 0 else '^'
            right = u[i + 1] if i + 1 < len(u) else '$'
            if x in ('p', 'f'):
                R['pf'].append(dict(g=x, L=left, R=right, s=st, page=page, lang=lang))
            else:
                R[x + '_all'].append(dict(L=left, s=st))
                if right == 'e':
                    after = u[i + 2] if i + 2 < len(u) else '$'
                    R[x + 'e'].append(dict(L=left, R=after, s=st, lang=lang))
    return R, dict(words=len(ws), dropped_tokens=dropped, excluded_first_word=dict(excl))

def jsd(P, Q):
    """rows of P (B,K) against fixed Q (K,), natural log"""
    P = P / P.sum(1, keepdims=True); Q = Q / Q.sum(); M = 0.5 * (P + Q)
    with np.errstate(divide='ignore', invalid='ignore'):
        a = np.where(P > 0, P * np.log(P / M), 0.0).sum(1); b = np.where(Q > 0, Q * np.log(Q / M), 0.0).sum(1)
    return 0.5 * (a + b)

class Test:
    """ctx codes of the test tokens, strata, reference counts (ke, te)"""
    def __init__(self, ctx_pf, strata, ref_ke, ref_te):
        allc = list(ctx_pf) + list(ref_ke) + list(ref_te); cnt = Counter(allc)
        cats = sorted(c for c in cnt if cnt[c] >= MINCAT) + ['other']; ix = {c: i for i, c in enumerate(cats)}
        f = lambda c: ix.get(c, ix['other'])
        self.cats = cats; self.K = len(cats)
        self.c = np.array([f(c) for c in ctx_pf], np.int64)
        su = sorted(set(strata)); sx = {s: i for i, s in enumerate(su)}; self.s = np.array([sx[s] for s in strata], np.int64)
        self.ke = np.bincount([f(c) for c in ref_ke], minlength=self.K).astype(float)
        self.te = np.bincount([f(c) for c in ref_te], minlength=self.K).astype(float)
        self.perm0 = np.argsort(self.s, kind='stable'); self.ssorted = self.s[self.perm0]
    def stat_counts(self, cp, cf):
        return (jsd(cp, self.te) - jsd(cp, self.ke)) + (jsd(cf, self.ke) - jsd(cf, self.te))
    def counts(self, isP):
        cp = np.bincount(self.c[isP], minlength=self.K).astype(float)[None]
        cf = np.bincount(self.c[~isP], minlength=self.K).astype(float)[None]
        return cp, cf
    def C(self, isP):
        cp, cf = self.counts(isP); return float(self.stat_counts(cp, cf)[0])
    def parts(self, isP):
        cp, cf = self.counts(isP)
        return dict(JSD_P_ke=float(jsd(cp, self.ke)[0]), JSD_P_te=float(jsd(cp, self.te)[0]),
                    JSD_F_ke=float(jsd(cf, self.ke)[0]), JSD_F_te=float(jsd(cf, self.te)[0]))
    def null(self, isP, R, rng, batch=500):
        lab = isP[self.perm0]; out = []; n = len(self.c); csorted = self.c[self.perm0]
        tot = np.bincount(self.c, minlength=self.K).astype(float)
        done = 0
        while done < R:
            B = min(batch, R - done)
            keys = self.ssorted[None, :] + rng.random((B, n))
            order = np.argsort(keys, axis=1)            # random order inside each stratum block
            cp_tok = csorted[order][:, lab]             # contexts of tokens that receive a P label
            flat = (np.arange(B)[:, None] * self.K + cp_tok).ravel()
            cp = np.bincount(flat, minlength=B * self.K).reshape(B, self.K).astype(float)
            out.append(self.stat_counts(cp, tot[None] - cp)); done += B
        return np.concatenate(out)

def pval(obs, nul): return float((1 + (nul >= obs - 1e-12).sum()) / (len(nul) + 1))
def pval_low(obs, nul): return float((1 + (nul <= obs + 1e-12).sum()) / (len(nul) + 1))

def build(R, which, pf=None, ke=None, te=None):
    pf = R['pf'] if pf is None else pf; ke = R['ke'] if ke is None else ke; te = R['te'] if te is None else te
    key = 'L' if which == 'TL' else 'R'
    return Test([d[key] for d in pf], [d['s'] for d in pf], [d[key] for d in ke], [d[key] for d in te])

def stage_prep():
    rep = {}
    for n in FILES:
        h = sha(FILES[n]); assert h == SHA[n], (n, h)
        R, info = records(n)
        info.update(sha256=h, n_p=sum(d['g'] == 'p' for d in R['pf']), n_f=sum(d['g'] == 'f' for d in R['pf']),
                    n_ke=len(R['ke']), n_te=len(R['te']), n_k_all=len(R['k_all']), n_t_all=len(R['t_all']),
                    strata_pf=len({d['s'] for d in R['pf']}))
        rep[n] = info; log(n, info)
    json.dump(rep, open(os.path.join(OUT, 'C145_prep.json'), 'w'), indent=1)

def _fpr_job(args):
    n, rep = args; R, _ = records(n); pf = R['pf']; rng = np.random.default_rng([S_FPR[n], rep])
    m = np.mean([d['g'] == 'p' for d in pf]); pages = sorted({d['page'] for d in pf})
    pi = dict(zip(pages, rng.beta(m * KAPPA, (1 - m) * KAPPA, len(pages))))
    isP = np.array([rng.random() < pi[d['page']] for d in pf])
    res = {}
    for w in ('TL', 'TR'):
        T = TESTS[(n, w)]; obs = T.C(isP); nul = T.null(isP, R_GATE, np.random.default_rng([S_FPR[n], rep, 1 if w == 'TL' else 2]))
        res[w] = pval(obs, nul)
    return res

def _pow_job(args):
    n, li, rep = args; lev, phi = LEVELS[li]; R, _ = records(n)
    rng = np.random.default_rng([S_POW[n], li, rep])
    nP = min(sum(d['g'] == 'p' for d in R['pf']), len(R['ke']) // 2)
    nF = min(sum(d['g'] == 'f' for d in R['pf']), len(R['te']) // 2)
    ke_i = rng.permutation(len(R['ke'])); te_i = rng.permutation(len(R['te']))
    # P draws round(phi*nP) from ke and the rest from te; F draws round(phi*nF) from te and the rest from ke
    aP, bP = int(round(phi * nP)), nP - int(round(phi * nP)); aF, bF = int(round(phi * nF)), nF - int(round(phi * nF))
    P_tok = [R['ke'][i] for i in ke_i[:aP]] + [R['te'][i] for i in te_i[:bP]]
    F_tok = [R['te'][i] for i in te_i[bP:bP + aF]] + [R['ke'][i] for i in ke_i[aP:aP + bF]]
    used_ke = set(ke_i[:aP + bF]); used_te = set(te_i[:bP + aF])
    ke_rest = [d for i, d in enumerate(R['ke']) if i not in used_ke]; te_rest = [d for i, d in enumerate(R['te']) if i not in used_te]
    pf = [dict(d, g='p') for d in P_tok] + [dict(d, g='f') for d in F_tok]
    isP = np.array([d['g'] == 'p' for d in pf]); res = {}
    for w in ('TL', 'TR'):
        T = build(R, w, pf, ke_rest, te_rest); obs = T.C(isP)
        nul = T.null(isP, R_GATE, np.random.default_rng([S_POW[n], li, rep, 1 if w == 'TL' else 2]))
        res[w] = pval(obs, nul)
    return res

TESTS = {}
def _init():
    for n in FILES:
        R, _ = records(n)
        for w in ('TL', 'TR'): TESTS[(n, w)] = build(R, w)

def stage_gates():
    _init(); rep = {}
    with Pool(7, initializer=_init) as pool:
        for n in FILES:
            out = {}
            fp = pool.map(_fpr_job, [(n, r) for r in range(N_FPR)], chunksize=10)
            for w in ('TL', 'TR'):
                k05 = sum(r[w] <= ALPHA for r in fp); out.setdefault(w, {})['fpr_page'] = dict(n=N_FPR, rej05=k05, rej0125=sum(r[w] <= HOLM1 for r in fp))
            log(n, 'FPR', {w: out[w]['fpr_page'] for w in ('TL', 'TR')})
            for li, (lev, phi) in enumerate(LEVELS):
                pw = pool.map(_pow_job, [(n, li, r) for r in range(N_POW)], chunksize=5)
                for w in ('TL', 'TR'):
                    out[w][lev] = dict(phi=phi, n=N_POW, rej05=sum(r[w] <= ALPHA for r in pw), rej0125=sum(r[w] <= HOLM1 for r in pw))
                log(n, lev, {w: (out[w][lev]['rej05'], out[w][lev]['rej0125']) for w in ('TL', 'TR')})
            for w in ('TL', 'TR'):
                out[w]['gates'] = dict(G_FPR_PAGE=out[w]['fpr_page']['rej05'] <= BAR['FPR'], G_POW=out[w]['pow100']['rej0125'] >= BAR['POW'],
                                       G_SPEC=out[w]['spec50']['rej05'] <= BAR['SPEC'])
            rep[n] = out; log(n, 'gates', {w: out[w]['gates'] for w in ('TL', 'TR')})
    json.dump(rep, open(os.path.join(OUT, 'C145_gates.json'), 'w'), indent=1)

def holm(ps):
    k = sorted(ps, key=ps.get); out = {}; run = 0.0; m = len(k)
    for i, key in enumerate(k): run = max(run, min(1.0, (m - i) * ps[key])); out[key] = run
    return out

def dist(T, isP, which):
    cp, cf = T.counts(isP); f = lambda v: {T.cats[i]: int(v[i]) for i in np.argsort(-v)[:8]}
    return dict(P=f(cp[0]), F=f(cf[0]), ke=f(T.ke), te=f(T.te))

def stage_real():
    rep = {}; ps = {}
    for n in FILES:
        R, info = records(n); isP = np.array([d['g'] == 'p' for d in R['pf']]); r = {}
        for j, w in enumerate(('TL', 'TR')):
            T = build(R, w); obs = T.C(isP); nul = T.null(isP, R_REAL, np.random.default_rng([S_REAL[n], j]))
            r[w] = dict(C=obs, p=pval(obs, nul), p_low=pval_low(obs, nul), null_mean=float(nul.mean()), null_sd=float(nul.std()),
                        null_q95=float(np.quantile(nul, 0.95)), z=float((obs - nul.mean()) / nul.std()), cats=T.cats, parts=T.parts(isP),
                        top_contexts=dist(T, isP, w), n_P=int(isP.sum()), n_F=int((~isP).sum()), n_ke=len(R['ke']), n_te=len(R['te']))
            ps[f'{w}|{n}'] = r[w]['p']
            # registered descriptives (seed S_DESC)
            d = {}
            for li, lang in enumerate(('A', 'B')):
                sel = [i for i, x in enumerate(R['pf']) if x['lang'] == lang]
                kel = [x for x in R['ke'] if x['lang'] == lang]; tel = [x for x in R['te'] if x['lang'] == lang]
                pf = [R['pf'][i] for i in sel]; iP = isP[sel]
                if iP.sum() >= 20 and (~iP).sum() >= 20:
                    Tl = build(R, w, pf, kel, tel); o = Tl.C(iP)
                    nl = Tl.null(iP, R_DESC, np.random.default_rng([S_DESC, 0 if n == 'ZL3b' else 1, j, li]))
                    d[f'lang_{lang}'] = dict(C=o, p=pval(o, nl), p_low=pval_low(o, nl), n_P=int(iP.sum()), n_F=int((~iP).sum()))
            Tp = Test([x['L' if w == 'TL' else 'R'] for x in R['pf']], [x['page'] + '|' + x['s'][-1] for x in R['pf']],
                      [x['L' if w == 'TL' else 'R'] for x in R['ke']], [x['L' if w == 'TL' else 'R'] for x in R['te']])
            nl = Tp.null(isP, R_DESC, np.random.default_rng([S_DESC, 0 if n == 'ZL3b' else 1, j, 9]))
            d['within_page'] = dict(C=Tp.C(isP), p=pval(Tp.C(isP), nl), null_mean=float(nl.mean()))
            if w == 'TL':
                Ta = Test([x['L'] for x in R['pf']], [x['s'] for x in R['pf']], [x['L'] for x in R['k_all']], [x['L'] for x in R['t_all']])
                nl = Ta.null(isP, R_DESC, np.random.default_rng([S_DESC, 0 if n == 'ZL3b' else 1, j, 8]))
                d['all_k_t_reference'] = dict(C=Ta.C(isP), p=pval(Ta.C(isP), nl), parts=Ta.parts(isP))
            else:
                bp = sum(1 for x in R['pf'] if x['g'] == 'p' and x['R'] in ('ch', 'sh')); bke = sum(1 for x in R['ke'] if x['R'] in ('ch', 'sh'))
                bf = sum(1 for x in R['pf'] if x['g'] == 'f' and x['R'] in ('ch', 'sh')); bte = sum(1 for x in R['te'] if x['R'] in ('ch', 'sh'))
                d['bench_after'] = dict(p=[bp, int(isP.sum())], ke=[bke, len(R['ke'])], f=[bf, int((~isP).sum())], te=[bte, len(R['te'])],
                                        p_e=sum(1 for x in R['pf'] if x['g'] == 'p' and x['R'] == 'e'), f_e=sum(1 for x in R['pf'] if x['g'] == 'f' and x['R'] == 'e'))
            r[w]['descriptive'] = d
            log(n, w, {k: v for k, v in r[w].items() if k not in ('cats', 'top_contexts', 'descriptive')})
            log(n, w, 'top', r[w]['top_contexts']); log(n, w, 'desc', d)
        r['info'] = info; rep[n] = r
    H = holm(ps); rep['holm'] = H; log('Holm(4)', H)
    json.dump(rep, open(os.path.join(OUT, 'C145_real.json'), 'w'), indent=1, default=float)

def stage_smoke():
    """toy check on synthetic tokens only (no manuscript p/f labels): aligned toy must give small p, neutral ~uniform"""
    rng = np.random.default_rng([S_DESC, 99999]); K = 6
    a = rng.dirichlet(np.ones(K)); b = rng.dirichlet(np.ones(K))
    ke = rng.choice(K, 2000, p=a); te = rng.choice(K, 800, p=b)
    for name, pp, pf_ in (('aligned', a, b), ('neutral', (a + b) / 2, (a + b) / 2)):
        P = rng.choice(K, 1000, p=pp); F = rng.choice(K, 300, p=pf_)
        ctx = list(P) + list(F); isP = np.array([True] * 1000 + [False] * 300); st = list(rng.integers(0, 4, 1300))
        T = Test(ctx, st, list(ke), list(te)); o = T.C(isP); nl = T.null(isP, 999, rng)
        log('smoke', name, round(o, 5), pval(o, nl))

if __name__ == '__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
    {'prep': stage_prep, 'gates': stage_gates, 'real': stage_real, 'smoke': stage_smoke}[sys.argv[1]]()
