#!/usr/bin/env python3
"""C148 (F-ORDER step 3, redo of C144's T1): within-slot contact avoidance under a FREQUENCY-STRATIFIED relabelling null.
DRAFT rev 0 -- written for Kryptos's blind review BEFORE any count.  Pre-registration draft: case-file/C148-t1-strata-draft.md.

Only stage `f0` may run in rev 0: an engine check on SYNTHETIC fixtures (hand-built pair tables, a Zipf toy frequency
vector, uniform word lengths).  It never opens a transcription or a corpus.  Stages `gates | real | contrast | final`
are written so the reviewer can read them; they refuse to run until FROZEN is set to the commit of the frozen prereg.

Statistic (imported unchanged from C144): C143-A1 pair values (adjacent focal-unit bigrams inside words, E by
quasi-independence with the diagonal excluded, pairs with E >= 30 both ways, x = ln O/E(A->B), y = ln O/E(B->A),
O = 0 -> 0.5); s = (x + y) / 2; T1 = mean s over eligible non-within pairs - mean s over eligible within pairs, with
'within' = the two units share at least one of Zattera's slots (C144 sec. 1).
Null STRAT-RELABEL: the units are ranked by their token frequency IN THE CORPUS AT HAND (recomputed per toy / per
transcription, METHODS-LESSONS 1), cut into strata of sizes STRATA_SIZES (rev 0: 6 / 6 / 5), and the slot sets are
permuted only among units of the same stratum.  Both tails: p_up = (1 + #{T* >= T}) / (R + 1),
p_low = (1 + #{T* <= T}) / (R + 1).
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, os, json, time, itertools
from collections import Counter
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c143_slot_order as C      # bigram_pairs (A1), parse; importing it reads no data
import c144_multislot as M       # FOCAL, ZSLOT, relmats, W0, ORD0, parse_lang, CMP_TEXTS, PHON, nl_words

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = C.ROOT; OUT = os.path.join(ROOT, 'analysis')
FROZEN = None                     # set to the frozen-prereg commit before any stage other than f0 may run
FOCAL, W0, ORD0 = M.FOCAL, M.W0, M.ORD0
STRATA_SIZES = (6, 6, 5)          # rev 0 proposal (Kryptos review question Q1/Q2)
SEED = dict(toys=12007, toynull=12008, ZL3b=12009, IT2a=12010, contrast=12011, f0=12012, currier=12013, amend=12014)
NEXT_FREE = 12015                 # 11964-11965 stay reserved for Kryptos
R_REAL, R_TOY = 10000, 2000
FAMS = {'neutral': 1000, 'neutralcol': 1000, 'neutralfreq': 1000, 'neutralpage': 1000,      # G-FPR (both tails)
        'within50n': 200, 'within71n': 200, 'order50n': 200, 'randslot50n': 200}           # power / specificity
FPR_BAR, POW_BAR, SPEC_BAR, MIN_WITHIN = 70, 180, 18, 8

# ---------------- statistic and null ----------------
def t1_batch(P, units, Wm, perms):
    """P: (A, B, x, y) pairs; Wm: within matrix over unit positions; perms[r, u] = position whose class unit u takes."""
    pos = {u: i for i, u in enumerate(units)}
    ia = np.array([pos[p[0]] for p in P]); ib = np.array([pos[p[1]] for p in P])
    s = (np.array([p[2] for p in P]) + np.array([p[3] for p in P])) / 2
    w = Wm[perms[:, ia], perms[:, ib]]; nw = w.sum(1); nb = (~w).sum(1)
    T1 = np.where((nw > 0) & (nb > 0), (s * ~w).sum(1) / np.maximum(nb, 1) - (s * w).sum(1) / np.maximum(nw, 1), np.nan)
    return T1, nw

def strata_of(counts, sizes=STRATA_SIZES):
    """counts: token counts in unit-position order.  Rank by count (desc; ties by position), cut by sizes."""
    order = sorted(range(len(counts)), key=lambda i: (-counts[i], i)); assert sum(sizes) == len(counts)
    out, k = [], 0
    for z in sizes: out.append(np.array(sorted(order[k:k + z]))); k += z
    return out

def strat_perms(strata, K, R, rng):
    perms = np.tile(np.arange(K), (R, 1))
    for st in strata:
        if len(st) > 1: perms[:, st] = st[np.argsort(rng.random((R, len(st))), axis=1)]
    return perms

def test(P, units, Wm, counts, R, seed, sizes=STRATA_SIZES):
    K = len(units); st = strata_of(counts, sizes)
    T, nw = t1_batch(P, units, Wm, np.arange(K)[None, :]); T, nw = float(T[0]), int(nw[0])
    nul, _ = t1_batch(P, units, Wm, strat_perms(st, K, R, np.random.default_rng(seed)))
    ok = ~np.isnan(nul); n = nul[ok]
    if np.isnan(T) or not len(n): return dict(T1=T, n_within=nw, p_up=1.0, p_low=1.0, strata=[list(map(int, s)) for s in st])
    return dict(T1=T, n_within=nw, n_pairs=len(P), p_up=float((1 + (n >= T - 1e-12).sum()) / (len(n) + 1)),
                p_low=float((1 + (n <= T + 1e-12).sum()) / (len(n) + 1)), null_mean=float(n.mean()),
                excess=float(T - n.mean()), null_q95=float(np.quantile(n, .95)), R_valid=int(ok.sum()),
                strata=[[units[i] for i in s] for s in st])

def cp(k, n, a=0.05):
    from scipy.stats import beta
    return [float(beta.ppf(a / 2, k, n - k + 1)) if k > 0 else 0.0, float(beta.ppf(1 - a / 2, k + 1, n - k)) if k < n else 1.0]

# ---------------- toy corpora (heterogeneous, page-structured) ----------------
def neutral_matrix(rng, f, kind):
    K = len(f); W = np.tile(f, (K, 1))
    if kind == 'neutralfreq':                      # rare units noisier: spread tied to frequency rank
        rank = np.argsort(np.argsort(-f)); sig = 0.2 + 0.8 * rank / (K - 1)
    else: sig = rng.uniform(0.2, 1.0, K)
    g = rng.normal(0, 0.5, K) if kind == 'neutralcol' else np.zeros(K)
    return W * np.exp(g[None, :] + sig[:, None] * rng.normal(size=(K, K)))

def toy(fam, rep, freq, lens, n_words, n_pages, seed=SEED['toys']):
    """neutral / neutralcol / neutralfreq: one heterogeneous Markov matrix (C144 families + frequency-tied spread).
    neutralpage and every plant family: a NULL DRAW made of two independent heterogeneous matrices mixed per page with
    a Beta(2, 2) page share (labels of the text grouped by page); plants are applied to that null draw, never to real text."""
    rng = np.random.default_rng([seed, list(FAMS).index(fam), rep]); K = len(FOCAL)
    f = np.array([freq[u] for u in FOCAL], float); f /= f.sum()
    page = fam not in ('neutral', 'neutralcol', 'neutralfreq')
    mats = [neutral_matrix(rng, f, 'neutral'), neutral_matrix(rng, f, 'neutral')] if page else [neutral_matrix(rng, f, fam)]
    if fam in ('within50n', 'within71n', 'order50n', 'randslot50n'):
        v = 0.7071 if fam == 'within71n' else 0.5
        if fam == 'randslot50n': perm = rng.permutation(K); Wm, Om = W0[np.ix_(perm, perm)], ORD0[np.ix_(perm, perm)]
        else: Wm, Om = W0, ORD0
        Mx = np.ones((K, K))
        if fam == 'order50n': Mx[Om.T] *= v
        else: Mx[Wm] *= v
        mats = [m * Mx for m in mats]
    cums = []
    for m in mats: m = m.copy(); np.fill_diagonal(m, 0); m /= m.sum(1, keepdims=True); cums.append(np.cumsum(m, 1))
    share = rng.beta(2, 2, n_pages) if page else np.ones(n_pages); words = []
    per_page = np.diff(np.linspace(0, n_words, n_pages + 1).astype(int))
    for pg, nwp in enumerate(per_page):
        for l in rng.choice(lens, nwp):
            cum = cums[0] if (len(cums) == 1 or rng.random() < share[pg]) else cums[1]
            s = [int(rng.choice(K, p=f))]
            for _ in range(int(l) - 1): s.append(int(np.searchsorted(cum[s[-1]], rng.random() * cum[s[-1], -1])))
            words.append(tuple(FOCAL[i] for i in s))
    return words

def run_toy(args):
    fam, rep, freq, lens, n_words, n_pages = args
    w = toy(fam, rep, freq, lens, n_words, n_pages); P, _, _ = C.bigram_pairs(w, FOCAL)
    cnt = Counter(x for u in w for x in u)               # strata from the toy's own counts (lesson 1)
    t = test(P, FOCAL, W0, [cnt[u] for u in FOCAL], R_TOY, [SEED['toynull'], list(FAMS).index(fam), rep])
    t.update(fam=fam, rep=rep); return t

# ---------------- F0: engine check on synthetic fixtures only ----------------
def stage_f0():
    out = {}; rng = np.random.default_rng(SEED['f0'])
    # (1) hand fixture: 4 units, classes {a,b} share slot 1; T1 by hand
    units = ['a', 'b', 'c', 'd']; Wm = M.relmats([{1}, {1}, {2}, {3}])[0]
    P = [('a', 'b', -2.0, -1.0), ('a', 'c', 0.5, 0.1), ('b', 'd', 0.3, -0.1), ('c', 'd', 0.2, 0.0)]
    T, nw = t1_batch(P, units, Wm, np.arange(4)[None, :]); hand = np.mean([0.3, 0.1, 0.1]) - (-1.5)
    out['F0_1_hand'] = dict(T1=float(T[0]), hand=float(hand), n_within=int(nw[0]), ok=bool(abs(T[0] - hand) < 1e-12 and nw[0] == 1))
    # (2) stratified permutations keep strata and are uniform within a stratum
    counts = list(range(170, 0, -10)); st = strata_of(counts); pr = strat_perms(st, 17, 20000, rng)
    keep = all(set(pr[:, u]) <= set(s) for s in st for u in s)
    c0 = np.bincount(pr[:, st[2][0]], minlength=17)[st[2]]; from scipy.stats import chisquare
    out['F0_2_strata'] = dict(strata=[list(map(int, s)) for s in st], kept=bool(keep), chi2_p_uniform=float(chisquare(c0).pvalue),
                              ok=bool(keep and chisquare(c0).pvalue > 0.001))
    # (3) Monte Carlo p vs exact enumeration on a 6-unit fixture with 2 strata of 3
    u6 = list('abcdef'); W6 = M.relmats([{1}, {1}, {2}, {2}, {3}, {4}])[0]
    P6 = [(u6[i], u6[j], float(rng.normal()), float(rng.normal())) for i in range(6) for j in range(i + 1, 6)]
    c6 = [60, 50, 40, 30, 20, 10]; st6 = strata_of(c6, (3, 3)); T6 = t1_batch(P6, u6, W6, np.arange(6)[None, :])[0][0]
    allp = []
    for p1 in itertools.permutations(st6[0]):
        for p2 in itertools.permutations(st6[1]):
            p = np.arange(6); p[st6[0]] = p1; p[st6[1]] = p2; allp.append(p)
    ex = t1_batch(P6, u6, W6, np.array(allp))[0]; ex = ex[~np.isnan(ex)]
    exact = float((ex >= T6 - 1e-12).mean()); mc = test(P6, u6, W6, c6, 20000, [SEED['f0'], 3], sizes=(3, 3))
    out['F0_3_exact'] = dict(n_perms=len(allp), exact_tail=exact, mc_p_up=mc['p_up'], ok=bool(abs(exact - mc['p_up']) < 0.015))
    # (4) generators run on a SYNTHETIC frequency vector (Zipf), uniform lengths 2-7, 3,000 words, 20 pages.
    #     Prints only whether the pipeline runs and the number of eligible / within pairs (no T1, no p: lesson 12).
    zipf = {u: 1000.0 / (r + 1) for r, u in enumerate(FOCAL)}; lens = np.arange(2, 8); runs = {}
    for fam in FAMS:
        w = toy(fam, 99999, zipf, lens, 3000, 20, seed=SEED['f0']); P, _, _ = C.bigram_pairs(w, FOCAL)
        runs[fam] = dict(words=len(w), eligible_pairs=len(P), within_pairs=int(t1_batch(P, FOCAL, W0, np.arange(17)[None, :])[1][0]) if P else 0)
    out['F0_4_generators'] = dict(runs=runs, ok=all(r['words'] == 3000 for r in runs.values()))
    out['F0'] = all(v['ok'] for v in out.values()); log(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(OUT, 'C148_f0.json'), 'w'), indent=1)

# ---------------- registered stages (locked in rev 0) ----------------
def n_pages_of(name):
    """Distinct page loci (<fNNx.line ...> page id) among the transcription lines that parse() reads."""
    pages = set()
    for raw in open(os.path.join(ROOT, C.FILES[name]), encoding='latin-1'):
        m = C.LOC.match(raw.rstrip('\n'))
        if m: pages.add(m.group(1))
    return len(pages)

def need_frozen():
    if not FROZEN: sys.exit('C148 rev 0: only stage f0 may run before the frozen prereg (Kryptos blind review).')

def stage_gates(fams):
    need_frozen(); w = C.parse('ZL3b'); freq = Counter(x for u in w for x in u if x in FOCAL)
    lens = np.array([len([x for x in u if x in FOCAL]) for u in w]); lens = lens[lens >= 1]
    n_words, n_pages = len(w), n_pages_of('ZL3b')       # real load: real word count and page count (no statistic)
    jobs = [(f, i, dict(freq), lens, n_words, n_pages) for f in fams for i in range(FAMS[f])]
    with Pool(8) as pool: res = pool.map(run_toy, jobs, chunksize=4)
    out = {}
    for f in fams:
        R = [r for r in res if r['fam'] == f]; n = len(R); ku = sum(r['p_up'] <= .05 for r in R); kl = sum(r['p_low'] <= .05 for r in R)
        out[f] = dict(n=n, rej_up=ku, rej_up_cp95=cp(ku, n), rej_low=kl, rej_low_cp95=cp(kl, n),
                      median_T1=float(np.nanmedian([r['T1'] for r in R])), median_excess=float(np.nanmedian([r.get('excess', np.nan) for r in R])))
        log(f, out[f])
    json.dump(out, open(os.path.join(OUT, f'C148_gates_{"_".join(fams)}.json'), 'w'), indent=1)

def stage_real():
    need_frozen(); res = {}
    for name in ('ZL3b', 'IT2a'):
        w = C.parse(name); P, _, _ = C.bigram_pairs(w, FOCAL); cnt = Counter(x for u in w for x in u)
        res[name] = test(P, FOCAL, W0, [cnt[u] for u in FOCAL], R_REAL, SEED[name]); log(name, res[name])
    json.dump(res, open(os.path.join(OUT, 'C148_real.json'), 'w'), indent=1)

def stage_contrast():
    need_frozen(); res = {}
    for name, path in M.CMP_TEXTS.items():
        w = M.nl_words(os.path.join(ROOT, path)); cnt = Counter(c for u in w for c in u); units = [c for c, _ in cnt.most_common(17)]
        w = [tuple(c for c in u if c in units) for u in w]; P, _, _ = C.bigram_pairs(w, units)
        Wm = np.array([[i != j and M.PHON.get(a, 'O') == M.PHON.get(b, 'O') for j, b in enumerate(units)] for i, a in enumerate(units)])
        res[name] = test(P, units, Wm, [cnt[u] for u in units], R_REAL, [SEED['contrast'], list(M.CMP_TEXTS).index(name)]); log(name, res[name])
    json.dump(res, open(os.path.join(OUT, 'C148_contrast.json'), 'w'), indent=1)

if __name__ == '__main__':
    st = sys.argv[1] if len(sys.argv) > 1 else 'f0'
    if st == 'f0': stage_f0()
    elif st == 'gates': stage_gates(sys.argv[2].split(',') if len(sys.argv) > 2 else list(FAMS))
    elif st == 'real': stage_real()
    elif st == 'contrast': stage_contrast()
    else: sys.exit('unknown stage')
