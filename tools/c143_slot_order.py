#!/usr/bin/env python3
"""C143 (F-ORDER step 2): is the local glyph order of Voynichese a SLOT ORDER (antisymmetric) or SYMMETRIC avoidance?
Pre-registered in case-file/C143-slot-order-map.md. Stages: prep | gates | real | final (each under timeout 600).

For every focal unit G (EVA units cth|ckh|cph|cfh|ch|sh|<letter>; focal = units with >= 1,000 tokens in ZL3b, fixed in prep)
a G-run is a maximal run of G units in a word; the skeleton is the word with its G-runs removed. C142's exact null
N-LEFT-PERM: for every left label X, the G-runs after X are re-dealt uniformly among all gaps after X in the whole text.
E(G->B) = sum_X o_X * n_XB / d_X (exact null expectation); O/E(G->B) = observed / E.
Pairs: unordered {A, B} of distinct focal units with E(A->B) >= 30 and E(B->A) >= 30. x = ln O/E(A->B), y = ln O/E(B->A)
(observed 0 -> 0.5 continuity). Statistic r_sym = Pearson correlation over the doubled list {(x,y),(y,x)} (intraclass).
Slot order (A must stand before B) makes one direction sought and the other shunned: r_sym < 0. Symmetric avoidance
(A and B shun touching either way) gives r_sym > 0. Null RE-PAIR: the 2P directional values are re-paired uniformly at
random (10,000 draws); two-sided p = (1 + #|r*| >= |r|) / (R + 1). Gates run the whole pipeline on Markov toy texts.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, re, json, time, hashlib
from collections import Counter
from multiprocessing import Pool
import numpy as np

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {'ZL3b': 'data/ZL3b-n.txt', 'IT2a': 'data/IT2a-n.txt'}
SHA = {'ZL3b': 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'IT2a': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
S_PERM = {'ZL3b': 11972, 'IT2a': 11973}
S_TOY = {'slot50': 11974, 'slot10': 11974, 'sym50': 11975, 'neutral': 11976}   # level index is mixed into the seed
R_PERM, R_PERM_TOY, NTOY, EMIN, MINPAIRS, FOCAL_MIN = 10000, 2000, 40, 30.0, 15, 1000
TOY_WORDS = 30000
GLY = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')
LOC = re.compile(r'<(f\w+)\.(\d+),([@+=*&~-])(\w+)>\s*(.*)')
OUT = os.path.join(ROOT, 'analysis')

def sha(p): return hashlib.sha256(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()

def parse(name):
    out = []
    for raw in open(os.path.join(ROOT, FILES[name]), encoding='latin-1'):
        m = LOC.match(raw.rstrip('\n'))
        if not m: continue
        t = m.group(5)
        t = re.sub(r'<!.*?>', '', t); t = t.replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'@\d+;', '?', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = t.replace('{', '').replace('}', '').replace("'", '').replace('!', '')
        for w in re.split(r'[.,\s]+', t):
            if w and re.fullmatch(r'[a-z]+', w): out.append(tuple(GLY.findall(w)))
    return out

def row(words, G):
    """O and exact N-LEFT-PERM expectation E for G's right neighbours. words = tuples of units."""
    n = Counter(); o = Counter()
    for u in words:
        if G not in u: 
            skel = u; gaps = ()
        else:
            skel, gaps, prev = [], [], False
            for x in u:
                if x == G:
                    if not prev: gaps.append(len(skel))
                    prev = True
                else: skel.append(x); prev = False
        L = ('^',) + tuple(skel); R = tuple(skel) + ('$',)
        for a, b in zip(L, R): n[(a, b)] += 1
        for g in gaps: o[(L[g], R[g])] += 1
    d = Counter(); ox = Counter(); O = Counter(); E = Counter()
    for (a, b), c in n.items(): d[a] += c
    for (a, b), c in o.items(): ox[a] += c; O[b] += c
    for (a, b), c in n.items():
        if ox[a]: E[b] += ox[a] * c / d[a]
    return O, E

def matrix(words, focal):
    M = {}
    for G in focal:
        O, E = row(words, G); M[G] = {B: (O[B], E[B]) for B in focal if B != G}
    return M

def pairs(M, focal):
    P = []
    for i, A in enumerate(focal):
        for B in focal[i + 1:]:
            oab, eab = M[A][B]; oba, eba = M[B][A]
            if eab >= EMIN and eba >= EMIN:
                P.append((A, B, float(np.log(max(oab, 0.5) / eab)), float(np.log(max(oba, 0.5) / eba))))
    return P

def rsym(x, y):
    a = np.concatenate([x, y]); b = np.concatenate([y, x]); a = a - a.mean(); b = b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum()); return float((a * b).sum() / den) if den > 0 else 0.0

def perm_test(P, R, seed):
    x = np.array([p[2] for p in P]); y = np.array([p[3] for p in P]); r = rsym(x, y)
    v = np.concatenate([x, y]); rng = np.random.default_rng(seed); k = len(P); cnt = 0; rs = np.empty(R)
    for i in range(R):
        q = rng.permutation(v); rs[i] = rsym(q[:k], q[k:])
    cnt = int((np.abs(rs) >= abs(r) - 1e-12).sum())
    return dict(r_sym=r, P=k, p_two=(1 + cnt) / (R + 1), null_mean=float(rs.mean()), null_sd=float(rs.std()),
                null_q025=float(np.quantile(rs, 0.025)), null_q975=float(np.quantile(rs, 0.975)))

def focal_set(words):
    c = Counter(x for u in words for x in u); return sorted([x for x, k in c.items() if k >= FOCAL_MIN], key=lambda x: -c[x]), c

# ---------- toy languages (first-order Markov over the focal units, real unit frequencies, real word-length law) ----------
def toy(level, rep, focal, freq, lens):
    rng = np.random.default_rng([S_TOY[level], {'slot50': 0, 'slot10': 1, 'sym50': 2, 'neutral': 3}[level], rep])
    K = len(focal); f = np.array([freq[x] for x in focal], float); f /= f.sum()
    W = np.tile(f, (K, 1))
    if level.startswith('slot'):
        v = 0.5 if level == 'slot50' else 0.1; rank = rng.permutation(K)
        W = W * np.where(rank[None, :] > rank[:, None], 1.0, v)
    elif level == 'sym50':
        S = np.ones((K, K)); iu = np.triu_indices(K, 1); hit = rng.random(len(iu[0])) < 0.3
        S[iu[0][hit], iu[1][hit]] = 0.5; S[iu[1][hit], iu[0][hit]] = 0.5; W = W * S
    else:
        sig = rng.uniform(0.2, 1.0, K); W = W * np.exp(sig[:, None] * rng.normal(size=(K, K)))
    np.fill_diagonal(W, 0); W /= W.sum(1, keepdims=True); cum = np.cumsum(W, 1)
    L = rng.choice(lens, TOY_WORDS); words = []
    for l in L:
        s = [int(rng.choice(K, p=f))]
        for _ in range(int(l) - 1): s.append(int(np.searchsorted(cum[s[-1]], rng.random() * cum[s[-1], -1])))
        words.append(tuple(focal[i] for i in s))
    return words

def run_toy(args):
    level, rep, focal, freq, lens = args
    w = toy(level, rep, focal, freq, lens); M = matrix(w, focal); P = pairs(M, focal)
    if len(P) < 3: return dict(level=level, rep=rep, P=len(P), r_sym=None, p_two=1.0)
    t = perm_test(P, R_PERM_TOY, [S_TOY[level], 99, rep]); t.update(level=level, rep=rep); return t

def stage_prep():
    rep = {}
    for nme in FILES:
        h = sha(FILES[nme]); assert h == SHA[nme], (nme, h); w = parse(nme)
        foc, c = focal_set(w) if nme == 'ZL3b' else (rep['ZL3b']['focal'], Counter(x for u in w for x in u))
        rep[nme] = dict(sha256=h, words=len(w), focal=foc, focal_tokens={x: c[x] for x in foc})
        log(nme, rep[nme])
    json.dump(rep, open(os.path.join(OUT, 'C143_prep.json'), 'w'), indent=1)

def stage_gates():
    pr = json.load(open(os.path.join(OUT, 'C143_prep.json'))); foc = pr['ZL3b']['focal']
    w = parse('ZL3b'); freq = Counter(x for u in w for x in u if x in foc)
    lens = np.array([len([x for x in u if x in foc]) for u in w]); lens = lens[lens >= 1]
    jobs = [(lv, i, foc, dict(freq), lens) for lv in ('slot50', 'slot10', 'sym50', 'neutral') for i in range(NTOY)]
    with Pool(8) as pool: res = pool.map(run_toy, jobs)
    out = {}
    for lv in ('slot50', 'slot10', 'sym50', 'neutral'):
        R = [r for r in res if r['level'] == lv]
        neg = sum(1 for r in R if r['r_sym'] is not None and r['r_sym'] < 0 and r['p_two'] <= 0.025)
        pos = sum(1 for r in R if r['r_sym'] is not None and r['r_sym'] > 0 and r['p_two'] <= 0.025)
        rej05 = sum(1 for r in R if r['p_two'] <= 0.05)
        out[lv] = dict(n=len(R), neg_sig=neg, pos_sig=pos, rej05=rej05, median_r=float(np.median([r['r_sym'] for r in R if r['r_sym'] is not None])),
                       median_P=float(np.median([r['P'] for r in R])))
        log(lv, out[lv])
    out['gates'] = dict(G_POW_SLOT=out['slot50']['neg_sig'] >= 36, G_PC_SLOT=out['slot10']['neg_sig'] >= 38,
                        G_POW_SYM=out['sym50']['pos_sig'] >= 36, G_FPR=out['neutral']['rej05'] <= 4,
                        G_WRONGSIGN=out['slot50']['pos_sig'] + out['sym50']['neg_sig'] <= 2)
    log('gates', out['gates'])
    json.dump(out, open(os.path.join(OUT, 'C143_gates.json'), 'w'), indent=1)

def stage_real():
    pr = json.load(open(os.path.join(OUT, 'C143_prep.json'))); foc = pr['ZL3b']['focal']; rep = {}
    for nme in FILES:
        w = parse(nme); M = matrix(w, foc); P = pairs(M, foc); t = perm_test(P, R_PERM, S_PERM[nme])
        t['G_LOW'] = len(P) >= MINPAIRS
        t['pairs'] = [dict(A=a, B=b, lnOE_AB=x, lnOE_BA=y, O_AB=M[a][b][0], E_AB=M[a][b][1], O_BA=M[b][a][0], E_BA=M[b][a][1]) for a, b, x, y in P]
        t['matrix'] = {G: {B: [int(o), float(e)] for B, (o, e) in M[G].items()} for G in foc}
        # descriptive: ordered relations A<B (A->B not shunned, O/E>=0.8; B->A shunned, O/E<=0.5) and their 3-cycles
        rel = {(p['A'], p['B']) if p['lnOE_BA'] <= np.log(0.5) and p['lnOE_AB'] >= np.log(0.8) else
               (p['B'], p['A']) if p['lnOE_AB'] <= np.log(0.5) and p['lnOE_BA'] >= np.log(0.8) else None for p in t['pairs']} - {None}
        both = [(p['A'], p['B']) for p in t['pairs'] if p['lnOE_AB'] <= np.log(0.5) and p['lnOE_BA'] <= np.log(0.5)]
        cyc = [(a, b, c) for (a, b) in rel for (b2, c) in rel if b2 == b for (c2, a2) in rel if c2 == c and a2 == a and a < b and a < c]
        t['desc'] = dict(ordered=sorted(rel), n_ordered=len(rel), both_shunned=both, n_both_shunned=len(both), three_cycles=cyc)
        rep[nme] = t
        log(nme, {k: t[k] for k in ('r_sym', 'P', 'p_two', 'null_mean', 'null_sd', 'null_q025', 'null_q975', 'G_LOW')})
        log(nme, 'ordered', len(rel), 'both-shunned', len(both), 'three-cycles', len(cyc))
    json.dump(rep, open(os.path.join(OUT, 'C143_real.json'), 'w'), indent=1, default=float)

def stage_final():
    G = json.load(open(os.path.join(OUT, 'C143_gates.json'))); R = json.load(open(os.path.join(OUT, 'C143_real.json')))
    ok = all(G['gates'].values()) and all(R[n]['G_LOW'] for n in FILES)
    ps = sorted(FILES, key=lambda n: R[n]['p_two']); holm = {}; run = 0
    for i, n in enumerate(ps): run = max(run, min(1.0, (2 - i) * R[n]['p_two'])); holm[n] = run
    sg = {n: (np.sign(R[n]['r_sym']) if holm[n] <= 0.05 else 0) for n in FILES}
    if not ok: v = 'NOT TESTABLE'
    elif all(s < 0 for s in sg.values()): v = 'SLOT ORDER'
    elif all(s > 0 for s in sg.values()): v = 'SYMMETRIC'
    elif all(s == 0 for s in sg.values()): v = 'NOT DETECTED'
    else: v = 'MIXED'
    out = dict(verdict=v, holm=holm, r_sym={n: R[n]['r_sym'] for n in FILES}, P={n: R[n]['P'] for n in FILES}, gates=G['gates'])
    json.dump(out, open(os.path.join(OUT, 'C143_results.json'), 'w'), indent=1, default=float); log(json.dumps(out, indent=1, default=float))



# ---------------- AMENDMENT 1 (committed before it runs; frozen run above gave NOT TESTABLE by G-FPR 8/40) ----------------
# Frozen O/E (C142's left-conditioned N-LEFT-PERM expectation) is not neutral for a pairwise test: the comparator gaps
# for A->B are the gaps after A's left neighbours, which are themselves shaped by B->A, so x and y share a term (neutral toy
# median r +0.08, FPR 8/40). A1 replaces the O/E by the adjacent-bigram contingency O/E under QUASI-INDEPENDENCE (diagonal
# excluded, IPF), keeping r_sym, the pair rule (E >= 30 both ways), RE-PAIR null, decision rule and bars. A1 gates: slot50 /
# slot10 / sym50 at 40 toys (same bars) and two neutral families at 1,000 toys each (FPR bar: rejections at p <= 0.05
# <= 70/1000): 'neutral' (as frozen) and 'neutralcol' (adds a column effect gamma_B ~ N(0, 0.5) to the log weights).
# Seeds: A1 toys [11977, level, rep]; real re-pairing 11978 (ZL3b), 11979 (IT2a). Next free 11980.
S_A1, S_A1_REAL = 11977, {'ZL3b': 11978, 'IT2a': 11979}
A1_LEVELS = {'slot50': 40, 'slot10': 40, 'sym50': 40, 'neutral': 1000, 'neutralcol': 1000}

def bigram_pairs(words, focal):
    """A1 O/E: adjacent focal-unit bigrams inside words; E by quasi-independence (diagonal excluded, IPF on off-diagonal
    row and column sums). Pairs {A,B} with E >= 30 both ways; x = ln O/E(AB), y = ln O/E(BA), O = 0 -> 0.5."""
    idx = {x: i for i, x in enumerate(focal)}; K = len(focal); N = np.zeros((K, K))
    for u in words:
        for a, b in zip(u, u[1:]):
            if a in idx and b in idx: N[idx[a], idx[b]] += 1
    np.fill_diagonal(N, 0); off = ~np.eye(K, dtype=bool); r = N.sum(1); c = N.sum(0); a = np.ones(K); b = np.ones(K)
    for _ in range(2000):
        a_new = r / np.maximum((off * b[None, :]).sum(1), 1e-300); b_new = c / np.maximum((off * a_new[:, None]).sum(0), 1e-300)
        done = np.abs(a_new - a).max() < 1e-9 * a.max() and np.abs(b_new - b).max() < 1e-9 * b.max(); a, b = a_new, b_new
        if done: break
    E = np.outer(a, b) * off; P = []
    for i in range(K):
        for j in range(i + 1, K):
            if E[i, j] >= EMIN and E[j, i] >= EMIN:
                P.append((focal[i], focal[j], float(np.log(max(N[i, j], 0.5) / E[i, j])), float(np.log(max(N[j, i], 0.5) / E[j, i]))))
    return P, N, E

def toy_a1(level, rep, focal, freq, lens):
    rng = np.random.default_rng([S_A1, list(A1_LEVELS).index(level), rep])
    K = len(focal); f = np.array([freq[x] for x in focal], float); f /= f.sum(); W = np.tile(f, (K, 1))
    if level.startswith('slot'):
        v = 0.5 if level == 'slot50' else 0.1; rank = rng.permutation(K); W = W * np.where(rank[None, :] > rank[:, None], 1.0, v)
    elif level == 'sym50':
        S = np.ones((K, K)); iu = np.triu_indices(K, 1); hit = rng.random(len(iu[0])) < 0.3
        S[iu[0][hit], iu[1][hit]] = 0.5; S[iu[1][hit], iu[0][hit]] = 0.5; W = W * S
    else:
        sig = rng.uniform(0.2, 1.0, K); g = rng.normal(0, 0.5, K) if level == 'neutralcol' else np.zeros(K)
        W = W * np.exp(g[None, :] + sig[:, None] * rng.normal(size=(K, K)))
    np.fill_diagonal(W, 0); W /= W.sum(1, keepdims=True); cum = np.cumsum(W, 1)
    words = []
    for l in rng.choice(lens, TOY_WORDS):
        s = [int(rng.choice(K, p=f))]
        for _ in range(int(l) - 1): s.append(int(np.searchsorted(cum[s[-1]], rng.random() * cum[s[-1], -1])))
        words.append(tuple(focal[i] for i in s))
    return words

def run_toy_a1(args):
    level, rep, focal, freq, lens = args
    w = toy_a1(level, rep, focal, freq, lens); P, _, _ = bigram_pairs(w, focal)
    if len(P) < 3: return dict(level=level, rep=rep, P=len(P), r=None, p=1.0)
    t = perm_test(P, R_PERM_TOY, [S_A1, 99, list(A1_LEVELS).index(level), rep])
    return dict(level=level, rep=rep, P=len(P), r=t['r_sym'], p=t['p_two'])

def stage_gates_a1():
    pr = json.load(open(os.path.join(OUT, 'C143_prep.json'))); foc = pr['ZL3b']['focal']
    w = parse('ZL3b'); freq = Counter(x for u in w for x in u if x in foc)
    lens = np.array([len([x for x in u if x in foc]) for u in w]); lens = lens[lens >= 1]
    jobs = [(lv, i, foc, dict(freq), lens) for lv, n in A1_LEVELS.items() for i in range(n)]
    with Pool(8) as pool: res = pool.map(run_toy_a1, jobs, chunksize=8)
    out = {}
    for lv in A1_LEVELS:
        R = [r for r in res if r['level'] == lv and r['r'] is not None]
        out[lv] = dict(n=len(R), neg_sig=sum(r['r'] < 0 and r['p'] <= 0.025 for r in R), pos_sig=sum(r['r'] > 0 and r['p'] <= 0.025 for r in R),
                       rej05=sum(r['p'] <= 0.05 for r in R), median_r=float(np.median([r['r'] for r in R])),
                       q975_r=float(np.quantile([r['r'] for r in R], 0.975)), max_r=float(max(r['r'] for r in R)))
        log(lv, out[lv])
    out['gates'] = dict(G_POW_SLOT=out['slot50']['neg_sig'] >= 36, G_PC_SLOT=out['slot10']['neg_sig'] >= 38, G_POW_SYM=out['sym50']['pos_sig'] >= 36,
                        G_FPR=out['neutral']['rej05'] <= 70, G_FPR_COL=out['neutralcol']['rej05'] <= 70,
                        G_WRONGSIGN=out['slot50']['pos_sig'] + out['sym50']['neg_sig'] <= 2)
    log('A1 gates', out['gates']); json.dump(out, open(os.path.join(OUT, 'C143_a1_gates.json'), 'w'), indent=1)

def stage_real_a1():
    pr = json.load(open(os.path.join(OUT, 'C143_prep.json'))); foc = pr['ZL3b']['focal']; rep = {}
    for nme in FILES:
        P, N, E = bigram_pairs(parse(nme), foc); t = perm_test(P, R_PERM, S_A1_REAL[nme]); t['G_LOW'] = len(P) >= MINPAIRS
        t['pairs'] = [dict(A=a, B=b, lnOE_AB=x, lnOE_BA=y, O_AB=int(N[foc.index(a), foc.index(b)]), E_AB=float(E[foc.index(a), foc.index(b)]),
                           O_BA=int(N[foc.index(b), foc.index(a)]), E_BA=float(E[foc.index(b), foc.index(a)])) for a, b, x, y in P]
        lo, hi = np.log(0.5), np.log(0.8)
        rel = {(p['A'], p['B']) if p['lnOE_BA'] <= lo and p['lnOE_AB'] >= hi else (p['B'], p['A']) if p['lnOE_AB'] <= lo and p['lnOE_BA'] >= hi else None for p in t['pairs']} - {None}
        both = sorted((p['A'], p['B']) for p in t['pairs'] if p['lnOE_AB'] <= lo and p['lnOE_BA'] <= lo)
        seek = sorted((p['A'], p['B']) for p in t['pairs'] if p['lnOE_AB'] >= hi and p['lnOE_BA'] >= hi)
        cyc = [(a, b, c) for (a, b) in rel for (b2, c) in rel if b2 == b for (c2, a2) in rel if c2 == c and a2 == a and a < b and a < c]
        t['desc'] = dict(ordered=sorted(rel), n_ordered=len(rel), both_shunned=both, n_both_shunned=len(both), both_sought=seek, n_both_sought=len(seek), three_cycles=cyc)
        rep[nme] = t; log(nme, {k: t[k] for k in ('r_sym', 'P', 'p_two', 'null_mean', 'null_sd', 'null_q025', 'null_q975', 'G_LOW')})
        log(nme, 'ordered', len(rel), 'both-shunned', len(both), 'both-sought', len(seek), '3-cycles', len(cyc))
    json.dump(rep, open(os.path.join(OUT, 'C143_a1_real.json'), 'w'), indent=1, default=float)

def stage_final_a1():
    G = json.load(open(os.path.join(OUT, 'C143_a1_gates.json'))); R = json.load(open(os.path.join(OUT, 'C143_a1_real.json')))
    ok = all(G['gates'].values()) and all(R[n]['G_LOW'] for n in FILES)
    ps = sorted(FILES, key=lambda n: R[n]['p_two']); holm = {}; run = 0
    for i, n in enumerate(ps): run = max(run, min(1.0, (2 - i) * R[n]['p_two'])); holm[n] = run
    sg = {n: (np.sign(R[n]['r_sym']) if holm[n] <= 0.05 else 0) for n in FILES}
    if not ok: v = 'NOT TESTABLE'
    elif all(s < 0 for s in sg.values()): v = 'SLOT ORDER'
    elif all(s > 0 for s in sg.values()): v = 'SYMMETRIC'
    elif all(s == 0 for s in sg.values()): v = 'NOT DETECTED'
    else: v = 'MIXED'
    out = dict(verdict_A1=v, frozen_verdict='NOT TESTABLE (G-FPR 8/40 > 4/40)', holm=holm, r_sym_bigram={n: R[n]['r_sym'] for n in FILES},
               P={n: R[n]['P'] for n in FILES}, gates=G['gates'])
    json.dump(out, open(os.path.join(OUT, 'C143_results.json'), 'w'), indent=1, default=float); log(json.dumps(out, indent=1, default=float))


if __name__ == '__main__':
    os.chdir(ROOT); dict(prep=stage_prep, gates=stage_gates, real=stage_real, final=stage_final,
                        gates_a1=stage_gates_a1, real_a1=stage_real_a1, final_a1=stage_final_a1)[sys.argv[1]]()

