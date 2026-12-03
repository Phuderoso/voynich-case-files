#!/usr/bin/env python3
"""C142 (NEW FAMILY F-ORDER step 1; external claim test): is EVA 'ech' rarer than the left-context habits of 'e' predict?
Claim under test: N. Pelling, Cipher Mysteries, 2026-12-02, "The Voynich Manuscript, and avoiding EVA ech"
(Takahashi: che 4825 vs ech 176, of which eech 33 and chech 8; pch 733, psh 72, kech 86, kesh 23; k 9758, p 1383).
Pre-registered in case-file/C142-ech-avoidance.md. Stages: prep | gates | real | final (each under timeout 600).

Units: EVA glyph units cth|ckh|cph|cfh|ch|sh|<single letter>. Words: [a-z]+ after markup removal, all loci.
An e-run is a maximal run of 'e' units inside a word; the skeleton is the word with its e-runs removed; an e-run sits in
a gap g of the skeleton (g = 0..n; left(g) = '^' or skel[g-1]; right(g) = skel[g] or '$').
Null N-LEFT: each word keeps its skeleton and its number m of e-runs; the m runs are re-placed in m distinct gaps by
successive weighted sampling with weight lambda[left(g)], lambda[X] = (# e-runs in gaps with left X) / (# gaps with left X),
estimated on the text under test. The null keeps where 'e' likes to stand (after k, t, ch, sh ...) and ignores what follows.
Statistic T_B = # e-runs whose right neighbour is B, for B in {ch, sh}. Exact null distribution: per word, the pmf of the
number of chosen gaps with right == B (closed form for m = 1, enumeration of ordered placements for m <= 4, Monte Carlo
pmf from 20,000 draws for m > 4), convolved over words. p_low = P_null(T <= T_obs). Holm over 4 = {ch, sh} x {ZL3b, IT2a}.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, re, json, time, hashlib, itertools
from collections import Counter, defaultdict
from multiprocessing import Pool
import numpy as np
from scipy.stats import binom

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {'ZL3b': 'data/ZL3b-n.txt', 'IT2a': 'data/IT2a-n.txt'}
SHA = {'ZL3b': 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'IT2a': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
S_MC = {'ZL3b': 11966, 'IT2a': 11967}        # Monte Carlo cross-check of the exact null on the real text
S_GATE = {'ZL3b': 11968, 'IT2a': 11969}      # surrogates for the gates; next free 11970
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
    """Words grouped by type = (skeleton, m). placement = per type an int array (count, m) of occupied gaps."""
    def __init__(self, words):
        self.types, self.obs = {}, {}
        tmp = defaultdict(list)
        for w in words:
            s, g = decompose(w); tmp[(s, len(g))].append(g)
        labs = sorted({x for (s, m) in tmp for x in s} | {'^', '$'})
        self.lab = {x: i for i, x in enumerate(labs)}; self.labs = labs
        self.den = np.zeros(len(labs))
        for (s, m), gl in tmp.items():
            left = np.array([self.lab['^']] + [self.lab[x] for x in s]); right = np.array([self.lab[x] for x in s] + [self.lab['$']])
            self.types[(s, m)] = dict(left=left, right=right, c=len(gl))
            self.den += np.bincount(left, minlength=len(labs)) * len(gl)
            if m: self.obs[(s, m)] = np.array(gl, dtype=np.int64).reshape(len(gl), m)
        self.n_words = len(words); self.n_runs = sum(a.size for a in self.obs.values())
    def lam(self, plc):
        num = np.zeros(len(self.labs))
        for k, a in plc.items(): num += np.bincount(self.types[k]['left'][a.ravel()], minlength=len(self.labs))
        return np.where(self.den > 0, num / np.maximum(self.den, 1), 0.0)
    def T(self, plc, B):
        b = self.lab.get(B, -1)
        return int(sum((self.types[k]['right'][a] == b).sum() for k, a in plc.items()))
    def right_counts(self, plc):
        c = np.zeros(len(self.labs))
        for k, a in plc.items(): c += np.bincount(self.types[k]['right'][a.ravel()], minlength=len(self.labs))
        return c
    def draw(self, lam, rng, phi=0.0, target='B'):
        """successive weighted sampling without replacement (Gumbel-top-m); plant multiplies weights at right==target by 1-phi"""
        tgt = [self.lab[x] for x in (BENCH if target == 'B' else (target,)) if x in self.lab]
        out = {}
        for k in self.obs:
            t = self.types[k]; m = k[1]; w = lam[t['left']].copy()
            if phi: w[np.isin(t['right'], tgt)] *= (1 - phi)
            with np.errstate(divide='ignore'): lw = np.log(w)
            key = lw[None, :] + rng.gumbel(size=(t['c'], len(w)))
            out[k] = np.argsort(-key, axis=1)[:, :m]
        return out

def word_pmf(w, isB, m, rng):
    """pmf of #chosen gaps with isB, and inclusion probs pi_g, for successive sampling of m gaps with weights w"""
    G = len(w); pos = np.flatnonzero(w > 0)
    if m == 1:
        p = w[isB].sum() / w.sum(); return np.array([1 - p, p]), w / w.sum()
    pmf = np.zeros(m + 1); pi = np.zeros(G)
    if m <= 4 and len(pos) <= 16:
        tot = w.sum()
        for seq in itertools.permutations(pos, m):
            pr, rem = 1.0, tot
            for g in seq: pr *= w[g] / rem; rem -= w[g]
            pmf[int(isB[list(seq)].sum())] += pr; pi[list(seq)] += pr
        return pmf, pi
    lw = np.log(np.where(w > 0, w, 1e-300)); key = lw[None, :] + rng.gumbel(size=(20000, G))
    ch = np.argsort(-key, axis=1)[:, :m]; k = isB[ch].sum(1)
    return np.bincount(k, minlength=m + 1) / 20000.0, np.bincount(ch.ravel(), minlength=G) / 20000.0

def exact_null(txt, lam, B, rng=None, want_pi=False):
    """exact null pmf of T_B (convolution over words), mean, plus expected right-context counts if want_pi"""
    b = txt.lab.get(B, -1); rng = rng or np.random.default_rng(0); dist = np.array([1.0]); mean = 0.0
    erc = np.zeros(len(txt.labs)); nmc = 0
    for k in txt.obs:
        t = txt.types[k]; m = k[1]; w = lam[t['left']]; isB = t['right'] == b; c = t['c']
        if m > 4: nmc += c
        pmf, pi = word_pmf(w, isB, m, rng)
        erc += np.bincount(t['right'], weights=pi, minlength=len(txt.labs)) * c
        mean += c * float((np.arange(len(pmf)) * pmf).sum())
        if m == 1:
            if pmf[1] <= 0: continue
            part = binom.pmf(np.arange(c + 1), c, pmf[1])
        else:
            if pmf[0] >= 1: continue
            part = np.array([1.0]); base = pmf; e = c
            while e:
                if e & 1: part = np.convolve(part, base)
                e >>= 1
                if e: base = np.convolve(base, base)
        dist = np.convolve(dist, part)
        nz = np.flatnonzero(dist > 1e-300); dist = dist[:nz[-1] + 1] if len(nz) else dist
    dist = np.clip(dist, 0, None); dist /= dist.sum()
    return dict(dist=dist, mean=mean, erc=erc, n_mc_words=nmc)

def ptest(nul, obs):
    cdf = np.cumsum(nul['dist']); p = float(cdf[obs]) if obs < len(cdf) else 1.0
    q = lambda a: int(np.searchsorted(cdf, a))
    var = float((np.arange(len(nul['dist']))**2 * nul['dist']).sum() - nul['mean']**2)
    return dict(obs=obs, E=nul['mean'], sd=var ** 0.5, OE=obs / nul['mean'] if nul['mean'] else None,
                p_low=max(p, 0.0), q025=q(0.025), q975=q(0.975))

def load(name):
    ws, dropped = parse(name); return Text([w for w, _ in ws]), ws, dropped

def sim_one(args):
    name, lev, phi, target, i = args
    txt = G_TXT[name]; rng = np.random.default_rng([S_GATE[name], LEVELS.index((lev, phi, target)), i])
    sur = txt.draw(G_LAM[name], rng, phi, target); lam = txt.lam(sur); r = {}
    for B in BENCH:
        r[B] = ptest(exact_null(txt, lam, B, rng), txt.T(sur, B))['p_low']
    return lev, i, r

G_TXT, G_LAM = {}, {}
def init_pool(names):
    for n in names:
        t, _, _ = load(n); G_TXT[n] = t; G_LAM[n] = t.lam(t.obs)

def stage_prep():
    rep = {}
    for n in FILES:
        h = sha(FILES[n]); assert h == SHA[n], (n, h)
        txt, ws, dr = load(n)
        rep[n] = dict(sha256=h, words=txt.n_words, dropped_tokens=dr, types=len(txt.types), labels=len(txt.labs))
        log(n, rep[n])
    t0 = time.time(); txt = Text([w for w, _ in parse('ZL3b')[0]]); lam = txt.lam(txt.obs)
    _ = exact_null(txt, lam, 'ch'); rep['timing_exact_null_s'] = time.time() - t0   # prints no statistic
    log('timing one exact null (no statistic printed):', round(rep['timing_exact_null_s'], 2), 's')
    json.dump(rep, open(os.path.join(OUT, 'C142_prep.json'), 'w'), indent=1)

def stage_gates():
    rep = {}
    with Pool(8, initializer=init_pool, initargs=(list(FILES),)) as P:
        for n in FILES:
            jobs = [(n, lev, phi, tg, i) for (lev, phi, tg) in LEVELS for i in range(NSIM)]
            res = defaultdict(lambda: defaultdict(list))
            for lev, i, r in P.imap_unordered(sim_one, jobs, chunksize=4):
                for B in BENCH: res[lev][B].append(r[B])
            out = {}
            for lev, phi, tg in LEVELS:
                out[lev] = {B: dict(n=len(res[lev][B]), rej05=int(sum(p <= ALPHA for p in res[lev][B])),
                                    rej0125=int(sum(p <= HOLM1 for p in res[lev][B]))) for B in BENCH}
                out[lev]['phi'] = phi; out[lev]['target'] = tg
                log(n, lev, {B: (out[lev][B]['rej05'], out[lev][B]['rej0125']) for B in BENCH})
            g = {}
            for B in BENCH:
                g[B] = dict(G_FPR=out['fpr'][B]['rej05'] <= 16, G_POW=out['pc30'][B]['rej0125'] >= 160,
                            G_PC=out['pc90'][B]['rej0125'] >= 190, G_NC=out['nc_o'][B]['rej05'] <= 20)
            out['gates'] = g; rep[n] = out; log(n, 'gates', g)
            json.dump(rep, open(os.path.join(OUT, 'C142_gates.json'), 'w'), indent=1)

def substr(ws, s): return sum(len(re.findall('(?=%s)' % s, w)) for w in ws)

def stage_real():
    rep = {}; L = currier()
    for n in FILES:
        txt, ws, dr = load(n); lam = txt.lam(txt.obs); r = dict(lam={txt.labs[i]: float(lam[i]) for i in range(len(lam)) if txt.den[i] > 0})
        rng = np.random.default_rng(S_MC[n]); mc = {B: np.empty(R_MC) for B in BENCH}
        for i in range(R_MC):
            d = txt.draw(lam, rng)
            for B in BENCH: mc[B][i] = txt.T(d, B)
        for B in BENCH:
            nul = exact_null(txt, lam, B); res = ptest(nul, txt.T(txt.obs, B)); res['n_mc_words'] = nul['n_mc_words']
            res['mc'] = dict(R=R_MC, mean=float(mc[B].mean()), se=float(mc[B].std(ddof=1) / R_MC ** 0.5),
                             p=float((1 + (mc[B] <= res['obs']).sum()) / (R_MC + 1)))
            res['G_EXACT'] = abs(res['mc']['mean'] - res['E']) <= 3 * max(res['mc']['se'], 1e-9)
            res['G_LOW'] = res['E'] >= EMIN
            r[B] = res; log(n, B, {k: res[k] for k in ('obs', 'E', 'OE', 'p_low', 'q025', 'q975', 'G_EXACT', 'G_LOW')}, 'mc', res['mc'])
        # descriptive: every right context (O/E with E >= 30), Pelling's contexts, strata
        nul = exact_null(txt, lam, 'ch'); oc = txt.right_counts(txt.obs)
        r['right_contexts'] = sorted([dict(ctx=txt.labs[i], O=int(oc[i]), E=float(nul['erc'][i]), OE=float(oc[i] / nul['erc'][i]))
                                      for i in range(len(txt.labs)) if nul['erc'][i] >= EMIN_DESC], key=lambda d: d['OE'])
        # left x right cells for Pelling's kech/kesh/tech/tesh (expected from inclusion probabilities)
        cells = Counter(); ecells = Counter()
        for k, a in txt.obs.items():
            t = txt.types[k]; m = k[1]; w = lam[t['left']]
            pmf, pi = word_pmf(w, t['right'] == -9, m, np.random.default_rng(1))
            for g in range(len(w)):
                key = (txt.labs[t['left'][g]], txt.labs[t['right'][g]])
                ecells[key] += pi[g] * t['c']
            for g in a.ravel(): cells[(txt.labs[t['left'][g]], txt.labs[t['right'][g]])] += 1
        r['pelling_cells'] = {f'{l}e{rr}': dict(O=cells[(l, rr)], E=float(ecells[(l, rr)])) for l in ('k', 't', 'p', 'f', 'o', 'ch', 'sh', '^') for rr in BENCH}
        sk = Counter()
        for k, v in txt.types.items():
            s = k[0]
            for i in range(len(s) - 1):
                if s[i] in ('k', 't', 'p', 'f') and s[i + 1] in BENCH: sk[s[i] + s[i + 1]] += v['c']
        r['skeleton_gallows_bench_words_counted_once_per_pair'] = dict(sk)
        words = [w for w, _ in ws]
        r['pelling_strings'] = {s: dict(ours=substr(words, s), pelling=PELLING[s]) for s in PELLING}
        strata = {}
        for lang in ('A', 'B'):
            sub = Text([w for w, p in ws if L.get(p) == lang]); sl = sub.lam(sub.obs); strata[lang] = {}
            for B in BENCH:
                strata[lang][B] = ptest(exact_null(sub, sl, B), sub.T(sub.obs, B))
            strata[lang]['words'] = sub.n_words
        r['strata_descriptive'] = strata
        r['words'] = txt.n_words; r['runs'] = txt.n_runs; r['dropped_tokens'] = dr
        rep[n] = r; log(n, 'right contexts (lowest 8):', [(d['ctx'], round(d['OE'], 3), round(d['E'], 1)) for d in r['right_contexts'][:8]])
        log(n, 'pelling strings', r['pelling_strings']); log(n, 'cells', {k: (v['O'], round(v['E'], 1)) for k, v in r['pelling_cells'].items() if v['E'] >= 1 or v['O']})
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
