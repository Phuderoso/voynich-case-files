#!/usr/bin/env python3
"""C142 (NEW FAMILY F-ORDER step 1; external claim test): is EVA 'ech' rarer than the left-context habits of 'e' predict?
Claim under test: N. Pelling, Cipher Mysteries, 2026-12-02, "The Voynich Manuscript, and avoiding EVA ech"
(Takahashi: che 4825 vs ech 176, of which eech 33 and chech 8; pch 733, psh 72, kech 86, kesh 23; k 9758, p 1383).
Pre-registered in case-file/C142-ech-avoidance.md. Stages: prep | gates | real | final (each under timeout 600).

Units: EVA glyph units cth|ckh|cph|cfh|ch|sh|<single letter>. Words: [a-z]+ after markup removal, all loci.
An e-run is a maximal run of 'e' units inside a word; the skeleton is the word with its e-runs removed; an e-run sits in
a gap g of the skeleton (g = 0..n; left(g) = '^' or skel[g-1]; right(g) = skel[g] or '$').
AMENDMENT 1 (v2, before any real count): null N-LEFT-PERM. For every left label X, the o_X gaps with left X that hold an
e-run are re-drawn uniformly (without replacement) from all d_X gaps with left X in the whole text (every word, with or
without e). The number of e-runs after each glyph is kept exactly; skeletons are untouched; only the right neighbour is
freed. Under it, T_B = sum over X of independent Hypergeometric(d_X, n_XB, o_X), n_XB = gaps with left X and right B;
exact null = convolution of these pmfs. p_low = P_null(T <= T_obs). Holm over 4 = {ch, sh} x {ZL3b, IT2a}.
(v1 null N-LEFT, a per-word successive-sampling model with plug-in weights, failed its own FPR gate 129/200 and 155/200:
the plug-in weights are not consistent for that model; see the case file, Amendment 1.)
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, re, json, time, hashlib, itertools
from collections import Counter, defaultdict
from multiprocessing import Pool
import numpy as np
from scipy.stats import hypergeom

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {'ZL3b': 'data/ZL3b-n.txt', 'IT2a': 'data/IT2a-n.txt'}
SHA = {'ZL3b': 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'IT2a': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
S_MC = {'ZL3b': 11966, 'IT2a': 11967}        # Monte Carlo cross-check of the exact null on the real text
S_GATE = {'ZL3b': 11970, 'IT2a': 11971}      # v2 gate surrogates (v1 spent 11968-11969); next free 11972
BENCH = ('ch', 'sh')
R_MC, NSIM, ALPHA, HOLM1, EMIN, EMIN_DESC = 2000, 200, 0.05, 0.0125, 20.0, 30.0
LEVELS = [('fpr', 0.0, 'B'), ('pc15', 0.15, 'B'), ('pc30', 0.30, 'B'), ('pc50', 0.50, 'B'), ('pc90', 0.90, 'B'),
          ('nc_o', 0.50, 'o')]
GLY = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')
LOC = re.compile(r'<(f\w+)\.(\d+),([@+=*&~-])(\w+)>\s*(.*)')
OUT = os.path.join(ROOT, 'analysis')
PELLING = dict(che=4825, ech=176, eech=33, chech=8, pch=733, psh=72, kech=86, kesh=23, k=9758, p=1383)

def sha(p): return hashlib.sha256(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()

def currier():
    M = {}
    for raw in open(os.path.join(ROOT, FILES['ZL3b']), encoding='latin-1'):
        m = re.match(r'<(f\w+)>\s*<!(.*)>', raw)
        if m: M[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))).get('L', '?')
    return M

def parse(name):
    out, dropped = [], 0
    for raw in open(os.path.join(ROOT, FILES[name]), encoding='latin-1'):
        m = LOC.match(raw.rstrip('\n'))
        if not m: continue
        page, t = m.group(1), m.group(5)
        t = re.sub(r'<!.*?>', '', t); t = t.replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'@\d+;', '?', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = t.replace('{', '').replace('}', '').replace("'", '').replace('!', '')
        for w in re.split(r'[.,\s]+', t):
            if not w: continue
            if re.fullmatch(r'[a-z]+', w): out.append((w, page))
            else: dropped += 1
    return out, dropped

def decompose(w):
    u = GLY.findall(w); skel, gaps, g, prev_e = [], [], 0, False
    for x in u:
        if x == 'e':
            if not prev_e: gaps.append(len(skel))
            prev_e = True
        else: skel.append(x); prev_e = False
    return tuple(skel), tuple(gaps)

class Text:
    """all gaps of all skeletons, as counts n[X, R] (left X, right R); o[X, R] = gaps that hold an e-run"""
    def __init__(self, words):
        dec = [decompose(w) for w in words]
        labs = sorted({x for s, g in dec for x in s} | {'^', '$'}); self.labs = labs; self.lab = {x: i for i, x in enumerate(labs)}
        K = len(labs); self.n = np.zeros((K, K), np.int64); self.o = np.zeros((K, K), np.int64)
        for s, g in dec:
            L = [self.lab['^']] + [self.lab[x] for x in s]; R = [self.lab[x] for x in s] + [self.lab['$']]
            for a, b in zip(L, R): self.n[a, b] += 1
            for gg in g: self.o[L[gg], R[gg]] += 1
        self.d = self.n.sum(1); self.ox = self.o.sum(1)
        self.n_words = len(words); self.n_runs = int(self.o.sum())
        self.rlab = [np.repeat(np.arange(K), self.n[x]) for x in range(K)]
    def T(self, o, B):
        b = self.lab.get(B); return int(o[:, b].sum()) if b is not None else 0
    def null(self, B):
        b = self.lab.get(B); dist = np.array([1.0]); E = 0.0; V = 0.0
        if b is None: return dict(dist=dist, mean=0.0)
        for x in range(len(self.labs)):
            M, nB, N = int(self.d[x]), int(self.n[x, b]), int(self.ox[x])
            if N == 0 or nB == 0: continue
            k = np.arange(0, min(nB, N) + 1); part = hypergeom.pmf(k, M, nB, N)
            dist = np.convolve(dist, part); E += N * nB / M
        dist = np.clip(dist, 0, None); dist /= dist.sum()
        return dict(dist=dist, mean=E)
    def expected(self):
        return (self.ox / np.maximum(self.d, 1))[:, None] * self.n
    def draw(self, rng, phi=0.0, target='B'):
        tgt = [self.lab[x] for x in (BENCH if target == 'B' else (target,)) if x in self.lab]
        o = np.zeros_like(self.o)
        for x in range(len(self.labs)):
            N = int(self.ox[x])
            if N == 0: continue
            r = self.rlab[x]
            if phi == 0:
                pick = rng.choice(len(r), N, replace=False)
            else:
                w = np.where(np.isin(r, tgt), 1 - phi, 1.0); key = np.log(w) + rng.gumbel(size=len(r))
                pick = np.argpartition(-key, N - 1)[:N]
            o[x] = np.bincount(r[pick], minlength=len(self.labs))
        return o

def ptest(nul, obs):
    cdf = np.cumsum(nul['dist']); p = float(min(1.0, cdf[obs])) if obs < len(cdf) else 1.0
    q = lambda a: int(np.searchsorted(cdf, a))
    var = float((np.arange(len(nul['dist']))**2 * nul['dist']).sum() - nul['mean']**2)
    return dict(obs=obs, E=nul['mean'], sd=max(var, 0) ** 0.5, OE=obs / nul['mean'] if nul['mean'] else None,
                p_low=max(p, 0.0), q025=q(0.025), q975=q(0.975))

def load(name):
    ws, dropped = parse(name); return Text([w for w, _ in ws]), ws, dropped

def stage_prep():
    rep = {}
    for n in FILES:
        h = sha(FILES[n]); assert h == SHA[n], (n, h)
        txt, ws, dr = load(n)
        rep[n] = dict(sha256=h, words=txt.n_words, dropped_tokens=dr, labels=len(txt.labs))
        log(n, rep[n])
    json.dump(rep, open(os.path.join(OUT, 'C142_prep.json'), 'w'), indent=1)

def stage_gates():
    rep = {}
    for n in FILES:
        txt, _, _ = load(n); nul = {B: txt.null(B) for B in BENCH}; cdf = {B: np.cumsum(nul[B]['dist']) for B in BENCH}
        pv = lambda B, t: float(cdf[B][t]) if t < len(cdf[B]) else 1.0
        out = {}
        for li, (lev, phi, tg) in enumerate(LEVELS):
            rng = np.random.default_rng([S_GATE[n], li]); ps = {B: [] for B in BENCH}
            for i in range(NSIM):
                o = txt.draw(rng, phi, tg)
                for B in BENCH: ps[B].append(pv(B, txt.T(o, B)))
            out[lev] = {B: dict(n=NSIM, rej05=int(sum(p <= ALPHA for p in ps[B])), rej0125=int(sum(p <= HOLM1 for p in ps[B])))
                        for B in BENCH}
            out[lev]['phi'] = phi; out[lev]['target'] = tg
            log(n, lev, {B: (out[lev][B]['rej05'], out[lev][B]['rej0125']) for B in BENCH})
        out['gates'] = {B: dict(G_FPR=out['fpr'][B]['rej05'] <= 16, G_POW=out['pc30'][B]['rej0125'] >= 160,
                                G_PC=out['pc90'][B]['rej0125'] >= 190, G_NC=out['nc_o'][B]['rej05'] <= 20) for B in BENCH}
        rep[n] = out; log(n, 'gates', out['gates'])
    json.dump(rep, open(os.path.join(OUT, 'C142_gates.json'), 'w'), indent=1)

def substr(ws, s): return sum(len(re.findall('(?=%s)' % s, w)) for w in ws)

def stage_real():
    rep = {}; L = currier()
    for n in FILES:
        txt, ws, dr = load(n); r = {}
        rng = np.random.default_rng(S_MC[n]); mc = {B: np.empty(R_MC) for B in BENCH}
        for i in range(R_MC):
            o = txt.draw(rng)
            for B in BENCH: mc[B][i] = txt.T(o, B)
        for B in BENCH:
            res = ptest(txt.null(B), txt.T(txt.o, B))
            res['mc'] = dict(R=R_MC, mean=float(mc[B].mean()), se=float(mc[B].std(ddof=1) / R_MC ** 0.5),
                             p=float((1 + (mc[B] <= res['obs']).sum()) / (R_MC + 1)))
            res['G_EXACT'] = abs(res['mc']['mean'] - res['E']) <= 3 * max(res['mc']['se'], 1e-9)
            res['G_LOW'] = res['E'] >= EMIN
            r[B] = res; log(n, B, {k: res[k] for k in ('obs', 'E', 'OE', 'p_low', 'q025', 'q975', 'G_EXACT', 'G_LOW')}, 'mc', res['mc'])
        Ex = txt.expected(); O = txt.o.sum(0); E = Ex.sum(0)
        r['right_contexts'] = sorted([dict(ctx=txt.labs[i], O=int(O[i]), E=float(E[i]), OE=float(O[i] / E[i]))
                                      for i in range(len(txt.labs)) if E[i] >= EMIN_DESC], key=lambda d: d['OE'])
        cells = {}
        for l in ('k', 't', 'p', 'f', 'o', 'ch', 'sh', '^', 'q', 'd', 'y', 'cth', 'ckh'):
            for rr in BENCH:
                if l in txt.lab and rr in txt.lab:
                    a, b = txt.lab[l], txt.lab[rr]
                    cells[f'{l}|e|{rr}'] = dict(O=int(txt.o[a, b]), E=float(Ex[a, b]), gaps=int(txt.n[a, b]), runs_after_left=int(txt.ox[a]), gaps_after_left=int(txt.d[a]))
        r['pelling_cells'] = cells
        r['skeleton_pairs'] = {f'{l}{rr}': int(txt.n[txt.lab[l], txt.lab[rr]]) for l in ('k', 't', 'p', 'f') for rr in BENCH if l in txt.lab}
        words = [w for w, _ in ws]
        r['pelling_strings'] = {s: dict(ours=substr(words, s), pelling=PELLING[s]) for s in PELLING}
        strata = {}
        for lang in ('A', 'B'):
            sub = Text([w for w, p in ws if L.get(p) == lang]); strata[lang] = {B: ptest(sub.null(B), sub.T(sub.o, B)) for B in BENCH}
            strata[lang]['words'] = sub.n_words
        r['strata_descriptive'] = strata
        r['words'] = txt.n_words; r['runs'] = txt.n_runs; r['dropped_tokens'] = dr
        rep[n] = r; log(n, 'right contexts (lowest 10):', [(d['ctx'], round(d['OE'], 3), round(d['E'], 1)) for d in r['right_contexts'][:10]])
        log(n, 'all right contexts:', [(d['ctx'], d['O'], round(d['E'], 1)) for d in r['right_contexts']])
        log(n, 'pelling strings', r['pelling_strings']); log(n, 'cells', {k: (v['O'], round(v['E'], 1)) for k, v in cells.items()})
        log(n, 'skeleton pairs', r['skeleton_pairs'])
        log(n, 'strata', {l: {B: (strata[l][B]['obs'], round(strata[l][B]['E'], 1), strata[l][B]['p_low']) for B in BENCH} for l in strata})
    json.dump(rep, open(os.path.join(OUT, 'C142_real.json'), 'w'), indent=1, default=float)
def holm(ps):
    k = sorted(ps, key=ps.get); out = {}; run = 0.0; m = len(k)
    for i, key in enumerate(k): run = max(run, min(1.0, (m - i) * ps[key])); out[key] = run
    return out

def stage_final():
    G = json.load(open(os.path.join(OUT, 'C142_gates.json'))); R = json.load(open(os.path.join(OUT, 'C142_real.json')))
    ps = {(n, B): R[n][B]['p_low'] for n in FILES for B in BENCH}; adj = holm(ps); ver = {}
    for B in BENCH:
        ok = all(all(G[n]['gates'][B].values()) and R[n][B]['G_LOW'] and R[n][B]['G_EXACT'] for n in FILES)
        rej = [n for n in FILES if adj[(n, B)] <= ALPHA]
        if not ok: v = 'NOT TESTABLE'
        elif len(rej) == 2: v = 'AVOIDED'
        elif len(rej) == 1: v = 'PARTIAL'
        else: v = 'NOT DETECTED'
        ver[B] = dict(verdict=v, holm={n: adj[(n, B)] for n in FILES}, gates_ok=ok)
    spec = {}
    for n in FILES:
        rc = [d for d in R[n]['right_contexts']]; low2 = {d['ctx'] for d in rc[:2]}
        spec[n] = dict(label='SPECIFIC' if low2 == set(BENCH) else 'NOT SPECIFIC', lowest=[(d['ctx'], d['OE']) for d in rc[:6]])
    out = dict(verdict=ver, H2_specificity_descriptive=spec)
    json.dump(out, open(os.path.join(OUT, 'C142_results.json'), 'w'), indent=1, default=str)
    log(json.dumps(out, indent=1, default=str))

if __name__ == '__main__':
    os.chdir(ROOT); dict(prep=stage_prep, gates=stage_gates, real=stage_real, final=stage_final)[sys.argv[1]]()
