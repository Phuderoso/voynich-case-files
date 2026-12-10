#!/usr/bin/env python3
"""K118 - KFG re-audit (README line 9 queue head): K030 verbatim on the pinned KFG data layer.
K030 = head-to-head on shared plants and nulls: D5 (K003: per-k sum of log10 v over matching pendants, min-p over k) against the
exact-odds detectors D7 (K029's W), D8 (per-hit -log q_k(x), summed) and D9 (per-k min-p of it). Dev stage (K 300) picks among
D7/D8/D9 with FPR <= 0.05 the best mean A/B plant recovery; eval stage (fresh seed, K 500) adopts it over D5 only if FPR <= 0.05,
mean gain >= 0.03 and exact McNemar p < 0.05. Pre-registered in case-file/K118-kfg-k030-exact-weights-vs-d5.md.
Engine = tools/k030_exact_weights_vs_d5.py's tables()/scores()/colrank_p()/pvals()/perm()/plant()/stage()/rate() and its selection and
adoption lines verbatim; only wrapped as functions (data passed in, one generator per stage), with extra RECORDING (per-test p of every
candidate, khipu id) that draws no random numbers. The K030 tool itself is not edited.
Stages (run from expeditions/khipu):
  unit      brute force q_k(x), p_k on synthetic sequences; naive scores and naive min-p vs the vectorised ones; big-integer q on 10 KFG khipus
  f0        OKR @4039ca5, K030's literal seeds 3030/3031; must reproduce analysis/k030_results.json (never writes it)
  size      KFG: NCOPY fresh shuffled copies per khipu, K 500 fresh nulls each, FPR of D5/D7/D8/D9 (seed 6603). G-SIZE-MATCH.
  pipeline  KFG: K030's dev (seed 6601, K 300) + eval (seed 6602, K 500) verbatim
  power     KFG: NPL further fresh A/B plant pairs per khipu >= 20 pendants, K 500 (seed 6604), all four detectors. Descriptive.
  decide    recomputes every rate, the selection, the adoption and the McNemar tests from the stored per-test rows (GK117-1)
  recheck117  recomputes K117's decision from its stored rows (GK117-1 applied to K117; no rng; writes analysis/k118_k117_recheck.json)
  smoke     values shuffled within each khipu (seed 1); timing and shape only, prints no rate; output outside the repo
Seeds: 6601 dev, 6602 eval, 6603 size, 6604 power; next free 6605. F0 uses K030's literal 3030/3031 only; unit uses the literal 20261210
on synthetic sequences only (as K117)."""
import sqlite3, sys, json, time, math, re, os, hashlib, itertools
import numpy as np
from collections import defaultdict, Counter
from fractions import Fraction
from math import comb, lgamma
T0 = time.time(); STAGE = sys.argv[1]
OKR_DB = 'data/khipu.db'; KFG_DB = '/workspace/kfg/kfg_20261111.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
KMAX = 12; CAP = 20000; TCAP = 270; WALL = 560      # TCAP = K030's per-stage cap (s); WALL = this tool's stop for size/power
SEEDS = dict(dev=6601, eval=6602, size=6603, power=6604); NEXT_FREE = 6605; F0_SEEDS = (3030, 3031)
KDEV, KEVAL, KSIZE = 300, 500, 500
NCOPY = int(os.environ.get('K118_NCOPY', 12)); NPL = int(os.environ.get('K118_NPL', 3))
CANDS = ['D5', 'D7', 'D8', 'D9']
OUT = dict(unit='analysis/k118_unit.json', f0='analysis/k118_f0.json', size='analysis/k118_size.json', pipeline='analysis/k118_pipeline.json',
           power='analysis/k118_power.json', decide='analysis/k118_decision.json', recheck117='analysis/k118_k117_recheck.json',
           smoke='/workspace/voynich/k118/k118_smoke.json')[STAGE]
res = dict(stage=STAGE, design=dict(KMAX=KMAX, CAP=CAP, TCAP=TCAP, WALL=WALL, KDEV=KDEV, KEVAL=KEVAL, KSIZE=KSIZE, NCOPY=NCOPY, NPL=NPL,
                                    seeds=SEEDS, next_free=NEXT_FREE, f0_seeds=F0_SEEDS))
def dump():
    res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1, default=float)
def stop(why):
    res['stopped'] = dict(stopped=True, reason=why); dump(); print('STOP:', why, flush=True); sys.exit(0)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
t0 = T0

# ---------------- K030 engine, verbatim ----------------
def lcomb(a, b): return lgamma(a + 1) - lgamma(b + 1) - lgamma(a - b + 1)
def tables(v):
    """-log q_k(x) lookup L (13, X+1) and -log p_k vector."""
    n = len(v); X = int(v.max()); f = np.zeros((KMAX + 1, X + 1)); f[0, 0] = 1.0
    for y in v:
        y = int(y)
        for cc in range(KMAX, 0, -1): f[cc, y:] += f[cc - 1, :X + 1 - y]
    cnt = Counter(int(y) for y in v); n0 = cnt.get(0, 0); L = np.zeros((KMAX + 1, X + 1)); p = np.zeros(KMAX + 1)
    for y, m in cnt.items():
        if y < 10: continue
        g = np.zeros_like(f); g[0] = f[0]
        for cc in range(1, KMAX + 1):
            g[cc] = f[cc].copy(); g[cc, y:] -= g[cc - 1, :X + 1 - y]
        for k in range(2, min(KMAX, n - 1) + 1):
            N = max(g[k, y] - (m - 1) * comb(n0, k - 1), 0.0)
            if N > 0:
                q = math.exp(math.log(N) - lcomb(n - 1, k)); L[k, y] = -math.log(min(q, 1.0)); p[k] += m * q / n
    lp = np.array([-math.log(x) if x > 0 else 0.0 for x in p]); return L, lp
def scores(V, L, lp):
    B, n = V.shape
    P = np.zeros((B, n + 1), np.int64); P[:, 1:] = np.cumsum(V, 1)
    NZ = np.zeros((B, n + 1), np.int64); NZ[:, 1:] = np.cumsum(V > 0, 1)
    idx = np.arange(n); big = V >= 10; w10 = np.where(big, np.log10(np.maximum(V, 1)), 0.0)
    W5 = np.zeros((B, 11)); W9 = np.zeros((B, 11)); d7 = np.zeros(B)
    for k in range(2, 13):
        hk = np.zeros((B, n), bool)
        i = idx[idx + k < n]
        hk[:, i] |= ((P[:, i + k + 1] - P[:, i + 1]) == V[:, i]) & ((NZ[:, i + k + 1] - NZ[:, i + 1]) >= 2)
        i = idx[idx - k >= 0]
        hk[:, i] |= ((P[:, i] - P[:, i - k]) == V[:, i]) & ((NZ[:, i] - NZ[:, i - k]) >= 2)
        hk &= big; W5[:, k - 2] = (w10 * hk).sum(1); W9[:, k - 2] = (L[k][V] * hk).sum(1); d7 += hk.sum(1) * lp[k]
    return dict(D5=W5, D7=d7, D8=W9.sum(1), D9=W9)
def colrank_p(N, x):
    Ns = np.sort(N, 0); K = N.shape[0]
    return np.stack([(K - np.searchsorted(Ns[:, j], x[:, j] - 1e-9, 'left')) / K for j in range(N.shape[1])], 1)
def pvals(x, null, cands):
    L, lp = tables(x); So = scores(x[None], L, lp); Sn = scores(null, L, lp); K = len(null); out = {}
    for d in cands:
        No, Nn = So[d], Sn[d]
        if No.ndim == 1: out[d] = (1 + (Nn >= No[0] - 1e-9).sum()) / (1 + K); continue
        live = (Nn.max(0) > 0) | (No[0] > 0)
        if not live.any(): out[d] = 1.0; continue
        Nn, No = Nn[:, live], No[:, live]
        pn = colrank_p(Nn, Nn).min(1); po = colrank_p(Nn, No).min(1)[0]
        out[d] = (1 + (pn <= po + 1e-12).sum()) / (1 + K)
    return out
def perm(rng, v, B): return np.array([rng.permutation(v) for _ in range(B)])
def plant(rng, v, spec):  # K003 plant code, unchanged
    pl = rng.permutation(v).copy(); n = len(pl)
    for _ in range(2):
        k = 3 if spec == 'A' else int(rng.integers(2, 11))
        if n < k + 2: return None
        right = spec == 'A' or rng.random() < 0.5
        st = int(rng.integers(0, n - k)) if right else int(rng.integers(k, n))
        sl = slice(st + 1, st + 1 + k) if right else slice(st - k, st)
        blk = pl[sl]
        if (blk > 0).sum() < 2: blk[:] = np.maximum(blk, rng.integers(1, 30, len(blk)))
        s = int(blk.sum())
        if s < 10: blk[0] += 10 - s; s = int(blk.sum())
        pl[sl] = blk; pl[st] = s
    return pl
def stage(seed, K, cands, data, rec_cands=None):
    """K030's stage() verbatim; data passed in. rec_cands (recording only) scores extra candidates on the same nulls (no extra draws)."""
    rc = rec_cands or cands
    rng = np.random.default_rng(seed); rec = {d: defaultdict(list) for d in rc}; ts = time.time(); done = 0
    for khid, v in data:
        tests = [('calib', rng.permutation(v))] + [(s, plant(rng, v, s)) for s in ('A', 'B') if len(v) >= 20]
        for lab, x in tests:
            if x is None or x.max() > CAP: continue
            p = pvals(x, perm(rng, x, K), rc)
            for d in rc: rec[d][lab].append((khid, p[d]))
        done += 1
        if done % 100 == 0: print('seed', seed, 'khipu', done, round(time.time() - t0, 1), flush=True)
        if time.time() - ts > TCAP: print('time cap at', done, flush=True); break
    return rec, done
def rate(lst): return float(np.mean([p <= 0.05 for _, p in lst])) if lst else float('nan')
def mcnemar_counts(n10, n01):
    nd = n10 + n01
    return min(1.0, 2 * sum(comb(nd, i) for i in range(min(n10, n01) + 1)) / 2 ** nd) if nd else 1.0
def pipeline(data, seed_dev, seed_eval, record_all=False):
    """K030 lines 93-107 verbatim (selection, eval, adoption); record_all scores all four in eval on the same nulls (recording only)."""
    dev, ndev = stage(seed_dev, KDEV, ['D5', 'D7', 'D8', 'D9'], data)
    devs = {d: dict(fpr=rate(r['calib']), A=rate(r['A']), B=rate(r['B'])) for d, r in dev.items()}
    ok = [d for d in ['D7', 'D8', 'D9'] if devs[d]['fpr'] <= 0.05]
    chosen = max(ok, key=lambda d: ((devs[d]['A'] + devs[d]['B']) / 2, -['D7', 'D8', 'D9'].index(d))) if ok else None
    print('dev chosen', chosen, flush=True)
    out = dict(dev=devs, dev_khipus=ndev, chosen=chosen); raw = dict(dev=dev)
    if chosen:
        ev, nev = stage(seed_eval, KEVAL, ['D5', chosen], data, rec_cands=CANDS if record_all else None)
        e = {d: dict(fpr=rate(r['calib']), A=rate(r['A']), B=rate(r['B'])) for d, r in ev.items() if d in ('D5', chosen)}
        a = np.array([p <= 0.05 for lab in 'AB' for _, p in ev[chosen][lab]]); b = np.array([p <= 0.05 for lab in 'AB' for _, p in ev['D5'][lab]])
        n10, n01 = int((a & ~b).sum()), int((~a & b).sum()); nd = n10 + n01
        mc = min(1.0, 2 * sum(comb(nd, i) for i in range(min(n10, n01) + 1)) / 2 ** nd) if nd else 1.0
        gain = (e[chosen]['A'] + e[chosen]['B']) / 2 - (e['D5']['A'] + e['D5']['B']) / 2
        out.update(eval=e, eval_khipus=nev, chosen_only=n10, d5_only=n01, mcnemar_p=mc, mean_gain=gain,
                   adopted=bool(e[chosen]['fpr'] <= 0.05 and gain >= 0.03 and mc < 0.05),
                   k003_bar_met=bool(e[chosen]['fpr'] <= 0.05 and e[chosen]['A'] >= 0.80 and e[chosen]['B'] >= 0.60))
        if record_all: out['eval_all4'] = {d: dict(fpr=rate(r['calib']), A=rate(r['A']), B=rate(r['B'])) for d, r in ev.items()}
        raw['eval'] = ev
    return out, raw
def rows_of(rec):  # recording: {cand: {lab: [(khid, p)]}} -> plain lists
    return {d: {lab: [[str(k), float(p)] for k, p in L] for lab, L in r.items()} for d, r in rec.items()}

# ---------------- loaders ----------------
def okr_data():  # K030 loader verbatim
    c = sqlite3.connect(OKR_DB)
    dups = {r[0] for r in c.execute("select KHIPU_ID from khipu_main where DUPLICATE_FLAG=1")}
    names = {r[0]: (r[1] or '', r[2] or '') for r in c.execute("select KHIPU_ID, OKR_NUM, INVESTIGATOR_NUM from khipu_main")}
    val = defaultdict(int)
    for cid, v in c.execute("select CORD_ID, knot_value_type from knot"):
        if v is not None: val[cid] += int(v)
    kh = defaultdict(list)
    for khid, cid in c.execute("select KHIPU_ID, CORD_ID from cord where CORD_LEVEL=1 order by KHIPU_ID, CORD_ORDINAL"):
        if khid not in dups: kh[khid].append(val.get(cid, 0))
    data = [(k, np.array(v, np.int64)) for k, v in kh.items() if (np.array(v) > 0).sum() >= 10]
    skipped = sorted(names[k][0] for k, v in data if v.max() > CAP); data = [(k, v) for k, v in data if v.max() <= CAP]
    return data, skipped, names
def kfg_load():  # K069 loader verbatim (as K117): pendants ^p\d+$ in sheet order, Value column, blank -> 0, no R5 mask
    c = sqlite3.connect(KFG_DB); PEN = re.compile(r'^p(\d+)$'); pend = defaultdict(list); bad = 0
    meta = {r[0]: ((r[1] or '').strip(), (r[2] or '').strip()) for r in c.execute('select name, aliases, museum_number from khipu')}
    for kh, idx, nm, v in c.execute('select khipu, idx, cord_name, value from cord order by khipu, idx'):
        m = PEN.match(str(nm or ''))
        if not m: continue
        try: x = int(float(v)) if v not in (None, '') else 0
        except Exception: x = 0; bad += 1
        pend[kh].append((int(m.group(1)), x))
    kh = {k: [x for _, x in L] for k, L in pend.items()}
    nonseq = [k for k, L in pend.items() if [p for p, _ in L] != list(range(1, len(L) + 1))]
    return kh, {k: (k, meta.get(k, ('', ''))[1]) for k in kh}, dict(bad_values=bad, nonsequential=nonseq)
def kfg_data(shuffle_seed=None):
    if shuffle_seed is None and sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
    kh, names, info = kfg_load()
    if shuffle_seed is not None:
        rs = np.random.default_rng(shuffle_seed); kh = {k: list(rs.permutation(v)) for k, v in kh.items()}
    data = [(k, np.array(v, np.int64)) for k, v in kh.items() if (np.array(v) > 0).sum() >= 10]   # K030 eligibility
    skipped = sorted(names[k][0] for k, v in data if v.max() > CAP); data = [(k, v) for k, v in data if v.max() <= CAP]
    res['loader'] = info; res['corpus'] = dict(khipus=len(kh), eligible=len(data), skipped_cap=skipped, n20=sum(len(v) >= 20 for _, v in data))
    return data, skipped, names
def cp95(k, n):
    from scipy.stats import beta
    return [float(beta.ppf(0.025, k, n - k + 1)) if k > 0 else 0.0, float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0]
def close(a, b, rel=1e-12):
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b): return True
    return a == b or (isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= rel * max(abs(a), abs(b)))
def deep_eq(a, b, path=''):
    """every key of the published dict b (except secs) must equal a: floats at relative 1e-12, others exactly. Returns list of diffs."""
    diffs = []
    if isinstance(b, dict):
        for k in b:
            if k == 'secs' and path == '': continue
            if not isinstance(a, dict) or k not in a: diffs.append(path + '/' + str(k) + ' missing'); continue
            diffs += deep_eq(a[k], b[k], path + '/' + str(k))
    elif isinstance(b, list):
        if not isinstance(a, list) or len(a) != len(b): return [path + ' list differs']
        for i, (x, y) in enumerate(zip(a, b)): diffs += deep_eq(x, y, path + '[%d]' % i)
    elif not close(a, b): diffs.append('%s: %r != %r' % (path, a, b))
    return diffs

# ======================= stages =======================
if STAGE == 'unit':
    rg = np.random.default_rng(20261210)   # literal, synthetic sequences only (as K117)
    def synth(t):
        n = int(rg.integers(8, 14)); hi = int(rg.choice([6, 12, 30])); v = rg.integers(0, hi, n)
        v[rg.random(n) < 0.3] = 0; v = np.sort(v)[::-1].copy() if t % 4 == 0 else v
        if v.max() < 10: v[0] = 10 + int(rg.integers(0, 15))
        return v.astype(np.int64)
    def brute_q(v):
        """q[k][x] = #k-subsets of the other n-1 cords (one copy of x removed) summing to x with >= 2 non-zero, / C(n-1, k); p_k as K029."""
        n = len(v); q = {}; p = np.zeros(KMAX + 1)
        for x in sorted(set(int(a) for a in v if a >= 10)):
            j0 = [i for i in range(n) if v[i] == x][0]; oth = [int(v[j]) for j in range(n) if j != j0]
            for k in range(2, min(KMAX, n - 1) + 1):
                c_ = sum(1 for T in itertools.combinations(oth, k) if sum(T) == x and sum(1 for a in T if a > 0) >= 2)
                q[(k, x)] = c_ / comb(n - 1, k)
        for k in range(2, min(KMAX, n - 1) + 1):
            p[k] = sum(q[(k, int(a))] for a in v if a >= 10) / n
        return q, p
    def naive_scores(x, L, lp):
        n = len(x); d5 = np.zeros(11); d9 = np.zeros(11); d7 = 0.0
        for k in range(2, 13):
            cnt = 0
            for i in range(n):
                if x[i] < 10: continue
                h = False
                if i + k < n:
                    w = x[i + 1:i + k + 1]; h |= (int(w.sum()) == x[i] and int((w > 0).sum()) >= 2)
                if i - k >= 0:
                    w = x[i - k:i]; h |= (int(w.sum()) == x[i] and int((w > 0).sum()) >= 2)
                if h: cnt += 1; d5[k - 2] += math.log10(x[i]); d9[k - 2] += L[k][x[i]]
            d7 += cnt * lp[k]
        return dict(D5=d5, D7=d7, D8=d9.sum(), D9=d9)
    def naive_p(So, Sn, K):
        out = {}
        for d in CANDS:
            o, N = So[d], Sn[d]
            if np.ndim(o) == 0: out[d] = (1 + sum(1 for r in N if r >= o - 1e-9)) / (1 + K); continue
            cols = [j for j in range(11) if max(N[r][j] for r in range(K)) > 0 or o[j] > 0]
            if not cols: out[d] = 1.0; continue
            def mp(row): return min(sum(1 for r in range(K) if N[r][j] >= row[j] - 1e-9) / K for j in cols)
            po = mp(o); pn = [mp(N[r]) for r in range(K)]
            out[d] = (1 + sum(1 for a in pn if a <= po + 1e-12)) / (1 + K)
        return out
    worst_q = worst_p = 0.0; n_q = 0; sc_bad = 0; p_bad = 0; ncase = 0
    for t in range(40):
        v = synth(t); L, lp = tables(v); qb, pb = brute_q(v); ncase += 1
        for (k, x), qq in qb.items():
            n_q += 1
            if qq == 0: worst_q = max(worst_q, abs(L[k, x])); continue
            worst_q = max(worst_q, abs(math.exp(-L[k, x]) - qq) / qq)
        for k in range(2, min(KMAX, len(v) - 1) + 1):
            pt = math.exp(-lp[k]) if lp[k] > 0 else 0.0
            worst_p = max(worst_p, abs(pt - pb[k]) / pb[k] if pb[k] > 0 else pt)
        # scores and min-p: vectorised vs naive on the sequence and 40 permutations (synthetic generator)
        X = np.array([rg.permutation(v) for _ in range(40)]); S = scores(X, L, lp); Sx = scores(v[None], L, lp)
        for r in range(40):
            nv = naive_scores(X[r], L, lp)
            for d in CANDS:
                if not np.allclose(np.atleast_1d(S[d][r]), np.atleast_1d(nv[d]), rtol=1e-12, atol=1e-12): sc_bad += 1
        Sn = {d: [S[d][r] for r in range(40)] for d in CANDS}; So = {d: Sx[d][0] for d in CANDS}
        pv_ = pvals(v, X, CANDS); pn_ = naive_p(So, Sn, 40)
        p_bad += sum(1 for d in CANDS if abs(pv_[d] - pn_[d]) > 1e-12)
    res['synthetic'] = dict(cases=ncase, q_entries=n_q, worst_relerr_q=float(worst_q), worst_relerr_p=float(worst_p), score_mismatches=sc_bad,
                            minp_mismatches=p_bad, pass_=bool(worst_q <= 1e-9 and worst_p <= 1e-9 and sc_bad == 0 and p_bad == 0))
    # big-integer q on 10 evenly spaced KFG khipus with max <= 3000 and n <= 150 (no rng; reads pendant values only)
    if sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
    kh, names, _ = kfg_load()
    small = [(k, np.array(v, np.int64)) for k, v in kh.items() if sum(x > 0 for x in v) >= 10 and max(v) <= 3000 and len(v) <= 150]
    pick = [small[i] for i in np.linspace(0, len(small) - 1, 10).astype(int)]
    def q_int(v):
        n = len(v); X = int(v.max()); f = [[0] * (X + 1) for _ in range(KMAX + 1)]; f[0][0] = 1
        for y in v:
            y = int(y)
            for cc in range(KMAX, 0, -1):
                a, b = f[cc], f[cc - 1]
                for s in range(X, y - 1, -1):
                    if b[s - y]: a[s] += b[s - y]
        cnt = Counter(int(y) for y in v); n0 = cnt.get(0, 0); q = {}
        for y, m in cnt.items():
            if y < 10: continue
            g = [list(f[0])] + [None] * KMAX
            for cc in range(1, KMAX + 1):
                g[cc] = list(f[cc])
                for s in range(y, X + 1): g[cc][s] -= g[cc - 1][s - y]
            for k in range(2, min(KMAX, n - 1) + 1):
                q[(k, y)] = Fraction(max(g[k][y] - (m - 1) * comb(n0, k - 1), 0), comb(n - 1, k))
        return q
    worst2 = 0.0; det = []
    for k_, v in pick:
        L, lp = tables(v); qi = q_int(v); err = 0.0
        for (k, y), qq in qi.items():
            err = max(err, abs(math.exp(-L[k, y]) - float(qq)) / float(qq) if qq > 0 else abs(L[k, y]))
        worst2 = max(worst2, err); det.append(dict(khipu=k_, n=len(v), max=int(v.max()), q_entries=len(qi), relerr=float(err)))
    res['bigint'] = dict(khipus=det, worst_relerr=float(worst2), pass_=bool(worst2 <= 1e-9))
    res['unit_pass'] = bool(res['synthetic']['pass_'] and res['bigint']['pass_']); dump(); print(json.dumps(res, indent=1, default=float)); sys.exit(0)

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
    data, skipped, names = okr_data()
    out, raw = pipeline(data, F0_SEEDS[0], F0_SEEDS[1]); out = dict(skipped_cap=skipped, **out)
    pub = json.load(open('analysis/k030_results.json')); diffs = deep_eq(out, pub)
    res['summary'] = out; res['f0_diffs'] = diffs; res['f0_pass'] = not diffs; res['published_keys'] = sorted(k for k in pub if k != 'secs'); dump()
    print(json.dumps(dict(f0_pass=res['f0_pass'], n_diffs=len(diffs), diffs=diffs[:20]), indent=1)); sys.exit(0)

if STAGE == 'smoke':   # timing and shape only (K117 lesson): prints and stores no rate
    data, skipped, names = kfg_data(shuffle_seed=1); rng = np.random.default_rng(1); tm = []
    for khid, v in data[::8]:
        x = rng.permutation(v); ts = time.time(); pvals(x, perm(rng, x, KSIZE), CANDS); tm.append(dict(n=len(v), max=int(v.max()), secs=time.time() - ts))
    res['timing'] = dict(tests=len(tm), secs_total=sum(t['secs'] for t in tm), secs_per_test=sum(t['secs'] for t in tm) / len(tm),
                         slowest=sorted(tm, key=lambda t: -t['secs'])[:5]); res['note'] = 'shuffled values; timing and shape only, no rate computed'
    dump(); print(json.dumps(dict(corpus=res['corpus'], timing=res['timing']), indent=1)); sys.exit(0)

if STAGE == 'size':
    data, skipped, names = kfg_data(); rng = np.random.default_rng(SEEDS['size']); recs = []
    for i, (khid, v) in enumerate(data):
        r1 = {d: [] for d in CANDS}
        for c_ in range(NCOPY):
            x = rng.permutation(v); p = pvals(x, perm(rng, x, KSIZE), CANDS)
            for d in CANDS: r1[d].append(float(p[d]))
        recs.append(dict(khipu=khid, n=len(v), p=r1))
        if i % 100 == 0: print('size', i, round(time.time() - T0, 1), flush=True)
        if time.time() - T0 > WALL: res['partial'] = dict(done=i + 1); print('wall stop at', i + 1, flush=True); break
    res['recs'] = recs; dump(); print('size done', len(recs), 'khipus', round(time.time() - T0, 1), flush=True); sys.exit(0)

if STAGE == 'pipeline':
    data, skipped, names = kfg_data()
    out, raw = pipeline(data, SEEDS['dev'], SEEDS['eval'], record_all=True); out = dict(skipped_cap=skipped, **out)
    res['summary'] = out; res['rows'] = {k: rows_of(v) for k, v in raw.items()}; dump()
    print('pipeline done', round(time.time() - T0, 1), flush=True); sys.exit(0)

if STAGE == 'power':
    data, skipped, names = kfg_data(); rng = np.random.default_rng(SEEDS['power']); rows = []
    for i, (khid, v) in enumerate(data):
        if len(v) < 20: continue
        for c_ in range(NPL):
            for s in ('A', 'B'):
                x = plant(rng, v, s)
                if x is None or x.max() > CAP: continue
                p = pvals(x, perm(rng, x, KEVAL), CANDS); rows.append(dict(khipu=khid, spec=s, p={d: float(p[d]) for d in CANDS}))
        if i % 100 == 0: print('power', i, round(time.time() - T0, 1), flush=True)
        if time.time() - T0 > WALL: res['partial'] = dict(done=i + 1); print('wall stop at', i + 1, flush=True); break
    res['rows'] = rows; dump(); print('power done', len(rows), 'plants', round(time.time() - T0, 1), flush=True); sys.exit(0)

def holm(ps):
    m = len(ps); o = np.argsort(ps); adj = np.zeros(m); run = 0.0
    for r, i in enumerate(o): run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return [float(a) for a in adj]

if STAGE == 'decide':
    un = json.load(open('analysis/k118_unit.json')); f0 = json.load(open('analysis/k118_f0.json')); sz = json.load(open('analysis/k118_size.json'))
    pp = json.load(open('analysis/k118_pipeline.json')); pw = json.load(open('analysis/k118_power.json'))
    # pre-gates recomputed from the stored numbers, not from the stored booleans (GK117-1)
    syn = un['synthetic']; unit_ok = bool(syn['worst_relerr_q'] <= 1e-9 and syn['worst_relerr_p'] <= 1e-9 and syn['score_mismatches'] == 0
                                          and syn['minp_mismatches'] == 0 and un['bigint']['worst_relerr'] <= 1e-9 and len(un['bigint']['khipus']) == 10)
    pub = json.load(open('analysis/k030_results.json')); f0_diffs = deep_eq(f0['summary'], pub); f0_ok = not f0_diffs
    # pipeline recomputed from the per-test rows
    R = pp['rows']; dev = R['dev']
    def rt(L): return float(np.mean([p <= 0.05 for _, p in L])) if L else float('nan')
    devs = {d: dict(fpr=rt(dev[d]['calib']), A=rt(dev[d].get('A', [])), B=rt(dev[d].get('B', []))) for d in CANDS}
    okc = [d for d in ['D7', 'D8', 'D9'] if devs[d]['fpr'] <= 0.05]
    chosen = max(okc, key=lambda d: ((devs[d]['A'] + devs[d]['B']) / 2, -['D7', 'D8', 'D9'].index(d))) if okc else None
    S = pp['summary']; consistency = dict(chosen=chosen == S['chosen'], dev=not deep_eq(devs, S['dev']))
    ev = None
    if chosen:
        E = R['eval']; e = {d: dict(fpr=rt(E[d]['calib']), A=rt(E[d]['A']), B=rt(E[d]['B'])) for d in CANDS}
        a = np.array([p <= 0.05 for lab in 'AB' for _, p in E[chosen][lab]]); b = np.array([p <= 0.05 for lab in 'AB' for _, p in E['D5'][lab]])
        ka = [k for lab in 'AB' for k, _ in E[chosen][lab]]; kb = [k for lab in 'AB' for k, _ in E['D5'][lab]]
        n10, n01 = int((a & ~b).sum()), int((~a & b).sum()); mc = mcnemar_counts(n10, n01)
        gain = (e[chosen]['A'] + e[chosen]['B']) / 2 - (e['D5']['A'] + e['D5']['B']) / 2
        adopted = bool(e[chosen]['fpr'] <= 0.05 and gain >= 0.03 and mc < 0.05)
        ev = dict(eval=e, chosen_only=n10, d5_only=n01, mcnemar_p=mc, mean_gain=gain, adopted=adopted, n_plants=int(len(a)), paired_ids_match=ka == kb,
                  k003_bar_met=bool(e[chosen]['fpr'] <= 0.05 and e[chosen]['A'] >= 0.80 and e[chosen]['B'] >= 0.60),
                  d5_k003_bar=bool(e['D5']['A'] >= 0.80 and e['D5']['B'] >= 0.60))
        consistency.update(adopted=adopted == S['adopted'], mcnemar=close(mc, S['mcnemar_p']), counts=(n10, n01) == (S['chosen_only'], S['d5_only']))
    # size gate from the per-copy rows
    recs = sz['recs']
    def pooled(sel, d):
        k = sum(sum(p <= 0.05 for p in r['p'][d]) for r in sel); n = sum(len(r['p'][d]) for r in sel); return dict(rate=k / n, k=k, n=n, cp95=cp95(k, n))
    ge20 = [r for r in recs if r['n'] >= 20]
    size = dict(all={d: pooled(recs, d) for d in CANDS}, ge20={d: pooled(ge20, d) for d in CANDS}, khipus=len(recs), complete=bool(len(recs) == sz['corpus']['eligible']))
    gate_dets = ['D5'] + ([chosen] if chosen else [])
    gate = dict(rule='G-SIZE-MATCH: pooled FPR at alpha 0.05 over the >=20-pendant khipus (NCOPY fresh copies each, K 500 fresh nulls) <= 0.06 for D5 and for the chosen candidate',
                detectors=gate_dets, values={d: size['ge20'][d]['rate'] for d in gate_dets}, passed=bool(all(size['ge20'][d]['rate'] <= 0.06 for d in gate_dets)))
    tok = [f'[size:above-nominal:{d}]' for d in CANDS if size['ge20'][d]['cp95'][0] > 0.05]
    # hypotheses
    H1 = dict(rule='K030 pipeline on KFG does not adopt the chosen exact-odds candidate (D5 stays)', chosen=chosen, adopted=(ev or {}).get('adopted', False))
    H2 = dict(rule='eval: D5-only > chosen-only and exact two-sided McNemar p < 0.05 (D5 significantly better), requires G-SIZE-MATCH and a chosen candidate')
    H3 = dict(rule='dev: D7 and D8 FPR > 0.05 and D9 chosen', dev=devs, chosen=chosen)
    if not (unit_ok and f0_ok):
        for H in (H1, H2, H3): H['label'] = 'NOT TESTABLE'; H['why'] = 'pre-gate failed (unit or F0)'
    else:
        H1['label'] = 'NOT REPLICATED' if H1['adopted'] else 'REPLICATED'
        H3['label'] = 'REPLICATED' if (chosen == 'D9' and devs['D7']['fpr'] > 0.05 and devs['D8']['fpr'] > 0.05) else 'NOT REPLICATED'
        if not chosen: H2['label'] = 'NOT TESTABLE'; H2['why'] = 'no exact-odds candidate passed the dev FPR rule: no head-to-head'
        elif not gate['passed']: H2['label'] = 'NOT TESTABLE'; H2['why'] = 'G-SIZE-MATCH failed'
        else:
            H2.update(d5_only=ev['d5_only'], chosen_only=ev['chosen_only'], mcnemar_p=ev['mcnemar_p'], mean_gain=ev['mean_gain'])
            H2['label'] = 'REPLICATED' if (ev['d5_only'] > ev['chosen_only'] and ev['mcnemar_p'] < 0.05) else 'NOT REPLICATED'
    # secondary: extra plants, all four, D5 vs each exact-odds detector, Holm over the three
    rows = pw['rows']; sec = {}
    if rows:
        A5 = np.array([r['p']['D5'] <= 0.05 for r in rows]); comp = {}
        for d in ['D7', 'D8', 'D9']:
            Ad = np.array([r['p'][d] <= 0.05 for r in rows]); n10, n01 = int((Ad & ~A5).sum()), int((~Ad & A5).sum())
            comp[d] = dict(rate=float(Ad.mean()), cand_only=n10, d5_only=n01, mcnemar_p=mcnemar_counts(n10, n01))
        hp = holm([comp[d]['mcnemar_p'] for d in ['D7', 'D8', 'D9']])
        for d, h in zip(['D7', 'D8', 'D9'], hp): comp[d]['holm_p'] = h
        sec = dict(n_plants=len(rows), by_spec={s: {d: float(np.mean([r['p'][d] <= 0.05 for r in rows if r['spec'] == s])) for d in CANDS} for s in 'AB'},
                   D5=float(A5.mean()), vs_D5=comp)
    any_nr = [h for h, H in (('H1', H1), ('H2', H2), ('H3', H3)) if H['label'] == 'NOT REPLICATED']
    res.update(pregates=dict(unit=unit_ok, f0=f0_ok, f0_diffs=f0_diffs), H1=H1, H2=H2, H3=H3, G_SIZE_MATCH=gate, size=size, eval=ev, dev_recomputed=devs,
               consistency_with_stored=consistency, tokens=tok, secondary_power=sec, correction_needed=any_nr,
               eval_all4=pp['summary'].get('eval_all4'))
    dump(); print(json.dumps({k: res[k] for k in ('pregates', 'H1', 'H2', 'H3', 'G_SIZE_MATCH', 'tokens', 'consistency_with_stored', 'correction_needed')}, indent=1, default=float)); sys.exit(0)

if STAGE == 'recheck117':   # GK117-1 applied to K117's committed rows; no rng
    g = json.load(open('analysis/k117_gates.json'))['gates']; z = json.load(open('analysis/k117_size.json')); d = json.load(open('analysis/k117_decision.json'))
    rows = json.load(open('analysis/k117_gates.json'))['rows']; un = json.load(open('analysis/k117_unit.json')); f0 = json.load(open('analysis/k117_f0.json'))
    ok_rows = [bool(abs(a['exact'] - a['mc']) <= 3 * a['se'] + 1e-9) for a in g['audit']]; n_ok = sum(ok_rows)
    calW = float(np.mean([r['calW'] <= 0.05 for r in rows])); pl = [r for r in rows if 'plW' in r]
    a = np.array([r['plW'] <= 0.05 for r in pl]); b = np.array([r['plS'] <= 0.05 for r in pl]); n10, n01 = int((a & ~b).sum()), int((~a & b).sum()); mc = mcnemar_counts(n10, n01)
    recs = z['recs']; sel = [r for r in recs if r['n'] >= 20]; kz = sum(sum(r['W']) for r in sel); nz = sum(len(r['W']) for r in sel)
    unit_ok = bool(un['brute']['worst_relerr'] <= 1e-9 and un['bigint']['worst_relerr'] <= 1e-9); f0_ok = bool(all(f0['f0_checks'].values()))
    H1 = n_ok >= 19; H2 = calW <= 0.06; G = kz / nz <= 0.06; H3 = (a.mean() - b.mean()) >= 0.05 and mc < 0.05
    v = ('NOT TESTABLE' if not (unit_ok and f0_ok) else 'NOT REPLICATED' if not H1 else 'NOT REPLICATED' if not H2 else 'NOT TESTABLE' if not G
         else 'NOT REPLICATED' if not H3 else 'REPLICATED')
    res.update(audit_ok_recomputed=n_ok, audit_ok_flags_agree=ok_rows == [x['ok'] for x in g['audit']], calW=calW, size_ge20=kz / nz, power_W=float(a.mean()), power_S=float(b.mean()),
               W_only=n10, S_only=n01, mcnemar_p=mc, verdict_recomputed=v, verdict_stored=d['verdict'], agree=v == d['verdict'] and n_ok == d['H1']['n_ok'])
    dump(); print(json.dumps({k: res[k] for k in res if k != 'design'}, indent=1, default=float)); sys.exit(0)
