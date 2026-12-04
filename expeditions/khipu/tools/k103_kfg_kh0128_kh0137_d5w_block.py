#!/usr/bin/env python3
"""K103 - KFG check left open by K099: do the D5w hits of KH0128 and KH0137 (the two new masked BH names of K099) sit inside
their shared K010 cross-khipu value block (KH0128 p40-p49 = KH0137 p41-p50, replicated on KFG in K073; khipulab joint-table row 19)?
Pre-registered in case-file/K103-kfg-kh0128-kh0137-d5w-block.md BEFORE any block-masked statistic, hit location, gate or p was computed.
Engine: the K054 functions IMPORTED VERBATIM (AST extraction, sha256 recorded; same names and hash as K099); kfg_r5 (+ place, CLU)
verbatim from tools/k080_kfg_k008_r5_mask.py. KFG pendants + CordGroups spans: the K099/K077 loader, restricted to the two khipus.
New code (declared): the block mask, the per-hit descriptive listing (hits_masked, checked against scores_w_masked), gates, labels.
Usage (from expeditions/khipu): python3 tools/k103_kfg_kh0128_kh0137_d5w_block.py {fixture|gates KHxxxx|real|labels}
Seeds: 6552 (gates; per-khipu streams spawned from it), 6553 (real); next free 6554. Checkpoint analysis/k103_checkpoint.json."""
import sqlite3, sys, json, time, os, re, glob, hashlib, zipfile, ast
import numpy as np, xml.etree.ElementTree as ET
from collections import defaultdict
from math import sqrt
from scipy.stats import binom, beta
T0 = time.time(); MODE = sys.argv[1] if len(sys.argv) > 1 else 'fixture'
KFG_DB = '/workspace/kfg/kfg_20261111.db'; XLSX = '/workspace/kfg/xlsx'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
CK = 'analysis/k103_checkpoint.json'; OUT = 'analysis/k103_results.json'; FIX = 'analysis/k103_fixture.json'
SEED_G, SEED_R, NEXT_FREE = 6552, 6553, 6554
K = 10000; Q = 0.05; CHUNK = 1000; MINP = 10; M_PLANT = 6; NG = 200
BAR = 0.0026066350710900474          # K099 masked BH bar (analysis/k099_results.json summary.bh_bar), fixed in advance
BLOCK = {'KH0128': (40, 49), 'KH0137': (41, 50)}   # pendant numbers, inclusive (K010 / K073 / joint-table row 19)
BLOCK_VALUES = [40, 9, 57, 30, 56, 80, 21, 8, 22, 12]
K099_REF = {'KH0128': dict(stat=23.292600269079315, p=0.0010998900109989002, n_r5=7),
            'KH0137': dict(stat=4.477121254719663, p=0.0018998100189981002, n_r5=1)}

def extract(path, names):
    src = open(path).read(); tree = ast.parse(src); out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names: out[node.name] = ast.get_source_segment(src, node)
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names:
            out[node.targets[0].id] = ast.get_source_segment(src, node)
    missing = [n for n in names if n not in out]
    if missing: sys.exit(f'verbatim import failed {path}: {missing}')
    return [out[n] for n in names]
K054_NAMES = ['valid_masks', 'scores_w', 'scores_w_masked', 'colrank_p', 'minp_pooled_detail', 'permmask', 'null_scores_masked',
              'masked_p', 'bh', 'group_ranges', '_fill', 'plant_within_m_masked']
K080_NAMES = ['place', 'CLU', 'kfg_r5']
_valid_cache = {}
eng_src = extract('tools/k054_multinumber_k036_f1.py', K054_NAMES); r5_src = extract('tools/k080_kfg_k008_r5_mask.py', K080_NAMES)
for s in eng_src + r5_src: exec(s, globals())
IMPORT_SHA = dict(k054_engine=hashlib.sha256('\n\n'.join(eng_src).encode()).hexdigest(),
                  k080_r5=hashlib.sha256('\n\n'.join(r5_src).encode()).hexdigest())
K099_IMPORT_SHA = dict(k054_engine='31dcb6f009e6dbe413245474688cfd2028a919b370011c9836abae095bb20e61',
                       k080_r5='cf8b6bf2581843cd4d211963bd73e54b1a72576636da3cede8e70eebd5ad5d48')

# ---------------- KFG data (K099 loader, restricted to the two khipus) ----------------
if hashlib.sha256(open(KFG_DB, 'rb').read()).hexdigest() != KFG_SHA: sys.exit('KFG hash mismatch')
k = sqlite3.connect(KFG_DB); sha = dict(k.execute('select name, sha256 from khipu'))
PEN = re.compile(r'^p(\d+)$'); pend = defaultdict(list)
for khn, nm, v, kn in k.execute('select khipu, cord_name, value, knots from cord order by khipu, idx'):
    if khn not in BLOCK: continue
    m = PEN.match(str(nm or ''))
    if not m: continue
    try: x = int(float(v)) if v not in (None, '') else 0
    except Exception: x = 0
    pend[khn].append((int(m.group(1)), x, kfg_r5(kn)))
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
GRP = re.compile(r'^[\d.]+cm group of (\d+) pendants \((\d+)-(\d+)\)'); ONE = re.compile(r'^[\d.]+cm 1 \((\d+)\)')
def sheet_strings(f, name):
    z = zipfile.ZipFile(f); wb = ET.fromstring(z.read('xl/workbook.xml'))
    i = [s.get('name') for s in wb.iter(NS + 'sheet')].index(name) + 1
    ss = [''.join(x.text or '' for x in si.iter(NS + 't')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si')] if 'xl/sharedStrings.xml' in z.namelist() else []
    out = []
    for cc in ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).iter(NS + 'c'):
        vv = cc.find(NS + 'v')
        if cc.get('t') == 's' and vv is not None: out.append(ss[int(vv.text)])
        elif cc.get('t') == 'inlineStr': out.append(''.join(x.text or '' for x in cc.iter(NS + 't')))
        elif vv is not None: out.append(vv.text)
    return out
D = {}
for khn in BLOCK:
    f = f'{XLSX}/{khn}.xlsx'
    if hashlib.sha256(open(f, 'rb').read()).hexdigest() != sha.get(khn): sys.exit(f'xlsx hash mismatch {khn}')
    spans = []
    for s in sheet_strings(f, 'CordGroups'):
        m = GRP.match(s)
        if m: spans.append((int(m.group(2)), int(m.group(3))))
        else:
            m = ONE.match(s)
            if m: spans.append((int(m.group(1)), int(m.group(1))))
    L = pend[khn]; n = len(L)
    assert [p for p, _, _ in L] == list(range(1, n + 1)) and [p for a, b in spans for p in range(a, b + 1)] == list(range(1, n + 1)), khn
    v = np.array([x for _, x, _ in L], np.int64); g = np.empty(n, np.int32)
    for gi, (a, b) in enumerate(spans): g[a - 1:b] = gi
    r5 = np.array([r for _, _, r in L], bool)
    blk = np.zeros(n, bool); a, b = BLOCK[khn]; blk[a - 1:b] = True
    D[khn] = dict(v=v, g=g, r5=r5, blk=blk, bad=r5 | blk, spans=spans)

# ---------------- declared new code: per-hit listing (mirrors scores_w_masked; checked against it) ----------------
def hits_masked(v, gids, bad):
    n = len(v); P = np.concatenate([[0], np.cumsum(v)]); NZ = np.concatenate([[0], np.cumsum(v > 0)]); BD = np.concatenate([[0], np.cumsum(bad)])
    vr, vl = valid_masks(gids); out = []
    for kk in range(2, 13):
        for i in range(n):
            if not (v[i] >= 10 and not bad[i]): continue
            if i + kk < n and vr[kk][i] and BD[i + kk + 1] - BD[i + 1] == 0 and P[i + kk + 1] - P[i + 1] == v[i] and NZ[i + kk + 1] - NZ[i + 1] >= 2:
                out.append(dict(k=kk, target=i + 1, side='right', window=[i + 2, i + kk + 1], value=int(v[i]), w=float(np.log10(v[i]))))
            if i - kk >= 0 and vl[kk][i] and BD[i] - BD[i - kk] == 0 and P[i] - P[i - kk] == v[i] and NZ[i] - NZ[i - kk] >= 2:
                out.append(dict(k=kk, target=i + 1, side='left', window=[i - kk + 1, i], value=int(v[i]), w=float(np.log10(v[i]))))
    return out
def hit_weight(hs):
    # scores_w_masked counts a target once per k (hk is OR over sides); reproduce that
    seen = {}
    for h in hs: seen[(h['k'], h['target'])] = h['w']
    return sum(seen.values())

def dump(obj, path): obj['secs'] = round(time.time() - T0, 1); json.dump(obj, open(path, 'w'), indent=1, default=str)

# ---------------- fixture (no block-masked statistic, no hit location) ----------------
fx = dict(imports=IMPORT_SHA, imports_eq_k099=IMPORT_SHA == K099_IMPORT_SHA, khipus={})
for khn, d in D.items():
    a, b = BLOCK[khn]; st = float(scores_w_masked(d['v'][None], d['g'], d['r5']).sum())
    blk_groups = sorted(set(int(x) for x in d['g'][a - 1:b]))
    fx['khipus'][khn] = dict(n_pend=len(d['v']), n_r5=int(d['r5'].sum()), r5_in_block=int((d['r5'] & d['blk']).sum()),
        block_values_ok=d['v'][a - 1:b].tolist() == BLOCK_VALUES, block_groups=[list(d['spans'][gi]) for gi in blk_groups],
        r5_masked_stat=st, r5_masked_stat_eq_k099=bool(np.isclose(st, K099_REF[khn]['stat'])), n_r5_eq_k099=int(d['r5'].sum()) == K099_REF[khn]['n_r5'],
        hits_listing_weight_eq_stat=bool(np.isclose(hit_weight(hits_masked(d['v'], d['g'], d['r5'])), st)),
        n_unmasked_nz_outside_block=int(((d['v'] > 0) & ~d['bad']).sum()))
fx['pass'] = bool(fx['imports_eq_k099'] and all(x['block_values_ok'] and x['r5_masked_stat_eq_k099'] and x['n_r5_eq_k099'] and x['hits_listing_weight_eq_stat']
                  for x in fx['khipus'].values()))
if MODE == 'fixture': print('FIXTURE', json.dumps(fx)); dump(fx, FIX); sys.exit(0 if fx['pass'] else 1)
if not fx['pass']: sys.exit('fixture failed')
ck = json.load(open(CK)) if os.path.exists(CK) else {}
def save(): json.dump(ck, open(CK, 'w'), indent=1)

# ---------------- gates (block mask), one khipu per call ----------------
if MODE == 'gates':
    khn = sys.argv[2]; d = D[khn]; i = sorted(BLOCK).index(khn)
    rng = np.random.default_rng([SEED_G, i]); cal, pw, skipped = [], [], 0; ts = time.time()
    for j in range(NG):
        xs = permmask(rng, d['v'], d['bad'], 1)[0]; cal.append(masked_p(rng, xs, d['g'], d['bad'])[0])
        planted, specs = plant_within_m_masked(rng, d['v'], d['g'], d['bad'], M_PLANT)
        if planted is None: skipped += 1
        else: pw.append(masked_p(rng, planted, d['g'], d['bad'])[0])
        if (j + 1) % 25 == 0: print(khn, 'gates', j + 1, '/', NG, round(time.time() - ts, 1), 's', flush=True)
    cal, pw = np.asarray(cal), np.asarray(pw); c05 = int((cal <= 0.05).sum())
    G = dict(seed=[SEED_G, i], K=K, n=NG, fpr_count=c05, fpr=c05 / NG, fpr_binom_upper_tail=float(binom.sf(c05 - 1, NG, 0.05)),
             fpr_at_bar=int((cal <= BAR).sum()), plant_n=int(len(pw)), plant_skipped=skipped,
             power_at_bar=float(np.mean(pw <= BAR)) if len(pw) else None, power_at_05=float(np.mean(pw <= 0.05)) if len(pw) else None)
    G['G1'] = bool(G['fpr_binom_upper_tail'] >= 0.05)
    G['G2'] = bool(G['plant_n'] >= 100 and G['power_at_bar'] is not None and G['power_at_bar'] >= 0.50)
    G['seconds'] = round(time.time() - ts, 1); ck.setdefault('gates', {})[khn] = G; save(); print('GATES', khn, json.dumps(G)); sys.exit(0)

# ---------------- real (block-masked p, seed 6553) ----------------
if MODE == 'real':
    if set(ck.get('gates', {})) != set(BLOCK): sys.exit('run gates for both khipus first')
    rng = np.random.default_rng(SEED_R); R = {}
    for khn in sorted(BLOCK):
        d = D[khn]; p, cnt, denom, se, st = masked_p(rng, d['v'], d['g'], d['bad'])
        h_r5 = hits_masked(d['v'], d['g'], d['r5']); a, b = BLOCK[khn]
        def where(h):
            lo, hi = min(h['target'], h['window'][0]), max(h['target'], h['window'][1])
            if a <= lo and hi <= b: return 'inside'
            if hi < a or lo > b: return 'outside'
            return 'straddles'
        for h in h_r5: h['where'] = where(h)
        wt = {}
        for h in h_r5: wt[(h['k'], h['target'])] = (h['w'], h['where'])
        tot = sum(w for w, _ in wt.values())
        share = {c: sum(w for w, z in wt.values() if z == c) / tot if tot else None for c in ('inside', 'straddles', 'outside')}
        R[khn] = dict(p_block=p, cnt=cnt, denom=denom, se=se, stat_block_masked=st, stat_r5_masked=K099_REF[khn]['stat'],
                      p_k099=K099_REF[khn]['p'], hits_r5_masked=h_r5, weight_share=share,
                      hits_block_masked=hits_masked(d['v'], d['g'], d['bad']))
    ck['real'] = dict(seed=SEED_R, rows=R); save(); MODE = 'labels'

# ---------------- labels (pre-registered) ----------------
if MODE == 'labels':
    G, R = ck['gates'], ck['real']['rows']; out = dict(cycle='K103', fixture=fx, bar=BAR, gates=G, rows={}, seeds=dict(gates=SEED_G, real=SEED_R, next_free=NEXT_FREE))
    ps = {x: R[x]['p_block'] for x in sorted(R)}
    order = sorted(ps, key=ps.get); holm = {}; run = 0.0
    for r, x in enumerate(order): run = max(run, min(1.0, (len(order) - r) * ps[x])); holm[x] = run
    for x in sorted(R):
        g, r = G[x], R[x]; ntest = fx['khipus'][x]['n_unmasked_nz_outside_block']
        if ntest < MINP or not g['G1']: lab, vl = 'NOT TESTABLE', 'NOT TESTABLE'
        elif r['p_block'] <= BAR: lab, vl = 'SURVIVES OUTSIDE THE BLOCK', 'CONFIRMED'
        elif g['G2']: lab, vl = 'BLOCK-DEPENDENT', 'NO-SIGNAL'
        else: lab, vl = 'NOT TESTABLE (underpowered outside the block)', 'NOT TESTABLE'
        out['rows'][x] = dict(label=lab, verdicts_label=vl, p_block=r['p_block'], p_over_bar=r['p_block'] / BAR, holm2=holm[x],
                              stat_block_masked=r['stat_block_masked'], stat_r5_masked=r['stat_r5_masked'], weight_share=r['weight_share'],
                              n_hits_r5=len(r['hits_r5_masked']), n_hits_block=len(r['hits_block_masked']))
    out['real'] = R; dump(out, OUT); print('LABELS', json.dumps(out['rows']))
