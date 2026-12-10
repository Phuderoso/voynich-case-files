#!/usr/bin/env python3
"""K114 - KFG re-audit (README line 9 queue head): K014 verbatim on the pinned KFG data layer.
K014 = power by planted copy length (6, 8, 10, 12, 16 raw cords; 100 plants each) for K012 (run-collapsed values), K013 (value, run
length symbols) and a combined detector (union of BH at FDR 0.025 on the K012 p and BH at 0.025 on the K013 p), all with K011's
per-pair longest-match Poisson chance probability; null = K011's run-preserving permutation (uncollapsed), then collapsing.
Combined calibration on 40 null corpora: (a) <= 6/40 corpora with any combined discovery, (b) pooled share of null pairs with
min(p12, p13) < 0.005 <= 0.02. Detection floor = smallest copy length with power >= 0.5.
Engine = tools/k113_kfg_k013.py (K013 engine wrapped so N, M and the rng are per corpus) + K014's two()/dets() verbatim
(BH level made a parameter, as K014 did). Pre-registered in case-file/K114-kfg-k014-power-by-length.md.
Stages (run from expeditions/khipu):
  f0     engine on OKR @4039ca5 with K014's own seed 20141105, one generator, K014's draw order (40 nulls, 5 x 100 plants, real);
         must reproduce analysis/k014_results.json exactly (never writes that file)
  gates  KFG: 40 null corpora + 5 x 100 plants, ONE generator seed 6579, K014's draw order. NO real pair statistic.
  size   KFG: 1000 further null corpora (seed 6580), secondary size estimate. NO real statistic.
  power L  KFG: 1000 further plants at copy length L (seeds 6581..6585 for L = 6, 8, 10, 12, 16). NO real statistic.
         Raw output outside the repo (/workspace/voynich/k114/), merged by 'powermerge' into analysis/k114_power.json.
  powermerge  merge the five power files (no random numbers)
  real   KFG observed K012/K013 p-values, BH 0.05 each and combined, read against stored nulls (no random numbers)
  smoke  values shuffled within each khipu (seed 1); 4 nulls, 4 plants per length; output outside the repo
Seeds: gates 6579, size 6580, power 6581-6585; next free 6586. F0 uses K014's literal 20141105 only."""
import sqlite3, json, sys, re, time, math, hashlib, os
import numpy as np
from collections import defaultdict, Counter
T0 = time.time(); STAGE = sys.argv[1]
OKR_DB = 'data/khipu.db'; KFG_DB = '/workspace/kfg/kfg_20261111.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
LENS = (6, 8, 10, 12, 16)
SEEDS = dict(gates=6579, size=6580, power={6: 6581, 8: 6582, 10: 6583, 12: 6584, 16: 6585}); NEXT_FREE = 6586; F0_SEED = 20141105
NNULL, NPL, CAP, NSIZE, NPOW, WALL = 40, 100, 300, 1000, 1000, 560
SMOKE = STAGE == 'smoke'
if SMOKE: NNULL, NPL, NSIZE, NPOW = 4, 4, 4, 4
DETS = ('K012', 'K013', 'combined')
KNOWN = {('KH0049', 'KH0362'): 'K010 pair', ('KH0128', 'KH0137'): 'K010 pair', ('KH0303', 'KH0304'): 'K010 pair', ('KH0301', 'KH0305'): 'K010 pair',
         ('KH0377', 'KH0590'): 'K073 candidate', ('KH0358', 'KH0602'): 'K073 candidate', ('KH0450', 'KH0682'): 'K073 candidate',
         ('KH0240', 'KH0496'): 'K012 lead', ('KH0616', 'KH0620'): 'K013 lead', ('KH0284', 'KH0285'): 'K012 same object (UR053B/C)',
         ('KH0147', 'KH0689'): 'K096 pair', ('KH0147', 'KH0690'): 'K096 pair', ('KH0132', 'KH0456'): 'K061 lead A'}
PL = int(sys.argv[2]) if STAGE == 'power' else None
OUT = dict(f0='analysis/k114_f0.json', gates='analysis/k114_gates.json', size='analysis/k114_size.json',
           power=f'/workspace/voynich/k114/k114_power_L{PL}.json', powermerge='analysis/k114_power.json',
           real='analysis/k114_real.json', smoke='/workspace/voynich/k114/k114_smoke.json')[STAGE]
res = dict(stage=STAGE, design=dict(NNULL=NNULL, NPL=NPL, CAP=CAP, NSIZE=NSIZE, NPOW=NPOW, LENS=LENS, seeds=SEEDS, next_free=NEXT_FREE,
                                    f0_seed=F0_SEED, rule_a_max=6, rule_b_max=0.02, rule_b_cut=0.005, power_min=0.5, fdr_single=0.05, fdr_arm=0.025))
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
def mcnemar(x, y):  # exact two-sided sign test on discordant paired plants; x, y = hit lists of two detectors on the same plants
    from scipy.stats import binom
    b = sum(1 for u, v in zip(x, y) if u and not v); c = sum(1 for u, v in zip(x, y) if v and not u)
    p = 1.0 if b + c == 0 else min(1.0, 2 * float(binom.cdf(min(b, c), b + c, 0.5)))
    return dict(x_only=b, y_only=c, gain=(b - c) / len(x), p=p)
def floor_of(curve, d):
    return next((L for L in sorted(curve) if curve[L][d] >= 0.5), None)

# ---------------- K014 engine, verbatim (K013 engine + K014's two()/dets(); only wrapped so N, M and the rng are per corpus) ----------------
def collapse(s):
    b = np.flatnonzero(np.diff(s) != 0) + 1; st = np.concatenate([[0], b]); ln = np.diff(np.concatenate([st, [len(s)]]))
    v = s[st]; assert ln.max() < 1000
    return np.where(v > 0, v * 1000 + ln, 0), ln
def runs(s):
    b = np.flatnonzero(np.diff(s) != 0) + 1; return np.split(s, b)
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
        for r, (key, p) in enumerate(items, 1):
            if p <= r * ALPHA / self.M: k = r
        return {key for key, p in items[:k]}
    def two(self, raw, keep=False):
        c13 = [collapse(x)[0] for x in raw]; c12 = [np.where(c > 0, c // 1000, 0) for c in c13]
        b12, b13 = self.longest(c12), self.longest(c13)
        P12 = self.pvals(c12, b12); P13 = self.pvals(c13, b13)
        return (P12, P13, b12, b13, c12, c13) if keep else (P12, P13)
    def dets(self, P12, P13):
        d12, d13 = self.bh(P12), self.bh(P13); u = self.bh(P12, 0.025) | self.bh(P13, 0.025); return d12, d13, u
    def nulls(self, n, label, ckpt=None):
        anyu, small, nd, any12, any13 = 0, 0, [], 0, 0
        for r in range(n):
            P12, P13 = self.two([self.runperm(k) for k in range(self.N)]); d12, d13, u = self.dets(P12, P13)
            anyu += bool(u); nd.append(len(u)); keys = set(P12) | set(P13); any12 += bool(d12); any13 += bool(d13)
            small += sum(min(P12.get(k, 1.0), P13.get(k, 1.0)) < 0.005 for k in keys)
            if r % 10 == 9 or r == n - 1:
                print(label, r + 1, anyu, round(time.time() - T0, 1), flush=True)
                if ckpt: json.dump(dict(done=r + 1, nd=nd, anyu=anyu, small=small), open(ckpt, 'w'))
            if time.time() - T0 > WALL: stop(f'wall clock exceeded in {label} after {r + 1}')
        return anyu, small, nd, any12, any13
    def plants(self, Lp, n, ckpt=None):
        rng = self.rng; N = self.N; hit = {'K012': [], 'K013': [], 'combined': []}; pp = {'K012': [], 'K013': []}
        for t in range(n):
            Sx = [self.runperm(k) for k in range(N)]
            while True:
                a, b = (int(x) for x in rng.choice(N, 2, replace=False)); sa = Sx[a]
                st = [i for i in range(len(sa) - Lp + 1) if (sa[i:i + Lp] > 0).sum() >= Lp - 1]
                if st and len(Sx[b]) >= Lp + 2: break
            i = int(rng.choice(st)); j = int(rng.integers(0, len(Sx[b]) - Lp + 1)); Sx[b] = Sx[b].copy(); Sx[b][j:j + Lp] = sa[i:i + Lp]
            P12, P13 = self.two(Sx); d12, d13, u = self.dets(P12, P13); k = (min(a, b), max(a, b))
            hit['K012'].append(k in d12); hit['K013'].append(k in d13); hit['combined'].append(k in u)
            pp['K012'].append(P12.get(k, 1.0)); pp['K013'].append(P13.get(k, 1.0))
            if ckpt and (t % 50 == 49 or t == n - 1):
                print('plant L', Lp, t + 1, {d: round(float(np.mean(v)), 3) for d, v in hit.items()}, round(time.time() - T0, 1), flush=True)
                json.dump(dict(done=t + 1, hit={d: [bool(x) for x in v] for d, v in hit.items()}), open(ckpt, 'w'))
            if time.time() - T0 > WALL:
                res['partial'] = dict(L=Lp, done=t + 1, hit={d: [bool(x) for x in v] for d, v in hit.items()}, planted_p=pp)
                stop(f'wall clock exceeded in plants L {Lp} after {t + 1}')
        return hit, pp

def okr_load():  # K014 (= K013 = K012) loader verbatim (duplicates removed, K007 R5 cords masked to 0, >= 10 non-zero)
    c = sqlite3.connect(OKR_DB)
    dups = {r[0] for r in c.execute("select KHIPU_ID from khipu_main where DUPLICATE_FLAG=1")}
    meta = {r[0]: dict(okr=r[1] or '', inv=r[2] or '', museum=(r[3] or '').strip(), mnum=(r[4] or '').strip())
            for r in c.execute("select KHIPU_ID, OKR_NUM, INVESTIGATOR_NUM, MUSEUM_NAME, MUSEUM_NUM from khipu_main")}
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
    return ids, [np.array(kh[k], np.int64) for k in ids], meta, len(R5)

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

def curve_of(hits):
    return {L: {d: float(np.mean(hits[L][d])) for d in DETS} for L in hits}

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
    ids, seqs, meta, nr5 = okr_load(); E = Engine(seqs, np.random.default_rng(F0_SEED))   # one rng, K014's draw order
    anyu, small, nd, any12, any13 = E.nulls(NNULL, 'null')
    calA, calB = anyu / NNULL, small / (NNULL * E.M); calibrated = bool(calA <= 0.15 and calB <= 0.02)
    hits = {}
    for Lp in LENS: hits[Lp] = E.plants(Lp, NPL)[0]; print('L', Lp, {d: float(np.mean(v)) for d, v in hits[Lp].items()}, round(time.time() - T0, 1), flush=True)
    curve = curve_of(hits); floor = {d: floor_of(curve, d) for d in DETS}
    rP12, rP13 = E.two(seqs); r12, r13, ru = E.dets(rP12, rP13)
    real = sorted([[ids[a], ids[b], rP12.get((a, b), 1.0), rP13.get((a, b), 1.0)] for a, b in ru], key=lambda x: min(x[2], x[3]))
    pub = json.load(open('analysis/k014_results.json')); ps = pub['summary']
    checks = dict(N=E.N == ps['N'], M=E.M == ps['M'], null_any=calA == ps['combined_null_any'],
                  null_share=abs(calB - ps['combined_null_share_minp_lt_0005']) < 1e-15, calibrated=calibrated == ps['combined_calibrated'],
                  null_mean=float(np.mean(nd)) == ps['combined_null_mean'],
                  power={str(L): {d: curve[L][d] == ps['power'][str(L)][d] for d in DETS} for L in LENS},
                  floor=floor == ps['floor'], real_K012=len(r12) == ps['real_K012'], real_K013=len(r13) == ps['real_K013'],
                  real_combined=len(ru) == ps['real_combined'],
                  real_rows=len(real) == len(pub['real_combined']) and all(r[0] == q[0] and r[1] == q[1] and abs(r[2] - q[2]) <= 1e-12 * q[2]
                                                                               and abs(r[3] - q[3]) <= 1e-12 * q[3] for r, q in zip(real, pub['real_combined'])))
    flat = [v for k, v in checks.items() if k != 'power'] + [x for L in checks['power'].values() for x in L.values()]
    res['F0'] = dict(pass_=all(flat), n_checks=len(flat), n_true=sum(flat), checks=checks,
                     got=dict(N=E.N, M=E.M, combined_null_any=calA, combined_null_share_minp_lt_0005=calB, combined_calibrated=calibrated,
                              combined_null_mean=float(np.mean(nd)), power={str(L): curve[L] for L in LENS}, floor=floor,
                              real_K012=len(r12), real_K013=len(r13), real_combined=len(ru), null_any_K012=any12, null_any_K013=any13),
                     published=ps, real_combined=real, n_R5=nr5)
    dump(); print(json.dumps({k: v for k, v in res['F0'].items() if k not in ('real_combined', 'published')}, indent=1))
    for r in real: print(r)
    sys.exit(0)

if STAGE == 'powermerge':
    PW = {L: json.load(open(f'/workspace/voynich/k114/k114_power_L{L}.json')) for L in LENS}
    G = json.load(open('analysis/k114_gates.json'))['gates']
    out = {}
    for L in LENS:
        p = PW[L]['power']; out[str(L)] = p
    res['power'] = out; res['source_files_sha256'] = {str(L): sha(f'/workspace/voynich/k114/k114_power_L{L}.json') for L in LENS}
    # secondary floors and registered flags
    cur = {L: {d: out[str(L)]['power'][d] for d in DETS} for L in LENS}
    pf = {d: G['floor'][d] for d in DETS}; flags = {}
    for d in DETS:
        f = pf[d]; fl = False
        if f is not None:
            fl = out[str(f)]['cp95'][d][1] < 0.5
            lower = [L for L in LENS if L < f]
            if lower: fl = fl or out[str(max(lower))]['cp95'][d][0] > 0.5
        flags[d] = bool(fl)
    res['secondary'] = dict(floor_1000={d: floor_of(cur, d) for d in DETS}, floor_primary=pf, FLOOR_DISAGREE=flags,
                            gain_combined_vs_K013={str(L): out[str(L)]['combined_vs_K013'] for L in LENS},
                            gain_K013_vs_K012={str(L): out[str(L)]['K013_vs_K012'] for L in LENS})
    sig_gain = [L for L in LENS if out[str(L)]['combined_vs_K013']['p'] < 0.01 and out[str(L)]['combined_vs_K013']['gain'] > 0]
    sig_loss = [L for L in LENS if out[str(L)]['combined_vs_K013']['p'] < 0.01 and out[str(L)]['combined_vs_K013']['gain'] < 0]
    res['secondary'].update(H3_sig_gain_lengths=sig_gain, H3_sig_loss_lengths=sig_loss)
    dump(); print(json.dumps(res['secondary'], indent=1))
    for L in LENS: print('L', L, {d: (round(out[str(L)]['power'][d], 3), [round(x, 3) for x in out[str(L)]['cp95'][d]]) for d in DETS}, 'n', out[str(L)]['n'])
    sys.exit(0)

if sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
ids, seqs, meta, nr5 = kfg_load()
if SMOKE:
    r0 = np.random.default_rng(1); seqs = [r0.permutation(s) for s in seqs]
res['corpus'] = dict(n_khipus=len(meta), n_eligible=len(seqs), n_R5_masked=nr5)
if STAGE in ('gates', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['gates'])); res['corpus']['M'] = E.M   # one rng, K014's draw order
    anyu, small, nd, any12, any13 = E.nulls(NNULL, 'null')
    calB = small / (NNULL * E.M); hits = {}; pps = {}
    for Lp in LENS:
        hits[Lp], pps[Lp] = E.plants(Lp, NPL); print('L', Lp, {d: float(np.mean(v)) for d, v in hits[Lp].items()}, round(time.time() - T0, 1), flush=True)
    curve = curve_of(hits)
    res['gates'] = dict(null_any=anyu, null_corpora=NNULL, rule_a=bool(anyu <= 6), null_share_minp_lt_0005=calB, rule_b=bool(calB <= 0.02),
                        calibrated=bool(anyu <= 6 and calB <= 0.02), null_discoveries=nd, null_mean=float(np.mean(nd)),
                        null_any_K012=any12, null_any_K013=any13,
                        power={str(L): curve[L] for L in LENS}, hits={str(L): {d: int(sum(hits[L][d])) for d in DETS} for L in LENS},
                        floor={d: floor_of(curve, d) for d in DETS},
                        combined_vs_K013_primary={str(L): mcnemar(hits[L]['combined'], hits[L]['K013']) for L in LENS},
                        plant_hits={str(L): {d: [bool(x) for x in hits[L][d]] for d in DETS} for L in LENS},
                        planted_p={str(L): pps[L] for L in LENS})
    print(json.dumps({k: v for k, v in res['gates'].items() if k not in ('plant_hits', 'planted_p')}, indent=1))
    if not SMOKE: dump(); sys.exit(0)
if STAGE in ('size', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['size'])); res['corpus']['M'] = E.M
    anyu, small, nd, any12, any13 = E.nulls(NSIZE, 'size', ckpt=None if SMOKE else '/workspace/voynich/k114/k114_size_checkpoint.json')
    ci = cp95(anyu, NSIZE)
    G = None if SMOKE else json.load(open('analysis/k114_gates.json'))['gates']
    res['size'] = dict(n=NSIZE, any=anyu, rate=anyu / NSIZE, cp95=ci, share_minp_lt_0005=small / (NSIZE * E.M), null_discoveries=nd,
                       null_mean=float(np.mean(nd)), null_max=int(max(nd)), any_K012=any12, any_K013=any13,
                       size_disagree=None if G is None else (bool(ci[0] > 0.15) if G['rule_a'] else bool(ci[1] < 0.15)))
    print(json.dumps({k: v for k, v in res['size'].items() if k != 'null_discoveries'}, indent=1))
    if not SMOKE: dump(); sys.exit(0)
if STAGE in ('power', 'smoke'):
    for Lp in ((PL,) if not SMOKE else LENS):
        E = Engine(seqs, np.random.default_rng(SEEDS['power'][Lp])); res['corpus']['M'] = E.M
        hit, pp = E.plants(Lp, NPOW, ckpt=None if SMOKE else f'/workspace/voynich/k114/k114_power_L{Lp}_checkpoint.json')
        res['power'] = dict(L=Lp, n=NPOW, seed=SEEDS['power'][Lp], hits={d: int(sum(hit[d])) for d in DETS}, power={d: float(np.mean(hit[d])) for d in DETS},
                            cp95={d: cp95(int(sum(hit[d])), NPOW) for d in DETS}, planted_median_p={d: float(np.median(pp[d])) for d in pp},
                            combined_vs_K013=mcnemar(hit['combined'], hit['K013']), K013_vs_K012=mcnemar(hit['K013'], hit['K012']),
                            plant_hits={d: [bool(x) for x in hit[d]] for d in DETS}, planted_p=pp)
        print(json.dumps({k: v for k, v in res['power'].items() if k not in ('plant_hits', 'planted_p')}, indent=1))
    dump(); sys.exit(0)

# real: observed KFG K012/K013 p-values, BH 0.05 each and the combined union; read against stored nulls (no random numbers)
G = json.load(open('analysis/k114_gates.json'))['gates']
SZ = json.load(open('analysis/k114_size.json'))['size']; PWm = json.load(open('analysis/k114_power.json'))
E = Engine(seqs, None); P12, P13, b12, b13, c12, c13 = E.two(seqs, keep=True); d12, d13, u = E.dets(P12, P13)
a12, a13 = E.bh(P12, 0.025), E.bh(P13, 0.025)
def row(key):
    a, b = key; r = dict(a=ids[a], a_alias=meta.get(ids[a], {}).get('aliases', ''), b=ids[b], b_alias=meta.get(ids[b], {}).get('aliases', ''),
                         p12=P12.get(key, 1.0), p13=P13.get(key, 1.0), arm_K012=bool(key in a12), arm_K013=bool(key in a13),
                         in_K012_005=key in d12, in_K013_005=key in d13, known=KNOWN.get((ids[a], ids[b]), ''))
    if key in b12: L, i, j = b12[key]; r.update(L12=L, block12=[int(x) for x in c12[a][i:i + L]])
    if key in b13: L, i, j = b13[key]; r.update(L13=L, block13=[int(x) // 1000 for x in c13[a][i:i + L]])
    return r
rows = sorted([row(k) for k in u], key=lambda r: min(r['p12'], r['p13']))
def pair_info(pk):
    if pk[0] not in ids or pk[1] not in ids: return dict(eligible=False)
    key = tuple(sorted((ids.index(pk[0]), ids.index(pk[1])))); r = row(key); r['eligible'] = True; r['combined'] = key in u; return r
nd = len(rows)
res['real'] = dict(N=E.N, M=E.M, real_K012=len(d12), real_K013=len(d13), real_combined=nd, arm_K012=len(a12), arm_K013=len(a13),
                   null40_ge_real=int(sum(x >= nd for x in G['null_discoveries'])), size1000_ge_real=int(sum(x >= nd for x in SZ['null_discoveries'])),
                   size1000_p=(1 + sum(x >= nd for x in SZ['null_discoveries'])) / (1 + SZ['n']),
                   calibrated=G['calibrated'], floor_primary=G['floor'], floor_1000=PWm['secondary']['floor_1000'],
                   known_pairs={'·'.join(k): pair_info(k) for k in KNOWN}, discoveries=rows,
                   dropped_from_K013_005=[dict(a=ids[k[0]], b=ids[k[1]], p13=P13[k]) for k in sorted(d13 - u, key=lambda k: P13[k])],
                   dropped_from_K012_005=[dict(a=ids[k[0]], b=ids[k[1]], p12=P12[k]) for k in sorted(d12 - u, key=lambda k: P12[k])])
dump(); print(json.dumps({k: v for k, v in res['real'].items() if k not in ('discoveries', 'known_pairs')}, indent=1))
for k, v in res['real']['known_pairs'].items(): print(k, {x: v.get(x) for x in ('eligible', 'combined', 'p12', 'p13', 'L12', 'L13', 'in_K012_005', 'in_K013_005')})
for r in rows: print(r['a'], r['b'], '%.2e' % r['p12'], '%.2e' % r['p13'], 'arm12' if r['arm_K012'] else '', 'arm13' if r['arm_K013'] else '', r['known'])
