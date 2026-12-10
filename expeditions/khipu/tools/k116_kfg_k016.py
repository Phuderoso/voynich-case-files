#!/usr/bin/env python3
"""K116 - KFG re-audit (README line 9 queue head): K016 verbatim on the pinned KFG data layer.
K016 = weighted longest common subsequence of each khipu's NON-ZERO pendant values (S1, bits, w(v) = -log2 corpus share of v) and its
normalised form S2 = S1 / sqrt(W_A W_B); thresholds T_k = 97.5th percentile of the null MAXIMUM of S_k over all m pairs from 100
run-preserving null corpora; discovery if S1 > T1 or S2 > T2; held-out calibration on 20 further null corpora (<= 3 of 20 with any
discovery, else EXCLUDED); accepted only if calibrated AND at least one Urton & Chu (2015) control (UR267A.UR255, UR267B.UR256) is a
discovery; 50 gapped 12-value plants (descriptive power).
Engine = tools/k016_gapped_subsequence.py's runs()/runperm()/nz()/scores()/pidx()/plant loop verbatim + tools/k016_wlcs.c unchanged, only
wrapped so N, M, W and the rng are per corpus (as K111-K115). Loader = K073 (KFG) / K016 (OKR). Pre-registered in
case-file/K116-kfg-k016-weighted-lcs.md.
Stages (run from expeditions/khipu):
  f0     engine on OKR @4039ca5, K016's seed 20161105, one generator, K016's draw order (100 threshold nulls, 20 held-out, 50 plants, real);
         must reproduce analysis/k016_results.json (never writes that file)
  gates  KFG: 100 threshold nulls (seed 6590), 20 held-out nulls (seed 6591), 50 gapped plants (seed 6592). NO real statistic.
  size   KFG: NSIZE further held-out nulls at the gate thresholds (seed 6593), secondary. NO real statistic.
  power  KFG: NPOW further gapped plants at the gate thresholds (seed 6594), secondary. NO real statistic.
  real   KFG observed S1/S2 vs gate thresholds, controls, known pairs, K016's lead (no random numbers)
  smoke  values shuffled within each khipu (seed 1); 4 threshold nulls, 4 held-out, 4 plants, 4 size, 4 power; output outside the repo
Seeds: 6590-6594; next free 6595. F0 uses K016's literal 20161105 only."""
import sqlite3, json, sys, re, time, math, hashlib, os, ctypes, subprocess
import numpy as np
from collections import defaultdict, Counter
T0 = time.time(); STAGE = sys.argv[1]
OKR_DB = 'data/khipu.db'; KFG_DB = '/workspace/kfg/kfg_20261111.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
SEEDS = dict(thresholds=6590, heldout=6591, plants=6592, size=6593, power=6594); NEXT_FREE = 6595; F0_SEED = 20161105
NTH, NHO, NPL, NSIZE, NPOW, WALL = 100, 20, 50, int(os.environ.get('K116_NSIZE', 1000)), int(os.environ.get('K116_NPOW', 1000)), 560
SMOKE = STAGE == 'smoke'
if SMOKE: NTH, NHO, NPL, NSIZE, NPOW = 4, 4, 4, 4, 4
CTRL_OKR = {'UR267A-UR255': (1000608, 1000597), 'UR267B-UR256': (1000609, 1000598)}
CTRL_KFG = {'UR267A-UR255': ('KH0503', 'KH0491'), 'UR267B-UR256': ('KH0504', 'KH0492')}
KNOWN_OKR = {'KH0362-KH0049': (1000323, 1000565), 'KH0128-KH0137': (1000063, 1000079), 'KH0140-KH0483': (1000082, 1000558),
             'KH0304-KH0303': (1000260, 1000261), 'KH0305-KH0301': (1000262, 1000263)}
KNOWN_KFG = {'KH0362-KH0049': ('KH0362', 'KH0049'), 'KH0128-KH0137': ('KH0128', 'KH0137'), 'KH0140-KH0483': ('KH0140', 'KH0483'),
             'KH0304-KH0303': ('KH0304', 'KH0303'), 'KH0305-KH0301': ('KH0305', 'KH0301')}
LEAD = ('KH0097', 'KH0586')   # K016's one new real discovery (H3)
OUT = dict(f0='analysis/k116_f0.json', gates='analysis/k116_gates.json', size='analysis/k116_size.json', power='analysis/k116_power.json',
           real='analysis/k116_real.json', smoke='/workspace/voynich/k116/k116_smoke.json')[STAGE]
os.makedirs('/workspace/voynich/k116', exist_ok=True)
res = dict(stage=STAGE, design=dict(NTH=NTH, NHO=NHO, NPL=NPL, NSIZE=NSIZE, NPOW=NPOW, seeds=SEEDS, next_free=NEXT_FREE, f0_seed=F0_SEED,
                                    q=0.975, heldout_max=3, plant_len=12))
def dump():
    res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1)
def stop(why):
    res['decision'] = dict(stopped=True, reason=why); dump(); print('STOP:', why, flush=True); sys.exit(0)
def wall(label, done):
    if time.time() - T0 > WALL: res['partial'] = dict(label=label, done=done); stop(f'wall clock exceeded in {label} after {done}')
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def place_(v):
    p = 0
    while v % 10 == 0: v //= 10; p += 1
    return p
def cp95(k, n):
    from scipy.stats import beta
    return [float(beta.ppf(0.025, k, n - k + 1)) if k > 0 else 0.0, float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0]

SO = '/tmp/k116_wlcs.so'; subprocess.run(['gcc', '-O3', '-shared', '-fPIC', '-o', SO, 'tools/k016_wlcs.c'], check=True)
lib = ctypes.CDLL(SO); dp = ctypes.POINTER(ctypes.c_double); ip = ctypes.POINTER(ctypes.c_int); lp = ctypes.POINTER(ctypes.c_longlong)

# ---------------- K016 engine, verbatim (only wrapped so N, M, W and the rng are per corpus) ----------------
def runs(s):
    b = np.flatnonzero(np.diff(s) != 0) + 1; return np.split(s, b)
def nz(s): return s[s > 0]
class Engine:
    def __init__(self, seqs, rng):
        self.seqs, self.rng = seqs, rng; self.RUNS = [runs(s) for s in seqs]; self.N = len(seqs); self.M = self.N * (self.N - 1) // 2
        freq = Counter(int(x) for s in seqs for x in s if x > 0); tot = sum(freq.values())
        self.W = {v: -math.log2(n / tot) for v, n in freq.items()}; self.WMAX = max(self.W.values())
    def runperm(self, k):
        r = self.RUNS[k]; o = self.rng.permutation(len(r)); return np.concatenate([r[i] for i in o])
    def scores(self, S):
        N, M, W = self.N, self.M, self.W
        S = [nz(s) for s in S]; L = np.array([len(s) for s in S], np.int32); off = np.concatenate([[0], np.cumsum(L)[:-1]]).astype(np.int32)
        v = np.concatenate(S).astype(np.int64); w = np.array([W.get(int(x), self.WMAX) for x in v], np.float64); out = np.zeros(M)
        lib.wlcs_all(N, off.ctypes.data_as(ip), L.ctypes.data_as(ip), v.ctypes.data_as(lp), w.ctypes.data_as(dp), out.ctypes.data_as(dp))
        tw = np.array([w[o:o + l].sum() for o, l in zip(off, L)]); a, b = np.triu_indices(N, 1)
        return out, out / np.sqrt(tw[a] * tw[b])
    def pidx(self, a, b):
        N = self.N; a, b = min(a, b), max(a, b); return a * N - a * (a + 1) // 2 + (b - a - 1)
    def thresholds(self, n, label):
        m1, m2 = [], []
        for r in range(n):
            s1, s2 = self.scores([self.runperm(k) for k in range(self.N)]); m1.append(float(s1.max())); m2.append(float(s2.max()))
            if r % 20 == 19 or r == n - 1: print(label, r + 1, round(time.time() - T0, 1), flush=True)
            wall(label, r + 1)
        return float(np.quantile(m1, 0.975)), float(np.quantile(m2, 0.975)), m1, m2
    def heldout(self, n, T1, T2, label):
        flags, nd = [], []
        for r in range(n):
            s1, s2 = self.scores([self.runperm(k) for k in range(self.N)]); d = (s1 > T1) | (s2 > T2); flags.append(bool(d.any())); nd.append(int(d.sum()))
            if r % 20 == 19 or r == n - 1: print(label, r + 1, sum(flags), round(time.time() - T0, 1), flush=True)
            wall(label, r + 1)
        return flags, nd
    def plants(self, n, T1, T2, label):
        rng, N = self.rng, self.N; rec = []
        for t in range(n):
            Sx = [self.runperm(k) for k in range(N)]
            while True:
                a, b = (int(x) for x in rng.choice(N, 2, replace=False)); A, B = nz(Sx[a]), nz(Sx[b])
                if len(A) >= 12 and len(B) >= 24: break
            i = int(rng.integers(0, len(A) - 11)); j = int(rng.integers(0, len(B) - 23)); B = B.copy(); B[j:j + 24:2] = A[i:i + 12]
            Sx[b] = B; Sx[a] = A
            s1, s2 = self.scores(Sx); p = self.pidx(a, b); rec.append(bool(s1[p] > T1 or s2[p] > T2))
            if t % 25 == 24 or t == n - 1: print(label, t + 1, sum(rec), round(time.time() - T0, 1), flush=True)
            wall(label, t + 1)
        return rec

def okr_load():  # K016 loader verbatim (duplicates removed, K007 R5 cords masked to 0, >= 10 non-zero)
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
def kfg_r5(knots):  # K072 KFG port of the K007/K008 R5 rule, verbatim from tools/k073_kfg_cross_khipu.py (as K115)
    cls = []
    for j, t in enumerate(str(knots or '').split(';')):
        m = CLU.match(t.strip())
        if not m: continue
        typ, pos, v = m.group(2), float(m.group(3)), int(m.group(4))
        if v == 0 or typ[0] not in 'SLE': continue
        cls.append((pos, j, place_(v) if typ[0] == 'S' else 0))
    s = [p for _, _, p in sorted(cls)]
    return len(s) >= 2 and not all(a > b for a, b in zip(s, s[1:]))
def kfg_load():  # K073 loader verbatim (as K115)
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

def pair_info(E, ids, s1, s2, T1, T2, x, y):
    pos = {k: i for i, k in enumerate(ids)}
    if x not in pos or y not in pos: return 'not in analysed set'
    p = E.pidx(pos[x], pos[y]); return dict(S1=float(s1[p]), S2=float(s2[p]), discovery=bool(s1[p] > T1 or s2[p] > T2))
def close(a, b, rel=1e-12): return a == b or abs(a - b) <= rel * max(abs(a), abs(b))

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
    ids, seqs, meta, nr5 = okr_load(); E = Engine(seqs, np.random.default_rng(F0_SEED))   # one rng, K016's draw order
    T1, T2, m1, m2 = E.thresholds(100, 'thr'); flags, _ = E.heldout(20, T1, T2, 'hold'); calA = sum(flags) / 20
    power = float(np.mean(E.plants(50, T1, T2, 'plant'))); s1, s2 = E.scores(seqs); hit = np.flatnonzero((s1 > T1) | (s2 > T2))
    AI, BI = np.triu_indices(E.N, 1)
    rows = sorted([dict(a=meta[ids[AI[p]]]['okr'] + ' ' + meta[ids[AI[p]]]['inv'], b=meta[ids[BI[p]]]['okr'] + ' ' + meta[ids[BI[p]]]['inv'],
                        S1=float(s1[p]), S2=float(s2[p]), by=('S1' if s1[p] > T1 else '') + ('S2' if s2[p] > T2 else '')) for p in hit], key=lambda r: -r['S1'])
    ctrl = {k: pair_info(E, ids, s1, s2, T1, T2, *v) for k, v in CTRL_OKR.items()}; known = {k: pair_info(E, ids, s1, s2, T1, T2, *v) for k, v in KNOWN_OKR.items()}
    pub = json.load(open('analysis/k016_results.json')); ps = pub['summary']
    def pi_eq(a, b): return a['discovery'] == b['discovery'] and close(a['S1'], b['S1']) and close(a['S2'], b['S2'])
    checks = dict(N=E.N == ps['N'], M=E.M == ps['M'], T1=close(T1, ps['T1']), T2=close(T2, ps['T2']), heldout_any=calA == ps['heldout_any'],
                  calibrated=bool(calA <= 0.15) == ps['calibrated'], power=power == ps['power_gapped12'],
                  controls={k: pi_eq(ctrl[k], ps['controls'][k]) for k in ps['controls']}, known={k: pi_eq(known[k], ps['known_pairs'][k]) for k in ps['known_pairs']},
                  real_discoveries=len(rows) == ps['real_discoveries'],
                  real_rows=len(rows) == len(pub['discoveries']) and all(r['a'] == q['a'] and r['b'] == q['b'] and r['by'] == q['by'] and close(r['S1'], q['S1'])
                                                                         and close(r['S2'], q['S2']) for r, q in zip(rows, pub['discoveries'])))
    flat = [v for k, v in checks.items() if k not in ('controls', 'known')] + list(checks['controls'].values()) + list(checks['known'].values())
    res['F0'] = dict(pass_=all(flat), n_checks=len(flat), n_true=sum(flat), checks=checks,
                     got=dict(N=E.N, M=E.M, T1=T1, T2=T2, heldout_any=calA, power_gapped12=power, controls=ctrl, known_pairs=known, real=rows),
                     bit_identical=dict(T1=T1 == ps['T1'], T2=T2 == ps['T2']), n_R5=nr5)
    dump(); print(json.dumps({k: v for k, v in res['F0'].items() if k != 'got'}, indent=1)); sys.exit(0)

if sha(KFG_DB) != KFG_SHA: stop('G0 KFG hash')
if sha(OKR_DB) != OKR_SHA: stop('G0 OKR hash')
ids, seqs, meta, nr5 = kfg_load()
if SMOKE:
    r0 = np.random.default_rng(1); seqs = [r0.permutation(s) for s in seqs]
res['corpus'] = dict(n_khipus=len(meta), n_eligible=len(seqs), n_R5_masked=nr5, M=len(seqs) * (len(seqs) - 1) // 2,
                     controls_eligible={k: bool(p[0] in ids and p[1] in ids) for k, p in CTRL_KFG.items()},
                     known_eligible={k: bool(p[0] in ids and p[1] in ids) for k, p in KNOWN_KFG.items()}, lead_eligible=bool(LEAD[0] in ids and LEAD[1] in ids))
if STAGE in ('gates', 'smoke'):
    T1, T2, m1, m2 = Engine(seqs, np.random.default_rng(SEEDS['thresholds'])).thresholds(NTH, 'thr')
    flags, nd = Engine(seqs, np.random.default_rng(SEEDS['heldout'])).heldout(NHO, T1, T2, 'hold')
    rec = Engine(seqs, np.random.default_rng(SEEDS['plants'])).plants(NPL, T1, T2, 'plant')
    res['gates'] = dict(T1=T1, T2=T2, null_max_S1=m1, null_max_S2=m2, heldout_any=int(sum(flags)), heldout_n=NHO, heldout_rate=sum(flags) / NHO,
                        calibrated=bool(sum(flags) <= 3), heldout_discoveries=nd, plants_hit=int(sum(rec)), plants_n=NPL, power=sum(rec) / NPL,
                        power_cp95=cp95(int(sum(rec)), NPL), plant_hits=rec)
    print(json.dumps({k: v for k, v in res['gates'].items() if k not in ('null_max_S1', 'null_max_S2', 'plant_hits')}))
    if not SMOKE: dump(); sys.exit(0)
G = res['gates'] if SMOKE else json.load(open('analysis/k116_gates.json'))['gates']
if STAGE in ('size', 'smoke'):
    flags, nd = Engine(seqs, np.random.default_rng(SEEDS['size'])).heldout(NSIZE, G['T1'], G['T2'], 'size'); k = int(sum(flags)); ci = cp95(k, NSIZE)
    res['size'] = dict(n=NSIZE, any=k, rate=k / NSIZE, cp95=ci, discoveries=nd, SIZE_DISAGREE=(bool(ci[0] > 0.15) if G['calibrated'] else bool(ci[1] < 0.15)))
    print(json.dumps({k_: v for k_, v in res['size'].items() if k_ != 'discoveries'}))
    if not SMOKE: dump(); sys.exit(0)
if STAGE in ('power', 'smoke'):
    rec = Engine(seqs, np.random.default_rng(SEEDS['power'])).plants(NPOW, G['T1'], G['T2'], 'power'); k = int(sum(rec))
    res['power'] = dict(n=NPOW, hits=k, power=k / NPOW, cp95=cp95(k, NPOW), plant_hits=rec)
    print(json.dumps({k_: v for k_, v in res['power'].items() if k_ != 'plant_hits'}))
    if not SMOKE: dump(); sys.exit(0)
if SMOKE: dump(); sys.exit(0)

# real: observed S1/S2 vs the gate thresholds (no random numbers)
T1, T2 = G['T1'], G['T2']; E = Engine(seqs, None); s1, s2 = E.scores(seqs); hit = np.flatnonzero((s1 > T1) | (s2 > T2)); AI, BI = np.triu_indices(E.N, 1)
rows = sorted([dict(a=ids[AI[p]], a_alias=meta.get(ids[AI[p]], {}).get('aliases', ''), b=ids[BI[p]], b_alias=meta.get(ids[BI[p]], {}).get('aliases', ''),
                    S1=float(s1[p]), S2=float(s2[p]), by=('S1' if s1[p] > T1 else '') + ('S2' if s2[p] > T2 else '')) for p in hit], key=lambda r: -r['S1'])
ctrl = {k: pair_info(E, ids, s1, s2, T1, T2, *v) for k, v in CTRL_KFG.items()}; known = {k: pair_info(E, ids, s1, s2, T1, T2, *v) for k, v in KNOWN_KFG.items()}
lead = pair_info(E, ids, s1, s2, T1, T2, *LEAD)
pos = {k: i for i, k in enumerate(ids)}
def rank(x, y, arr):
    if x not in pos or y not in pos: return None
    v = arr[E.pidx(pos[x], pos[y])]; return int((arr > v).sum()) + 1
res['real'] = dict(N=E.N, M=E.M, T1=T1, T2=T2, calibrated=G['calibrated'], real_discoveries=len(rows), discoveries=rows, controls=ctrl,
                   control_rank_S1={k: rank(*v, s1) for k, v in CTRL_KFG.items()}, control_rank_S2={k: rank(*v, s2) for k, v in CTRL_KFG.items()},
                   known_pairs=known, lead=lead, lead_rank_S1=rank(*LEAD, s1),
                   accepted=bool(G['calibrated'] and any(isinstance(v, dict) and v['discovery'] for v in ctrl.values())))
dump(); print(json.dumps({k: v for k, v in res['real'].items() if k != 'discoveries'}, indent=1)); [print(r) for r in rows]
