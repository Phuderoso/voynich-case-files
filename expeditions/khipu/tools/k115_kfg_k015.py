#!/usr/bin/env python3
"""K115 - KFG re-audit (README line 9 queue head): K015 verbatim on the pinned KFG data layer.
K015 = close-match detector: each pendant window (s_i, s_i+1, s_i+2) becomes its sorted triple if all three are non-zero, else a blank;
longest aligned run of equal non-blank window symbols per pair (shared 3-window seeds, CAP 300), K011's Poisson longest-match p on the
window symbols, BH at FDR 0.05 over all m pairs; run-preserving null (K011); swapped plants (copy of 10 or 16 raw cords, each
non-overlapping adjacent pair swapped with probability 0.3); positive controls UR267A.UR255 and UR267B.UR256 (Urton & Chu 2015).
Calibration rule (frozen, K015): (a) <= 6/40 null corpora with any BH discovery and (b) pooled null share p < 0.01 <= 0.02, else the
detector is EXCLUDED as a tool and its real discoveries are counted, not reported as findings.
Engine = tools/k015_close_match_windows.py's longest()/pvals()/bh()/win()/run()/swapped()/runperm() verbatim, only wrapped so N, M and
the rng are per corpus (as K111-K114 did). Loader = K073 (KFG) / K015 (OKR). Pre-registered in case-file/K115-kfg-k015-close-match-windows.md.
Stages (run from expeditions/khipu):
  f0     engine on OKR @4039ca5 with K015's own seed 20151105, one generator, K015's draw order (40 nulls, 100 plants L10, 100 plants
         L16, real); must reproduce analysis/k015_results.json exactly (never writes that file)
  gates  KFG: 40 null corpora (seed 6586), then 100 + 100 swapped plants L10, L16 (one generator, seed 6587). NO real statistic.
  size   KFG: 1000 further null corpora (seed 6588), secondary size estimate. NO real statistic.
  power  KFG: 1000 + 1000 further swapped plants L10, L16 (one generator, seed 6589), secondary. NO real statistic.
  real   KFG observed window p-values, BH 0.05, controls, read against stored nulls (no random numbers)
  smoke  values shuffled within each khipu (seed 1); 4 nulls, 4 plants per length, 4 size, 4 power; output outside the repo
Seeds: 6586 (gate nulls), 6587 (gate plants), 6588 (size), 6589 (power); next free 6590. F0 uses K015's literal 20151105 only."""
import sqlite3, json, sys, re, time, math, hashlib, os
import numpy as np
from collections import defaultdict, Counter
T0 = time.time(); STAGE = sys.argv[1]
OKR_DB = 'data/khipu.db'; KFG_DB = '/workspace/kfg/kfg_20261111.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
LENS = (10, 16)
SEEDS = dict(gate_nulls=6586, gate_plants=6587, size=6588, power=6589); NEXT_FREE = 6590; F0_SEED = 20151105
NNULL, NPL, CAP, NSIZE, NPOW, WALL = 40, 100, 300, 1000, 1000, 560
SMOKE = STAGE == 'smoke'
if SMOKE: NNULL, NPL, NSIZE, NPOW = 4, 4, 4, 4
CTRL_OKR = ((1000608, 1000597), (1000609, 1000598))          # K015's KHIPU_IDs: KH0503 UR267A . KH0491 UR255, KH0504 UR267B . KH0492 UR256
CTRL_KFG = (('KH0503', 'KH0491'), ('KH0504', 'KH0492'))      # same khipus by KFG name (aliases UR267A, UR255, UR267B, UR256)
KNOWN = {('KH0049', 'KH0362'): 'K010 pair', ('KH0128', 'KH0137'): 'K010 pair', ('KH0303', 'KH0304'): 'K010 pair', ('KH0301', 'KH0305'): 'K010 pair',
         ('KH0377', 'KH0590'): 'K073 candidate', ('KH0358', 'KH0602'): 'K073 candidate', ('KH0450', 'KH0682'): 'K073 candidate',
         ('KH0240', 'KH0496'): 'K012 lead', ('KH0616', 'KH0620'): 'K013 lead', ('KH0284', 'KH0285'): 'K012 same object (UR053B/C)',
         ('KH0147', 'KH0689'): 'K096 pair', ('KH0147', 'KH0690'): 'K096 pair', ('KH0132', 'KH0456'): 'K061 lead A'}
OUT = dict(f0='analysis/k115_f0.json', gates='analysis/k115_gates.json', size='analysis/k115_size.json', power='analysis/k115_power.json',
           real='analysis/k115_real.json', smoke='/workspace/voynich/k115/k115_smoke.json')[STAGE]
CK = '/workspace/voynich/k115/k115_%s_checkpoint.json'
res = dict(stage=STAGE, design=dict(NNULL=NNULL, NPL=NPL, CAP=CAP, NSIZE=NSIZE, NPOW=NPOW, LENS=LENS, seeds=SEEDS, next_free=NEXT_FREE,
                                    f0_seed=F0_SEED, rule_a_max=6, rule_b_max=0.02, rule_b_cut=0.01, fdr=0.05, swap_prob=0.3))
def dump():
    res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1)
def stop(why):
    res['decision'] = dict(stopped=True, reason=why); dump(); print('STOP:', why, flush=True); sys.exit(0)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def place_(v):
    p = 0
    while v % 10 == 0: v //= 10; p += 1
    return p
def cp95(k, n):
    from scipy.stats import beta
    lo = float(beta.ppf(0.025, k, n - k + 1)) if k > 0 else 0.0
    hi = float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0
    return [lo, hi]

# ---------------- K015 engine, verbatim (only wrapped so N, M and the rng are per corpus) ----------------
def runs(s):
    b = np.flatnonzero(np.diff(s) != 0) + 1; return np.split(s, b)
WID = {}
def win(s):
    out = np.zeros(max(len(s) - 2, 1), np.int64)
    for i in range(len(s) - 2):
        a, b, c = int(s[i]), int(s[i + 1]), int(s[i + 2])
        if a > 0 and b > 0 and c > 0: out[i] = WID.setdefault(tuple(sorted((a, b, c))), len(WID) + 1)
    return out
class Engine:
    def __init__(self, seqs, rng):
        self.seqs, self.rng = seqs, rng; self.RUNS = [runs(s) for s in seqs]
        self.N = len(seqs); self.M = self.N * (self.N - 1) // 2
    def runperm(self, k):
        r = self.RUNS[k]; o = self.rng.permutation(len(r)); return np.concatenate([r[i] for i in o])
    @staticmethod
    def longest(S):
        """longest aligned block of equal non-zero values per pair, from shared 3-value seeds"""
        idx = defaultdict(list)
        for a, s in enumerate(S):
            for i in range(len(s) - 2):
                if s[i] > 0 and s[i + 1] > 0 and s[i + 2] > 0: idx[(s[i], s[i + 1], s[i + 2])].append((a, i))
        best = {}
        for g, occ in idx.items():
            if len(occ) > CAP or len(occ) < 2: continue
            for x in range(len(occ)):
                a, i = occ[x]
                for y in range(x + 1, len(occ)):
                    b, j = occ[y]
                    if a == b: continue
                    sa, sb = S[a], S[b]
                    if i > 0 and j > 0 and sa[i - 1] == sb[j - 1] and sa[i - 1] > 0: continue
                    L = 3
                    while i + L < len(sa) and j + L < len(sb) and sa[i + L] == sb[j + L] and sa[i + L] > 0: L += 1
                    key = (a, b) if a < b else (b, a); ia, ib = (i, j) if a < b else (j, i)
                    if L > best.get(key, (0,))[0]: best[key] = (L, ia, ib)
        return best
    @staticmethod
    def pvals(S, best):
        P = {}
        dist = [Counter(int(x) for x in s) for s in S]
        for (a, b), (L, i, j) in best.items():
            na, nb = len(S[a]), len(S[b]); da, db = dist[a], dist[b]
            q = sum((k / na) * (db[v] / nb) for v, k in da.items() if v > 0 and v in db)
            lam = (1 - q) * q ** L * (na - L + 1) * (nb - L + 1)
            P[(a, b)] = -math.expm1(-lam)
        return P
    def bh(self, P, ALPHA=0.05):
        items = sorted(P.items(), key=lambda kv: kv[1]); k = 0
        for r, (pk, p) in enumerate(items, 1):
            if p <= r * ALPHA / self.M: k = r
        return {pk for pk, p in items[:k]}
    def run(self, raw, keep=False):
        W = [win(x) for x in raw]; best = self.longest(W); P = self.pvals(W, best)
        return (P, best, W) if keep else P
    def swapped(self, x):
        x = x.copy(); i = 0
        while i < len(x) - 1:
            if self.rng.random() < 0.3: x[i], x[i + 1] = x[i + 1], x[i]; i += 2
            else: i += 1
        return x
    def nulls(self, n, label, ckpt=None):
        anyd, small, nd = 0, 0, []
        for r in range(n):
            P = self.run([self.runperm(k) for k in range(self.N)]); D = self.bh(P); anyd += bool(D); nd.append(len(D))
            small += sum(p < 0.01 for p in P.values())
            if r % 10 == 9 or r == n - 1:
                print(label, r + 1, anyd, round(time.time() - T0, 1), flush=True)
                if ckpt: json.dump(dict(done=r + 1, nd=nd, anyd=anyd, small=small), open(ckpt, 'w'))
            if time.time() - T0 > WALL:
                res['partial'] = dict(label=label, done=r + 1, nd=nd, anyd=anyd, small=small); stop(f'wall clock exceeded in {label} after {r + 1}')
        return anyd, small, nd
    def plants(self, Lp, n, ckpt=None):
        rng = self.rng; N = self.N; hit, pp, LL = [], [], []
        for t in range(n):
            Sx = [self.runperm(k) for k in range(N)]
            while True:
                a, b = (int(x) for x in rng.choice(N, 2, replace=False)); sa = Sx[a]
                st = [i for i in range(len(sa) - Lp + 1) if (sa[i:i + Lp] > 0).sum() >= Lp - 1]
                if st and len(Sx[b]) >= Lp + 2: break
            i = int(rng.choice(st)); j = int(rng.integers(0, len(Sx[b]) - Lp + 1)); Sx[b] = Sx[b].copy(); Sx[b][j:j + Lp] = self.swapped(sa[i:i + Lp])
            P = self.run(Sx); D = self.bh(P); pk = (min(a, b), max(a, b)); hit.append(pk in D); pp.append(P.get(pk, 1.0))
            if ckpt and (t % 50 == 49 or t == n - 1):
                print('plant L', Lp, t + 1, round(float(np.mean(hit)), 3), round(time.time() - T0, 1), flush=True)
                json.dump(dict(L=Lp, done=t + 1, hit=[bool(x) for x in hit]), open(ckpt, 'w'))
            if time.time() - T0 > WALL:
                res['partial'] = dict(L=Lp, done=t + 1, hit=[bool(x) for x in hit], planted_p=pp); stop(f'wall clock exceeded in plants L {Lp} after {t + 1}')
        return hit, pp

def okr_load():  # K015 loader verbatim (duplicates removed, K007 R5 cords masked to 0, >= 10 non-zero)
    c = sqlite3.connect(OKR_DB)
    dups = {r[0] for r in c.execute("select KHIPU_ID from khipu_main where DUPLICATE_FLAG=1")}
    val = defaultdict(int)
    for cid, v in c.execute("select CORD_ID, knot_value_type from knot"):
        if v is not None: val[cid] += int(v)
    clpl = defaultdict(set); clcd = {}
    for cid_, cl_, t_, v_ in c.execute("select CORD_ID, CLUSTER_ID, TYPE_CODE, knot_value_type from knot"):
        t_ = (t_ or '').strip()
        if t_ in ('S', 'L', 'E') and v_: clpl[cl_].add(place_(int(v_)) if t_ == 'S' else 0)
        clcd[cl_] = cid_
    ordn_ = {r[0]: r[1] for r in c.execute("select CLUSTER_ID, ORDINAL from knot_cluster")}
    bc_ = defaultdict(dict)
    for cl_, pl_ in clpl.items():
        if len(pl_) == 1 and ordn_.get(cl_) is not None: bc_[clcd[cl_]][ordn_[cl_]] = next(iter(pl_))
    R5 = {cd for cd, d in bc_.items() if len(d) >= 2 and not all(a > b for a, b in zip([d[o] for o in sorted(d)], [d[o] for o in sorted(d)][1:]))}
    kh = defaultdict(list)
    for khid, cid in c.execute("select KHIPU_ID, CORD_ID from cord where CORD_LEVEL=1 order by KHIPU_ID, CORD_ORDINAL"):
        if khid not in dups: kh[khid].append(0 if cid in R5 else val.get(cid, 0))
    ids = [k for k, v in kh.items() if sum(x > 0 for x in v) >= 10]
    return ids, [np.array(kh[k], np.int64) for k in ids], len(R5)

CLU = re.compile(r'^(\d+)([A-Z]+)\(([-\d.]+),[^)]*\),(-?\d+)$')
def kfg_r5(knots):  # K072 KFG port of the K007/K008 R5 rule, verbatim from tools/k073_kfg_cross_khipu.py
    cls = []
    for j, t in enumerate(str(knots or '').split(';')):
        m = CLU.match(t.strip())
        if not m: continue
        typ, pos, v = m.group(2), float(m.group(3)), int(m.group(4))
        if v == 0 or typ[0] not in 'SLE': continue
        cls.append((pos, j, place_(v) if typ[0] == 'S' else 0))
    s = [p for _, _, p in sorted(cls)]
    return len(s) >= 2 and not all(a > b for a, b in zip(s, s[1:]))
def kfg_load():  # K073 loader verbatim: p<n> pendants in order, KFG value, R5 masked to 0, >= 10 non-zero (KFG has no duplicate flag)
    k = sqlite3.connect(KFG_DB); PEN = re.compile(r'^p(\d+)$'); pend = defaultdict(list); nr5 = 0
    meta = {r[0]: dict(aliases=r[1] or '', museum=(r[2] or '').strip(), mnum=(r[3] or '').strip())
            for r in k.execute('select name, aliases, museum_name, museum_number from khipu')}
    for khn, nm, v, kn in k.execute('select khipu, cord_name, value, knots from cord order by khipu, idx'):
        m = PEN.match(str(nm or ''))
        if not m: continue
        try: x = int(float(v)) if v not in (None, '') else 0
        except Exception: x = 0
        r5 = kfg_r5(kn); nr5 += r5
        pend[khn].append((int(m.group(1)), 0 if r5 else x))
    kseq = {n: np.array([x for _, x in sorted(L)], np.int64) for n, L in pend.items()}
    ids = sorted(n for n, s in kseq.items() if (s > 0).sum() >= 10)
    return ids, [kseq[n] for n in ids], meta, nr5

def ctrl_info(ids, P, best, D, pairs, W=None):
    pos = {k: i for i, k in enumerate(ids)}; out = {}
    for x, y in pairs:
        nm = '%s-%s' % (x, y)
        if x in pos and y in pos:
            pk = (min(pos[x], pos[y]), max(pos[x], pos[y])); out[nm] = dict(p=P.get(pk, 1.0), L=best.get(pk, (0,))[0], discovery=pk in D)
            if W is not None:
                wa, wb = set(int(v) for v in W[pos[x]] if v > 0), set(int(v) for v in W[pos[y]] if v > 0); out[nm]['shared_window_symbols'] = len(wa & wb)
        else: out[nm] = 'not in analysed set'
    return out

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
    ids, seqs, nr5 = okr_load(); E = Engine(seqs, np.random.default_rng(F0_SEED))   # one rng, K015's draw order
    anyd, small, nd = E.nulls(NNULL, 'null')
    calA, calB = anyd / NNULL, small / (NNULL * E.M); calibrated = bool(calA <= 0.15 and calB <= 0.02)
    power = {}
    for Lp in LENS: h, _ = E.plants(Lp, NPL); power[Lp] = float(np.mean(h)); print('power', Lp, power[Lp], round(time.time() - T0, 1), flush=True)
    P, best, W = E.run(seqs, keep=True); D = E.bh(P)
    ctrl = ctrl_info(ids, P, best, D, CTRL_OKR)
    rows = [dict(a=ids[a], b=ids[b], L_windows=best[(a, b)][0], p=P[(a, b)]) for a, b in sorted(D, key=lambda k: P[k])]
    pub = json.load(open('analysis/k015_results.json')); ps = pub['summary']
    checks = dict(N=E.N == ps['N'], M=E.M == ps['M'], null_any=calA == ps['null_any'], null_share=abs(calB - ps['null_share_p_lt_001']) < 1e-15,
                  calibrated=calibrated == ps['calibrated'], power={str(L): power[L] == ps['power_swapped'][str(L)] for L in LENS},
                  controls={k: ctrl[k] == ps['controls'][k] for k in ps['controls']}, real_discoveries=len(rows) == ps['real_discoveries'],
                  real_rows=len(rows) == len(pub['discoveries']) and all(r['a'] == q['a'] and r['b'] == q['b'] and r['L_windows'] == q['L_windows']
                                                                          and abs(r['p'] - q['p']) <= 1e-12 * q['p'] for r, q in zip(rows, pub['discoveries'])))
    flat = [v for k, v in checks.items() if k not in ('power', 'controls')] + list(checks['power'].values()) + list(checks['controls'].values())
    res['F0'] = dict(pass_=all(flat), n_checks=len(flat), n_true=sum(flat), checks=checks,
                     got=dict(N=E.N, M=E.M, null_any=calA, null_share_p_lt_001=calB, calibrated=calibrated, power_swapped={str(L): power[L] for L in LENS},
                              controls=ctrl, real_discoveries=len(rows), null_discoveries=nd, null_mean=float(np.mean(nd))),
                     published=ps, n_R5=nr5)
    dump(); print(json.dumps({k: v for k, v in res['F0'].items() if k != 'published'}, indent=1))
    sys.exit(0)

if sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
ids, seqs, meta, nr5 = kfg_load()
if SMOKE:
    r0 = np.random.default_rng(1); seqs = [r0.permutation(s) for s in seqs]
res['corpus'] = dict(n_khipus=len(meta), n_eligible=len(seqs), n_R5_masked=nr5, M=len(seqs) * (len(seqs) - 1) // 2,
                     controls_eligible={'%s-%s' % p: bool(p[0] in ids and p[1] in ids) for p in CTRL_KFG})
def plant_block(E, n, tag, ck):
    out = {}
    for Lp in LENS:
        h, pp = E.plants(Lp, n, ckpt=None if SMOKE else ck % f'{tag}_L{Lp}')
        k = int(sum(h)); out[str(Lp)] = dict(n=n, hits=k, power=k / n, cp95=cp95(k, n), planted_median_p=float(np.median(pp)),
                                             plant_hits=[bool(x) for x in h], planted_p=pp)
        print(tag, 'L', Lp, k, n, round(time.time() - T0, 1), flush=True)
    return out
if STAGE in ('gates', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['gate_nulls']))
    anyd, small, nd = E.nulls(NNULL, 'null', ckpt=None if SMOKE else CK % 'gate_nulls')
    calB = small / (NNULL * E.M)
    E = Engine(seqs, np.random.default_rng(SEEDS['gate_plants']))       # one generator for L10 then L16, K015's order
    pw = plant_block(E, NPL, 'gate_plants', CK)
    res['gates'] = dict(null_any=anyd, null_corpora=NNULL, rule_a=bool(anyd <= 6), null_share_p_lt_001=calB, rule_b=bool(calB <= 0.02),
                        calibrated=bool(anyd <= 6 and calB <= 0.02), null_discoveries=nd, null_mean=float(np.mean(nd)),
                        null_min=int(min(nd)), null_max=int(max(nd)), power=pw)
    print(json.dumps({k: v for k, v in res['gates'].items() if k != 'power'}, indent=1))
    for L in LENS: print('L', L, {k: v for k, v in pw[str(L)].items() if k not in ('plant_hits', 'planted_p')})
    if not SMOKE: dump(); sys.exit(0)
if STAGE in ('size', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['size']))
    anyd, small, nd = E.nulls(NSIZE, 'size', ckpt=None if SMOKE else CK % 'size')
    ci = cp95(anyd, NSIZE); share = small / (NSIZE * E.M)
    G = None if SMOKE else json.load(open('analysis/k115_gates.json'))['gates']
    res['size'] = dict(n=NSIZE, any=anyd, rate=anyd / NSIZE, cp95=ci, share_p_lt_001=share, null_discoveries=nd,
                       null_mean=float(np.mean(nd)), null_min=int(min(nd)), null_max=int(max(nd)),
                       SIZE_DISAGREE=None if G is None else (bool(ci[0] > 0.15) if G['rule_a'] else bool(ci[1] < 0.15)),
                       SHARE_DISAGREE=None if G is None else (bool(share > 0.02) if G['rule_b'] else bool(share <= 0.02)))
    print(json.dumps({k: v for k, v in res['size'].items() if k != 'null_discoveries'}, indent=1))
    if not SMOKE: dump(); sys.exit(0)
if STAGE in ('power', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['power']))
    res['power'] = plant_block(E, NPOW, 'power', CK)
    for L in LENS: print('L', L, {k: v for k, v in res['power'][str(L)].items() if k not in ('plant_hits', 'planted_p')})
    if not SMOKE: dump(); sys.exit(0)
if SMOKE: dump(); sys.exit(0)

# real: observed KFG window p-values, BH 0.05, controls; read against stored nulls (no random numbers)
G = json.load(open('analysis/k115_gates.json'))['gates']; SZ = json.load(open('analysis/k115_size.json'))['size']
E = Engine(seqs, None); P, best, W = E.run(seqs, keep=True); D = E.bh(P)
ctrl = ctrl_info(ids, P, best, D, CTRL_KFG, W)
def row(pk):
    a, b = pk; L = best[pk][0]; ia = best[pk][1]
    return dict(a=ids[a], a_alias=meta.get(ids[a], {}).get('aliases', ''), b=ids[b], b_alias=meta.get(ids[b], {}).get('aliases', ''),
                L_windows=L, p=P[pk], cords_a=[int(x) for x in seqs[a][ia:ia + L + 2]], known=KNOWN.get((ids[a], ids[b]), ''))
rows = [row(pk) for pk in sorted(D, key=lambda k: P[k])]
nd = len(rows)
def kinfo(pr):
    if pr[0] not in ids or pr[1] not in ids: return dict(eligible=False)
    pk = tuple(sorted((ids.index(pr[0]), ids.index(pr[1])))); return dict(eligible=True, p=P.get(pk, 1.0), L=best.get(pk, (0,))[0], discovery=pk in D)
res['real'] = dict(N=E.N, M=E.M, calibrated=G['calibrated'], reported_as_findings=bool(G['calibrated']), real_discoveries=nd,
                   null40_ge_real=int(sum(x >= nd for x in G['null_discoveries'])), size1000_ge_real=int(sum(x >= nd for x in SZ['null_discoveries'])),
                   size1000_rank_p=(1 + sum(x >= nd for x in SZ['null_discoveries'])) / (1 + SZ['n']),
                   controls=ctrl, known_pairs={'·'.join(k): kinfo(k) for k in KNOWN},
                   discoveries=rows, discoveries_are_findings=bool(G['calibrated']),
                   note=None if G['calibrated'] else 'detector EXCLUDED as a tool on KFG (frozen K015 rule): discoveries counted and listed for transparency (as K015 stored its 227), NOT reported as findings')
dump(); print(json.dumps({k: v for k, v in res['real'].items() if k not in ('discoveries',)}, indent=1))
