#!/usr/bin/env python3
"""K110 - KFG re-audit (README line 9): K006 engine verbatim (composition-aware score S, information score I,
run-preserving null, FWER = 95th percentile of the corpus-wide max over R = 200 null corpora, calibration first 150 /
last 50, planted 6-cord copies). Pre-registered in case-file/K110-kfg-k006-run-preserving.md.
Stages: f0 (engine on OKR, seed 20020, must reproduce analysis/k006_results.json), gates (KFG null + plants, NO real
pair statistic computed), real (KFG observed pairs vs the stored null maxima; no random numbers), smoke.
Usage: python3 tools/k110_kfg_k006.py {f0|gates|real|smoke}   (run from expeditions/khipu)
Seeds: KFG null 6566, KFG plants 6567 (next free 6568). F0 uses K006's own seed 20020."""
import sqlite3, json, sys, re, time, math, hashlib
import numpy as np
from collections import defaultdict, Counter
T0 = time.time(); STAGE = sys.argv[1]
OKR_DB = 'data/khipu.db'; KFG_DB = '/workspace/kfg/kfg_20261111.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
R, CAP = 200, 300; SMOKE = STAGE == 'smoke'
if SMOKE: R = 12
SEEDS = dict(null=6566, plants=6567); NEXT_FREE = 6568
OKR_PAIRS = [('KH0362', 'KH0049'), ('KH0128', 'KH0137'), ('KH0140', 'KH0483'), ('KH0305', 'KH0301'), ('KH0304', 'KH0303')]
ARTEFACT = ('KH0277', 'KH0449')   # K005's UR047/UR211, called a null artefact by K006
OUT = dict(f0='analysis/k110_f0.json', gates='analysis/k110_gates.json', real='analysis/k110_real.json', smoke='analysis/k110_smoke.json')[STAGE]
res = {}
def dump():
    res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1)
def stop(why):
    res['decision'] = dict(excluded=True, reason=why); dump(); print('STOP:', why, flush=True); sys.exit(0)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def runs(s):
    b = np.flatnonzero(np.diff(s) != 0) + 1; return np.split(s, b)

class Engine:
    def __init__(self, seqs, rng):   # K006 engine verbatim
        self.seqs, self.rng = seqs, rng
        freq = Counter(int(x) for s in seqs for x in s if x > 0); tot = sum(freq.values())
        self.ginfo = {v: -math.log2(n / tot) for v, n in freq.items()}
        self.lnn = [math.log2(len(s)) for s in seqs]; self.RUNS = [runs(s) for s in seqs]
    def runperm(self, k):
        r = self.RUNS[k]; o = self.rng.permutation(len(r)); return np.concatenate([r[i] for i in o])
    def pairstats(self, S, want=None):
        lp = {}; lnn, ginfo = self.lnn, self.ginfo
        for k in (want if want else range(len(S))):
            cn = Counter(int(x) for x in S[k]); lp[k] = {v: -math.log2(m / len(S[k])) for v, m in cn.items()}
        idx = defaultdict(list)
        for a, s in enumerate(S):
            if want and a not in want: continue
            for i in range(len(s) - 2):
                if s[i] > 0 and s[i + 1] > 0 and s[i + 2] > 0: idx[(s[i], s[i + 1], s[i + 2])].append((a, i))
        bS, bI = {}, {}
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
                    blk = [int(v) for v in sa[i:i + L]]
                    Sc = sum(lp[a][v] + lp[b][v] for v in blk) - lnn[a] - lnn[b]
                    I = sum(ginfo.get(v, 20.0) for v in blk)
                    key = (a, b) if a < b else (b, a); ia, ib = (i, j) if a < b else (j, i)
                    if Sc > bS.get(key, (-1e9,))[0]: bS[key] = (Sc, ia, ib, L)
                    if I > bI.get(key, (0,))[0]: bI[key] = (I, ia, ib, L)
        return bS, bI
    def null_max(self, n, tick=None):
        mS, mI = [], []
        for r in range(n):
            Sx = [self.runperm(k) for k in range(len(self.seqs))]; a, b = self.pairstats(Sx)
            mS.append(max((v[0] for v in a.values()), default=0)); mI.append(max((v[0] for v in b.values()), default=0))
            if tick and r % 50 == 49: print('rep', r + 1, round(time.time() - T0, 1), flush=True)
        return np.array(mS), np.array(mI)
    def plants(self, n, L, TS, TI, rng=None):
        rng = rng or self.rng; rec, recI, pl = [], [], []; seqs = self.seqs
        for t in range(n):
            Sx = [self.runperm(k) for k in range(len(seqs))]
            while True:
                a, b = (int(x) for x in rng.choice(len(Sx), 2, replace=False)); sa = Sx[a]
                st = [i for i in range(len(sa) - L + 1) if (sa[i:i + L] > 0).sum() >= L - 1]
                if st and len(Sx[b]) >= L + 2: break
            i = int(rng.choice(st)); j = int(rng.integers(0, len(Sx[b]) - L + 1)); Sx[b] = Sx[b].copy(); Sx[b][j:j + L] = sa[i:i + L]
            ps, pi = self.pairstats(Sx, want={a, b}); k = (min(a, b), max(a, b))
            s = ps.get(k, (-1e9,))[0]; rec.append(s > TS); recI.append(pi.get(k, (0,))[0] > TI); pl.append(s)
        return rec, recI, pl

def okr_load():  # K006 loader verbatim
    c = sqlite3.connect(OKR_DB)
    dups = {r[0] for r in c.execute("select KHIPU_ID from khipu_main where DUPLICATE_FLAG=1")}
    names = {r[0]: r[1] or '' for r in c.execute("select KHIPU_ID, OKR_NUM from khipu_main")}
    val = defaultdict(int)
    for cid, v in c.execute("select CORD_ID, knot_value_type from knot"):
        if v is not None: val[cid] += int(v)
    kh = defaultdict(list)
    for khid, cid in c.execute("select KHIPU_ID, CORD_ID from cord where CORD_LEVEL=1 order by KHIPU_ID, CORD_ORDINAL"):
        if khid not in dups: kh[khid].append(val.get(cid, 0))
    ids = [k for k, v in kh.items() if sum(x > 0 for x in v) >= 10]
    return [names[i] for i in ids], [np.array(kh[i], np.int64) for i in ids]

def kfg_load():  # K071/K072/K073 pendant loader, no R5 mask (K006 did not mask)
    k = sqlite3.connect(KFG_DB); PEN = re.compile(r'^p(\d+)$'); pend = defaultdict(list)
    meta = {r[0]: dict(aliases=r[1] or '', museum=(r[2] or '').strip(), mnum=(r[3] or '').strip())
            for r in k.execute('select name, aliases, museum_name, museum_number from khipu')}
    for khn, nm, v in k.execute('select khipu, cord_name, value from cord order by khipu, idx'):
        m = PEN.match(str(nm or ''))
        if not m: continue
        try: x = int(float(v)) if v not in (None, '') else 0
        except Exception: x = 0
        pend[khn].append((int(m.group(1)), x))
    kseq = {n: np.array([x for _, x in sorted(L)], np.int64) for n, L in pend.items()}
    ids = sorted(n for n, s in kseq.items() if (s > 0).sum() >= 10)
    return ids, [kseq[n] for n in ids], meta, kseq

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
    names, seqs = okr_load(); rng = np.random.default_rng(20020); E = Engine(seqs, rng)
    oS, oI = E.pairstats(seqs); mS, mI = E.null_max(R, tick=True)
    TS, TI = float(np.quantile(mS, .95)), float(np.quantile(mI, .95))
    calS = float((mS[150:] > np.quantile(mS[:150], .95)).mean()); calI = float((mI[150:] > np.quantile(mI[:150], .95)).mean())
    rec, recI, pl = E.plants(100, 6, TS, TI)
    sigS = {tuple(sorted((names[a], names[b]))): round(v[0], 2) for (a, b), v in oS.items() if v[0] > TS}
    sigI = {tuple(sorted((names[a], names[b]))): round(v[0], 2) for (a, b), v in oI.items() if v[0] > TI}
    pub = json.load(open('analysis/k006_results.json')); ps = pub['summary']
    pS = {tuple(sorted((r['a'], r['b']))): r['score'] for r in pub['significant_S']}
    pI = {tuple(sorted((r['a'], r['b']))): r['score'] for r in pub['significant_I']}
    got = dict(T_S=round(TS, 2), T_I=round(TI, 2), calib_S=calS, calib_I=calI, rec_S=float(np.mean(rec)), rec_I=float(np.mean(recI)),
               n_sig_S=len(sigS), n_sig_I=len(sigI))
    ok = (abs(got['T_S'] - ps['T_S']) <= .01 and abs(got['T_I'] - ps['T_I']) <= .01 and got['calib_S'] == ps['calib_S'] and got['calib_I'] == ps['calib_I']
          and got['rec_S'] == ps['planted_recovery_S'] and got['rec_I'] == ps['planted_recovery_I'] and sigS.keys() == pS.keys() and sigI.keys() == pI.keys()
          and all(abs(sigS[k] - pS[k]) <= .01 for k in pS) and all(abs(sigI[k] - pI[k]) <= .01 for k in pI))
    res.update(F0=dict(pass_=bool(ok), got=got, published=ps, sigS={'·'.join(k): v for k, v in sigS.items()}, sigI={'·'.join(k): v for k, v in sigI.items()}))
    dump(); print(json.dumps(res['F0'], indent=1)); sys.exit(0)

if sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
ids, seqs, meta, kseq = kfg_load()
if SMOKE:
    r0 = np.random.default_rng(1); seqs = [r0.permutation(s) for s in seqs]
res['corpus'] = dict(n_eligible=len(seqs), design=dict(R=R, CAP=CAP, seeds=SEEDS, next_free=NEXT_FREE))
if STAGE in ('gates', 'smoke'):
    rngn = np.random.default_rng(SEEDS['null']); rngp = np.random.default_rng(SEEDS['plants'])
    E = Engine(seqs, rngn); mS, mI = E.null_max(R, tick=True)
    TS, TI = float(np.quantile(mS, .95)), float(np.quantile(mI, .95))
    calS = float((mS[150:] > np.quantile(mS[:150], .95)).mean()) if R >= 200 else None
    calI = float((mI[150:] > np.quantile(mI[:150], .95)).mean()) if R >= 200 else None
    np_ = 5 if SMOKE else 100
    r6, r6I, p6 = E.plants(np_, 6, TS, TI, rngp); r7, r7I, p7 = E.plants(np_, 7, TS, TI, rngp)
    res['gates'] = dict(T_S=round(TS, 2), T_I=round(TI, 2), calib_S=calS, calib_I=calI, rec6_S=float(np.mean(r6)), rec6_I=float(np.mean(r6I)),
                        rec7_S=float(np.mean(r7)), rec7_I=float(np.mean(r7I)), med6=round(float(np.median(p6)), 2), med7=round(float(np.median(p7)), 2),
                        null_max_S=mS.round(3).tolist(), null_max_I=mI.round(3).tolist())
    dump(); print(json.dumps({k: v for k, v in res['gates'].items() if not k.startswith('null')}, indent=1)); sys.exit(0)

# real
G = json.load(open('analysis/k110_gates.json'))['gates']; TS, TI = G['T_S'], G['T_I']
mS, mI = np.array(G['null_max_S']), np.array(G['null_max_I'])
# recompute exact thresholds from stored maxima (identical to the gates stage)
TS, TI = float(np.quantile(mS, .95)), float(np.quantile(mI, .95))
E = Engine(seqs, np.random.default_rng(0)); oS, oI = E.pairstats(seqs)
pos = {n: i for i, n in enumerate(ids)}
def padj(v, m): return (1 + int((m >= v).sum())) / (1 + len(m))
def row(a, b, v, i, j, L, mx):
    A, B = meta.get(ids[a], {}), meta.get(ids[b], {}); nz = min(int((seqs[a] > 0).sum()), int((seqs[b] > 0).sum()))
    same = bool(A.get('mnum') and A.get('mnum') == B.get('mnum') and A.get('museum') == B.get('museum'))
    return dict(a=ids[a], b=ids[b], score=round(v, 2), block_len=L, block=[int(x) for x in seqs[a][i:i + L]], p_adj=padj(v, mx),
                a_museum=A.get('museum', '') + ' ' + A.get('mnum', ''), b_museum=B.get('museum', '') + ' ' + B.get('mnum', ''),
                cls='probable duplicate record' if (same or L >= nz / 2) else 'inter-khipu match')
sigS = sorted([row(a, b, v, i, j, L, mS) for (a, b), (v, i, j, L) in oS.items() if v > TS], key=lambda r: -r['score'])
sigI = sorted([row(a, b, v, i, j, L, mI) for (a, b), (v, i, j, L) in oI.items() if v > TI], key=lambda r: -r['score'])
verd = []
for a, b in OKR_PAIRS:
    if a not in pos or b not in pos:
        verd.append(dict(pair=f'{a}·{b}', verdict='NOT TESTABLE as a pair', why={x: ('absent from KFG' if x not in kseq else f'ineligible ({int((kseq[x] > 0).sum())} non-zero pendants)') for x in (a, b) if x not in pos})); continue
    kk = (min(pos[a], pos[b]), max(pos[a], pos[b])); o = oS.get(kk)
    if o is None: verd.append(dict(pair=f'{a}·{b}', verdict='CHANGED (correction): no shared 3-run on KFG', score=None)); continue
    verd.append(dict(pair=f'{a}·{b}', score=round(o[0], 2), block_len=o[3], p_adj=padj(o[0], mS), T_S=round(TS, 2),
                     verdict='REPLICATED' if o[0] > TS else 'CHANGED (correction)'))
a, b = ARTEFACT
if a in pos and b in pos:
    kk = (min(pos[a], pos[b]), max(pos[a], pos[b])); s_ = oS.get(kk); i_ = oI.get(kk)
    art = dict(pair=f'{a}·{b}', S=None if s_ is None else round(s_[0], 2), S_block=None if s_ is None else s_[3], I=None if i_ is None else round(i_[0], 2),
               T_S=round(TS, 2), T_I=round(TI, 2),
               verdict='ARTEFACT STANDS (not flagged under S or I)' if (s_ is None or s_[0] <= TS) and (i_ is None or i_[0] <= TI) else 'FLAGGED on KFG (artefact call does not replicate)')
else: art = dict(pair=f'{a}·{b}', verdict='NOT TESTABLE (absent/ineligible on KFG)')
okrset = {tuple(sorted(x)) for x in OKR_PAIRS}
res['real'] = dict(T_S=round(TS, 2), T_I=round(TI, 2), n_sig_S=len(sigS), n_sig_I=len(sigI), sigS=sigS, sigI=sigI, okr_pair_verdicts=verd, artefact=art,
                   new_pairs_S=[r for r in sigS if tuple(sorted((r['a'], r['b']))) not in okrset])
dump(); print(json.dumps(res['real'], indent=1)[:6000])
