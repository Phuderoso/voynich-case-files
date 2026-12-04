#!/usr/bin/env python3
"""C144 (F-ORDER step 3): does a MULTI-MEMBER SLOT order, with classes fixed in advance from Zattera's published slot
alphabet (Zattera 2022, CEUR-WS Vol-3313 paper 10; v4j Note 005), explain C143-A1's pairwise O/E matrix better than random
relabellings of the same shape?  Pre-registered in case-file/C144-multislot.md.  Stages: gates | real | comparator | final
(each under timeout 600).

Statistic layer = C143 Amendment 1, imported unchanged: adjacent focal-unit bigrams inside words, E by quasi-independence
(diagonal excluded, IPF), pairs {A,B} with E >= 30 both ways, x = ln O/E(A->B), y = ln O/E(B->A), O = 0 -> 0.5.
Zattera slot sets of the 17 focal units (slot numbers 0-11 of his table; glyph strings ee/eee/ii/iii are runs of e/i):
  q{0} s{0,7} d{0,7,10} o{1,8} y{1,11} l{2,10} r{2,10} k,t,p{3} ch,sh{4} e{6} a{8} i{9} n,m{10}
WITHIN pair: the two units share at least one slot.  ORDERED pair A<B: max slot(A) < min slot(B).  Others: interleaved.
T1 (within-slot contact avoidance) = mean s(between pairs) - mean s(within pairs), s = (x + y) / 2; H1a: T1 > 0.
T2 (between-slot order) = mean over ordered pairs of (x_AB - x_BA) / 2 oriented A<B; H1b: T2 > 0.
Null RELABEL: the 17 slot sets are dealt to the 17 units by a uniformly random bijection (10,000 draws; the O/E matrix is
untouched, the table's shape is kept); one-sided p = (1 + #{T* >= T}) / (R + 1).
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote and ran this)"""
import sys, os, re, json, time, unicodedata
from collections import Counter
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c143_slot_order as C   # parse, bigram_pairs (A1), rsym, perm_test, FILES, SHA, LOC, GLY

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = C.ROOT; OUT = os.path.join(ROOT, 'analysis')
FOCAL = ['o', 'e', 'y', 'a', 'd', 'i', 'ch', 'l', 'k', 'r', 'n', 't', 'q', 'sh', 's', 'p', 'm']   # C143 prep, ZL3b
ZSLOT = {'q': {0}, 's': {0, 7}, 'd': {0, 7, 10}, 'o': {1, 8}, 'y': {1, 11}, 'l': {2, 10}, 'r': {2, 10}, 'k': {3}, 't': {3},
         'p': {3}, 'ch': {4}, 'sh': {4}, 'e': {6}, 'a': {8}, 'i': {9}, 'n': {10}, 'm': {10}}
SEED_TOY, SEED_REAL, SEED_CMP = 11980, {'ZL3b': 11981, 'IT2a': 11982}, 11983
R_REAL, R_TOY, TOY_WORDS = 10000, 2000, 30000
FAMS = {'multi50': 40, 'multi70': 40, 'within50': 40, 'order50': 40, 'neutral': 1000, 'neutralcol': 1000, 'randslot50': 200, 'multi85': 40}
MIN_WITHIN, MIN_ORDERED = 8, 15

def relmats(slotsets):
    K = len(slotsets); W = np.zeros((K, K), bool); Ord = np.zeros((K, K), bool)
    for i in range(K):
        for j in range(K):
            if i == j: continue
            if slotsets[i] & slotsets[j]: W[i, j] = True
            elif max(slotsets[i]) < min(slotsets[j]): Ord[i, j] = True
    return W, Ord
W0, ORD0 = relmats([ZSLOT[u] for u in FOCAL])   # in the FOCAL index order

def stats_batch(P, perms):
    """P: list of (A, B, x, y). perms: (R, K) array; unit u gets the slot set of position perms[r, u]. Returns T1, T2 arrays."""
    ia = np.array([FOCAL.index(p[0]) for p in P]); ib = np.array([FOCAL.index(p[1]) for p in P])
    x = np.array([p[2] for p in P]); y = np.array([p[3] for p in P]); s = (x + y) / 2; d = (x - y) / 2
    pa = perms[:, ia]; pb = perms[:, ib]
    w = W0[pa, pb]; o_ab = ORD0[pa, pb]; o_ba = ORD0[pb, pa]
    nw = w.sum(1); nb = (~w).sum(1)
    T1 = np.where((nw > 0) & (nb > 0), (s * ~w).sum(1) / np.maximum(nb, 1) - (s * w).sum(1) / np.maximum(nw, 1), np.nan)
    no = o_ab.sum(1) + o_ba.sum(1)
    T2 = np.where(no > 0, ((d * o_ab).sum(1) - (d * o_ba).sum(1)) / np.maximum(no, 1), np.nan)
    return T1, T2, nw, no

def relabel_test(P, R, seed):
    ident = np.arange(len(FOCAL))[None, :]
    T1, T2, nw, no = stats_batch(P, ident); T1, T2, nw, no = float(T1[0]), float(T2[0]), int(nw[0]), int(no[0])
    rng = np.random.default_rng(seed); perms = np.array([rng.permutation(len(FOCAL)) for _ in range(R)])
    n1, n2, _, _ = stats_batch(P, perms)
    def pv(t, null):
        if np.isnan(t): return 1.0
        null = np.where(np.isnan(null), -np.inf, null); return float((1 + (null >= t - 1e-12).sum()) / (R + 1))
    return dict(T1=T1, T2=T2, n_within=nw, n_ordered=no, n_pairs=len(P), p1=pv(T1, n1), p2=pv(T2, n2),
                null1_mean=float(np.nanmean(n1)), null1_q95=float(np.nanquantile(n1, 0.95)),
                null2_mean=float(np.nanmean(n2)), null2_q95=float(np.nanquantile(n2, 0.95)))

# ---------- toy languages (C143-A1 generator; plants on Zattera's classes) ----------
def toy(fam, rep, freq, lens):
    fi = list(FAMS).index(fam); rng = np.random.default_rng([SEED_TOY, fi, rep])
    K = len(FOCAL); f = np.array([freq[u] for u in FOCAL], float); f /= f.sum(); W = np.tile(f, (K, 1))
    if fam in ('multi50', 'multi70', 'multi85', 'within50', 'order50', 'randslot50'):
        v = {'multi70': 0.7, 'multi85': 0.85}.get(fam, 0.5)
        if fam == 'randslot50':
            perm = rng.permutation(K); Wm, Om = W0[np.ix_(perm, perm)], ORD0[np.ix_(perm, perm)]   # same shape, wrong units
        else: Wm, Om = W0, ORD0
        M = np.ones((K, K))
        if fam != 'order50': M[Wm] *= v
        if fam != 'within50': M[Om.T] *= v      # backward transition B->A for A<B
        W = W * M
    else:
        sig = rng.uniform(0.2, 1.0, K); g = rng.normal(0, 0.5, K) if fam == 'neutralcol' else np.zeros(K)
        W = W * np.exp(g[None, :] + sig[:, None] * rng.normal(size=(K, K)))
    np.fill_diagonal(W, 0); W /= W.sum(1, keepdims=True); cum = np.cumsum(W, 1); words = []
    for l in rng.choice(lens, TOY_WORDS):
        s = [int(rng.choice(K, p=f))]
        for _ in range(int(l) - 1): s.append(int(np.searchsorted(cum[s[-1]], rng.random() * cum[s[-1], -1])))
        words.append(tuple(FOCAL[i] for i in s))
    return words

def run_toy(args):
    fam, rep, freq, lens = args
    w = toy(fam, rep, freq, lens); P, _, _ = C.bigram_pairs(w, FOCAL)
    t = relabel_test(P, R_TOY, [SEED_TOY, 99, list(FAMS).index(fam), rep]); t.update(fam=fam, rep=rep); return t

def cp(k, n, a=0.05):
    from scipy.stats import beta
    return [float(beta.ppf(a / 2, k, n - k + 1)) if k > 0 else 0.0, float(beta.ppf(1 - a / 2, k + 1, n - k)) if k < n else 1.0]

def stage_gates(smoke=False):
    w = C.parse('ZL3b'); freq = Counter(x for u in w for x in u if x in FOCAL)
    lens = np.array([len([x for x in u if x in FOCAL]) for u in w]); lens = lens[lens >= 1]
    if smoke:
        for fam in FAMS: log('SMOKE', fam, {k: v for k, v in run_toy((fam, 99999, dict(freq), lens)).items()})
        return
    jobs = [(fam, i, dict(freq), lens) for fam, n in FAMS.items() for i in range(n)]
    with Pool(8) as pool: res = pool.map(run_toy, jobs, chunksize=4)
    out = {}
    for fam in FAMS:
        R = [r for r in res if r['fam'] == fam]; n = len(R)
        k1 = sum(r['p1'] <= 0.05 for r in R); k2 = sum(r['p2'] <= 0.05 for r in R); kb = sum(r['p1'] <= 0.05 and r['p2'] <= 0.05 for r in R)
        out[fam] = dict(n=n, rej1=k1, rej2=k2, rej_both=kb, rate1=k1 / n, rate1_cp95=cp(k1, n), rate2=k2 / n, rate2_cp95=cp(k2, n),
                        median_T1=float(np.nanmedian([r['T1'] for r in R])), median_T2=float(np.nanmedian([r['T2'] for r in R])),
                        median_n_within=float(np.median([r['n_within'] for r in R])), median_n_ordered=float(np.median([r['n_ordered'] for r in R])))
        log(fam, out[fam])
    g = dict(G_POW_MULTI=out['multi50']['rej_both'] >= 36, G_POW_T1=out['within50']['rej1'] >= 36, G_SPEC_T2=out['within50']['rej2'] <= 4,
             G_POW_T2=out['order50']['rej2'] >= 36, G_SPEC_T1=out['order50']['rej1'] <= 4,
             G_FPR=max(out['neutral']['rej1'], out['neutral']['rej2']) <= 70, G_FPR_COL=max(out['neutralcol']['rej1'], out['neutralcol']['rej2']) <= 70,
             G_SPEC_RAND=max(out['randslot50']['rej1'], out['randslot50']['rej2']) <= 18)
    out['gates'] = g; log('gates', g); json.dump(out, open(os.path.join(OUT, 'C144_gates.json'), 'w'), indent=1)

def parse_lang(name):
    """ZL3b/IT2a words split by Currier language ($L in page header), parse as C143 otherwise."""
    out = {'A': [], 'B': []}; lang = None
    for raw in open(os.path.join(ROOT, C.FILES[name]), encoding='latin-1'):
        h = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if h: m = re.search(r'\$L=(\w)', h.group(2)); lang = m.group(1) if m else None; continue
        m = C.LOC.match(raw.rstrip('\n'))
        if not m or lang not in out: continue
        t = m.group(5); t = re.sub(r'<!.*?>', '', t); t = t.replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'@\d+;', '?', t); t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = t.replace('{', '').replace('}', '').replace("'", '').replace('!', '')
        for w in re.split(r'[.,\s]+', t):
            if w and re.fullmatch(r'[a-z]+', w): out[lang].append(tuple(C.GLY.findall(w)))
    return out

def stage_real():
    rep = {}
    for nme in C.FILES:
        assert C.sha(C.FILES[nme]) == C.SHA[nme]; P, N, E = C.bigram_pairs(C.parse(nme), FOCAL)
        t = relabel_test(P, R_REAL, SEED_REAL[nme]); t['G_LOW'] = t['n_within'] >= MIN_WITHIN and t['n_ordered'] >= MIN_ORDERED
        t['pairs'] = [dict(A=a, B=b, x=x, y=y, rel='within' if W0[FOCAL.index(a), FOCAL.index(b)] else 'A<B' if ORD0[FOCAL.index(a), FOCAL.index(b)]
                           else 'B<A' if ORD0[FOCAL.index(b), FOCAL.index(a)] else 'interleaved') for a, b, x, y in P]
        rep[nme] = t; log(nme, {k: v for k, v in t.items() if k != 'pairs'})
    lg = parse_lang('ZL3b')
    for L in ('A', 'B'):
        P, _, _ = C.bigram_pairs(lg[L], FOCAL); t = relabel_test(P, R_REAL, [SEED_REAL['ZL3b'], 7, ord(L)])
        t['words'] = len(lg[L]); rep['ZL3b_' + L] = t; log('ZL3b Currier', L, t)
    json.dump(rep, open(os.path.join(OUT, 'C144_real.json'), 'w'), indent=1, default=float)

# ---------- natural-language comparator (descriptive only): Latin letters as units ----------
CMP_TEXTS = {'Latin_Caesar_BG': 'data/corpora/pg218.txt', 'Latin_Descartes_Med': 'data/corpora/pg23306.txt'}
PHON = {**{c: 'V' for c in 'aeiouy'}, **{c: 'S' for c in 'lmnr'}}   # V vowel, S sonorant; every other letter O obstruent

def nl_words(path):
    t = open(os.path.join(ROOT, path), encoding='utf-8', errors='ignore').read()
    a = t.find('*** START'); b = t.find('*** END'); t = t[t.find('\n', a) + 1:b] if a >= 0 and b > a else t
    t = unicodedata.normalize('NFKD', t.lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    return [tuple(w) for w in re.findall(r'[a-z]+', t)]

def stage_comparator():
    rep = {}
    for nme, path in CMP_TEXTS.items():
        w = nl_words(path); c = Counter(x for u in w for x in u); foc = [x for x, _ in c.most_common(17)]
        P, _, _ = C.bigram_pairs(w, foc); rs = C.perm_test(P, R_TOY, [SEED_CMP, 1, len(rep)])
        cls = [PHON.get(u, 'O') for u in foc]; K = len(foc)
        Wn = np.array([[i != j and cls[i] == cls[j] for j in range(K)] for i in range(K)])
        ia = np.array([foc.index(p[0]) for p in P]); ib = np.array([foc.index(p[1]) for p in P]); s = np.array([(p[2] + p[3]) / 2 for p in P])
        rng = np.random.default_rng([SEED_CMP, 2, len(rep)])
        def t1(perm): ww = Wn[perm[ia], perm[ib]]; return s[~ww].mean() - s[ww].mean() if ww.any() and (~ww).any() else np.nan
        T = t1(np.arange(K)); null = np.array([t1(rng.permutation(K)) for _ in range(R_REAL)])
        rep[nme] = dict(words=len(w), focal=foc, classes=cls, n_pairs=len(P), r_sym=rs['r_sym'], r_sym_p=rs['p_two'],
                        T1_phon=float(T), T1_phon_p=float((1 + (np.nan_to_num(null, nan=-np.inf) >= T - 1e-12).sum()) / (R_REAL + 1)),
                        n_within=int(Wn[ia, ib].sum()))
        log(nme, rep[nme])
    json.dump(rep, open(os.path.join(OUT, 'C144_comparator.json'), 'w'), indent=1, default=float)

def stage_final():
    G = json.load(open(os.path.join(OUT, 'C144_gates.json'))); R = json.load(open(os.path.join(OUT, 'C144_real.json')))
    ok = all(G['gates'].values()) and all(R[n]['G_LOW'] for n in C.FILES)
    ps = sorted(((R[n]['p' + k], n, k) for n in C.FILES for k in '12')); holm = {}; run = 0
    for i, (p, n, k) in enumerate(ps): run = max(run, min(1.0, (4 - i) * p)); holm[f'{n}_T{k}'] = run
    comp = {}
    for k in '12':
        sig = [holm[f'{n}_T{k}'] <= 0.05 for n in C.FILES]
        comp['T' + k] = 'DETECTED' if all(sig) else 'EXCLUDED (certified size)' if not any(sig) else 'MIXED'
    if not ok: v = 'NOT TESTABLE'
    elif comp['T1'] == comp['T2'] == 'DETECTED': v = 'MULTI-SLOT ORDER SUPPORTED'
    elif comp['T1'] == comp['T2'] == 'EXCLUDED (certified size)': v = 'EXCLUDED'
    else: v = f"PARTIAL (T1 {comp['T1']}; T2 {comp['T2']})"
    out = dict(verdict=v, components=comp if ok else None, holm=holm, T1={n: R[n]['T1'] for n in C.FILES}, T2={n: R[n]['T2'] for n in C.FILES},
               gates=G['gates'], G_LOW={n: R[n]['G_LOW'] for n in C.FILES})
    json.dump(out, open(os.path.join(OUT, 'C144_results.json'), 'w'), indent=1, default=float); log(json.dumps(out, indent=1, default=float))

# ---------------- AMENDMENT 1 (committed after the gates, before any real T1/T2 number) ----------------
# Frozen gates: G_FPR failed on T1 only (neutral 81/1000, neutralcol 72/1000 at p <= 0.05; bar 70); every T2 gate passed
# (neutral 48, neutralcol 51, randslot50 10/200, order50 40/40, multi50 40/40, within50 1/40). Frozen verdict: NOT TESTABLE.
# A1 reads each component under its own gates: T2 is read (Holm over the same 4 p-values, unchanged, so no weaker);
# T1 is NOT TESTABLE and printed descriptively only. No statistic, null, seed or bar changes.
def stage_final_a1():
    G = json.load(open(os.path.join(OUT, 'C144_gates.json'))); R = json.load(open(os.path.join(OUT, 'C144_real.json')))
    g = G['gates']; low = all(R[n]['G_LOW'] for n in C.FILES)
    t2_ok = g['G_POW_MULTI'] and g['G_POW_T2'] and g['G_SPEC_T2'] and g['G_SPEC_RAND'] and low and \
            max(G['neutral']['rej2'], G['neutralcol']['rej2']) <= 70
    ps = sorted(((R[n]['p' + k], n, k) for n in C.FILES for k in '12')); holm = {}; run = 0
    for i, (p, n, k) in enumerate(ps): run = max(run, min(1.0, (4 - i) * p)); holm[f'{n}_T{k}'] = run
    sig = [holm[f'{n}_T2'] <= 0.05 and R[n]['T2'] > 0 for n in C.FILES]
    t2 = 'NOT TESTABLE' if not t2_ok else 'DETECTED' if all(sig) else 'EXCLUDED (certified size)' if not any(sig) else 'MIXED'
    out = dict(frozen_verdict='NOT TESTABLE (G_FPR T1 81/1000, G_FPR_COL T1 72/1000; bar 70)', verdict_A1=dict(T1='NOT TESTABLE (descriptive only)', T2=t2),
               holm=holm, T1={n: R[n]['T1'] for n in C.FILES}, p1={n: R[n]['p1'] for n in C.FILES}, T2={n: R[n]['T2'] for n in C.FILES},
               p2={n: R[n]['p2'] for n in C.FILES}, n_ordered={n: R[n]['n_ordered'] for n in C.FILES}, n_within={n: R[n]['n_within'] for n in C.FILES},
               gates=g, G_LOW=low)
    json.dump(out, open(os.path.join(OUT, 'C144_results.json'), 'w'), indent=1, default=float); log(json.dumps(out, indent=1, default=float))

if __name__ == '__main__':
    os.chdir(ROOT)
    a = sys.argv[1]
    if a == 'smoke': stage_gates(smoke=True)
    else: dict(gates=stage_gates, real=stage_real, comparator=stage_comparator, final=stage_final, final_a1=stage_final_a1)[a]()
