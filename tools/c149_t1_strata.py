#!/usr/bin/env python3
"""C149 (F-ORDER step 3, redo of C144's T1): within-slot contact avoidance under a FREQUENCY-STRATIFIED relabelling null.
REV 1 (frozen prereg: case-file/C149-t1-strata-prereg.md).  Supersedes C148 rev 0 (tools/c148_t1_strata.py, sha 6de9eefa...),
with Kryptos's blind review of 2026-12-04 12:47 PT folded in (credited in the prereg, sec. 0):
  A) FPR families neutralslot, neutralcurrier, slotgrammar appended at the END of FAMS (seed uses the list index);
     neutralfreq kept as confirmation only.
  B) G-SPEC-ORDER planted forward x2 (rev 0's backward x0.5 pushed T1 down: wrong sign), N = 1,000.
  C) Gates: FPR upper tail only (lower descriptive), toys with n_within < 8 or T NaN excluded and reported;
     NaN rule for null draws declared (a NaN T* counts as an exceedance in BOTH tails: conservative);
     G-POW N = 500, pass if the CP95 lower limit >= 0.80; power gates only EXCLUDED.
  Q1/Q2: 3 frequency-rank strata 6/6/5 primary; pre-declared ladder to 4 strata 5/4/4/4 if any gating FPR family fails
     with 3 (toy gates only); G-STRATA computed in code per corpus and per toy, counting distinct WITHIN GRAPHS.
  Q4: Latin contrast without rev 0's 17-letter filter (as C144 stage_comparator), 200 wrong (globally permuted W0) tables,
     excess in null-SD units, Latin subsampled to the ZL3b word count and eligible-pair count.
  B5: F0 compares the full exact distribution (chi-square), adds NaN and tie fixtures, shuffled counts and a joint check.
Statistic unchanged from C144: T1 = mean s(eligible non-within pairs) - mean s(eligible within pairs), s = (x + y)/2,
x, y = C143-A1 ln O/E both orders.  Null: slot sets permuted only among units of the same frequency stratum (rank by
token count in the corpus at hand, recomputed per toy / per text).
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, os, json, time, itertools, hashlib, re
from collections import Counter
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c143_slot_order as C      # parse, bigram_pairs (A1), FILES, SHA, sha, LOC; importing reads no data
import c144_multislot as M       # FOCAL, ZSLOT, relmats, W0, ORD0, parse_lang, CMP_TEXTS, PHON, nl_words

T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
ROOT = C.ROOT; OUT = os.path.join(ROOT, 'analysis'); CK = os.path.join(OUT, 'c149_ckpt')
PREREG = os.path.join(ROOT, 'case-file', 'C149-t1-strata-prereg.md')
FOCAL, W0, ORD0, ZSLOT = M.FOCAL, M.W0, M.ORD0, M.ZSLOT
K = len(FOCAL)
S3, S4, S2 = (6, 6, 5), (5, 4, 4, 4), (9, 8)
SEED = dict(toys=12015, toynull=12016, ZL3b=12017, IT2a=12018, contrast=12019, f0=12020, currier=12021,
            load=12022, strata=12023, amend=12024)
NEXT_FREE = 12025                 # 11964-11965 stay reserved for Kryptos
R_REAL, R_TOY, R_WRONG, N_WRONG, R_STRATA = 10000, 2000, 2000, 200, 20000
# order matters: the toy seed uses list(FAMS).index(fam).  Positions 0-7 as rev 0 (pos. 6 re-planted: forward x2).
FAMS = {'neutral': 1000, 'neutralcol': 1000, 'neutralfreq': 1000, 'neutralpage': 1000,
        'within50n': 500, 'within71n': 200, 'orderfwd2n': 1000, 'randslot50n': 200,
        'neutralslot': 1000, 'neutralcurrier': 1000, 'slotgrammar': 200}
GATING_FPR = ('neutral', 'neutralcol', 'neutralpage', 'neutralslot', 'neutralcurrier')   # neutralfreq: confirmation only
FPR_RATE, SPEC_ORDER_RATE, SPEC_RAND_MAX, POW_CP_LOW, MIN_WITHIN, MIN_GRAPHS = 0.070, 0.070, 18, 0.80, 8, 10000

def self_sha(): return hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()

# ---------------- statistic and null ----------------
def t1_batch(P, units, Wm, perms):
    pos = {u: i for i, u in enumerate(units)}
    ia = np.array([pos[p[0]] for p in P]); ib = np.array([pos[p[1]] for p in P])
    s = (np.array([p[2] for p in P]) + np.array([p[3] for p in P])) / 2
    w = Wm[perms[:, ia], perms[:, ib]]; nw = w.sum(1); nb = (~w).sum(1)
    T1 = np.where((nw > 0) & (nb > 0), (s * ~w).sum(1) / np.maximum(nb, 1) - (s * w).sum(1) / np.maximum(nw, 1), np.nan)
    return T1, nw

def strata_of(counts, sizes):
    order = sorted(range(len(counts)), key=lambda i: (-counts[i], i)); assert sum(sizes) == len(counts)
    out, k = [], 0
    for z in sizes: out.append(np.array(sorted(order[k:k + z]))); k += z
    return out

def strat_perms(strata, Kn, R, rng):
    perms = np.tile(np.arange(Kn), (R, 1))
    for st in strata:
        if len(st) > 1: perms[:, st] = st[np.argsort(rng.random((R, len(st))), axis=1)]
    return perms

def pvals(T, null):
    """NaN rule (declared): a NaN null draw counts as an exceedance in BOTH tails; R is the full number of draws."""
    R = len(null); nan = np.isnan(null); nn = np.where(nan, 0.0, null)
    up = ((nn >= T - 1e-12) & ~nan).sum() + nan.sum(); lo = ((nn <= T + 1e-12) & ~nan).sum() + nan.sum()
    return float((1 + up) / (R + 1)), float((1 + lo) / (R + 1)), int(nan.sum())

def test(P, units, Wm, counts, R, seed, sizes=S3):
    Kn = len(units); st = strata_of(counts, sizes)
    T, nw = t1_batch(P, units, Wm, np.arange(Kn)[None, :]) if P else (np.array([np.nan]), np.array([0]))
    T, nw = float(T[0]), int(nw[0])
    base = dict(T1=T, n_within=nw, n_pairs=len(P), strata=[[units[i] for i in s] for s in st])
    if np.isnan(T): base.update(valid=False); return base
    nul, _ = t1_batch(P, units, Wm, strat_perms(st, Kn, R, np.random.default_rng(seed)))
    pu, pl, nnan = pvals(T, nul); n = nul[~np.isnan(nul)]; sd = float(n.std(ddof=1)) if len(n) > 1 else np.nan
    base.update(valid=True, p_up=pu, p_low=pl, null_nan=nnan, null_mean=float(n.mean()), null_sd=sd,
                excess=float(T - n.mean()), z=float((T - n.mean()) / sd) if sd and sd > 0 else np.nan,
                null_q95=float(np.quantile(n, .95)))
    return base

def cp(k, n, a=0.05):
    from scipy.stats import beta
    if n == 0: return [0.0, 1.0]
    return [float(beta.ppf(a / 2, k, n - k + 1)) if k > 0 else 0.0, float(beta.ppf(1 - a / 2, k + 1, n - k)) if k < n else 1.0]

# ---------------- G-STRATA: distinct within graphs (sampled lower bound) ----------------
_GCACHE = {}
def g_strata(units, slotsets, counts, sizes, seed):
    st = strata_of(counts, sizes); key = (tuple(units), tuple(tuple(s) for s in st))
    if key in _GCACHE: return _GCACHE[key]
    Wm = M.relmats(slotsets)[0]; iu = np.triu_indices(len(units), 1)
    sets_ok = all(len({frozenset(slotsets[i]) for i in s}) >= 2 for s in st)
    perms = strat_perms(st, len(units), R_STRATA, np.random.default_rng(SEED['strata']))
    G = Wm[perms[:, iu[0]], perms[:, iu[1]]]
    d = len(np.unique(np.packbits(G, axis=1), axis=0))
    r = dict(distinct_sets_per_stratum=[len({frozenset(slotsets[i]) for i in s}) for s in st],
             distinct_graphs_lower_bound=int(d), draws=R_STRATA, ok=bool(sets_ok and d >= MIN_GRAPHS))
    _GCACHE[key] = r; return r

# ---------------- toy corpora (vectorised generator) ----------------
GROUPS = sorted({frozenset(ZSLOT[u]) for u in FOCAL}, key=sorted)
GRP = np.array([GROUPS.index(frozenset(ZSLOT[u])) for u in FOCAL])

def neutral_matrix(rng, f, kind):
    W = np.tile(f, (K, 1))
    if kind == 'neutralfreq':
        rank = np.argsort(np.argsort(-f)); sig = 0.2 + 0.8 * rank / (K - 1); g = np.zeros(K); Z = rng.normal(size=(K, K))
    elif kind == 'neutralslot':     # spread, column effect and part of the row noise shared by units with one W0 slot set
        nG = len(GROUPS); sg = rng.uniform(0.2, 1.0, nG); gg = rng.normal(0, 0.5, nG); Cg = rng.normal(size=(nG, K))
        sig = sg[GRP]; g = gg[GRP]; Z = 0.7 * Cg[GRP] + np.sqrt(1 - 0.49) * rng.normal(size=(K, K))
    else:
        sig = rng.uniform(0.2, 1.0, K); g = rng.normal(0, 0.5, K) if kind == 'neutralcol' else np.zeros(K); Z = rng.normal(size=(K, K))
    return W * np.exp(g[None, :] + sig[:, None] * Z)

def gen_markov(rng, cums, starts, mat_of_word, lens_w):
    """cums: (nm, K, K) cumulative rows; starts: start units; mat_of_word: matrix index per word."""
    n = len(lens_w); L = int(lens_w.max()); S = np.full((n, L), -1); S[:, 0] = starts
    for t in range(1, L):
        a = np.where(lens_w > t)[0]
        if not len(a): break
        cr = cums[mat_of_word[a], S[a, t - 1]]; u = rng.random(len(a)) * cr[:, -1]
        S[a, t] = np.minimum((cr < u[:, None]).sum(1), K - 1)
    return [tuple(FOCAL[i] for i in row[:l]) for row, l in zip(S, lens_w)]

def toy(fam, rep, freq, lens, n_words, n_pages, seed=SEED['toys']):
    rng = np.random.default_rng([seed, list(FAMS).index(fam), rep])
    f = np.array([freq[u] for u in FOCAL], float); f /= f.sum()
    if fam == 'slotgrammar':        # words = slots 0..11 in order, each filled w.p. 0.45 by a member (freq-weighted); no extra avoidance
        words = []; slots = sorted({k for u in FOCAL for k in ZSLOT[u]})
        mem = {k: np.array([i for i, u in enumerate(FOCAL) if k in ZSLOT[u]]) for k in slots}
        fill = rng.random((n_words, len(slots))) < 0.45
        pick = {k: rng.choice(mem[k], n_words, p=f[mem[k]] / f[mem[k]].sum()) for k in slots}
        for wi in range(n_words):
            s = []
            for j, k in enumerate(slots):
                if fill[wi, j]:
                    x = int(pick[k][wi])
                    if not s or s[-1] != x: s.append(x)
            if s: words.append(tuple(FOCAL[i] for i in s))
        return words
    per_page = np.diff(np.linspace(0, n_words, n_pages + 1).astype(int)); page_of = np.repeat(np.arange(n_pages), per_page)
    lens_w = rng.choice(lens, n_words)
    if fam == 'neutralcurrier':     # two languages: f_A, f_B lognormal-perturbed, own matrices, pages by language
        fs = [f * np.exp(rng.normal(0, 0.5, K)) for _ in range(2)]; fs = [x / x.sum() for x in fs]
        mats = [neutral_matrix(rng, fs[i], 'neutral') for i in range(2)]
        lang = (rng.random(n_pages) < 0.4).astype(int); mw = lang[page_of]
        u0 = rng.random(n_words); cf = np.cumsum(np.array(fs), 1)
        starts = np.minimum((cf[mw] < u0[:, None]).sum(1), K - 1)
    else:
        page = fam not in ('neutral', 'neutralcol', 'neutralfreq', 'neutralslot')
        mats = [neutral_matrix(rng, f, 'neutral'), neutral_matrix(rng, f, 'neutral')] if page else [neutral_matrix(rng, f, fam)]
        if fam in ('within50n', 'within71n', 'orderfwd2n', 'randslot50n'):
            if fam == 'randslot50n': perm = rng.permutation(K); Wm, Om = W0[np.ix_(perm, perm)], ORD0[np.ix_(perm, perm)]
            else: Wm, Om = W0, ORD0
            Mx = np.ones((K, K))
            if fam == 'orderfwd2n': Mx[Om] *= 2.0                       # forward A->B (slot(A) < slot(B)) x2 (Kryptos B)
            else: Mx[Wm] *= (0.7071 if fam == 'within71n' else 0.5)
            mats = [m * Mx for m in mats]
        share = rng.beta(2, 2, n_pages) if page else np.ones(n_pages)
        mw = (rng.random(n_words) >= share[page_of]).astype(int) if page else np.zeros(n_words, int)
        starts = np.minimum((np.cumsum(f)[None, :] < rng.random(n_words)[:, None]).sum(1), K - 1)
    cums = []
    for m in mats: m = m.copy(); np.fill_diagonal(m, 0); m /= m.sum(1, keepdims=True); cums.append(np.cumsum(m, 1))
    return gen_markov(rng, np.array(cums), starts, mw, lens_w)

SLOTSETS = [ZSLOT[u] for u in FOCAL]
def run_toy(args):
    fam, rep, freq, lens, n_words, n_pages = args
    w = toy(fam, rep, freq, lens, n_words, n_pages); P, _, _ = C.bigram_pairs(w, FOCAL)
    cnt = Counter(x for u in w for x in u); c = [cnt[u] for u in FOCAL]          # strata from the toy's own counts
    out = dict(fam=fam, rep=rep, words=len(w))
    for lab, sz in (('s3', S3), ('s4', S4)):
        t = test(P, FOCAL, W0, c, R_TOY, [SEED['toynull'], list(FAMS).index(fam), rep, len(sz)], sizes=sz)
        t['g_strata_ok'] = g_strata(FOCAL, SLOTSETS, c, sz, 0)['ok']; t.pop('strata'); out[lab] = t
    return out

# ---------------- F0: engine check on synthetic fixtures only ----------------
def stage_f0():
    from scipy.stats import chisquare
    out = {}; rng = np.random.default_rng(SEED['f0'])
    units = ['a', 'b', 'c', 'd']; Wm = M.relmats([{1}, {1}, {2}, {3}])[0]
    P = [('a', 'b', -2.0, -1.0), ('a', 'c', 0.5, 0.1), ('b', 'd', 0.3, -0.1), ('c', 'd', 0.2, 0.0)]
    T, nw = t1_batch(P, units, Wm, np.arange(4)[None, :]); hand = np.mean([0.3, 0.1, 0.1]) - (-1.5)
    out['F0_1_hand'] = dict(T1=float(T[0]), hand=float(hand), ok=bool(abs(T[0] - hand) < 1e-12 and nw[0] == 1))
    # (2) shuffled counts: strata cut by COUNT, not index; joint uniformity over a 3+4 fixture
    counts = list(rng.permutation(np.arange(170, 0, -10))); st = strata_of(counts, S3)
    exp = [sorted(np.argsort(-np.array(counts), kind='stable')[a:b]) for a, b in ((0, 6), (6, 12), (12, 17))]
    pr = strat_perms(st, 17, 20000, rng); keep = all(set(pr[:, u]) <= set(s) for s in st for u in s)
    c7 = [5, 90, 30, 70, 10, 50, 80]; st7 = strata_of(c7, (3, 4)); p7 = strat_perms(st7, 7, 28800, rng)
    joint = Counter(map(tuple, p7)); exp_n = 6 * 24
    chi = chisquare(list(joint.values()) + [0] * (exp_n - len(joint))).pvalue
    out['F0_2_strata'] = dict(strata_match=[list(map(int, s)) == list(map(int, e)) for s, e in zip(st, exp)], kept=bool(keep),
                              joint_cells=len(joint), joint_expected=exp_n, chi2_p_joint=float(chi),
                              ok=bool(all(list(map(int, s)) == list(map(int, e)) for s, e in zip(st, exp)) and keep and len(joint) == exp_n and chi > 0.001))
    # (3) MC vs exact enumeration: generic, NaN and ties fixtures (2 strata of 3, 36 relabellings)
    u6 = list('abcdef'); c6 = [60, 50, 40, 30, 20, 10]; st6 = strata_of(c6, (3, 3))
    allp = []
    for p1 in itertools.permutations(st6[0]):
        for p2 in itertools.permutations(st6[1]):
            p = np.arange(6); p[st6[0]] = p1; p[st6[1]] = p2; allp.append(p)
    allp = np.array(allp)
    fx = {'generic': ([{1}, {1}, {2}, {2}, {3}, {4}], [(u6[i], u6[j], float(rng.normal()), float(rng.normal())) for i in range(6) for j in range(i + 1, 6)]),
          'nan': ([{1}, {2}, {3}, {1}, {4}, {5}], [('a', 'd', 1.0, 0.5), ('a', 'b', -0.3, 0.2), ('c', 'e', 0.1, 0.0), ('b', 'f', 0.4, 0.4)]),
          'ties': ([{1}, {1}, {2}, {2}, {3}, {4}], [(u6[i], u6[j], float(rng.integers(-1, 2)), float(rng.integers(-1, 2))) for i in range(6) for j in range(i + 1, 6)])}
    res3 = {}
    for nm, (ss, Pf) in fx.items():
        Wf = M.relmats(ss)[0]; T6 = float(t1_batch(Pf, u6, Wf, np.arange(6)[None, :])[0][0])
        ex = t1_batch(Pf, u6, Wf, allp)[0]; nan = np.isnan(ex)
        ex_up = float((((ex >= T6 - 1e-12) & ~nan).sum() + nan.sum()) / 36)
        R = 20000; mcnull = t1_batch(Pf, u6, Wf, strat_perms(st6, 6, R, np.random.default_rng([SEED['f0'], 3, len(res3)])))[0]
        pu, _, nn = pvals(T6, mcnull); se = np.sqrt(ex_up * (1 - ex_up) / R)
        # full-distribution check: MC frequency of each exact relabelling value (NaN as its own bin)
        keys = [('nan' if np.isnan(v) else round(float(v), 9)) for v in ex]; kc = Counter(keys)
        mk = Counter(('nan' if np.isnan(v) else round(float(v), 9)) for v in mcnull)
        obs = [mk.get(k, 0) for k in kc]; expd = [R * kc[k] / 36 for k in kc]
        chi = float(chisquare(obs, expd).pvalue) if len(kc) > 1 else 1.0
        thr = sorted(v for v in kc if v != 'nan'); mcv = np.where(np.isnan(mcnull), np.inf, mcnull); exv = np.where(nan, np.inf, ex)
        dz = max(abs((exv >= t - 1e-12).mean() - (mcv >= t - 1e-12).mean()) / max(np.sqrt((exv >= t - 1e-12).mean() * (1 - (exv >= t - 1e-12).mean()) / R), 1 / R) for t in thr)
        res3[nm] = dict(T=T6, exact_p_up=ex_up, mc_p_up=pu, se=float(se), exact_nan=int(nan.sum()), mc_nan=nn,
                        distinct_values=len(kc), chi2_p_full=chi, max_tail_dev_in_se=float(dz), unmatched_mc=int(sum(mk.values()) - sum(obs)),
                        ok=bool(abs(ex_up - pu) <= 4 * se + 1 / R and dz <= 4 and chi > 0.001 and sum(mk.values()) == sum(obs)))
    res3['nan']['ok'] = res3['nan']['ok'] and res3['nan']['exact_nan'] > 0
    res3['ties']['ok'] = res3['ties']['ok'] and res3['ties']['distinct_values'] < 36
    out['F0_3_exact'] = dict(fixtures=res3, ok=all(v['ok'] for v in res3.values()))
    # (4) every generator once on a SYNTHETIC Zipf vector (no T1, no p printed: lesson 12)
    zipf = {u: 1000.0 / (r + 1) for r, u in enumerate(FOCAL)}; lens = np.arange(2, 8); runs = {}
    for fam in FAMS:
        w = toy(fam, 99999, zipf, lens, 3000, 20, seed=SEED['f0']); P, _, _ = C.bigram_pairs(w, FOCAL)
        runs[fam] = dict(words=len(w), eligible_pairs=len(P), within_pairs=int(t1_batch(P, FOCAL, W0, np.arange(K)[None, :])[1][0]) if P else 0)
    out['F0_4_generators'] = dict(runs=runs, ok=all(r['words'] >= 2500 for r in runs.values()))
    # (5) G-STRATA engine on the public C143 ordering (table only)
    pub = list(range(170, 0, -10)); out['F0_5_gstrata'] = {lab: g_strata(FOCAL, SLOTSETS, pub, sz, 0) for lab, sz in (('s3', S3), ('s4', S4), ('s2', S2))}
    out['F0_5_gstrata']['ok'] = out['F0_5_gstrata']['s3']['ok']
    out['F0'] = all(v['ok'] for v in out.values() if isinstance(v, dict)); log(json.dumps(out, indent=1, default=str))
    json.dump(out, open(os.path.join(OUT, 'C149_f0.json'), 'w'), indent=1, default=str)

# ---------------- registered stages ----------------
def need_frozen():
    sha = self_sha()
    if not os.path.exists(PREREG) or sha not in open(PREREG, encoding='utf-8').read():
        sys.exit(f'C149: prereg missing or does not record this tool sha {sha}; registered stages refuse to run.')

def n_pages_of(name):
    pages = set()
    for raw in open(os.path.join(ROOT, C.FILES[name]), encoding='latin-1'):
        m = C.LOC.match(raw.rstrip('\n'))
        if m: pages.add(m.group(1))
    return len(pages)

def load_inputs():
    assert C.sha(C.FILES['ZL3b']) == C.SHA['ZL3b']; w = C.parse('ZL3b'); freq = Counter(x for u in w for x in u if x in FOCAL)
    lens = np.array([len([x for x in u if x in FOCAL]) for u in w]); lens = lens[lens >= 1]
    return dict(freq), lens, len(w), n_pages_of('ZL3b')

def summarise(R, lab):
    v = [r[lab] for r in R if r[lab]['valid'] and r[lab]['n_within'] >= MIN_WITHIN and r[lab]['g_strata_ok']]; n = len(v)
    ku = sum(r['p_up'] <= .05 for r in v); kl = sum(r['p_low'] <= .05 for r in v)
    nw = Counter(r[lab]['n_within'] for r in R)
    return dict(n_toys=len(R), n_valid=n, excluded_lowwithin_nan_or_strata=len(R) - n, n_within_dist={int(k): int(nw[k]) for k in sorted(nw)},
                g_strata_fail=sum(not r[lab]['g_strata_ok'] for r in R), rej_up=ku, rate_up=ku / n if n else np.nan, rej_up_cp95=cp(ku, n),
                rej_low=kl, rej_low_cp95=cp(kl, n), median_z=float(np.nanmedian([r['z'] for r in v])) if n else np.nan,
                z_q95=float(np.nanquantile([r['z'] for r in v], .95)) if n else np.nan)

def stage_gates(fams):
    need_frozen(); freq, lens, n_words, n_pages = load_inputs()
    log('load', dict(words=n_words, pages=n_pages, mean_len=float(lens.mean())))
    with Pool(8) as pool:
        for f in fams:
            ck = os.path.join(CK, f'{f}.json')
            if os.path.exists(ck): log(f, 'checkpoint exists, skipped'); continue
            jobs = [(f, i, freq, lens, n_words, n_pages) for i in range(FAMS[f])]
            R = pool.map(run_toy, jobs, chunksize=4)
            json.dump(dict(fam=f, s3=summarise(R, 's3'), s4=summarise(R, 's4'), toys=R), open(ck, 'w'), default=float)
            log(f, 's3', {k: v for k, v in summarise(R, 's3').items() if k != 'n_within_dist'})

def gate_verdict(lvl, S):
    g = {}
    for f in GATING_FPR: g[f'G_FPR_{f}'] = bool(S[f][lvl]['rate_up'] <= FPR_RATE)
    g['G_SPEC_ORDER'] = bool(S['orderfwd2n'][lvl]['rate_up'] <= SPEC_ORDER_RATE)
    g['G_SPEC_RAND'] = bool(S['randslot50n'][lvl]['rej_up'] <= SPEC_RAND_MAX)
    g['G_POW'] = bool(S['within50n'][lvl]['rej_up_cp95'][0] >= POW_CP_LOW)     # power: gates EXCLUDED only
    g['size_gates_pass'] = all(v for k, v in g.items() if k != 'G_POW')
    return g

def stage_gates_final():
    need_frozen(); S = {}
    for f in FAMS:
        d = json.load(open(os.path.join(CK, f'{f}.json'))); S[f] = dict(s3=d['s3'], s4=d['s4'])
    g3, g4 = gate_verdict('s3', S), gate_verdict('s4', S)
    fpr3 = all(g3[f'G_FPR_{f}'] for f in GATING_FPR)
    lvl = 's3' if fpr3 else 's4'                                              # pre-declared ladder (toy gates only)
    out = dict(summary=S, gates_s3=g3, gates_s4=g4, ladder_level=lvl, sizes=list(S3 if lvl == 's3' else S4),
               gates=g3 if lvl == 's3' else g4, tool_sha256=self_sha())
    json.dump(out, open(os.path.join(OUT, 'C149_gates.json'), 'w'), indent=1, default=float)
    log('ladder', lvl, out['gates'])

def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o): run = max(run, (m - r) * ps[i]); adj[i] = min(1, run)
    return adj.tolist()

def stage_real():
    need_frozen(); G = json.load(open(os.path.join(OUT, 'C149_gates.json')))     # gates must be recorded first
    sizes = tuple(G['sizes']); res = dict(sizes=list(sizes))
    for name in ('ZL3b', 'IT2a'):
        assert C.sha(C.FILES[name]) == C.SHA[name]
        w = C.parse(name); P, _, _ = C.bigram_pairs(w, FOCAL); cnt = Counter(x for u in w for x in u); c = [cnt[u] for u in FOCAL]
        r = test(P, FOCAL, W0, c, R_REAL, SEED[name], sizes=sizes); r['G_LOW'] = r['n_within'] >= MIN_WITHIN
        r['G_STRATA'] = g_strata(FOCAL, SLOTSETS, c, sizes, 0)
        r['sensitivity'] = {f'{len(sz)}strata': {k: test(P, FOCAL, W0, c, R_REAL, [SEED[name], len(sz)], sizes=sz)[k] for k in ('T1', 'p_up', 'p_low', 'z')}
                            for sz in (S2, S3, S4) if sz != sizes}
        # load readout under C144's global null: draws whose within pairs have the real stratum composition
        st = strata_of(c, sizes); sof = np.empty(K, int)
        for i, s in enumerate(st): sof[s] = i
        rng = np.random.default_rng([SEED['load'], len(res)]); gp = np.array([rng.permutation(K) for _ in range(R_REAL)])
        Tg, _ = t1_batch(P, FOCAL, W0, gp); ia = np.array([FOCAL.index(p[0]) for p in P]); ib = np.array([FOCAL.index(p[1]) for p in P])
        def comp(perm):
            wm = W0[perm[ia], perm[ib]]; return tuple(sorted(Counter(tuple(sorted((sof[a], sof[b]))) for a, b in zip(ia[wm], ib[wm])).items()))
        rc = comp(np.arange(K)); same = np.array([comp(p) == rc for p in gp])
        pu_g, _, _ = pvals(r['T1'], Tg)
        r['load_readout'] = dict(real_composition=[[list(map(int, k)), int(v)] for k, v in rc], global_null_p_up=pu_g,
                                 share_same_composition=float(same.mean()), n_same=int(same.sum()),
                                 conditional_p_up=pvals(r['T1'], Tg[same])[0] if same.sum() >= 20 else None)
        r['pairs'] = [dict(A=a, B=b, s=(x + y) / 2, within=bool(W0[FOCAL.index(a), FOCAL.index(b)]),
                           stratum=[int(sof[FOCAL.index(a)]), int(sof[FOCAL.index(b)])]) for a, b, x, y in P]
        res[name] = r; log(name, {k: v for k, v in r.items() if k not in ('pairs',)})
    res['holm_p_up'] = dict(zip(('ZL3b', 'IT2a'), holm([res['ZL3b']['p_up'], res['IT2a']['p_up']])))
    res['holm_p_low'] = dict(zip(('ZL3b', 'IT2a'), holm([res['ZL3b']['p_low'], res['IT2a']['p_low']])))
    lg = M.parse_lang('ZL3b'); cur = {}
    for L in ('A', 'B'):
        P, _, _ = C.bigram_pairs(lg[L], FOCAL); cnt = Counter(x for u in lg[L] for x in u)
        t = test(P, FOCAL, W0, [cnt[u] for u in FOCAL], R_REAL, [SEED['currier'], ord(L)], sizes=sizes); t['words'] = len(lg[L]); cur[L] = t
    hc = holm([cur[L]['p_up'] if cur[L]['valid'] else 1.0 for L in ('A', 'B')]); cur['holm_p_up'] = dict(A=hc[0], B=hc[1]); res['currier'] = cur
    sg = json.load(open(os.path.join(CK, 'slotgrammar.json')))[G['ladder_level']]
    res['slotgrammar_compare'] = dict(slotgrammar_z_q95=sg['z_q95'], slotgrammar_median_z=sg['median_z'], real_z_ZL3b=res['ZL3b'].get('z'),
                                      beyond_slotgrammar=bool(res['ZL3b'].get('z', -np.inf) > sg['z_q95']))
    res['label'] = decide(G, res); log('label', res['label'])
    json.dump(res, open(os.path.join(OUT, 'C149_real.json'), 'w'), indent=1, default=float)

def decide(G, res):
    g = G['gates']; low = res['ZL3b']['G_LOW'] and res['IT2a']['G_LOW']; strata = res['ZL3b']['G_STRATA']['ok'] and res['IT2a']['G_STRATA']['ok']
    if not (g['size_gates_pass'] and low and strata): return 'NOT TESTABLE'
    h = res['holm_p_up']; rej = [h[n] <= 0.05 for n in ('ZL3b', 'IT2a')]
    if all(rej): return 'DETECTED' + ('' if res['slotgrammar_compare']['beyond_slotgrammar'] else ' (compatible with a table built from the text; not beyond slotgrammar)')
    if any(rej): return 'MIXED'
    return 'NULL-SENSITIVE; ' + ('EXCLUDED at the certified size (x0.5)' if g['G_POW'] else 'not detected, low power')

def stage_contrast():
    need_frozen(); G = json.load(open(os.path.join(OUT, 'C149_gates.json'))); sizes = tuple(G['sizes'])
    zl = C.parse('ZL3b'); Pz, _, _ = C.bigram_pairs(zl, FOCAL); n_zw, n_zp = len(zl), len(Pz); res = dict(sizes=list(sizes), zl3b_words=n_zw, zl3b_pairs=n_zp)
    for ti, (name, path) in enumerate(M.CMP_TEXTS.items()):
        w = M.nl_words(os.path.join(ROOT, path)); cnt = Counter(c for u in w for c in u); units = [c for c, _ in cnt.most_common(17)]
        P, _, _ = C.bigram_pairs(w, units)                       # no 17-letter filter (as C144 stage_comparator)
        cls = [M.PHON.get(u, 'O') for u in units]; Wm = np.array([[i != j and cls[i] == cls[j] for j in range(17)] for i in range(17)])
        c = [cnt[u] for u in units]; r = dict(words=len(w), units=units)
        r['full'] = test(P, units, Wm, c, R_REAL, [SEED['contrast'], ti, 0], sizes=sizes)
        rng = np.random.default_rng([SEED['contrast'], ti, 1]); idx = np.sort(rng.choice(len(w), min(n_zw, len(w)), replace=False))
        ws = [w[i] for i in idx]; Ps, _, _ = C.bigram_pairs(ws, units); cs = Counter(x for u in ws for x in u)
        if len(Ps) > n_zp: Ps = [Ps[i] for i in sorted(rng.choice(len(Ps), n_zp, replace=False))]
        r['subsampled'] = test(Ps, units, Wm, [cs[u] for u in units], R_REAL, [SEED['contrast'], ti, 2], sizes=sizes); r['subsampled']['words'] = len(ws)
        # wrong-table control: Zattera's W0 shape globally permuted onto the 17 letters, stratified null each
        rejs, zs = 0, []
        for k in range(N_WRONG):
            pm = np.random.default_rng([SEED['contrast'], ti, 3, k]).permutation(17); Wr = W0[np.ix_(pm, pm)]
            t = test(P, units, Wr, c, R_WRONG, [SEED['contrast'], ti, 4, k], sizes=sizes)
            if t['valid']: rejs += t['p_up'] <= .05; zs.append(t['z'])
        r['wrong_tables'] = dict(n=N_WRONG, rej_up=int(rejs), cp95=cp(int(rejs), N_WRONG), median_z=float(np.nanmedian(zs)))
        for k in ('full', 'subsampled'): r[k].pop('strata', None)
        res[name] = r; log(name, r)
    json.dump(res, open(os.path.join(OUT, 'C149_contrast.json'), 'w'), indent=1, default=float)

if __name__ == '__main__':
    st = sys.argv[1] if len(sys.argv) > 1 else 'f0'
    if st == 'f0': stage_f0()
    elif st == 'gates': stage_gates(sys.argv[2].split(',') if len(sys.argv) > 2 else list(FAMS))
    elif st == 'gates_final': stage_gates_final()
    elif st == 'real': stage_real()
    elif st == 'contrast': stage_contrast()
    else: sys.exit('unknown stage')
