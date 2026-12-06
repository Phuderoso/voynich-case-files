#!/usr/bin/env python3
"""K113 - KFG re-audit (README line 9 queue head): K013 verbatim on the pinned KFG data layer.
K013 = run-length-aware symbols (each run of equal pendant values becomes ONE symbol (value, run length), encoded value*1000+length;
zero runs stay as symbol 0 and break blocks), K011's per-pair longest-match chance probability on those symbols + Benjamini-Hochberg
at FDR 0.05 over all m = N(N-1)/2 pairs; null = K011's run-preserving permutation on the uncollapsed sequence, then re-collapsing;
calibration on 40 null corpora: (a) <= 6/40 corpora with any BH discovery, (b) pooled share of null pairs with p < 0.01 <= 0.02;
power = 200 planted 6-cord copies (planted uncollapsed, then collapsed), testable only if calibrated and >= 0.5.
Engine = tools/k112_kfg_k012.py (K012 wrapped) with exactly one change: collapse() returns the (value, run length) symbol (K013's change).
Pre-registered in case-file/K113-kfg-k013-runlength-symbols-bh.md.
Stages (run from expeditions/khipu):
  f0    engine on OKR @4039ca5 with K013's own seed 20131105, same draw order as tools/k013_runlength_symbols_bh.py;
        must reproduce analysis/k013_results.json exactly (never writes that file)
  gates KFG: 40 null corpora (seed 6575) + 200 plants (seed 6576). NO real pair statistic is computed.
  size  KFG: 1000 further null corpora (seed 6577), secondary size estimate (K100 lesson). NO real statistic.
  power KFG: 1000 further planted copies (seed 6578), secondary power estimate. NO real statistic.
  real  KFG observed run-length-symbol p-values + BH, read against the stored nulls (no random numbers)
  smoke values shuffled within each khipu (seed 1), 4 nulls + 4 plants + 4 size + 4 power; output outside the repo, deleted
Seeds: KFG null 6575, plants 6576, size 6577, power 6578; next free 6579. F0 uses K013's literal 20131105 only."""
import sqlite3, json, sys, re, time, math, hashlib
import numpy as np
from collections import defaultdict, Counter
T0 = time.time(); STAGE = sys.argv[1]
OKR_DB = 'data/khipu.db'; KFG_DB = '/workspace/kfg/kfg_20261111.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
SEEDS = dict(null=6575, plants=6576, size=6577, power=6578); NEXT_FREE = 6579; F0_SEED = 20131105
NNULL, NPLANT, CAP, NSIZE, NPOW, WALL = 40, 200, 300, 1000, 1000, 560
SMOKE = STAGE == 'smoke'
if SMOKE: NNULL, NPLANT, NSIZE, NPOW = 4, 4, 4, 4
KNOWN = {('KH0049', 'KH0362'): 'K010 pair', ('KH0128', 'KH0137'): 'K010 pair', ('KH0303', 'KH0304'): 'K010 pair', ('KH0301', 'KH0305'): 'K010 pair',
         ('KH0377', 'KH0590'): 'K073 candidate', ('KH0358', 'KH0602'): 'K073 candidate', ('KH0450', 'KH0682'): 'K073 candidate',
         ('KH0240', 'KH0496'): 'K012 lead', ('KH0616', 'KH0620'): 'K013 lead', ('KH0284', 'KH0285'): 'K012 same object (UR053B/C)'}
LEAD = ('KH0616', 'KH0620')
OUT = dict(f0='analysis/k113_f0.json', gates='analysis/k113_gates.json', size='analysis/k113_size.json', power='analysis/k113_power.json',
           real='analysis/k113_real.json', smoke='/workspace/voynich/k113/k113_smoke.json')[STAGE]
res = dict(stage=STAGE, design=dict(NNULL=NNULL, NPLANT=NPLANT, CAP=CAP, NSIZE=NSIZE, NPOW=NPOW, seeds=SEEDS, next_free=NEXT_FREE, f0_seed=F0_SEED,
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
def cp95(k, n):
    from scipy.stats import beta
    lo = float(beta.ppf(0.025, k, n - k + 1)) if k > 0 else 0.0
    hi = float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0
    return [lo, hi]
def disagree(ci, cut, decided_low):  # registered: interval lies entirely on the OTHER side of cut from the main decision
    return bool(ci[0] > cut) if decided_low else bool(ci[1] < cut)

# ---------------- K013 engine, verbatim (K011 engine + K013 symbol collapse; only wrapped so N, M and the rng are per corpus) ----------------
def collapse(s):
    b = np.flatnonzero(np.diff(s) != 0) + 1; st = np.concatenate([[0], b]); ln = np.diff(np.concatenate([st, [len(s)]]))
    v = s[st]; assert ln.max() < 1000
    return np.where(v > 0, v * 1000 + ln, 0), ln   # K013's only change: symbol = (value, run length) = value*1000 + length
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
        anydisc, small, ndisc = 0, 0, []
        for r in range(n):
            Sx = [collapse(self.runperm(k))[0] for k in range(self.N)]; P = self.pvals(Sx, self.longest(Sx)); D = self.bh(P)
            anydisc += bool(D); ndisc.append(len(D)); small += sum(p < 0.01 for p in P.values())
            if r % 10 == 9 or r == n - 1:
                print(label, r + 1, anydisc, round(time.time() - T0, 1), flush=True)
                if ckpt: json.dump(dict(done=r + 1, ndisc=ndisc, anydisc=anydisc, small=small), open(ckpt, 'w'))
            if time.time() - T0 > WALL: stop(f'wall clock exceeded in {label} after {r + 1}')
        return anydisc, small, ndisc
    def plants(self, n, rng=None, ckpt=None):
        rng = rng or self.rng; rec, plP = [], []; N = self.N
        for t in range(n):
            Sx = [self.runperm(k) for k in range(N)]
            while True:
                a, b = (int(x) for x in rng.choice(N, 2, replace=False)); sa = Sx[a]
                st = [i for i in range(len(sa) - 5) if (sa[i:i + 6] > 0).sum() >= 5]
                if st and len(Sx[b]) >= 8: break
            i = int(rng.choice(st)); j = int(rng.integers(0, len(Sx[b]) - 5)); Sx[b] = Sx[b].copy(); Sx[b][j:j + 6] = sa[i:i + 6]
            Sx = [collapse(x)[0] for x in Sx]
            P = self.pvals(Sx, self.longest(Sx)); D = self.bh(P); k = (min(a, b), max(a, b)); rec.append(k in D); plP.append(P.get(k, 1.0))
            if t % 50 == 49 or t == n - 1:
                print('plant', t + 1, round(float(np.mean(rec)), 3), round(time.time() - T0, 1), flush=True)
                if ckpt: json.dump(dict(done=t + 1, rec=[bool(x) for x in rec]), open(ckpt, 'w'))
            if time.time() - T0 > WALL: stop(f'wall clock exceeded in plants after {t + 1}')
        return rec, plP

def okr_load():  # K013 (= K012) loader verbatim (K009 data: duplicates removed, K007 R5 cords masked to 0, >= 10 non-zero)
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

def rows_of(seqs, ids, meta, best, P, D, okr=False):
    CL = [collapse(x) for x in seqs]; cs = [x[0] for x in CL]; rows = []
    for key in sorted(D, key=lambda k: P[k]):
        a, b = key; L, i, j = best[key]; A, B = meta.get(ids[a], {}), meta.get(ids[b], {})
        r = dict(a=A.get('okr', ids[a]) if okr else ids[a], a_inv=A.get('inv', A.get('aliases', '')), b=B.get('okr', ids[b]) if okr else ids[b],
                 b_inv=B.get('inv', B.get('aliases', '')), L=L, p=P[key], block=[int(x) // 1000 for x in cs[a][i:i + L]],
                 runlen_a=[int(x) for x in CL[a][1][i:i + L]], runlen_b=[int(x) for x in CL[b][1][j:j + L]],
                 runlen_agree=bool((CL[a][1][i:i + L] == CL[b][1][j:j + L]).all()),
                 a_museum=A.get('museum', '') + ' ' + A.get('mnum', ''), b_museum=B.get('museum', '') + ' ' + B.get('mnum', ''))
        if not okr: r['known'] = KNOWN.get(tuple(sorted((ids[a], ids[b]))), '')
        rows.append(r)
    return rows

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
    ids, seqs, meta, nr5 = okr_load(); rng = np.random.default_rng(F0_SEED); E = Engine(seqs, rng)   # one rng, K013's draw order
    anydisc, small, ndisc = E.nulls(NNULL, 'null')
    rec, plP = E.plants(NPLANT)
    cs = [collapse(x)[0] for x in seqs]; best = E.longest(cs); P = E.pvals(cs, best); D = E.bh(P)
    rows = rows_of(seqs, ids, meta, best, P, D, okr=True)
    got = dict(N=E.N, M=E.M, null_any_discovery=anydisc / NNULL, null_mean_discoveries=float(np.mean(ndisc)), null_share_p_lt_001=small / (NNULL * E.M),
               planted_power=float(np.mean(rec)), planted_median_p=float(np.median(plP)), real_blocks=len(best), real_discoveries=len(rows),
               real_runlen_agree=sum(r['runlen_agree'] for r in rows))
    pub = json.load(open('analysis/k013_results.json')); ps = pub['summary']
    def rowkey(r): return (r['a'], r['a_inv'], r['b'], r['b_inv'], r['L'], r['block'], r['runlen_a'], r['runlen_b'], r['runlen_agree'], r['a_museum'], r['b_museum'])
    checks = dict(N=got['N'] == ps['N'], M=got['M'] == ps['M'], real_blocks=got['real_blocks'] == ps['real_blocks'],
                  null_list=ndisc == pub['null_discoveries'], any=got['null_any_discovery'] == ps['null_any_discovery'],
                  share=abs(got['null_share_p_lt_001'] - ps['null_share_p_lt_001']) < 1e-15, power=got['planted_power'] == ps['planted_power'],
                  planted_p=len(plP) == len(pub['planted_p']) and all(abs(x - y) <= 1e-12 * max(abs(y), 1e-300) for x, y in zip(plP, pub['planted_p'])),
                  median_p=abs(got['planted_median_p'] - ps['planted_median_p']) <= 1e-12 * ps['planted_median_p'],
                  real_disc=got['real_discoveries'] == ps['real_discoveries'], runlen_agree=got['real_runlen_agree'] == ps['real_runlen_agree'],
                  rows=[rowkey(r) for r in rows] == [rowkey(r) for r in pub['discoveries']]
                       and all(abs(r['p'] - q['p']) <= 1e-12 * q['p'] for r, q in zip(rows, pub['discoveries'])))
    res['F0'] = dict(pass_=all(checks.values()), checks=checks, got=got, published=ps, null_discoveries=ndisc, n_R5=nr5, rows=rows)
    dump(); print(json.dumps({k: v for k, v in res['F0'].items() if k != 'rows'}, indent=1))
    for r in rows: print(r['a'], r['a_inv'], r['b'], r['b_inv'], r['L'], '%.2e' % r['p'], r['runlen_agree'], r['block'][:10])
    sys.exit(0)

if sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
ids, seqs, meta, nr5 = kfg_load()
if SMOKE:
    r0 = np.random.default_rng(1); seqs = [r0.permutation(s) for s in seqs]
res['corpus'] = dict(n_khipus=len(meta), n_eligible=len(seqs), n_R5_masked=nr5, lead_eligible=[x in ids for x in LEAD])
if STAGE in ('gates', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['null'])); res['corpus']['M'] = E.M
    anydisc, small, ndisc = E.nulls(NNULL, 'null')
    calB = small / (NNULL * E.M)
    rec, plP = E.plants(NPLANT, np.random.default_rng(SEEDS['plants']))
    res['gates'] = dict(null_any=anydisc, null_corpora=NNULL, rule_a=bool(anydisc <= 6), null_share_p_lt_001=calB, rule_b=bool(calB <= 0.02),
                        calibrated=bool(anydisc <= 6 and calB <= 0.02), null_discoveries=ndisc, null_mean=float(np.mean(ndisc)),
                        null_min=int(min(ndisc)), null_max=int(max(ndisc)), planted_power=float(np.mean(rec)), planted_hits=int(sum(rec)),
                        power_rule=bool(np.mean(rec) >= 0.5), planted_median_p=float(np.median(plP)), planted_p=plP)
    print(json.dumps({k: v for k, v in res['gates'].items() if k != 'planted_p'}, indent=1))
    if not SMOKE: dump(); sys.exit(0)
if STAGE in ('size', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['size'])); res['corpus']['M'] = E.M
    anydisc, small, ndisc = E.nulls(NSIZE, 'size', ckpt=None if SMOKE else '/workspace/voynich/k113/k113_size_checkpoint.json')
    ci = cp95(anydisc, NSIZE)
    G = None if SMOKE else json.load(open('analysis/k113_gates.json'))['gates']
    res['size'] = dict(n=NSIZE, any=anydisc, rate=anydisc / NSIZE, cp95=ci, share_p_lt_001=small / (NSIZE * E.M), null_discoveries=ndisc,
                       null_mean=float(np.mean(ndisc)), null_min=int(min(ndisc)), null_max=int(max(ndisc)),
                       size_disagree=None if G is None else disagree(ci, 0.15, G['rule_a']))
    print(json.dumps({k: v for k, v in res['size'].items() if k != 'null_discoveries'}, indent=1))
    if not SMOKE: dump(); sys.exit(0)
if STAGE in ('power', 'smoke'):
    E = Engine(seqs, np.random.default_rng(SEEDS['power'])); res['corpus']['M'] = E.M
    rec, plP = E.plants(NPOW, ckpt=None if SMOKE else '/workspace/voynich/k113/k113_power_checkpoint.json')
    ci = cp95(int(sum(rec)), NPOW)
    G = None if SMOKE else json.load(open('analysis/k113_gates.json'))['gates']
    res['power'] = dict(n=NPOW, hits=int(sum(rec)), power=float(np.mean(rec)), cp95=ci, planted_median_p=float(np.median(plP)), planted_p=plP,
                        power_disagree=None if G is None else disagree(ci, 0.5, not G['power_rule']))
    print(json.dumps({k: v for k, v in res['power'].items() if k != 'planted_p'}, indent=1)); dump(); sys.exit(0)

# real: observed KFG collapsed p-values + BH; read against stored nulls (no random numbers)
G = json.load(open('analysis/k113_gates.json'))['gates']
SZ = json.load(open('analysis/k113_size.json'))['size']; PW = json.load(open('analysis/k113_power.json'))['power']
E = Engine(seqs, None); cs = [collapse(x)[0] for x in seqs]; best = E.longest(cs); P = E.pvals(cs, best); D = E.bh(P)
rows = rows_of(seqs, ids, meta, best, P, D); nd = len(rows)
def pair_info(pk):
    if pk[0] not in ids or pk[1] not in ids: return dict(eligible=False)
    a, b = sorted((ids.index(pk[0]), ids.index(pk[1]))); key = (a, b)
    out = dict(eligible=True, L=best[key][0] if key in best else 0, p=P.get(key, 1.0), bh=key in D,
               rank=next((n + 1 for n, r in enumerate(rows) if tuple(sorted((r['a'], r['b']))) == pk), None))
    if key in best:
        L, i, j = best[key]; CA, CB = collapse(seqs[a]), collapse(seqs[b])
        out.update(block=[int(x) // 1000 for x in CA[0][i:i + L]], runlen_a=[int(x) for x in CA[1][i:i + L]], runlen_b=[int(x) for x in CB[1][j:j + L]])
    return out
calibrated, powered = G['calibrated'], G['power_rule']
verdict = 'CHANGED (calibration fails on KFG: tool excluded)' if not calibrated else ('CHANGED (calibrated and power >= 0.5: short matches testable)' if powered else 'REPLICATED (calibrated, power < 0.5: short matches not testable)')
lead = pair_info(LEAD)
res['real'] = dict(N=E.N, M=E.M, real_blocks=len(best), real_discoveries=nd, share_p_lt_001=sum(p < 0.01 for p in P.values()) / E.M,
                   null40_ge_real=int(sum(x >= nd for x in G['null_discoveries'])), null40_range=[G['null_min'], G['null_max']],
                   size1000_ge_real=int(sum(x >= nd for x in SZ['null_discoveries'])), size1000_p=(1 + sum(x >= nd for x in SZ['null_discoveries'])) / (1 + SZ['n']),
                   runlen_agree=int(sum(r['runlen_agree'] for r in rows)),
                   known_pairs={'·'.join(k): pair_info(k) for k in KNOWN}, lead=lead,
                   H2_lead=None if not calibrated else ('REPLICATED' if lead.get('bh') else 'NOT REPLICATED'),
                   calibrated=calibrated, planted_power=G['planted_power'], verdict=verdict, discoveries=rows)
dump(); print(json.dumps({k: v for k, v in res['real'].items() if k not in ('discoveries', 'known_pairs')}, indent=1))
for k, v in res['real']['known_pairs'].items(): print(k, {x: v.get(x) for x in ('eligible', 'L', 'p', 'bh', 'rank')})
for r in rows[:40]: print(r['a'], r['b'], r['L'], '%.2e' % r['p'], 'RLA' if r['runlen_agree'] else '', r['known'], r['block'][:10])
