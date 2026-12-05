#!/usr/bin/env python3
"""K111 - KFG re-audit (README line 9 queue head): K011 verbatim on the pinned KFG data layer.
K011 = per-pair longest-match chance probability (independent positions, declumped Poisson) + Benjamini-Hochberg at
FDR 0.05 over all m = N(N-1)/2 pairs; calibration on 40 run-preserving null corpora: (a) <= 6/40 corpora with any BH
discovery, (b) pooled share of null pairs with p < 0.01 <= 0.02; power = 200 planted 6-cord copies (>= 0.5).
Pre-registered in case-file/K111-kfg-k011-per-pair-bh.md.
Stages (run from expeditions/khipu):
  f0    engine on OKR @4039ca5 with K011's own seed 20111105, same draw order as tools/k011_per_pair_bh.py;
        must reproduce analysis/k011_results.json exactly (never writes that file)
  gates KFG: 40 null corpora (seed 6568) + 200 plants (seed 6569). NO real pair statistic is computed.
  size  KFG: 1000 further null corpora (seed 6570), secondary size estimate (K100 lesson). NO real statistic.
  real  KFG observed p-values + BH, read against the stored nulls (no random numbers)
  smoke values shuffled within each khipu (seed 1), 4 nulls + 4 plants + 4 size nulls; output deleted after use
Seeds: KFG null 6568, KFG plants 6569, KFG size 6570; next free 6571. F0 uses K011's literal 20111105 only."""
import sqlite3, json, sys, re, time, math, hashlib
import numpy as np
from collections import defaultdict, Counter
T0 = time.time(); STAGE = sys.argv[1]
OKR_DB = 'data/khipu.db'; KFG_DB = '/workspace/kfg/kfg_20261111.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
SEEDS = dict(null=6568, plants=6569, size=6570); NEXT_FREE = 6571; F0_SEED = 20111105
NNULL, NPLANT, CAP, NSIZE, WALL = 40, 200, 300, 1000, 560
SMOKE = STAGE == 'smoke'
if SMOKE: NNULL, NPLANT, NSIZE = 4, 4, 4
KNOWN = {('KH0049', 'KH0362'): 'K010 pair', ('KH0128', 'KH0137'): 'K010 pair', ('KH0303', 'KH0304'): 'K010 pair', ('KH0301', 'KH0305'): 'K010 pair',
         ('KH0377', 'KH0590'): 'K073 candidate', ('KH0358', 'KH0602'): 'K073 candidate', ('KH0450', 'KH0682'): 'K073 candidate'}
OUT = dict(f0='analysis/k111_f0.json', gates='analysis/k111_gates.json', size='analysis/k111_size.json', real='analysis/k111_real.json',
           smoke='/workspace/voynich/k111/k111_smoke.json')[STAGE]
res = dict(stage=STAGE, design=dict(NNULL=NNULL, NPLANT=NPLANT, CAP=CAP, NSIZE=NSIZE, seeds=SEEDS, next_free=NEXT_FREE, f0_seed=F0_SEED,
                                    rule_a_max=6, rule_b_max=0.02, power_min=0.5, fdr=0.05))
def dump():
    res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1)
def stop(why):
    res['decision'] = dict(stopped=True, reason=why); dump(); print('STOP:', why, flush=True); sys.exit(0)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def place_(v):
    p = 0
    while v % 10 == 0: v //= 10; p += 1
    return p

# ---------------- K011 engine, verbatim (only wrapped so N, M and the rng are per corpus) ----------------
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
    def bh(self, P):
        items = sorted(P.items(), key=lambda kv: kv[1]); k = 0
        for r, (key, p) in enumerate(items, 1):
            if p <= r * 0.05 / self.M: k = r
        return {key for key, p in items[:k]}
    def nulls(self, n, label, ckpt=None):
        anydisc, small, ndisc, rundom, ntot = 0, 0, [], 0, 0
        for r in range(n):
            Sx = [self.runperm(k) for k in range(self.N)]; best = self.longest(Sx); P = self.pvals(Sx, best); D = self.bh(P)
            anydisc += bool(D); ndisc.append(len(D)); small += sum(p < 0.01 for p in P.values())
            for key in D:   # descriptive D1 (no random numbers): block dominated by one value (top value covers >= L-1 positions)
                L, i, j = best[key]; blk = Sx[key[0]][i:i + L]; ntot += 1
                rundom += Counter(int(x) for x in blk).most_common(1)[0][1] >= L - 1
            if r % 10 == 9 or r == n - 1:
                print(label, r + 1, anydisc, round(time.time() - T0, 1), flush=True)
                if ckpt: json.dump(dict(done=r + 1, ndisc=ndisc, anydisc=anydisc, small=small), open(ckpt, 'w'))
            if time.time() - T0 > WALL: stop(f'wall clock exceeded in {label} after {r + 1}')
        return anydisc, small, ndisc, rundom, ntot
    def plants(self, n, rng=None):
        rng = rng or self.rng; rec, plP = [], []; N = self.N
        for t in range(n):
            Sx = [self.runperm(k) for k in range(N)]
            while True:
                a, b = (int(x) for x in rng.choice(N, 2, replace=False)); sa = Sx[a]
                st = [i for i in range(len(sa) - 5) if (sa[i:i + 6] > 0).sum() >= 5]
                if st and len(Sx[b]) >= 8: break
            i = int(rng.choice(st)); j = int(rng.integers(0, len(Sx[b]) - 5)); Sx[b] = Sx[b].copy(); Sx[b][j:j + 6] = sa[i:i + 6]
            P = self.pvals(Sx, self.longest(Sx)); D = self.bh(P); k = (min(a, b), max(a, b)); rec.append(k in D); plP.append(P.get(k, 1.0))
            if t % 50 == 49 or t == n - 1: print('plant', t + 1, round(float(np.mean(rec)), 3), round(time.time() - T0, 1), flush=True)
            if time.time() - T0 > WALL: stop(f'wall clock exceeded in plants after {t + 1}')
        return rec, plP

def okr_load():  # K011 loader verbatim (K009 data: duplicates removed, K007 R5 cords masked to 0, >= 10 non-zero)
    c = sqlite3.connect(OKR_DB)
    dups = {r[0] for r in c.execute("select KHIPU_ID from khipu_main where DUPLICATE_FLAG=1")}
    meta = {r[0]: dict(okr=r[1] or '', inv=r[2] or '') for r in c.execute("select KHIPU_ID, OKR_NUM, INVESTIGATOR_NUM from khipu_main")}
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

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
    ids, seqs, meta, nr5 = okr_load(); rng = np.random.default_rng(F0_SEED); E = Engine(seqs, rng)   # one rng, K011's draw order
    anydisc, small, ndisc, rundom, ntot = E.nulls(NNULL, 'null')
    rec, plP = E.plants(NPLANT)
    best = E.longest(seqs); P = E.pvals(seqs, best); D = E.bh(P)
    top = []
    for key in sorted(D, key=lambda k: P[k])[:10]:
        a, b = key; L, i, j = best[key]
        top.append(dict(a=meta[ids[a]]['okr'], b=meta[ids[b]]['okr'], L=L, p=float('%.2e' % P[key]), block=[int(x) for x in seqs[a][i:i + L]]))
    got = dict(N=E.N, M=E.M, real_blocks=len(best), null_any_discovery=anydisc / NNULL, null_mean_discoveries=float(np.mean(ndisc)),
               null_min=int(min(ndisc)), null_max=int(max(ndisc)), null_share_p_lt_001=small / (NNULL * E.M), planted_power=float(np.mean(rec)),
               planted_median_p=float(np.median(plP)), real_discoveries=len(D), null_ge_real=int(sum(x >= len(D) for x in ndisc)))
    pub = json.load(open('analysis/k011_results.json')); ps = pub['summary']
    ptop = [dict(a=r['a'], b=r['b'], L=r['L'], p=r['p'], block=r['block']) for r in pub['top10']]
    checks = dict(N=got['N'] == ps['N'], M=got['M'] == ps['M'], real_blocks=got['real_blocks'] == ps['real_blocks'],
                  null_list=ndisc == pub['null_discoveries'], any=got['null_any_discovery'] == ps['null_any_discovery'],
                  share=abs(got['null_share_p_lt_001'] - ps['null_share_p_lt_001']) < 1e-15, power=got['planted_power'] == ps['planted_power'],
                  median_p=abs(got['planted_median_p'] - ps['planted_median_p']) <= 1e-12 * ps['planted_median_p'],
                  real_disc=got['real_discoveries'] == ps['real_discoveries'], top10=top == ptop)
    res['F0'] = dict(pass_=all(checks.values()), checks=checks, got=got, published=ps, null_discoveries=ndisc, n_R5=nr5,
                     null_disc_run_dominated=[rundom, ntot], top10=top)
    dump(); print(json.dumps({k: v for k, v in res['F0'].items() if k != 'top10'}, indent=1)); sys.exit(0)

if sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
ids, seqs, meta, nr5 = kfg_load()
if SMOKE:
    r0 = np.random.default_rng(1); seqs = [r0.permutation(s) for s in seqs]
res['corpus'] = dict(n_khipus=len(meta), n_eligible=len(seqs), n_R5_masked=nr5)
if STAGE in ('gates', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['null'])); res['corpus']['M'] = E.M
    anydisc, small, ndisc, rundom, ntot = E.nulls(NNULL, 'null')
    calA, calB = anydisc / NNULL, small / (NNULL * E.M)
    rec, plP = E.plants(NPLANT, np.random.default_rng(SEEDS['plants']))
    res['gates'] = dict(null_any=anydisc, null_corpora=NNULL, rule_a=bool(anydisc <= 6), null_share_p_lt_001=calB, rule_b=bool(calB <= 0.02),
                        calibrated=bool(anydisc <= 6 and calB <= 0.02), null_discoveries=ndisc, null_mean=float(np.mean(ndisc)),
                        null_min=int(min(ndisc)), null_max=int(max(ndisc)), null_disc_run_dominated=[rundom, ntot],
                        planted_power=float(np.mean(rec)), planted_hits=int(sum(rec)), planted_median_p=float(np.median(plP)), planted_p=plP)
    print(json.dumps({k: v for k, v in res['gates'].items() if k != 'planted_p'}, indent=1))
    if not SMOKE: dump(); sys.exit(0)
if STAGE in ('size', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['size'])); res['corpus']['M'] = E.M
    anydisc, small, ndisc, rundom, ntot = E.nulls(NSIZE, 'size', ckpt=None if SMOKE else 'analysis/k111_size_checkpoint.json')
    from scipy.stats import beta
    lo = float(beta.ppf(0.025, anydisc, NSIZE - anydisc + 1)) if anydisc > 0 else 0.0
    hi = float(beta.ppf(0.975, anydisc + 1, NSIZE - anydisc)) if anydisc < NSIZE else 1.0
    res['size'] = dict(n=NSIZE, any=anydisc, rate=anydisc / NSIZE, cp95=[lo, hi], share_p_lt_001=small / (NSIZE * E.M), null_discoveries=ndisc,
                       null_mean=float(np.mean(ndisc)), null_min=int(min(ndisc)), null_max=int(max(ndisc)), null_disc_run_dominated=[rundom, ntot],
                       size_disagree=bool((hi < 0.15) or (lo > 0.15)))
    print(json.dumps({k: v for k, v in res['size'].items() if k != 'null_discoveries'}, indent=1)); dump(); sys.exit(0)

# real: observed KFG p-values + BH; read against stored nulls (no random numbers)
G = json.load(open('analysis/k111_gates.json'))['gates']
try: SZ = json.load(open('analysis/k111_size.json'))['size']
except Exception: SZ = None
E = Engine(seqs, None); best = E.longest(seqs); P = E.pvals(seqs, best); D = E.bh(P)
rows = []
for key in sorted(D, key=lambda k: P[k]):
    a, b = key; L, i, j = best[key]; A, B = meta.get(ids[a], {}), meta.get(ids[b], {}); blk = [int(x) for x in seqs[a][i:i + L]]
    pk = tuple(sorted((ids[a], ids[b])))
    rows.append(dict(a=ids[a], b=ids[b], L=L, p=P[key], block=blk, run_dominated=bool(Counter(blk).most_common(1)[0][1] >= L - 1),
                     known=KNOWN.get(pk, ''), a_museum=A.get('museum', '') + ' ' + A.get('mnum', ''), b_museum=B.get('museum', '') + ' ' + B.get('mnum', '')))
nd = len(rows)
res['real'] = dict(N=E.N, M=E.M, real_blocks=len(best), real_discoveries=nd, share_p_lt_001=sum(p < 0.01 for p in P.values()) / E.M,
                   null40_ge_real=int(sum(x >= nd for x in G['null_discoveries'])), null40_range=[G['null_min'], G['null_max']], null40_mean=G['null_mean'],
                   size1000_ge_real=None if SZ is None else int(sum(x >= nd for x in SZ['null_discoveries'])),
                   size1000_p=None if SZ is None else (1 + sum(x >= nd for x in SZ['null_discoveries'])) / (1 + SZ['n']),
                   run_dominated=int(sum(r['run_dominated'] for r in rows)),
                   known_pairs_found={'·'.join(k): next((dict(rank=n + 1, L=r['L'], p=r['p']) for n, r in enumerate(rows) if tuple(sorted((r['a'], r['b']))) == k), None) for k in KNOWN},
                   calibrated=G['calibrated'], planted_power=G['planted_power'],
                   verdict=('CHANGED' if G['calibrated'] else 'REPLICATED'), discoveries=rows)
dump(); print(json.dumps({k: v for k, v in res['real'].items() if k != 'discoveries'}, indent=1))
for r in rows[:25]: print(r['a'], r['b'], r['L'], '%.2e' % r['p'], 'RUN' if r['run_dominated'] else '', r['known'], r['block'][:10])
