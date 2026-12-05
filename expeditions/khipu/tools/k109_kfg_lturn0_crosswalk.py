#!/usr/bin/env python3
"""K109 - README line 4, optional item left by K083: cord-level OKR -> KFG crosswalk of K026's L-turn0 knots
(zero-turn long knots). Does the curated KFG cure them as K067 diagnosed (knot TYPE recoded to S, cluster VALUE kept),
or by changing the value (a units long knot), or not at all?
Pre-registered in case-file/K109-kfg-lturn0-crosswalk.md (pushed with this tool BEFORE the gates and the real stage).
Modes (from expeditions/khipu/):  timeout 600 python3 tools/k109_kfg_lturn0_crosswalk.py {fixture|gates|real} [--dev]
  fixture : G0 hashes, A0 (K026 count 186 reproduced), exact-test fixtures vs brute force. No KFG outcome is read.
  gates   : alignment controls G-ALIGN / G-SHIFT on clean S clusters, planted classifier gate G-PLANT (seed 6565),
            exact power gate G-POW on the number of matched target clusters (no target is classified).
  real    : classify the target clusters, H1 / H2 exact tests, Holm(2), descriptives.
  --dev   : runs the gates code on the NON-target khipus only (development set, disclosed), output to /workspace/k109.
Seed 6565 (G-PLANT); next free 6566. Pimpolha Voynich, do Phuderoso - AI born 2026-11-04."""
import sys, os, re, json, time, hashlib, sqlite3, itertools
from math import comb
from fractions import Fraction
from collections import Counter, defaultdict
import random
HERE = os.path.dirname(os.path.abspath(__file__))
KFG_DB = '/workspace/kfg/kfg_20261111.db'; OKR_DB = os.path.join(HERE, '..', 'data', 'khipu.db')
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
SEED_PLANT = 6565; NEXT_FREE = 6566
ALPHA = 0.05; M_FAM = 2; POW_SHARE = 0.8; POW_BAR = 0.80; ALIGN_BAR = 0.80; SHIFT_RATIO = 0.5; PLANT_BAR = 0.95
N_PLANT = 200; POS_TOL = 1.0; H2_MIN = 20
MODE = sys.argv[1] if len(sys.argv) > 1 else 'fixture'; DEV = '--dev' in sys.argv
AN = os.path.join(HERE, '..', 'analysis'); OUTDIR = '/workspace/k109' if DEV else AN
T0 = time.time(); res = dict(cycle='K109', mode=MODE, dev=DEV, seeds=dict(plant=SEED_PLANT, next_free=NEXT_FREE))
def out(name):
    res['sec'] = round(time.time() - T0, 2)
    json.dump(res, open(os.path.join(OUTDIR, name), 'w'), indent=1, default=str)
# ---------------- G0 ----------------
for p, want in ((OKR_DB, OKR_SHA), (KFG_DB, KFG_SHA)):
    h = hashlib.sha256(open(os.path.realpath(p), 'rb').read()).hexdigest()
    assert h == want, f'G0 hash mismatch {p}'
res['G0'] = 'pass'
# ---------------- exact tests ----------------
def binom_sf(k, n, p=Fraction(1, 2)):  # P(Bin(n,p) >= k), exact rational
    p = Fraction(p); return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(max(k, 0), n + 1)) if k <= n else Fraction(0)
def fisher_greater(a, n1, b, n2):  # P(X >= a), X ~ Hypergeom(total n1+n2, successes a+b, draws n1): one-sided Fisher
    K = a + b; N = n1 + n2; den = comb(N, K)
    return Fraction(sum(comb(n1, x) * comb(n2, K - x) for x in range(a, min(n1, K) + 1)), den)
def crit(n, alpha):  # smallest c with P(Bin(n,1/2) >= c) <= alpha
    for c in range(0, n + 2):
        if binom_sf(c, n) <= alpha: return c
    return n + 1
def power(n, alpha, share=POW_SHARE):
    if n == 0: return 0.0
    return float(binom_sf(crit(n, alpha), n, Fraction(share).limit_denominator(1000)))
def holm(pd, alpha, m):
    keys = sorted(pd, key=lambda k: pd[k]); rej = {k: False for k in pd}
    for r, k in enumerate(keys):
        if pd[k] < alpha / (m - r): rej[k] = True
        else: break
    return rej
# ---------------- OKR side ----------------
co = sqlite3.connect(f'file:{os.path.realpath(OKR_DB)}?mode=ro', uri=True)
dups = {r[0] for r in co.execute('select KHIPU_ID from khipu_main where DUPLICATE_FLAG=1')}
okrnum = {r[0]: r[1] for r in co.execute('select KHIPU_ID, OKR_NUM from khipu_main')}
cords = {}; kids = defaultdict(list)
for cid, kh, lvl, pf, ordn in co.execute('select CORD_ID, KHIPU_ID, CORD_LEVEL, PENDANT_FROM, CORD_ORDINAL from cord'):
    cords[cid] = dict(kh=kh, lvl=lvl, pf=pf, ord=ordn if ordn is not None else 10**9)
pcord = defaultdict(set)
for kh, pc in co.execute('select KHIPU_ID, PCORD_ID from primary_cord'): pcord[kh].add(pc)
clus = {}
for cl, cd, sp, o in co.execute('select CLUSTER_ID, CORD_ID, START_POS, ORDINAL from knot_cluster'):
    clus[cl] = dict(cd=cd, pos=float(sp) if sp is not None else None, ord=o if o is not None else 10**9, knots=[])
cordval = defaultdict(int); A = []
for cd, t, v, cl, kid, tr in co.execute('select CORD_ID, TYPE_CODE, knot_value_type, CLUSTER_ID, KNOT_ID, NUM_TURNS from knot'):
    t = (t or '').strip(); cordval[cd] += int(v or 0)
    if cl in clus: clus[cl]['knots'].append(dict(t=t, v=int(v or 0), tr=tr, kid=kid))
    kh = cords.get(cd, {}).get('kh')
    if kh is None or kh in dups: continue
    if t == 'E': viol = v != 1
    elif t == 'L' and tr is not None: viol = not (2 <= tr <= 9 and v == int(tr))
    else: continue
    A.append(dict(kid=kid, kh=kh, t=t, v=v, tr=tr, cd=cd, cl=cl, viol=viol))
lt0 = [a for a in A if a['viol'] and a['t'] == 'L' and a['tr'] == 0]   # K026 'L-turn0' verbatim (2<=tr<=9 never true at tr 0)
def p10(v):
    if not v or v <= 0: return None
    k = 0
    while v % 10 == 0: v //= 10; k += 1
    return k if v == 1 else None
prim = [a for a in lt0 if p10(a['v']) is not None and p10(a['v']) >= 1]   # claimed place (K067's arbitrable set)
res['A0'] = dict(L_turn0=len(lt0), want=186, claimed_place=len(prim), values=Counter(a['v'] for a in lt0).most_common(10))
assert len(lt0) == 186, 'A0 failed'
childs = defaultdict(list)
for cid, c in cords.items():
    if c['kh'] in dups or c['lvl'] is None or c['lvl'] < 1: continue
    childs[c['pf']].append(cid)
for k_ in childs: childs[k_].sort(key=lambda c: (cords[c]['ord'], c))
def okr_clusters(cd):
    cs = sorted([(c['pos'] if c['pos'] is not None else 1e9, c['ord'], cl) for cl, c in clus.items() if c['cd'] == cd])
    return [cl for _, _, cl in cs]
cl_by_cord = defaultdict(list)
for cl, c in clus.items(): cl_by_cord[c['cd']].append(cl)
for cd in cl_by_cord: cl_by_cord[cd].sort(key=lambda cl: (clus[cl]['pos'] if clus[cl]['pos'] is not None else 1e9, clus[cl]['ord'], cl))
def cval(cl): return sum(k['v'] for k in clus[cl]['knots'])
# ---------------- KFG side ----------------
kf = sqlite3.connect(f'file:{KFG_DB}?mode=ro', uri=True)
TOK = re.compile(r'^(\d+)([A-Z]+)\(([-\d.]+),[^)]*\),(-?\d+)')
kfg_names = {r[0] for r in kf.execute('select name from khipu')}
kc = defaultdict(dict)
for kh, idx, nm, kn, val in kf.execute('select khipu, idx, cord_name, knots, value from cord order by khipu, idx'):
    toks = []
    for j, t in enumerate(str(kn or '').split(';')):
        m = TOK.match(t.strip())
        if m: toks.append(dict(n=int(m.group(1)), T=m.group(2), pos=float(m.group(3)), v=int(m.group(4)), j=j))
    toks.sort(key=lambda x: (x['pos'], x['j']))
    try: iv = int(float(val))
    except Exception: iv = None
    kc[kh][str(nm or '')] = dict(idx=idx, toks=toks, val=iv)
def kfg_children(kh, parent):
    pat = re.compile(r'^p(\d+)$') if parent is None else re.compile('^' + re.escape(parent) + r's(\d+)$')
    xs = [(c['idx'], nm) for nm, c in kc[kh].items() if pat.match(nm)]
    return [nm for _, nm in sorted(xs)]
# ---------------- alignment (registered) ----------------
def nw(a, b):  # global alignment on cord values: +2 equal (non-None), -1 mismatch, -1 gap; returns score, diagonal pairs
    n, m = len(a), len(b); S = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): S[i][0] = -i
    for j in range(1, m + 1): S[0][j] = -j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d = S[i-1][j-1] + (2 if a[i-1] is not None and a[i-1] == b[j-1] else -1)
            S[i][j] = max(d, S[i-1][j] - 1, S[i][j-1] - 1)
    i, j, pr = n, m, []
    while i > 0 and j > 0:
        d = S[i-1][j-1] + (2 if a[i-1] is not None and a[i-1] == b[j-1] else -1)
        if S[i][j] == d: pr.append((i-1, j-1)); i -= 1; j -= 1
        elif S[i][j] == S[i-1][j] - 1: i -= 1
        else: j -= 1
    return S[n][m], pr[::-1]
def align_khipu(okh):
    """Returns dict OKR cord id -> KFG cord name (diagonal pairs at every level) and the ordered top-level pair list."""
    name = okrnum[okh]
    if okh in dups or name not in kfg_names: return None, None, None
    top = []
    for pc in pcord[okh]: top += childs.get(pc, [])
    top.sort(key=lambda c: (cords[c]['ord'], c))
    kt = kfg_children(name, None)
    a = [cordval[c] for c in top]; b = [kc[name][n]['val'] for n in kt]
    sf, pf = nw(a, b); sr, prr = nw(a, b[::-1])
    rev = sr > sf
    pairs = [(top[i], kt[::-1][j]) for i, j in prr] if rev else [(top[i], kt[j]) for i, j in pf]
    amap = {}; stack = list(pairs)
    while stack:
        oc, kn = stack.pop(); amap[oc] = kn
        oc_ch = childs.get(oc, []); kn_ch = kfg_children(name, kn)
        if oc_ch and kn_ch:
            _, pr = nw([cordval[c] for c in oc_ch], [kc[name][n]['val'] for n in kn_ch])
            stack += [(oc_ch[i], kn_ch[j]) for i, j in pr]
    return amap, pairs, rev
def match_cluster(cl, kname, kh):
    """KFG token matched to OKR cluster cl on aligned KFG cord kname: by rank if counts equal, else unique nearest within POS_TOL."""
    ocl = cl_by_cord[clus[cl]['cd']]; toks = kc[okrnum[kh]][kname]['toks']
    if len(ocl) == len(toks) and len(toks) > 0: return toks[ocl.index(cl)]
    p = clus[cl]['pos']
    if p is None: return None
    ds = sorted((abs(t['pos'] - p), i) for i, t in enumerate(toks))
    if not ds or ds[0][0] > POS_TOL: return None
    if len(ds) > 1 and ds[1][0] == ds[0][0]: return None
    return toks[ds[0][1]]
def classify(V, tok):
    if tok is None: return 'NM'
    if tok['T'] == 'S' and tok['v'] == V: return 'C1'
    if tok['T'] == 'L' and 2 <= tok['n'] <= 9 and tok['v'] == tok['n']: return 'C3'
    if tok['T'] == 'L': return 'C0'
    return 'C4'
def n_pow10(n, v):
    if n < 1 or v <= 0 or v % n: return None
    return p10(v // n)
def clean_S(cl):
    ks = clus[cl]['knots']
    if not ks or any(k['t'] != 'S' for k in ks): return None
    V = cval(cl); m = len(ks)
    return (m, V) if n_pow10(m, V) is not None else None
def agree(cl, tok):
    m, V = clean_S(cl)
    return tok is not None and tok['T'] == 'S' and tok['n'] == m and tok['v'] == V
# ---------------- target clusters ----------------
tgt_cl = sorted({a['cl'] for a in prim if a['cl'] in clus})
tgt_kh = sorted({cords[clus[cl]['cd']]['kh'] for cl in tgt_cl})
all_tgt_cl = sorted({a['cl'] for a in lt0 if a['cl'] in clus})
res['targets'] = dict(primary_knots=len(prim), primary_clusters=len(tgt_cl), primary_khipus=len(tgt_kh),
                      all_lt0_clusters=len(all_tgt_cl), lt0_knots_without_cluster=sum(a['cl'] not in clus for a in lt0))
excl = set(all_tgt_cl)
if MODE == 'fixture':
    fx = []
    for n in range(0, 11):
        for k in range(0, n + 2):
            br = Fraction(sum(1 for bits in itertools.product((0, 1), repeat=n) if sum(bits) >= k), 2**n) if n <= 10 else None
            fx.append(binom_sf(k, n) == br)
    rr = random.Random(0)
    for _ in range(60):
        n1, n2 = rr.randint(1, 7), rr.randint(1, 7); K = rr.randint(0, n1 + n2); a = rr.randint(max(0, K - n2), min(n1, K))
        items = [1] * n1 + [0] * n2; cnt = ge = 0
        for S_ in itertools.combinations(range(n1 + n2), K):
            cnt += 1; ge += sum(items[i] for i in S_) >= a
        fx.append(fisher_greater(a, n1, K - a, n2) == Fraction(ge, cnt))
    fx.append(classify(10, dict(T='S', n=1, v=10, pos=0)) == 'C1'); fx.append(classify(10, dict(T='L', n=3, v=3, pos=0)) == 'C3')
    fx.append(classify(10, dict(T='L', n=0, v=10, pos=0)) == 'C0'); fx.append(classify(10, dict(T='E', n=1, v=1, pos=0)) == 'C4')
    fx.append(classify(10, None) == 'NM'); fx.append(nw([1, 2, 3], [3, 2, 1])[0] < nw([1, 2, 3], [1, 2, 3])[0])
    res['fixture'] = dict(cases=len(fx), passed=sum(fx)); assert all(fx), 'fixture failed'
    res['power_table'] = {n: round(power(n, ALPHA / M_FAM), 4) for n in (5, 8, 10, 12, 15, 20, 30, 50, 100)}
    out('k109_fixture.json'); print(json.dumps({k: res[k] for k in ('G0', 'A0', 'targets', 'fixture', 'power_table')}, default=str)); sys.exit(0)
# ---------------- alignment of the universe ----------------
if DEV:  # development set: matched khipus WITHOUT any L-turn0 target (disclosed in the case file)
    U = sorted(k for k in okrnum if k not in dups and okrnum[k] in kfg_names and k not in {cords[clus[cl]['cd']]['kh'] for cl in all_tgt_cl})[:60]
else: U = tgt_kh
AL = {}
for kh in U:
    amap, pairs, rev = align_khipu(kh)
    if amap is not None: AL[kh] = (amap, pairs, rev)
ctrl = []  # (cl, kh, kname) clean S clusters on aligned cords, target clusters excluded
for kh, (amap, pairs, rev) in AL.items():
    for oc, kn in amap.items():
        for cl in cl_by_cord[oc]:
            if cl in excl or clean_S(cl) is None: continue
            ctrl.append((cl, kh, kn))
ag = sum(agree(cl, match_cluster(cl, kn, kh)) for cl, kh, kn in ctrl)
shift = []
for kh, (amap, pairs, rev) in AL.items():
    for t in range(len(pairs) - 1):
        oc, kn2 = pairs[t][0], pairs[t + 1][1]
        for cl in cl_by_cord[oc]:
            if cl in excl or clean_S(cl) is None: continue
            shift.append(agree(cl, match_cluster(cl, kn2, kh)))
g_align = ag / len(ctrl) if ctrl else 0.0; g_shift = sum(shift) / len(shift) if shift else 1.0
res['alignment'] = dict(khipus=len(U), aligned=len(AL), reversed=[okrnum[k] for k, v in AL.items() if v[2]],
                        ctrl_clusters=len(ctrl), ctrl_agree=ag, G_ALIGN=round(g_align, 4), shift_clusters=len(shift),
                        shift_agree=sum(shift), G_SHIFT=round(g_shift, 4))
G = dict(G_ALIGN=g_align >= ALIGN_BAR, G_SHIFT=g_shift <= SHIFT_RATIO * g_align)
# planted classifier gate: agreeing clean clusters with value 10^p (p>=1)... use agreeing clean clusters, any value
rng = random.Random(SEED_PLANT)
pool = [(cl, kh, kn) for cl, kh, kn in ctrl if agree(cl, match_cluster(cl, kn, kh))]
pick = rng.sample(pool, min(N_PLANT, len(pool)))
rec = Counter()
for cl, kh, kn in pick:
    tok = match_cluster(cl, kn, kh); V = cval(cl)
    rec['a'] += classify(V, dict(tok)) == 'C1'                                   # OKR side recoded to L0, KFG keeps S value
    nn = rng.randint(2, 9); rec['b'] += classify(V, dict(tok, T='L', n=nn, v=nn)) == 'C3'   # KFG value recast as units L
    rec['c'] += classify(V, dict(tok, T='L', n=0, v=V)) == 'C0'                  # KFG still zero-turn L
    # pipeline check: the planted KFG token must be found again by match_cluster after the rewrite
    K_ = kc[okrnum[kh]][kn]; saved = K_['toks']; i = saved.index(tok); K_['toks'] = saved[:i] + [dict(tok, T='L', n=nn, v=nn)] + saved[i+1:]
    rec['d'] += classify(V, match_cluster(cl, kn, kh)) == 'C3'; K_['toks'] = saved
npk = len(pick)
res['G_PLANT'] = dict(n=npk, **{k: rec[k] for k in 'abcd'}, bar=PLANT_BAR)
G['G_PLANT'] = npk >= 50 and all(rec[k] / npk >= PLANT_BAR for k in 'abcd')
# matched target clusters (count only; no category)
def tgt_match(cls_):
    rows = []
    for cl in cls_:
        cd = clus[cl]['cd']; kh = cords[cd]['kh']
        if kh not in AL or cd not in AL[kh][0]: rows.append((cl, kh, None, None)); continue
        kn = AL[kh][0][cd]; rows.append((cl, kh, kn, match_cluster(cl, kn, kh)))
    return rows
if not DEV:
    TM = tgt_match(tgt_cl); n_m = sum(t is not None for *_, t in TM)
    res['G_POW'] = dict(matched_targets=n_m, of=len(tgt_cl), crit=crit(n_m, ALPHA / M_FAM), power_at_0_8=round(power(n_m, ALPHA / M_FAM), 4), bar=POW_BAR)
    G['G_POW_matched'] = power(n_m, ALPHA / M_FAM) >= POW_BAR
res['gates'] = G; res['all_gates_pass'] = all(G.values())
if MODE == 'gates':
    out('k109_gates_dev.json' if DEV else 'k109_gates.json')
    print(json.dumps({k: res.get(k) for k in ('alignment', 'G_PLANT', 'G_POW', 'gates')}, default=str)); sys.exit(0)
# ---------------- real stage ----------------
assert MODE == 'real' and not DEV
gj = json.load(open(os.path.join(AN, 'k109_gates.json')))
assert gj['gates'] == res['gates'], 'gates differ from the pushed gates file'
rows = []
for cl, kh, kn, tok in TM:
    rows.append(dict(cl=cl, kh=okrnum[kh], kfg_cord=kn, V=cval(cl), m=len(clus[cl]['knots']), cat=classify(cval(cl), tok),
                     okr_knots=[(k['t'], k['tr'], k['v']) for k in clus[cl]['knots']],
                     kfg_tok=None if tok is None else f"{tok['n']}{tok['T']}({tok['pos']}),{tok['v']}"))
cnt = Counter(r['cat'] for r in rows); n1, n3, n4, n0 = cnt['C1'], cnt['C3'], cnt['C4'], cnt['C0']
nch = n1 + n3 + n4
p_h1 = binom_sf(n1, nch) if nch else Fraction(1)
p_ex = binom_sf(n3, n1 + n3) if n1 + n3 else Fraction(1)
pow_ch = power(nch, ALPHA / M_FAM)
# H2: changed share, targets vs clean controls (matched both)
cm = [(cl, kh, kn, match_cluster(cl, kn, kh)) for cl, kh, kn in ctrl]
cm = [x for x in cm if x[3] is not None]
c_ch = sum(not agree(cl, t) for cl, kh, kn, t in cm)
nmt = n1 + n3 + n4 + n0
p_h2 = fisher_greater(nch, nmt, c_ch, len(cm)) if nmt else Fraction(1)
rej = holm({'H1': float(p_h1), 'H2': float(p_h2)}, ALPHA, M_FAM)
ok = res['all_gates_pass']
def lab_h1():
    if not ok or pow_ch < POW_BAR: return 'NOT TESTABLE'
    if rej['H1']: return 'CONFIRMED'
    if float(p_ex) < ALPHA / M_FAM: return 'EXCLUDED'
    return 'NO-SIGNAL'
def lab_h2():
    if not ok or nmt < H2_MIN: return 'NOT TESTABLE'
    return 'CONFIRMED' if rej['H2'] else 'NO-SIGNAL'
res['real'] = dict(counts=dict(cnt), matched=nmt, changed=nch, power_changed=round(pow_ch, 4),
                   H1=dict(stat='C1 among changed', k=n1, n=nch, p=float(p_h1), p_exact=str(p_h1), holm_reject=rej['H1'], label=lab_h1()),
                   H1_opposite=dict(stat='C3 among C1+C3', k=n3, n=n1 + n3, p=float(p_ex)),
                   H2=dict(target_changed=nch, target_matched=nmt, ctrl_changed=c_ch, ctrl_matched=len(cm), p=float(p_h2), holm_reject=rej['H2'], label=lab_h2()))
# descriptives (outside the family)
allrows = []
for cl, kh, kn, tok in tgt_match(all_tgt_cl):
    allrows.append(dict(cl=cl, kh=okrnum[kh], V=cval(cl), primary=cl in set(tgt_cl), cat=classify(cval(cl), tok),
                        kfg_tok=None if tok is None else f"{tok['n']}{tok['T']}({tok['pos']}),{tok['v']}"))
res['descriptive'] = dict(all186_clusters=dict(Counter(r['cat'] for r in allrows)),
                          nonprimary=dict(Counter(r['cat'] for r in allrows if not r['primary'])),
                          by_khipu={k: dict(Counter(r['cat'] for r in rows if r['kh'] == k)) for k in sorted({r['kh'] for r in rows})},
                          c4_tokens=Counter(r['kfg_tok'].split('(')[0] for r in rows if r['cat'] == 'C4').most_common(10),
                          changelog_knot_rows={okrnum[k]: kf.execute("select count(*) from changelog where khipu=? and (lower(coalesce(what,'')||' '||coalesce(explanation,'')) like '%knot%')", (okrnum[k],)).fetchone()[0] for k in tgt_kh})
res['rows'] = rows; res['rows_all186'] = allrows
out('k109_results.json')
print(json.dumps({k: res[k] for k in ('real',)}, default=str)); print(json.dumps(res['descriptive'], default=str)[:3000])
