#!/usr/bin/env python3
"""K117 - KFG re-audit (README line 9 queue head): K029 verbatim on the pinned KFG data layer.
K029 = exact per-window chance probability p_k of a K001 sum window (subset-count DP over (count, sum), exact one-item deletion by the
inverse recursion, K001's ">= 2 non-zero" rule), detector W = sum over matching (cord, side, k) of -log p_k against K001's hit count S,
both with 1000 within-khipu permutations shared by W and S. Pre-registered in case-file/K117-kfg-k029-exact-window-probability.md.
Engine = tools/k029_exact_window_probability.py's pk_exact()/matches()/perms()/pv()/bh()/planting loop verbatim; only wrapped as functions
(rng per stage), with extra RECORDING (null counts) that draws no random numbers.
Stages (run from expeditions/khipu):
  unit   no data: brute-force enumeration vs pk_exact on synthetic sequences; big-integer DP vs float DP on 10 KFG khipus (no rng)
  f0     OKR @4039ca5, K029's literal seed 29029, original draw order incl. real; must reproduce analysis/k029_results.json (never writes it)
  gates  KFG: audit (20 khipus x 2000 perms), 1 calibration copy per khipu, 1 plant per khipu >= 20 pendants (seed 6595). NO real statistic.
  size   KFG: NCOPY further fresh shuffled copies per khipu, calibration rate of W and S (seed 6596). NO real statistic.
  power  KFG: NPL further fresh plants per khipu >= 20 pendants (seed 6597). NO real statistic.
  real   KFG observed W,S vs R=1000 shared nulls, BH (seed 6598).
  refine KFG khipus with p_W <= 0.01 re-tested with R=20000 fresh nulls, BH again (seed 6599).
  decide reads the JSONs, applies the frozen rules, writes analysis/k117_decision.json
  smoke  values shuffled within each khipu (seed 1), tiny sizes, output outside the repo
Seeds: 6595-6599; next free 6600. F0 uses K029's literal 29029 only."""
import sqlite3, sys, json, time, math, re, os, hashlib, itertools
import numpy as np
from collections import defaultdict, Counter
from fractions import Fraction
from math import comb
T0 = time.time(); STAGE = sys.argv[1]
OKR_DB = 'data/khipu.db'; KFG_DB = '/workspace/kfg/kfg_20261111.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
KMAX = 12; MINP = 10; R = 1000; CAP = 20000; WALL = 560
SEEDS = dict(gates=6595, size=6596, power=6597, real=6598, refine=6599); NEXT_FREE = 6600; F0_SEED = 29029
NCOPY = int(os.environ.get('K117_NCOPY', 12)); NPL = int(os.environ.get('K117_NPL', 3)); RREF = int(os.environ.get('K117_RREF', 20000))
SMOKE = STAGE == 'smoke'
if SMOKE: R, NCOPY, NPL, RREF = 20, 2, 2, 200
OUT = dict(unit='analysis/k117_unit.json', f0='analysis/k117_f0.json', gates='analysis/k117_gates.json', size='analysis/k117_size.json',
           power='analysis/k117_power.json', real='analysis/k117_real.json', refine='analysis/k117_refine.json',
           decide='analysis/k117_decision.json', smoke='/workspace/voynich/k117/k117_smoke.json')[STAGE]
res = dict(stage=STAGE, design=dict(R=R, KMAX=KMAX, MINP=MINP, CAP=CAP, NCOPY=NCOPY, NPL=NPL, RREF=RREF, seeds=SEEDS, next_free=NEXT_FREE, f0_seed=F0_SEED))
def dump():
    res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1, default=float)
def stop(why):
    res['decision'] = dict(stopped=True, reason=why); dump(); print('STOP:', why, flush=True); sys.exit(0)
def wall(label, done):
    if time.time() - T0 > WALL: res['partial'] = dict(label=label, done=done); stop(f'wall clock exceeded in {label} after {done}')
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

# ---------------- K029 engine, verbatim ----------------
def pk_exact(v):
    n = len(v); X = int(v.max()); f = np.zeros((KMAX + 1, X + 1)); f[0, 0] = 1.0
    for y in v:
        y = int(y)
        if y > X: continue
        for cc in range(KMAX, 0, -1): f[cc, y:] += f[cc - 1, :X + 1 - y]
    cnt = Counter(int(y) for y in v); n0 = cnt.get(0, 0); p = np.zeros(KMAX + 1)
    for y, m in cnt.items():
        if y < 10: continue
        g = np.zeros_like(f); g[0] = f[0]
        for cc in range(1, KMAX + 1):
            g[cc] = f[cc].copy(); g[cc, y:] -= g[cc - 1, :X + 1 - y]
        for k in range(2, KMAX + 1):
            if k > n - 1: break
            N = g[k, y] - (m - 1) * comb(n0, k - 1)
            p[k] += m * max(N, 0.0) / comb(n - 1, k)
    return p / n
def matches(V):
    B, n = V.shape
    P = np.zeros((B, n + 1), np.int64); P[:, 1:] = np.cumsum(V, 1)
    NZ = np.zeros((B, n + 1), np.int64); NZ[:, 1:] = np.cumsum(V > 0, 1)
    hit = np.zeros((B, n), bool); idx = np.arange(n); M = np.zeros((B, KMAX + 1), np.int64); big = V >= 10
    for k in range(2, KMAX + 1):
        ok = idx + k < n; i = idx[ok]
        m = (P[:, i + k + 1] - P[:, i + 1] == V[:, i]) & (NZ[:, i + k + 1] - NZ[:, i + 1] >= 2) & big[:, i]
        hit[:, i] |= m; M[:, k] += m.sum(1)
        ok = idx - k >= 0; i = idx[ok]
        m = (P[:, i] - P[:, i - k] == V[:, i]) & (NZ[:, i] - NZ[:, i - k] >= 2) & big[:, i]
        hit[:, i] |= m; M[:, k] += m.sum(1)
    return M, hit.sum(1)
def perms(rng, v, B): return np.array([rng.permutation(v) for _ in range(B)])
def pv(o, nul): return (1 + np.sum(nul >= o - 1e-9)) / (1 + len(nul))
def wvec(p): return np.array([-math.log(p[k]) if p[k] > 0 else 0.0 for k in range(KMAX + 1)])
def cnts(o, nul):  # recording only: (#null > obs, #null >= obs), same 1e-9 tolerance as pv()
    return int(np.sum(nul > o + 1e-9)), int(np.sum(nul >= o - 1e-9))
def midp(o, nul):  # descriptive: S with mid-p (ties count half); the observed itself is one of the R+1
    gt, ge = cnts(o, nul); return (gt + 0.5 * (ge - gt + 1)) / (1 + len(nul))
def bh(ps, q=0.05):
    ps = np.asarray(ps); m = len(ps); o = np.argsort(ps); ok = ps[o] <= q * np.arange(1, m + 1) / m
    kmax = np.max(np.where(ok)[0]) + 1 if ok.any() else 0; s = np.zeros(m, bool); s[o[:kmax]] = True; return s
def cp95(k, n):
    from scipy.stats import beta
    return [float(beta.ppf(0.025, k, n - k + 1)) if k > 0 else 0.0, float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0]
def plant(rng, v):  # K029 planting verbatim
    pl = rng.permutation(v).copy()
    for st in rng.choice(np.arange(0, len(v) - 4), 2, replace=False):
        blk = pl[st + 1: st + 4]
        if (blk > 0).sum() < 2: blk[:] = np.maximum(blk, rng.integers(1, 30, 3))
        pl[st + 1: st + 4] = blk; pl[st] = blk.sum() if blk.sum() >= 10 else blk.sum() + 10
        if pl[st] != blk.sum(): pl[st + 1] += pl[st] - blk.sum()
    return pl
def plant_scores(rng, pl):
    pp = pk_exact(pl); ww = wvec(pp); Mn, Snl = matches(perms(rng, pl, R)); Mo, Sol = matches(pl[None])
    Wo = float(Mo[0] @ ww); Wn = Mn @ ww; So = int(Sol[0])
    return dict(plW=pv(Wo, Wn), plS=pv(So, Snl), plSmid=midp(So, Snl), plWmid=midp(Wo, Wn), S_gt=cnts(So, Snl)[0], S_ge=cnts(So, Snl)[1])

# ---------------- loaders ----------------
def okr_load():  # K029 loader verbatim
    c = sqlite3.connect(OKR_DB)
    dups = {r[0] for r in c.execute("select KHIPU_ID from khipu_main where DUPLICATE_FLAG=1")}
    names = {r[0]: (r[1] or '', r[2] or '') for r in c.execute("select KHIPU_ID, OKR_NUM, INVESTIGATOR_NUM from khipu_main")}
    val = defaultdict(int)
    for cid, v in c.execute("select CORD_ID, knot_value_type from knot"):
        if v is not None: val[cid] += int(v)
    kh = defaultdict(list)
    for khid, cid in c.execute("select KHIPU_ID, CORD_ID from cord where CORD_LEVEL=1 order by KHIPU_ID, CORD_ORDINAL"):
        if khid not in dups: kh[khid].append(val.get(cid, 0))
    return kh, names
def kfg_load():  # K069 loader verbatim (the K001 KFG replication): pendants ^p\d+$ in sheet order, Value column, blank -> 0, no R5 mask
    c = sqlite3.connect(KFG_DB); PEN = re.compile(r'^p(\d+)$'); pend = defaultdict(list); bad = 0
    meta = {r[0]: ((r[1] or '').strip(), (r[2] or '').strip()) for r in c.execute('select name, aliases, museum_number from khipu')}
    for kh, idx, nm, v in c.execute('select khipu, idx, cord_name, value from cord order by khipu, idx'):
        m = PEN.match(str(nm or ''))
        if not m: continue
        try: x = int(float(v)) if v not in (None, '') else 0
        except Exception: x = 0; bad += 1
        pend[kh].append((int(m.group(1)), x))
    kh = {k: [x for _, x in L] for k, L in pend.items()}      # K069 keeps sheet order; names p1..pn are checked sequential there
    nonseq = [k for k, L in pend.items() if [p for p, _ in L] != list(range(1, len(L) + 1))]
    return kh, {k: (k, meta.get(k, ('', ''))[1]) for k in kh}, dict(bad_values=bad, nonsequential=nonseq)
def elig_of(kh, names):
    elig = [(k, np.array(v, np.int64)) for k, v in kh.items() if sum(x > 0 for x in v) >= MINP]
    skipped = [names[k][0] for k, v in elig if v.max() > CAP]; elig = [(k, v) for k, v in elig if v.max() <= CAP]
    return elig, skipped

def audit_stage(rng, elig, names):
    aud = []
    for j in rng.choice(len(elig), 20, replace=False):
        k_, v = elig[j]; p = pk_exact(v); n = len(v)
        E = sum(2 * (n - k) * p[k] for k in range(2, KMAX + 1) if k < n)
        M, _ = matches(perms(rng, v, 2000)); tot = M.sum(1); se = tot.std() / math.sqrt(len(tot))
        aud.append(dict(okr=names[k_][0], n=n, exact=float(E), mc=float(tot.mean()), se=float(se), ok=bool(abs(E - tot.mean()) <= 3 * se + 1e-9)))
    return aud

def mcnemar(a, b):
    n10, n01 = int(np.sum(a & ~b)), int(np.sum(~a & b)); nd = n10 + n01
    mc = min(1.0, 2 * sum(comb(nd, i) for i in range(0, min(n10, n01) + 1)) / 2 ** nd) if nd else 1.0
    return n10, n01, mc

def orig_loop(rng, elig, names, with_real):
    """K029's main loop. with_real=True is the original draw order (F0); False skips the real-null draw (gates stage)."""
    aud = audit_stage(rng, elig, names); rows = []
    print('audit', sum(a['ok'] for a in aud), '/20', round(time.time() - T0, 1), flush=True)
    for idx_, (k_, v) in enumerate(elig):
        p = pk_exact(v); w = wvec(p)
        def score(V):
            M, S = matches(V); return M @ w, S
        row = dict(okr=names[k_][0], inv=names[k_][1], n=len(v))
        if with_real:
            nulV = perms(rng, v, R); Wn, Sn = score(nulV); Wo, So = score(v[None])
            row.update(W_obs=float(Wo[0]), S_obs=int(So[0]), pW=pv(Wo[0], Wn), pS=pv(So[0], Sn))
        fake = rng.permutation(v); Wf, Sf = score(fake[None]); Wfn, Sfn = score(perms(rng, fake, R))
        row.update(calW=pv(Wf[0], Wfn), calS=pv(Sf[0], Sfn))
        if len(v) >= 20:
            pl = plant(rng, v)
            if pl.max() <= CAP:
                r_ = plant_scores(rng, pl); row.update(r_)
        rows.append(row)
        if idx_ % 50 == 0: print('khipu', idx_, round(time.time() - T0, 1), flush=True)
        wall('loop', idx_ + 1)
    return aud, rows
def summarize(aud, rows, names_bh=True):
    calW = np.mean([r['calW'] <= 0.05 for r in rows]); calS = np.mean([r['calS'] <= 0.05 for r in rows])
    pl = [r for r in rows if 'plW' in r]; a = np.array([r['plW'] <= 0.05 for r in pl]); b = np.array([r['plS'] <= 0.05 for r in pl])
    n10, n01, mc = mcnemar(a, b); aud_pass = sum(x['ok'] for x in aud) >= 19
    powW, powS = float(a.mean()), float(b.mean())
    out = dict(n_scored=len(rows), audit=aud, audit_pass=bool(aud_pass), calib_fpr=dict(W=float(calW), S=float(calS)),
               power=dict(W=powW, S=powS, n=len(pl), W_only=n10, S_only=n01, mcnemar_p=mc),
               adopted=bool(aud_pass and calW <= 0.06 and powW - powS >= 0.05 and mc < 0.05))
    if names_bh and rows and 'pW' in rows[0]:
        sigW = bh([r['pW'] for r in rows]); sigS = bh([r['pS'] for r in rows])
        out['bh_W'] = [r['okr'] + ' ' + r['inv'] for r, s in zip(rows, sigW) if s]; out['bh_S'] = [r['okr'] + ' ' + r['inv'] for r, s in zip(rows, sigS) if s]
    return out
def close(a, b, rel=1e-12): return a == b or abs(a - b) <= rel * max(abs(a), abs(b))

# ======================= stages =======================
if STAGE == 'unit':
    # (1) brute force: p_k by enumerating every k-subset, on synthetic sequences (no khipu data)
    def brute(v):
        n = len(v); p = np.zeros(KMAX + 1)
        for k in range(2, min(KMAX, n - 1) + 1):
            tot = 0
            for i in range(n):
                if v[i] < 10: continue
                oth = [j for j in range(n) if j != i]
                for T in itertools.combinations(oth, k):
                    if sum(v[j] for j in T) == v[i] and sum(1 for j in T if v[j] > 0) >= 2: tot += 1
            p[k] = tot / (n * comb(n - 1, k))
        return p
    rg = np.random.default_rng(20261210); worst = 0.0; cases = []
    for t in range(40):
        n = int(rg.integers(8, 14)); hi = int(rg.choice([6, 12, 30])); v = rg.integers(0, hi, n)
        v[rg.random(n) < 0.3] = 0; v = np.sort(v)[::-1].copy() if t % 4 == 0 else v
        if v.max() < 10: v[0] = 10 + int(rg.integers(0, 15))
        pe = pk_exact(v.astype(np.int64)); pb = brute([int(x) for x in v]); kk = min(KMAX, n - 1)
        err = max(abs(pe[k] - pb[k]) / max(pb[k], 1e-300) if pb[k] > 0 else abs(pe[k]) for k in range(2, kk + 1)); worst = max(worst, err)
        cases.append(dict(n=n, max=int(v.max()), relerr=float(err)))
    res['brute'] = dict(cases=len(cases), worst_relerr=float(worst), pass_=bool(worst <= 1e-9))
    # (2) big-integer DP vs float DP on 10 evenly spaced KFG khipus with max <= 3000 and n <= 150 (no rng)
    if sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
    kh, names, _ = kfg_load(); elig, _ = elig_of(kh, names)
    small = [(k, v) for k, v in elig if v.max() <= 3000 and len(v) <= 150]
    pick = [small[i] for i in np.linspace(0, len(small) - 1, 10).astype(int)]
    def pk_int(v):
        n = len(v); X = int(v.max()); f = [[0] * (X + 1) for _ in range(KMAX + 1)]; f[0][0] = 1
        for y in v:
            y = int(y)
            for cc in range(KMAX, 0, -1):
                a, b = f[cc], f[cc - 1]
                for s in range(X, y - 1, -1):
                    if b[s - y]: a[s] += b[s - y]
        cnt = Counter(int(y) for y in v); n0 = cnt.get(0, 0); p = [Fraction(0)] * (KMAX + 1)
        for y, m in cnt.items():
            if y < 10: continue
            g = [list(f[0])] + [None] * KMAX
            for cc in range(1, KMAX + 1):
                g[cc] = list(f[cc])
                for s in range(y, X + 1): g[cc][s] -= g[cc - 1][s - y]
            for k in range(2, KMAX + 1):
                if k > n - 1: break
                N = g[k][y] - (m - 1) * comb(n0, k - 1); p[k] += Fraction(m * max(N, 0), comb(n - 1, k))
        return [x / n for x in p]
    worst2 = 0.0; det = []
    for k_, v in pick:
        pe = pk_exact(v); pi = pk_int(v); kk = min(KMAX, len(v) - 1)
        err = max(abs(pe[k] - float(pi[k])) / float(pi[k]) if pi[k] > 0 else abs(pe[k]) for k in range(2, kk + 1)); worst2 = max(worst2, err)
        det.append(dict(khipu=k_, n=len(v), max=int(v.max()), relerr=float(err)))
    res['bigint'] = dict(khipus=det, worst_relerr=float(worst2), pass_=bool(worst2 <= 1e-9))
    res['unit_pass'] = bool(res['brute']['pass_'] and res['bigint']['pass_']); dump(); print(json.dumps(res, indent=1, default=float)); sys.exit(0)

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
    kh, names = okr_load(); elig, skipped = elig_of(kh, names)
    rng = np.random.default_rng(F0_SEED); aud, rows = orig_loop(rng, elig, names, True)
    out = summarize(aud, rows); out['skipped_cap'] = skipped
    pub = json.load(open('analysis/k029_results.json')); ps = pub['summary']; checks = {}
    checks['n_scored'] = out['n_scored'] == ps['n_scored']; checks['skipped_cap'] = skipped == ps['skipped_cap']
    checks['audit_20'] = all(close(a['exact'], b['exact']) and close(a['mc'], b['mc']) and a['ok'] == b['ok'] and a['okr'] == b['okr'] for a, b in zip(aud, ps['audit'])) and len(aud) == len(ps['audit'])
    checks['audit_pass'] = out['audit_pass'] == ps['audit_pass']
    checks['calib'] = close(out['calib_fpr']['W'], ps['calib_fpr']['W']) and close(out['calib_fpr']['S'], ps['calib_fpr']['S'])
    checks['power'] = all(close(float(out['power'][k]), float(ps['power'][k])) for k in ('W', 'S', 'n', 'W_only', 'S_only', 'mcnemar_p'))
    checks['adopted'] = out['adopted'] == ps['adopted']; checks['bh_W'] = out['bh_W'] == ps['bh_W']; checks['bh_S'] = out['bh_S'] == ps['bh_S']
    keys = ['W_obs', 'S_obs', 'pW', 'pS', 'calW', 'calS']; ok_rows = len(rows) == len(pub['rows'])
    for a, b in zip(rows, pub['rows']):
        ok_rows &= a['okr'] == b['okr'] and all(close(float(a[k]), float(b[k])) for k in keys) and all(close(a.get(k, -1), b.get(k, -1)) for k in ('plW', 'plS'))
    checks['rows_444'] = bool(ok_rows)
    res['summary'] = out; res['f0_checks'] = {k: bool(v) for k, v in checks.items()}; res['f0_pass'] = bool(all(checks.values())); dump()
    print(json.dumps(dict(f0_checks=res['f0_checks'], pass_=res['f0_pass'], summary={k: out[k] for k in out if k != 'audit'}), indent=1, default=float)); sys.exit(0)

if STAGE in ('gates', 'size', 'power', 'real', 'refine', 'smoke'):
    if not SMOKE and sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
    kh, names, ldinfo = kfg_load(); res['loader'] = ldinfo
    if SMOKE:
        rs = np.random.default_rng(1); kh = {k: list(rs.permutation(v)) for k, v in kh.items()}
    elig, skipped = elig_of(kh, names); res['corpus'] = dict(khipus=len(kh), eligible=len(elig), skipped_cap=skipped, n20=sum(len(v) >= 20 for _, v in elig))
    print('KFG eligible', len(elig), 'skipped', len(skipped), flush=True)
    seed = SEEDS.get(STAGE, 1); rng = np.random.default_rng(seed)
    if STAGE in ('gates', 'smoke'):
        aud, rows = orig_loop(rng, elig, names, False); out = summarize(aud, rows, names_bh=False); out['skipped_cap'] = skipped
        res['gates'] = out; res['rows'] = rows
        if SMOKE: res['note'] = 'shuffled values; shape only'
        dump(); print(json.dumps({k: out[k] for k in out if k != 'audit'}, indent=1, default=float)); sys.exit(0)
    if STAGE == 'size':
        recs = []
        for i, (k_, v) in enumerate(elig):
            w = wvec(pk_exact(v)); r1 = []
            for c_ in range(NCOPY):
                fake = rng.permutation(v); Wf, Sf = (lambda M_, S_: (M_ @ w, S_))(*matches(fake[None])); Wn, Sn = (lambda M_, S_: (M_ @ w, S_))(*matches(perms(rng, fake, R)))
                r1.append((pv(Wf[0], Wn) <= 0.05, pv(Sf[0], Sn) <= 0.05))
            recs.append(dict(okr=names[k_][0], n=len(v), W=[int(a) for a, _ in r1], S=[int(b) for _, b in r1]))
            if i % 50 == 0: print('size', i, round(time.time() - T0, 1), flush=True)
            wall('size', i + 1)
        def rate(sel, key): k = sum(sum(r[key]) for r in sel); n = sum(len(r[key]) for r in sel); return dict(rate=k / n, k=k, n=n, cp95=cp95(k, n))
        res['size_all'] = dict(W=rate(recs, 'W'), S=rate(recs, 'S')); sel = [r for r in recs if r['n'] >= 20]
        res['size_ge20'] = dict(W=rate(sel, 'W'), S=rate(sel, 'S')); res['recs'] = recs; dump(); print(json.dumps({k: res[k] for k in ('size_all', 'size_ge20')}, indent=1)); sys.exit(0)
    if STAGE == 'power':
        rows = []
        for i, (k_, v) in enumerate(elig):
            if len(v) < 20: continue
            for c_ in range(NPL):
                pl = plant(rng, v)
                if pl.max() <= CAP: r_ = plant_scores(rng, pl); r_.update(okr=names[k_][0], n=len(v)); rows.append(r_)
            if i % 50 == 0: print('power', i, round(time.time() - T0, 1), flush=True)
            wall('power', i + 1)
        a = np.array([r['plW'] <= 0.05 for r in rows]); b = np.array([r['plS'] <= 0.05 for r in rows]); n10, n01, mc = mcnemar(a, b)
        am = np.array([r['plSmid'] <= 0.05 for r in rows]); n10m, n01m, mcm = mcnemar(a, am)
        res['power'] = dict(n=len(rows), W=float(a.mean()), S=float(b.mean()), diff=float(a.mean() - b.mean()), W_only=n10, S_only=n01, mcnemar_p=mc,
                            S_midp=float(am.mean()), diff_vs_Smidp=float(a.mean() - am.mean()), W_only_vs_midp=n10m, Smid_only=n01m, mcnemar_p_vs_midp=mcm)
        res['rows'] = rows; dump(); print(json.dumps(res['power'], indent=1)); sys.exit(0)
    if STAGE == 'real':
        rows = []
        for i, (k_, v) in enumerate(elig):
            w = wvec(pk_exact(v)); M, S = matches(perms(rng, v, R)); Wn = M @ w; Mo, So = matches(v[None]); Wo = float(Mo[0] @ w)
            rows.append(dict(okr=names[k_][0], inv=names[k_][1], n=len(v), W_obs=Wo, S_obs=int(So[0]), pW=pv(Wo, Wn), pS=pv(int(So[0]), S), null_mean_W=float(Wn.mean()), null_mean_S=float(S.mean())))
            if i % 100 == 0: print('real', i, round(time.time() - T0, 1), flush=True)
            wall('real', i + 1)
        sW = bh([r['pW'] for r in rows]); sS = bh([r['pS'] for r in rows])
        for r, a_, b_ in zip(rows, sW, sS): r['bh_W'] = bool(a_); r['bh_S'] = bool(b_)
        res['bh_W'] = [r['okr'] + ' ' + r['inv'] for r in rows if r['bh_W']]; res['bh_S'] = [r['okr'] + ' ' + r['inv'] for r in rows if r['bh_S']]
        res['n_scored'] = len(rows); res['rows'] = rows; dump(); print(json.dumps(dict(bh_W=res['bh_W'], bh_S=res['bh_S'], n=len(rows)), indent=1)); sys.exit(0)
    if STAGE == 'refine':
        real = json.load(open('analysis/k117_real.json')); rows = real['rows']; byname = {names[a][0]: b for a, b in elig}
        cand = [r for r in rows if r['pW'] <= 0.01]; out = {}
        for r in cand:
            v = byname[r['okr']]; w = wvec(pk_exact(v)); Mo, _ = matches(v[None]); Wo = float(Mo[0] @ w); ge = 0; done = 0
            while done < RREF:
                B = min(2000, RREF - done); M, _ = matches(perms(rng, v, B)); ge += int(np.sum((M @ w) >= Wo - 1e-9)); done += B
            out[r['okr']] = (1 + ge) / (1 + RREF); wall('refine', len(out))
        allp = [out.get(r['okr'], r['pW']) for r in rows]; thr_max = 0.05
        sig = bh(allp); res['candidates'] = len(cand); res['p_refined'] = out
        res['bh_W_refined'] = [r['okr'] + ' ' + r['inv'] for r, s in zip(rows, sig) if s]
        res['valid_note'] = 'BH threshold at the last accepted rank must be < 0.01 for unrefined p to be irrelevant; max accepted p = %g' % (max([p for p, s in zip(allp, sig) if s] or [0]))
        dump(); print(json.dumps(dict(cand=len(cand), bh=res['bh_W_refined'], note=res['valid_note']), indent=1)); sys.exit(0)

if STAGE == 'decide':
    g = json.load(open('analysis/k117_gates.json')); z = json.load(open('analysis/k117_size.json')); pw = json.load(open('analysis/k117_power.json'))
    f0 = json.load(open('analysis/k117_f0.json')); un = json.load(open('analysis/k117_unit.json')); G = g['gates']
    H1 = dict(rule='audit >= 19/20 within 3 SE', passed=bool(G['audit_pass']), n_ok=sum(a['ok'] for a in G['audit']))
    H2 = dict(rule='W calibration FPR at alpha 0.05 <= 0.06 (one fresh copy per khipu)', value=G['calib_fpr']['W'], passed=bool(G['calib_fpr']['W'] <= 0.06))
    size_g = z['size_ge20']['W']; gate = dict(rule='G-SIZE-MATCH: pooled W FPR over the >=20-pendant khipus (NCOPY=12 further fresh copies each) <= 0.06',
                                              value=size_g['rate'], cp95=size_g['cp95'], passed=bool(size_g['rate'] <= 0.06))
    H3 = dict(rule='W-S >= 0.05 and exact McNemar p < 0.05 on the paired planted results', diff=G['power']['W'] - G['power']['S'], mcnemar_p=G['power']['mcnemar_p'],
              passed=bool(G['power']['W'] - G['power']['S'] >= 0.05 and G['power']['mcnemar_p'] < 0.05))
    pre = dict(unit=bool(un['unit_pass']), f0=bool(f0['f0_pass']))
    if not (pre['unit'] and pre['f0']): v = 'NOT TESTABLE'; why = 'pre-gate failed (unit or F0)'
    elif not H1['passed']: v = 'NOT REPLICATED'; why = 'H1: exactness audit failed (formula not exact on KFG)'
    elif not H2['passed']: v = 'NOT REPLICATED'; why = 'H2: W calibration FPR above 0.06 (W not adopted)'
    elif not gate['passed']: v = 'NOT TESTABLE'; why = 'G-SIZE-MATCH failed: the power comparison is not interpretable'
    elif not H3['passed']: v = 'NOT REPLICATED'; why = 'H3: power gain / McNemar rule failed (W not adopted)'
    else: v = 'REPLICATED'; why = 'H1, H2, G-SIZE-MATCH and H3 all pass: W adopted over S as in K029'
    tok = []
    if size_g['cp95'][0] > 0.05: tok.append('[size:above-nominal]')
    res.update(H1=H1, H2=H2, G_SIZE_MATCH=gate, H3=H3, pregates=pre, verdict=v, why=why, tokens=tok, secondary=dict(size_all=z['size_all'], size_ge20=z['size_ge20'], power_extra=pw['power']))
    dump(); print(json.dumps({k: res[k] for k in res if k not in ('design',)}, indent=1, default=float)); sys.exit(0)
