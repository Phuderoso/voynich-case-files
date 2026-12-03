#!/usr/bin/env python3
"""C140 (F-ENT step 3 / F-REPL follow-up): a CALIBRATED interval for C042's normalised h4 question.
Is Voynich h4/log2|A| below EVERY natural text of the C042 panel (intersection-union test), in ZL3b and IT2a?
Interval: half-sampling of the 20 C042 blocks WITHOUT replacement (C139 comparator), deviations widened by a
factor kappa calibrated on planted order-3 Markov pairs (realistic gap), then validated on fresh plants,
an exact-zero plant and a real-text random-split null. Pre-registered in case-file/C140-h4-calibrated.md.
Stages (each under timeout 600, each writes analysis/C140_<stage>.json):
  prep   reproduce C042 point values (rtol 1e-9) and save block count matrices
  truth  Monte-Carlo targets of the plant sources (seed 11954)
  cal    choose kappa on calibration plants (seed 11955)
  val    validation gates GV1-GV3 on fresh plants (seed 11956)
  split  real-text random-split null GV4 (seed 11957)
  real   primary + secondary tests on the manuscript (seed 11958)
— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04"""
import sys, os, json, time, math
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import c003_position_rigidity as T
import c030_line_edge_glyphs as L
import c041_conditional_entropy as C41
import c042_entropy_profile as C42

N, NBLK, M = 50000, 20, 10
SEEDS = dict(truth=11954, cal=11955, val=11956, split=11957, real=11958)
B_REAL, B_PLANT, B_SPLIT = 2000, 1000, 400
N_TRUTH, N_CAL, N_VAL, N_SPLIT = 300, 200, 200, 30
KGRID = [round(1.0 + 0.05 * i, 2) for i in range(13)]  # 1.00 .. 1.60
ALPHA, DELTA_EQ, MIN_OCC = 0.05, 0.0075, 50
C = 'data/corpora/'
OUT = 'analysis/'
NAT = {'Latin_Caesar': ('g', 'pg218.txt'), 'Latin_Descartes': ('g', 'pg23306.txt'), 'Italian_Dante': ('g', 'pg1012.txt'),
       'Italian_Machiavelli': ('g', 'pg56498.txt'), 'Spanish_Cervantes': ('g', 'pg2000.txt'),
       'Hebrew_Genesis': ('h', 'Gen.xml'), 'Hebrew_Exodus': ('h', 'Exod.xml')}
VOY = {'Voynich_ZL3b': 'data/ZL3b-n.txt', 'Voynich_IT2a': 'data/IT2a-n.txt'}


def load_streams():
    S = {}
    for k, (kind, f) in NAT.items():
        w = [x for l in (T.gutenberg(C + f) if kind == 'g' else T.hebrew(C + f)) for x in l]
        S[k] = C41.prep(w, None)[0]
    for k, p in VOY.items():
        w = [x for ws, _ in L.ivtff_paragraphs(p) for x in ws]
        S[k] = C41.prep(w, T.units)[0]
    return S


def Hrows(X):
    """row-wise plug-in entropy (bits) of a 2-D count array"""
    X = np.asarray(X, float); tot = X.sum(1, keepdims=True)
    P = np.where(X > 0, X / tot, 1.0)
    return -(np.where(X > 0, P * np.log2(P), 0.0)).sum(1)


def block_mats(a, nblk=NBLK):
    """per-block within-block k-gram count matrices, k = 1..4 (codes base A = max+1, as C042)"""
    a = np.asarray(a, np.int64); A = int(a.max()) + 1
    edges = np.linspace(0, len(a), nblk + 1).astype(int)
    mats = {}
    for k in (1, 2, 3, 4):
        codes = []
        for b in range(nblk):
            s = a[edges[b]:edges[b + 1]]; n = len(s) - k + 1
            c = s[k - 1:].copy(); mul = 1
            for j in range(k - 2, -1, -1):
                mul *= A; c = c + s[j:j + n] * mul
            codes.append(c)
        u, inv = np.unique(np.concatenate(codes), return_inverse=True)
        Mk = np.zeros((nblk, len(u)), np.int64); off = 0
        for b in range(nblk):
            n = len(codes[b]); np.add.at(Mk[b], inv[off:off + n], 1); off += n
        mats[k] = Mk
    return mats


def stats_from_sel(mats, S, logA, logA50):
    """S: (B, nblk) 0/1 selection. Returns dict of arrays N1, N2, N3 (h4 normalisations) and raw h4."""
    out = {'h4': [], 'h1': []}
    for i in range(0, len(S), 250):
        s = S[i:i + 250].astype(float)
        h4 = Hrows(s @ mats[4]) - Hrows(s @ mats[3])
        out['h4'].append(h4); out['h1'].append(Hrows(s @ mats[1]))
    h4 = np.concatenate(out['h4']); h1 = np.concatenate(out['h1'])
    return dict(h4=h4, N1=h4 / logA, N2=h4 / logA50, N3=h4 / h1)


def point(a):
    a = np.asarray(a); cnt = np.bincount(a)
    A = int((cnt > 0).sum()); A50 = int((cnt >= MIN_OCC).sum())
    pr = C42.profile(a)
    return dict(h1=pr['h1'], h4=pr['h4'], A=A, A50=A50, N1=pr['h4'] / math.log2(A),
                N2=pr['h4'] / math.log2(A50), N3=pr['h4'] / pr['h1'])


def half_dev(mats, rng, B, logA, logA50, nblk=NBLK, m=M):
    S = np.zeros((B, nblk), np.int8)
    for b in range(B):
        S[b, rng.choice(nblk, m, replace=False)] = 1
    st = stats_from_sel(mats, S, logA, logA50)
    f = math.sqrt(m / (nblk - m))
    return {k: (v - v.mean()) * f for k, v in st.items()}


def decide(delta, d, kappa, alpha=ALPHA):
    """delta: point difference; d: deviation draws of the difference. Basic interval, deviations x kappa."""
    kd = kappa * np.asarray(d)
    lo2, hi2 = delta - np.quantile(kd, 0.975), delta - np.quantile(kd, 0.025)
    lo1, hi1 = delta - np.quantile(kd, 0.95), delta - np.quantile(kd, 0.05)   # 90 % two-sided (TOST)
    p_low = (1 + int((kd <= delta).sum())) / (len(kd) + 1)   # H: difference < 0
    return dict(delta=float(delta), ci95=[float(lo2), float(hi2)], ci90=[float(lo1), float(hi1)], p_low=float(p_low))

# ---------------- Markov plants (empirical order-3, cyclic) ----------------

class Markov3:
    def __init__(self, a):
        a = np.asarray(a, np.int64); self.A = int(a.max()) + 1; A = self.A
        ext = np.concatenate([a, a[:3]])
        ctx = ext[:-3] * A * A + ext[1:-2] * A + ext[2:-1]; nxt = ext[3:]
        o = np.argsort(ctx, kind='stable'); cs, ns = ctx[o], nxt[o]
        u, st, ct = np.unique(cs, return_index=True, return_counts=True)
        self.nxt = ns.tolist(); self.idx = {int(c): (int(s), int(n)) for c, s, n in zip(u, st, ct)}
        self.start = a[:3].tolist(); self.logA = math.log2(int((np.bincount(a) > 0).sum()))
        self.logA50 = math.log2(int((np.bincount(a) >= MIN_OCC).sum()))

    def gen(self, rng, n=N):
        A = self.A; out = list(self.start); idx = self.idx; nx = self.nxt
        u = rng.random(n).tolist(); c = out[0] * A * A + out[1] * A + out[2]; AA = A * A
        for i in range(n - 3):
            s, k = idx[c]; y = nx[s + int(u[i] * k)]; out.append(y); c = (c % AA) * A + y
        return np.array(out, np.int64)


def h4n_full(a, logA):
    return C42.profile(a)['h4'] / logA

_SRC = {}

def _init(src):
    global _SRC; _SRC = src

def _truth_job(args):
    name, seed = args; mk = _SRC[name]; rng = np.random.default_rng(seed)
    return h4n_full(mk.gen(rng), mk.logA)

def _pair_job(args):
    """one plant pair: returns delta-hat and the N1 deviations of the difference"""
    x, y, seed = args; rng = np.random.default_rng(seed)
    mx, my = _SRC[x], _SRC[y]
    ax, ay = mx.gen(rng), my.gen(rng)
    dx = half_dev(block_mats(ax), rng, B_PLANT, mx.logA, mx.logA50)['N1']
    dy = half_dev(block_mats(ay), rng, B_PLANT, my.logA, my.logA50)['N1']
    return float(h4n_full(ax, mx.logA) - h4n_full(ay, my.logA)), (dx - dy).tolist()

PAIRS = {'PA': ('Voynich_ZL3b', 'Latin_Descartes'), 'PB': ('Voynich_IT2a', 'Latin_Descartes'),
         'P0': ('Latin_Descartes', 'Latin_Descartes')}


def sources(S):
    return {k: Markov3(S[k]) for k in ('Voynich_ZL3b', 'Voynich_IT2a', 'Latin_Descartes')}


def run_pairs(src, seed, nrep, procs=8):
    ss = np.random.SeedSequence(seed).spawn(3 * nrep)
    jobs = [(PAIRS[p][0], PAIRS[p][1], ss[i * nrep + r].generate_state(1)[0]) for i, p in enumerate(PAIRS) for r in range(nrep)]
    with Pool(procs, initializer=_init, initargs=(src,)) as pool:
        res = pool.map(_pair_job, jobs, chunksize=4)
    return {p: res[i * nrep:(i + 1) * nrep] for i, p in enumerate(PAIRS)}


def main(stage):
    t0 = time.time(); S = load_streams()
    if stage == 'prep':
        pub = json.load(open(OUT + 'C042_results.json'))['texts']
        R = {}; diffs = []
        for k, a in S.items():
            p = point(a); R[k] = p
            for key, pk in (('h4', 'h4'), ('N1', 'h4_norm'), ('h1', 'h1')):
                if not math.isclose(p[key], pub[k][pk], rel_tol=1e-9): diffs.append([k, key, p[key], pub[k][pk]])
            assert p['A'] == pub[k]['A']
        json.dump(dict(points=R, reproduction_diffs=diffs, elapsed_s=time.time() - t0), open(OUT + 'C140_prep.json', 'w'), indent=1)
        print('reproduction diffs:', diffs); print({k: {x: round(v, 4) for x, v in p.items()} for k, p in R.items()}); return
    src = sources(S)
    if stage == 'truth':
        ss = np.random.SeedSequence(SEEDS['truth']).spawn(3 * N_TRUTH); names = list(src)
        jobs = [(n, ss[i * N_TRUTH + r].generate_state(1)[0]) for i, n in enumerate(names) for r in range(N_TRUTH)]
        with Pool(8, initializer=_init, initargs=(src,)) as pool:
            v = pool.map(_truth_job, jobs, chunksize=8)
        Tr = {n: dict(mean=float(np.mean(v[i * N_TRUTH:(i + 1) * N_TRUTH])), sd=float(np.std(v[i * N_TRUTH:(i + 1) * N_TRUTH], ddof=1)))
              for i, n in enumerate(names)}
        tgt = {p: Tr[x]['mean'] - Tr[y]['mean'] if p != 'P0' else 0.0 for p, (x, y) in PAIRS.items()}
        json.dump(dict(seed=SEEDS['truth'], n=N_TRUTH, sources=Tr, targets=tgt, elapsed_s=time.time() - t0),
                  open(OUT + 'C140_truth.json', 'w'), indent=1)
        print(json.dumps(dict(sources=Tr, targets=tgt), indent=1)); return
    tgt = json.load(open(OUT + 'C140_truth.json'))['targets']
    if stage in ('cal', 'val'):
        nrep = N_CAL if stage == 'cal' else N_VAL
        res = run_pairs(src, SEEDS[stage], nrep)
        cov = {p: {} for p in PAIRS}; fpr = {}; pw = {}
        for p in PAIRS:
            for kap in KGRID:
                dd = [decide(dl, d, kap) for dl, d in res[p]]
                cov[p][str(kap)] = sum(x['ci95'][0] <= tgt[p] <= x['ci95'][1] for x in dd)
                if p == 'P0': fpr.setdefault(str(kap), sum(x['p_low'] <= ALPHA for x in dd))
                if p == 'PA': pw.setdefault(str(kap), sum(x['p_low'] <= ALPHA / 2 for x in dd))
        out = dict(stage=stage, seed=SEEDS[stage], nrep=nrep, targets=tgt, coverage=cov, fpr_P0_onesided05=fpr,
                   power_PA_onesided025=pw, deltahat_mean={p: float(np.mean([r[0] for r in res[p]])) for p in PAIRS})
        if stage == 'cal':
            ok = [k for k in KGRID if cov['PA'][str(k)] >= 190 and cov['PB'][str(k)] >= 190]
            out['kappa'] = ok[0] if ok else KGRID[-1]; out['kappa_flag'] = not ok
        else:
            kap = json.load(open(OUT + 'C140_cal.json'))['kappa']; k = str(kap)
            out['kappa'] = kap
            out['gates'] = dict(GV1_PA=cov['PA'][k], GV1_PB=cov['PB'][k], GV1_ok=cov['PA'][k] >= 182 and cov['PB'][k] >= 182,
                                GV2_P0_fpr=fpr[k], GV2_ok=fpr[k] <= 16, GV3_power=pw[k], GV3_ok=pw[k] >= 160)
        out['elapsed_s'] = time.time() - t0
        json.dump(out, open(OUT + f'C140_{stage}.json', 'w'), indent=1)
        print(json.dumps({x: out[x] for x in out if x not in ('coverage',)}, indent=1))
        print('coverage', {p: {k: v for k, v in c.items()} for p, c in cov.items()}); return
    kap = json.load(open(OUT + 'C140_cal.json'))['kappa']
    if stage == 'split':
        rng = np.random.default_rng(SEEDS['split']); rows = []
        for name in NAT:
            a = S[name]; mats = block_mats(a); cnt = np.bincount(a)
            lA, lA50 = math.log2(int((cnt > 0).sum())), math.log2(int((cnt >= MIN_OCC).sum()))
            for r in range(N_SPLIT):
                perm = rng.permutation(NBLK); g1, g2 = perm[:10], perm[10:]
                m1 = {k: v[g1] for k, v in mats.items()}; m2 = {k: v[g2] for k, v in mats.items()}
                one = np.ones((1, 10), np.int8)
                th1 = stats_from_sel(m1, one, lA, lA50)['N1'][0]; th2 = stats_from_sel(m2, one, lA, lA50)['N1'][0]
                d1 = half_dev(m1, rng, B_SPLIT, lA, lA50, nblk=10, m=5)['N1']; d2 = half_dev(m2, rng, B_SPLIT, lA, lA50, nblk=10, m=5)['N1']
                x = decide(th1 - th2, d1 - d2, kap); x['text'] = name; rows.append(x)
        rej = sum(x['p_low'] <= ALPHA for x in rows); cov0 = sum(x['ci95'][0] <= 0 <= x['ci95'][1] for x in rows)
        json.dump(dict(seed=SEEDS['split'], kappa=kap, n=len(rows), GV4_rejections=rej, GV4_ok=rej <= 17, coverage0=cov0,
                       rows=rows, elapsed_s=time.time() - t0), open(OUT + 'C140_split.json', 'w'), indent=1)
        print('GV4 rejections', rej, '/', len(rows), 'cover 0:', cov0); return
    if stage == 'real':
        rng = np.random.default_rng(SEEDS['real']); P = {}; D = {}
        for name, a in S.items():
            cnt = np.bincount(a); P[name] = point(a)
            D[name] = half_dev(block_mats(a), rng, B_REAL, math.log2(P[name]['A']), math.log2(P[name]['A50']))
        R = {}
        for v in VOY:
            R[v] = {}
            for norm in ('N1', 'N2', 'N3'):
                per = {j: decide(P[v][norm] - P[j][norm], D[v][norm] - D[j][norm], kap) for j in NAT}
                closest = min(NAT, key=lambda j: P[j][norm] - P[v][norm])
                R[v][norm] = dict(p_iut=max(x['p_low'] for x in per.values()), closest=closest, per_text=per,
                                  equiv_closest=bool(-DELTA_EQ < per[closest]['ci90'][0] and per[closest]['ci90'][1] < DELTA_EQ))
        def holm(ps):
            o = sorted(ps, key=ps.get); m = len(o); rej = {}; stop = False
            for i, k in enumerate(o):
                if not stop and ps[k] <= ALPHA / (m - i): rej[k] = True
                else: stop = True; rej[k] = False
            return rej
        prim = holm({v: R[v]['N1']['p_iut'] for v in VOY})
        sec = holm({f'{v}|{n}': R[v][n]['p_iut'] for v in VOY for n in ('N2', 'N3')})
        nb = sum(prim.values())
        verdict = 'UNUSUALLY LOW (both)' if nb == 2 else ('SPLIT' if nb == 1 else 'NOT LOW')
        json.dump(dict(seed=SEEDS['real'], B=B_REAL, kappa=kap, points=P, results=R, primary_holm=prim, secondary_holm=sec,
                       verdict_H=verdict, elapsed_s=time.time() - t0), open(OUT + 'C140_real.json', 'w'), indent=1)
        for v in VOY:
            for n in ('N1', 'N2', 'N3'):
                x = R[v][n]; c = x['per_text'][x['closest']]
                print(v, n, 'p_iut', round(x['p_iut'], 4), 'closest', x['closest'], 'delta', round(c['delta'], 5), 'ci95', [round(z, 5) for z in c['ci95']], 'equiv', x['equiv_closest'])
        print('primary', prim, 'secondary', sec, 'VERDICT', verdict); return


if __name__ == '__main__':
    main(sys.argv[1])
