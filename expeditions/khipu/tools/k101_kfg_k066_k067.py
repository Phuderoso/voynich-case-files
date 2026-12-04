#!/usr/bin/env python3
"""K101 - KFG re-audit step 30 (README line 9): K066 (sum context of the K065 L1 segment KH0143.KH0591) and K067 (height / order
arbitration of K026's odd long knots) re-run on Khipu Field Guide data. Pre-registered in case-file/K101-kfg-k066-k067.md BEFORE any
KFG statistic, gate or p-value of K066/K067 was computed.
ENGINES ARE THE PUBLISHED SOURCE, EXECUTED VERBATIM: the K066 engine = tools/k066_l1_sum_context.py from '# ---- K001 sum relations'
to the end; the K067 engine = tools/k067_height_arbitration.py from '# G0 fixture' to the end. Only declared literal substitutions are
made (seed numbers; nothing else), each asserted to occur the expected number of times; sha256 of every executed segment is recorded.
Only the DATA LAYER is new (KFG). Header constants (R, NF, NP, RH2, ALPHA, KMAX, NMIN, ACC, FAM) are set by this harness.
  K066 KFG data: K094 pendant loader (p# in pendant order, kfg_r5 -> 0; AST-imported kfg_r5 / place_ from K094), khipus with >= 10
    nonzero pendants; K066's collapse / find / wF AST-imported; rarity counts over the KFG corpus (K066 data-section lines verbatim).
  K067 KFG data: KFG tokens 'nT(pos,dir),v' (K083 TOK regex); flagged families by K083's K026-on-KFG classification (A0-KFG must give
    L-shift 262, L-turn0 14, E-type 38 = analysis/k083_results.json, else EXCLUDED); level = 1 + number of 's' in p#s#...; p#m# cords
    out; height = pos (> 0); order key (pos, token index); 'below' = another token with value > 0 later on the same cord;
    U = one L token with 2..9 turns and value = turns, or one E token n = 1, value 1; P_c = one S token, 1..9 knots, value n x 10^c, c >= 1.
    Claimed place: L-shift and E-type n_pow10(n, v) (K083); L-turn0 p10(v) (K067). vote / calib / poibin_tail AST-imported from K067.
Modes (from expeditions/khipu):
  fixture - hashes; F0 harness checks on the OKR (K066 and K067 engines fed their own verbatim OKR data sections with their own seeds
            must reproduce analysis/k066_results.json and analysis/k067_results.json exactly, bar runtime_s); KFG L1 segment location;
            A0-KFG counts and scope (no K066 T, no K067 vote/score, no gate on KFG).
  a0      - tools/k066 and tools/k067 re-run UNCHANGED on the OKR in a scratch dir must reproduce the published JSON (bar runtime_s).
  all     - fixture checks + the registered KFG runs + labels.
Seeds: K066-KFG reference / FPR / power / H2 6538 / 6539 / 6540 / 6541; K067-KFG M1 set A / set B / M2 set B / set A 6542 / 6543 / 6544 /
6545 (K067's [seed, family] spawning unchanged). Next free 6546.
Pimpolha Voynich, do Phuderoso - AI born 2026-11-04"""
import sqlite3, sys, os, json, time, math, hashlib, itertools, ast, re, shutil, subprocess
import numpy as np
from collections import defaultdict, Counter
T0 = time.time(); MODE = sys.argv[1] if len(sys.argv) > 1 else 'fixture'
OKR_DB = '/workspace/khipu/khipu.db'; OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
KFG_DB = '/workspace/kfg/kfg_20261111.db'; KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
S66 = {6409: 6538, 6410: 6539, 6411: 6540, 6412: 6541}; S67 = {6413: 6542, 6414: 6543, 6415: 6544, 6416: 6545}; NEXT_FREE = 6546
NF_KFG = 1000          # K066 G1 FPR draws on KFG (house rule: >= 1 000 draws); K066 used 200 (first 200 reported beside it)
R67_KFG = 1000         # K067 gate trials per plant set on KFG (house rule); K067 used 200
K083_COUNTS = {'L-shift': 262, 'L-turn0': 14, 'E-type': 38}
OUT = 'analysis/k101_results.json'; FX_OUT = 'analysis/k101_fixture.json'; A0_OUT = 'analysis/k101_a0.json'
def log(*a): print(*a, round(time.time() - T0, 1), flush=True)
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def strip_rt(x): return {k: v for k, v in x.items() if k != 'runtime_s'}
def rt(x): return json.loads(json.dumps(x, default=str))

# ---------------- A0: published tools unchanged on the OKR ----------------
if MODE == 'a0':
    d = '/tmp/k101_a0'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/analysis'); os.makedirs(d + '/tools')
    res = {}; logf = open('analysis/k101_a0_run.log', 'w')
    for t, j in (('k066_l1_sum_context.py', 'k066_results.json'), ('k067_height_arbitration.py', 'k067_results.json')):
        shutil.copy('tools/' + t, d + '/tools/')
        subprocess.run(['timeout', '300', 'python3', 'tools/' + t, OKR_DB, 'analysis/' + j], cwd=d, check=True, stdout=logf, stderr=subprocess.STDOUT)
        A = json.load(open(d + '/analysis/' + j)); P = json.load(open('analysis/' + j))
        res[j] = dict(equal_except_runtime=strip_rt(A) == strip_rt(P), tool_sha256=hashlib.sha256(open('tools/' + t, 'rb').read()).hexdigest())
    res['pass'] = all(v['equal_except_runtime'] for v in res.values()); res['seconds'] = round(time.time() - T0, 1)
    json.dump(res, open(A0_OUT, 'w'), indent=1); print(json.dumps(res)); sys.exit(0 if res['pass'] else 1)

# ---------------- verbatim sources ----------------
def extract(path, names):
    src = open(path).read(); tree = ast.parse(src); out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names: out[node.name] = ast.get_source_segment(src, node)
    miss = [n for n in names if n not in out]
    if miss: sys.exit(f'verbatim import failed {path}: {miss}')
    return '\n\n'.join(out[n] for n in names)
def segment(path, start, end=None):
    L = open(path).read().split('\n'); i = next(k for k, l in enumerate(L) if l.startswith(start))
    j = len(L) if end is None else next(k for k, l in enumerate(L) if l.startswith(end))
    return '\n'.join(L[i:j]) + '\n'
def subst(src, table, expect):
    for a, b in table.items():
        n = len(re.findall(r'(?<!\d)%d(?!\d)' % a, src))
        if n != expect[a]: sys.exit(f'substitution count {a}: {n} != {expect[a]}')
        src = re.sub(r'(?<!\d)%d(?!\d)' % a, str(b), src)
    return src
K66 = 'tools/k066_l1_sum_context.py'; K67 = 'tools/k067_height_arbitration.py'
ENG66 = segment(K66, '# ---- K001 sum relations'); DATA66_OKR = segment(K66, '# ---- data: K064', '# ---- K001 sum relations')
ENG67 = segment(K67, '# G0 fixture'); DATA67_OKR = segment(K67, 'c = sqlite3.connect', '# G0 fixture')
F66 = extract(K66, ['collapse', 'wF', 'find']); F67 = extract(K67, ['p10', 'vote', 'calib', 'poibin_tail'])
F94 = extract('tools/k094_kfg_k065_rescue_family.py', ['place_', 'kfg_r5'])
F83 = extract('tools/k083_kfg_k007_k026_decoding.py', ['place', 'n_pow10', 'viol_E', 'viol_L'])
ENG66_KFG = subst(ENG66, S66, {6409: 2, 6410: 2, 6411: 2, 6412: 1}); ENG67_KFG = subst(ENG67, S67, {6413: 1, 6414: 1, 6415: 1, 6416: 1})
HASHES = dict(k066_engine=sha(ENG66), k066_engine_kfg=sha(ENG66_KFG), k066_okr_data=sha(DATA66_OKR), k066_funcs=sha(F66),
              k067_engine=sha(ENG67), k067_engine_kfg=sha(ENG67_KFG), k067_okr_data=sha(DATA67_OKR), k067_funcs=sha(F67),
              k094_r5=sha(F94), k083_classifier=sha(F83))
res = dict(cycle='K101', mode=MODE, hashes=HASHES, seeds=dict(k066=S66, k067=S67, next_free=NEXT_FREE), NF_KFG=NF_KFG, R67_KFG=R67_KFG)
def dump(p=OUT): res['secs'] = round(time.time() - T0, 1); json.dump(res, open(p, 'w'), indent=1, default=str)
G0 = dict(okr_sha_ok=hashlib.sha256(open(OKR_DB, 'rb').read()).hexdigest() == OKR_SHA,
          kfg_sha_ok=hashlib.sha256(open(KFG_DB, 'rb').read()).hexdigest() == KFG_SHA)
res['G0_hashes'] = G0
if not all(G0.values()): res['stopped'] = 'hash mismatch'; dump(); sys.exit(1)
def base_ns(**kw):
    ns = dict(np=np, json=json, sys=sys, time=time, math=math, hashlib=hashlib, os=os, itertools=itertools, sqlite3=sqlite3,
              defaultdict=defaultdict, Counter=Counter, t0=time.time(), log=lambda *a: None, SMOKE=False)
    ns.update(kw); return ns

# ---------------- K066 harness ----------------
def k066_okr(out):
    ns = base_ns(ALPHA=0.05, KMAX=12, R=5000, NF=200, NP=200, RH2=5000, OUT=out,
                 c=sqlite3.connect('file:' + OKR_DB + '?mode=ro', uri=True))
    exec(DATA66_OKR, ns); exec(ENG66, ns); return ns
def k066_kfg_data(ns):
    ns['re'] = re; ns['CLU'] = re.compile(r'^(\d+)([A-Z]+)\(([-\d.]+),[^)]*\),(-?\d+)$')   # K094 line verbatim
    exec(F94, ns); exec(F66, ns)
    kc = sqlite3.connect('file:' + KFG_DB + '?mode=ro', uri=True); PEN = re.compile(r'^p(\d+)$'); pend = defaultdict(list)
    for khn, nm, v, kn in kc.execute('select khipu, cord_name, value, knots from cord order by khipu, idx'):   # K094 loader
        m = PEN.match(str(nm or ''))
        if not m: continue
        try: x = int(float(v)) if v not in (None, '') else 0
        except Exception: x = 0
        pend[khn].append((int(m.group(1)), 0 if ns['kfg_r5'](kn) else x))
    kh = {khn: np.array([x for _, x in sorted(L)], np.int64) for khn, L in pend.items()}
    ids = sorted(k for k, v in kh.items() if (v > 0).sum() >= 10); seqs = [kh[k] for k in ids]
    cs = [ns['collapse'](s) for s in seqs]
    cntF = Counter(int(v) for s in cs for v in s if v > 0); NTF = sum(cntF.values()); VF = len(cntF); DENF = NTF + VF + 1   # K066 lines
    okr2k = {k: i for i, k in enumerate(ids)}
    ns.update(kh_all=kh, ids=ids, seqs=seqs, cs=cs, cntF=cntF, NTF=NTF, VF=VF, DENF=DENF, okr2k=okr2k)
    A, B = seqs[okr2k['KH0143']], seqs[okr2k['KH0591']]; ns.update(A=A, B=B)
    loc = {}
    for nm_, s_, pat in (('KH0143', A, [226, 115, 124, 200, 161]), ('KH0591', B, [226, 115, 124, 357, 161])):
        h = [i for i in range(len(s_) - 4) if s_[i:i + 5].tolist() == pat]; loc[nm_] = dict(n=len(s_), hits=h)
    ok = all(len(v['hits']) == 1 for v in loc.values())
    if ok:
        ia, ib = loc['KH0143']['hits'][0], loc['KH0591']['hits'][0]
        ns.update(ia=ia, ib=ib, SA=list(range(ia, ia + 5)), SB=list(range(ib, ib + 5)))
        for nm_, s_, i_ in (('KH0143', A, ia), ('KH0591', B, ib)): loc[nm_]['window'] = s_[max(i_ - 6, 0):i_ + 8].tolist()
    return ok, loc, len(ids)

# ---------------- K067 harness ----------------
FAM = ('L-shift', 'L-turn0', 'E-type')
def k067_okr(out):
    ns = base_ns(R=200, ALPHA=0.05, NMIN=5, ACC=0.90, FAM=FAM, OUT=out); ns['sys'] = type('S', (), {'argv': ['x', OKR_DB], 'exit': staticmethod(sys.exit)})
    exec(DATA67_OKR, ns); exec(ENG67, ns); return ns
TOK = re.compile(r'^(\d+)([A-Z]+)\(([-\d.]+),[^)]*\),(-?\d+)')   # K083 verbatim
LEV = re.compile(r'^p\d+((?:s\d+)*)$')
def k067_kfg_data(ns):
    exec(F67, ns); exec(F83, ns); p10, n_pow10, viol_E, viol_L = ns['p10'], ns['n_pow10'], ns['viol_E'], ns['viol_L']
    kc = sqlite3.connect('file:' + KFG_DB + '?mode=ro', uri=True)
    meta = {r[0]: (r[0] + ' ' + (r[1] or '')).strip() for r in kc.execute('select name, aliases from khipu')}
    cords = []
    for kh, idx, nm, kn in kc.execute('select khipu, idx, cord_name, knots from cord order by khipu, idx'):
        toks = []
        for j, t in enumerate(str(kn or '').split(';')):
            t = t.strip(); m = TOK.match(t) if t else None
            if not m: continue
            toks.append(dict(kh=kh, cord=(kh, idx), name=str(nm or ''), j=j, n=int(m.group(1)), t=m.group(2), pos=float(m.group(3)), v=int(m.group(4))))
        sle = [x for x in toks if x['t'] in ('S', 'L', 'E')]
        if sle:   # K083: 'last' among S/L/E tokens by (pos, j)
            mx = max((x['pos'], x['j']) for x in sle)
            for x in sle: x['last'] = (x['pos'], x['j']) == mx
        mm = LEV.match(str(nm or '')); lev = 1 + mm.group(1).count('s') if mm else None
        for x in toks: x['lev'] = lev
        cords.append(toks)
    # K083 K026-H2 classification on KFG tokens (verbatim logic), restricted to the three K067 families
    cat = {}; A0 = Counter()
    for toks in cords:
        for x in toks:
            if x['t'] not in ('L', 'E'): continue
            n, v = x['n'], x['v']; bad = viol_E(n, v) if x['t'] == 'E' else viol_L(n, v)
            if not bad: continue
            f = claimed = None
            if x['t'] == 'E':
                pp = n_pow10(n, v) if n >= 1 else None
                if not (n == 0 or v == 0) and pp is not None and pp >= 1 and not x['last']: f, claimed = 'E-type', pp
            else:
                if 2 <= n <= 9:
                    pp = n_pow10(n, v)
                    if v != 0 and pp is not None and pp >= 1: f, claimed = 'L-shift', pp
                elif n == 0: f, claimed = 'L-turn0', p10(v)
            if f: A0[f] += 1; cat[id(x)] = (f, claimed)
    A0 = dict(A0)
    def clean_place(x):
        if x['t'] == 'L' and 2 <= x['n'] <= 9 and x['v'] == x['n']: return 0
        if x['t'] == 'E' and x['n'] == 1 and x['v'] == 1: return 0
        if x['t'] == 'S' and 1 <= x['n'] <= 9:
            q = n_pow10(x['n'], x['v'])
            if q is not None and q >= 1: return q
        return None
    def below(x, toks): return int(any(y['v'] > 0 and (y['pos'], y['j']) > (x['pos'], x['j']) for y in toks if y is not x))
    ref = defaultdict(list); ref2 = defaultdict(list); FL = defaultdict(list); FL2 = defaultdict(list); scope = Counter(); tid = 0
    for toks in cords:
        for x in toks:
            tid += 1; usable = x['lev'] is not None and x['pos'] > 0
            if id(x) in cat:
                f, claimed = cat[id(x)]
                if claimed is None: scope[f + ' unscorable value (not a power of ten)'] += 1; continue
                if claimed == 0: scope[f + ' claimed place is units (value 1): position cannot arbitrate'] += 1; continue
                if not usable: scope[f + ' no height / marker cord'] += 1; continue
                s = (x['kh'], x['lev'], claimed); FL[f].append((s, x['pos'], tid)); FL2[f].append((s, below(x, toks), tid)); continue
            q = clean_place(x) if usable else None
            if q is not None: ref[(x['kh'], x['lev'], q)].append(x['pos']); ref2[(x['kh'], x['lev'], q)].append(below(x, toks))
    ns.update(meta=meta, A0=A0, ref=ref, ref2=ref2, FL=FL, FL2=FL2, scope=scope)
    return A0, dict(scope), {f: len(FL[f]) for f in FAM}

# ---------------- fixture (F0 on the OKR; KFG inputs only) ----------------
os.makedirs('/tmp/k101', exist_ok=True)
log('F0: K066 harness on OKR (seeds 6409-6412)')
ns = k066_okr('/tmp/k101/f0_k066.json'); a = json.load(open('/tmp/k101/f0_k066.json')); p = json.load(open('analysis/k066_results.json'))
F0_66 = strip_rt(a) == strip_rt(p)
log('F0: K067 harness on OKR (seeds 6413-6416)')
ns = k067_okr('/tmp/k101/f0_k067.json'); a = json.load(open('/tmp/k101/f0_k067.json')); p = json.load(open('analysis/k067_results.json'))
F0_67 = strip_rt(a) == strip_rt(p)
ns66 = base_ns(ALPHA=0.05, KMAX=12, R=5000, NF=NF_KFG, NP=200, RH2=5000, OUT='/tmp/k101/k066_kfg.json')
seg_ok, seg_loc, n_ids = k066_kfg_data(ns66)
ns67 = base_ns(R=R67_KFG, ALPHA=0.05, NMIN=5, ACC=0.90, FAM=FAM, OUT='/tmp/k101/k067_kfg.json')
A0K, scopeK, nFL = k067_kfg_data(ns67)
res['fixture'] = dict(F0_k066_harness_reproduces_published=F0_66, F0_k067_harness_reproduces_published=F0_67,
                      k066_kfg=dict(n_khipus_ge10_nonzero=n_ids, L1_segment_found_once_each=seg_ok, location=seg_loc),
                      k067_kfg=dict(A0_counts=A0K, A0_expected_K083=K083_COUNTS, A0_pass=A0K == K083_COUNTS, scope_losses=scopeK,
                                    n_flagged_with_height=nFL))
log('fixture', json.dumps(res['fixture']))
if MODE == 'fixture': dump(FX_OUT); sys.exit(0 if (F0_66 and F0_67 and A0K == K083_COUNTS) else 1)
if not (F0_66 and F0_67): res['stopped'] = 'F0 harness check failed: EXCLUDED'; dump(); sys.exit(1)
a0 = json.load(open(A0_OUT))
if not a0['pass']: res['stopped'] = 'A0 failed: EXCLUDED'; dump(); sys.exit(1)

# ---------------- registered KFG run: K066 ----------------
OKR66 = json.load(open('analysis/k066_results.json')); OKR67 = json.load(open('analysis/k067_results.json'))
lab = {}
if not seg_ok:
    res['K066'] = dict(verdict_kfg='NOT TESTABLE (L1 segment not found exactly once on KFG)'); lab['K066 H1'] = 'NOT TESTABLE'
else:
    exec(ENG66_KFG, ns66); K = json.load(open('/tmp/k101/k066_kfg.json'))
    ref_ = ns66['ref']; pv = ns66['pval']; fp = ns66['fp']
    size_exact = float(np.mean([pv(t) <= 0.05 for t in ref_]))
    K['G1']['share_first_200'] = float(np.mean([q <= 0.05 for q in fp[:200]])); K['G1']['exact_size_on_stored_null'] = size_exact
    K['G1']['bar'] = 0.10; K['G2']['bar'] = 0.80
    v = K['H1']['verdict']
    lab['K066 H1'] = {'NOT SUPPORTED': 'REPLICATED', 'SUPPORTED': 'CORRECTED', 'NOT TESTABLE': 'NOT TESTABLE', 'EXCLUDED': 'EXCLUDED'}[v]
    res['K066'] = dict(kfg=K, okr=dict(T_obs=OKR66['H1']['T_obs'], p=OKR66['H1']['p'], verdict=OKR66['H1']['verdict'],
                       G1=OKR66['G1']['share'], G2=OKR66['G2']['power'], H2_p=OKR66['H2_exploratory']['p']), verdict_kfg=v, label=lab['K066 H1'])
    log('K066 KFG', v, K['H1'].get('T_obs'), K['H1'].get('p'), 'G1', K['G1']['share'], 'G2', K['G2']['power'])

# ---------------- registered KFG run: K067 ----------------
if A0K != K083_COUNTS:
    res['K067'] = dict(stopped='A0-KFG counts differ from K083: EXCLUDED')
    for f in FAM:
        for m in ('M1', 'M2'): lab[f'K067 {f} {m}'] = 'EXCLUDED'
else:
    exec(ENG67_KFG, ns67); K7 = json.load(open('/tmp/k101/k067_kfg.json'))
    def core(v): return v.split(' (')[0]
    rows = {}
    for f in FAM:
        for m, key in (('M1', 'results'), ('M2', 'results_M2')):
            vo = OKR67[key][f]['verdict']; vk = K7[key][f]['verdict']; co, ck = core(vo), core(vk)
            if 'FPR gate failed' in vk: L = 'EXCLUDED'
            elif co == ck: L = 'REPLICATED'
            elif 'SAYS' in co and ck == 'NOT TESTABLE': L = 'NOT TESTABLE'
            elif 'SAYS' in co: L = 'CORRECTED'
            elif ck in ('NOT TESTABLE', 'NOT APPLICABLE'): L = 'REPLICATED'
            else: L = 'CHANGED'
            rows[f'{f} {m}'] = dict(okr=vo, kfg=vk, label=L); lab[f'K067 {f} {m}'] = L
    # disclosed sensitivity (borrowed from Kryptos c253 leave-one-out): drop the khipu with most flagged clusters, recompute p (no gates)
    loo = {}
    sc, sc2, refK, ref2K, metaK = ns67['score'], ns67['score2'], ns67['ref'], ns67['ref2'], ns67['meta']
    for f in FAM:
        it = ns67['read_items'][f]
        if len(it) >= 5:
            top = Counter(s[0] for s, h in it).most_common(1)[0][0]; it2 = [(s, h) for s, h in it if s[0] != top]
            if len(it2) >= 5:
                Ur = {s: refK[(s[0], s[1], 0)] for s, h in it2}; Pr = {s: refK[s] for s, h in it2}; vu, vc, pc, pu = sc(it2, Ur, Pr)
                loo[f + ' M1'] = dict(dropped=metaK.get(top, top), n=len(it2), V_units=vu, V_claimed=vc, p_c=pc, p_u=pu)
            else: loo[f + ' M1'] = dict(dropped=metaK.get(top, top), n=len(it2), note='fewer than 5 left')
        it = ns67['read2'][f]
        if len(it) >= 5:
            top = Counter(s[0] for s, b in it).most_common(1)[0][0]; it2 = [(s, b) for s, b in it if s[0] != top]
            if len(it2) >= 5:
                Ur = {s: ref2K[(s[0], s[1], 0)] for s, b in it2}; Pr = {s: ref2K.get(s, []) for s, b in it2}; nb, nl, p2u, p2c, nc = sc2(it2, Ur, Pr)
                loo[f + ' M2'] = dict(dropped=metaK.get(top, top), n=len(it2), below=nb, lowest=nl, p2_u=p2u, p2_c=p2c, n_with_Pc=nc)
            else: loo[f + ' M2'] = dict(dropped=metaK.get(top, top), n=len(it2), note='fewer than 5 left')
    res['K067'] = dict(kfg=K7, rows=rows, leave_largest_khipu_out=loo)
    log('K067 KFG', json.dumps(rows))
# disclosed flag: Holm over all K101 primary p-values (K066 p + every K067 computed p), family alpha 0.05
P = []
if 'K066' in res and 'kfg' in res['K066'] and 'p' in res['K066']['kfg']['H1']: P.append(('K066 H1', res['K066']['kfg']['H1']['p']))
if 'kfg' in res.get('K067', {}):
    for f in FAM:
        r1 = res['K067']['kfg']['results'][f]; r2 = res['K067']['kfg']['results_M2'][f]
        for k_ in ('p_c', 'p_u'):
            if r1.get(k_) is not None: P.append((f'K067 {f} M1 {k_}', r1[k_]))
        for k_ in ('p2_u', 'p2_c'):
            if r2.get(k_) is not None: P.append((f'K067 {f} M2 {k_}', r2[k_]))
P.sort(key=lambda x: x[1]); m = len(P); hol = {}; run = 0.0
for i, (k_, p_) in enumerate(P): run = max(run, min(1.0, (m - i) * p_)); hol[k_] = run
res['holm_all_flag'] = dict(m=m, adjusted=hol)
res['labels'] = lab; dump(); log('labels', json.dumps(lab)); log('wrote', OUT)
