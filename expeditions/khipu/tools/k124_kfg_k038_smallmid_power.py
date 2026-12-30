#!/usr/bin/env python3
"""K124 - KFG re-audit of K038 (fixed-K=10000 BH-level F1 power, small and mid, m in {2,3,4}).
Generated mechanically from tools/k038_fixedk_smallmid_power.py by tools/k124_make.py: K038 engine and
power loop unchanged; OKR loader replaced by the K123 KFG loader (verbatim); p-map and calibration
INHERITED from analysis/k123_main.json (K123, KFG fixed-K scan), not recomputed. Power seed 6621 only.
Usage: python3 tools/k124_kfg_k038_smallmid_power.py [--smoke]
"""
import sqlite3, sys, json, time, os
import numpy as np
from collections import defaultdict
from math import lgamma, log, exp, sqrt

t0 = time.time()
SMOKE = '--smoke' in sys.argv
K = 10000  # fixed; no adaptive cut (as K036)
Q = 0.05
CHUNK = 1000
SEEDS = dict(power=6621)  # next free 6622
MS = (2, 3, 4)
POWER_STRATA = ('small', 'mid')
WALL = 520
K036_JSON = 'analysis/k123_main.json'  # K123 KFG p-map/calibration
OUT = '/tmp/k124/k124_smoke.json' if SMOKE else 'analysis/k124_main.json'
os.makedirs('/tmp/k124', exist_ok=True)
CKPT = '/tmp/k124/ckpt_smoke.json' if SMOKE else '/tmp/k124/ckpt.json'


def stop_excluded(reason):
    res = dict(decision=dict(excluded=True, reason=reason, verdicts={s: 'excluded' for s in POWER_STRATA}),
               secs=round(time.time() - t0, 1))
    json.dump(res, open(OUT, 'w'), indent=1)
    print('EXCLUDED:', reason, flush=True)
    sys.exit(0)


# --- Rule 1: inherit K036 p-map and calibration, or stop ---
if not os.path.exists(K036_JSON):
    stop_excluded('k036_results.json missing')
try:
    k036 = json.load(open(K036_JSON))
except Exception as e:  # noqa
    stop_excluded(f'k036_results.json unreadable: {e}')
if k036.get('decision', {}).get('gate_F1') is not True:
    stop_excluded('K123 gate_F1 is not true')
k036_rows = k036.get('rows') or []
if not k036_rows:
    stop_excluded('K036 rows missing')

import glob, hashlib, re, zipfile
import xml.etree.ElementTree as ET
KFG_DB = '/workspace/kfg/kfg_20261111.db'
XLSX = '/workspace/kfg/xlsx'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def stop(why):
    stop_excluded(why)
# ---------------- KFG data (K077/K099/K119/K120/K121/K122 loader, no R5 mask) ----------------
if sha(KFG_DB) != KFG_SHA:
    stop('KFG hash mismatch')
k = sqlite3.connect(KFG_DB)
xsha = dict(k.execute('select name, sha256 from khipu'))
PEN = re.compile(r'^p(\d+)$')
pend = defaultdict(list)
for khn, nm, v, kn in k.execute('select khipu, cord_name, value, knots from cord order by khipu, idx'):
    m = PEN.match(str(nm or ''))
    if not m:
        continue
    try:
        x = int(float(v)) if v not in (None, '') else 0
    except Exception:
        x = 0
    pend[khn].append((int(m.group(1)), x))

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
GRP = re.compile(r'^[\d.]+cm group of (\d+) pendants \((\d+)-(\d+)\)')
ONE = re.compile(r'^[\d.]+cm 1 \((\d+)\)')

def sheet_strings(f, name):
    z = zipfile.ZipFile(f)
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    i = [s.get('name') for s in wb.iter(NS + 'sheet')].index(name) + 1
    ss = [''.join(x.text or '' for x in si.iter(NS + 't'))
          for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si')] if 'xl/sharedStrings.xml' in z.namelist() else []
    out = []
    for cc in ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).iter(NS + 'c'):
        vv = cc.find(NS + 'v')
        if cc.get('t') == 's' and vv is not None:
            out.append(ss[int(vv.text)])
        elif cc.get('t') == 'inlineStr':
            out.append(''.join(x.text or '' for x in cc.iter(NS + 't')))
        elif vv is not None:
            out.append(vv.text)
    return out

g0_bad, g1_bad, groups = [], [], {}
for f in sorted(glob.glob(f'{XLSX}/*.xlsx')):
    khn = f.split('/')[-1][:-5]
    if sha(f) != xsha.get(khn):
        g0_bad.append(khn)
        continue
    spans = []
    for s in sheet_strings(f, 'CordGroups'):
        m = GRP.match(s)
        if m:
            spans.append((int(m.group(2)), int(m.group(3))))
        else:
            m = ONE.match(s)
            if m:
                spans.append((int(m.group(1)), int(m.group(1))))
    L = pend.get(khn, [])
    n = len(L)
    if n and [p for p, _ in L] == list(range(1, n + 1)) and [p for a, b in spans for p in range(a, b + 1)] == list(range(1, n + 1)):
        groups[khn] = spans
    elif n:
        g1_bad.append(khn)

data = []
for khn in sorted(groups):
    spans = groups[khn]
    v = np.array([x for _, x in pend[khn]], np.int64)
    if (v > 0).sum() < 10:
        continue
    g = np.empty(len(v), np.int32)
    for gi, (a, b) in enumerate(spans):
        g[a - 1:b] = gi
    sizes = [b - a + 1 for a, b in spans]
    data.append((khn, v, g, sum(1 for s in sizes if s >= 4), len(sizes)))

names = {d[0]: (d[0], '') for d in data}

# Strata on the FULL eligible set (identical to K031-K036); smoke subsamples afterwards.
pop = [d for d in data if d[3] >= 2]
ps = np.array([len(d[1]) for d in pop])
t1, t2 = np.quantile(ps, [1 / 3, 2 / 3])
stratum = {}
for d in data:
    if d[3] < 2:
        stratum[d[0]] = 'S0'
    elif len(d[1]) <= t1:
        stratum[d[0]] = 'small'
    elif len(d[1]) <= t2:
        stratum[d[0]] = 'mid'
    else:
        stratum[d[0]] = 'large'
STRATA = ('S0', 'small', 'mid', 'large')
pop_ids = {d[0] for d in pop}

# Consistency check against K036 (same data, same strata) before using its p-map
k036_strata = {r['khipu_id']: r['stratum'] for r in k036_rows}
consistency = dict(
    n_eligible_match=len(data) == k036['corpus'].get('n_eligible'),
    n_pop_match=len(pop) == k036['corpus'].get('n_pop'),
    thirds_match=bool(np.allclose([t1, t2], k036['corpus'].get('thirds', [0, 0]))),
    strata_match=all(k036_strata.get(d[0]) == stratum[d[0]] for d in data) and len(k036_strata) == len(data),
)
if not all(consistency.values()):
    stop_excluded(f'data/strata do not match K123: {consistency}')

real_F1 = {r['khipu_id']: r['p_D5w'] for r in k036_rows if r['khipu_id'] in pop_ids}
if len(real_F1) != len(pop_ids):
    stop_excluded('K036 p-map does not cover pop')
cal = k036['calibration']
inherited_calibration = dict(
    source=K036_JSON + ' (K123, prereg 8d0a1f2, results 9b190ac); NOT recomputed in K124',
    gate_F1=k036['decision']['gate_F1'],
    fpr={s: cal['fpr'][s] for s in cal['fpr']},
    bh_hits_per_null_corpus=cal['bh_hits_per_null_corpus'],
    bh_gate_pass=cal['bh_gate_pass'],
    n_null_corpora=cal['n_null_corpora'],
    k036_seeds=k036['design']['seeds'],
    real_F1_hits=k036['real']['hits']['F1'],
    k036_power_large=k036['power']['large'],
    k036_m_star_large=k036['decision']['m_star_large'],
)

work = {s: [d for d in data if stratum[d[0]] == s] for s in POWER_STRATA}
if SMOKE:
    work = {s: work[s][::11] for s in POWER_STRATA}
# Interleave small and mid (data order) so a wall cap leaves both strata partially covered.
order = []
for i in range(max(len(work[s]) for s in POWER_STRATA)):
    for s in POWER_STRATA:
        if i < len(work[s]):
            order.append((s, work[s][i]))

print(json.dumps(dict(n_eligible=len(data), n_pop=len(pop), thirds=[float(t1), float(t2)],
                      counts={s: sum(1 for v in stratum.values() if v == s) for s in STRATA},
                      work={s: len(work[s]) for s in POWER_STRATA}, seeds=SEEDS, K=K, MS=MS,
                      consistency=consistency, smoke=SMOKE)), flush=True)

_valid_cache = {}


def valid_masks(gids):
    key = gids.tobytes()
    if key in _valid_cache:
        return _valid_cache[key]
    n = len(gids)
    vr, vl = [None] * 13, [None] * 13
    for k in range(2, 13):
        r = np.zeros(n, bool)
        l = np.zeros(n, bool)
        for i in range(n):
            if i + k < n:
                r[i] = bool(np.all(gids[i:i + k + 1] == gids[i]))
            if i - k >= 0:
                l[i] = bool(np.all(gids[i - k:i + 1] == gids[i]))
        vr[k], vl[k] = r, l
    _valid_cache[key] = (vr, vl)
    return vr, vl


def scores_w(V, gids):
    """D5w only (within-group), same formula as K033/K035 scores(..., within=True)."""
    B, n = V.shape
    P = np.zeros((B, n + 1), np.int64)
    P[:, 1:] = np.cumsum(V, 1)
    NZ = np.zeros((B, n + 1), np.int64)
    NZ[:, 1:] = np.cumsum(V > 0, 1)
    idx = np.arange(n)
    big = V >= 10
    w = np.where(big, np.log10(np.maximum(V.astype(np.float64), 1)), 0.0)
    W = np.zeros((B, 11))
    vr, vl = valid_masks(gids)
    for k in range(2, 13):
        hk = np.zeros((B, n), bool)
        i = idx[idx + k < n]
        i = i[vr[k][i]]
        if len(i):
            hk[:, i] |= ((P[:, i + k + 1] - P[:, i + 1]) == V[:, i]) & (
                (NZ[:, i + k + 1] - NZ[:, i + 1]) >= 2)
        i = idx[idx - k >= 0]
        i = i[vl[k][i]]
        if len(i):
            hk[:, i] |= ((P[:, i] - P[:, i - k]) == V[:, i]) & (
                (NZ[:, i] - NZ[:, i - k]) >= 2)
        hk &= big
        W[:, k - 2] = (w * hk).sum(1)
    return W


def colrank_p(N, x):
    Ns = np.sort(N, 0)
    KK = N.shape[0]
    return np.stack([(KK - np.searchsorted(Ns[:, j], x[:, j] - 1e-9, 'left')) / KK
                     for j in range(N.shape[1])], 1)


def null_scores_w(rng, x, gids, KK):
    out = []
    left = KK
    while left > 0:
        m = min(CHUNK, left)
        V = np.array([rng.permutation(x) for _ in range(m)])
        out.append(scores_w(V, gids))
        left -= m
    return np.vstack(out)


def minp_pooled_detail(No, Nn):
    """Return (p, count, denom) under pooled exchangeable min-p (K033)."""
    A = np.vstack([No, Nn])
    live = A.max(0) > 0
    if not live.any():
        return 1.0, int(A.shape[0]), int(A.shape[0])
    A = A[:, live]
    pa = colrank_p(A, A).min(1)
    cnt = int((pa <= pa[0] + 1e-12).sum())
    denom = int(A.shape[0])
    return float(cnt / denom), cnt, denom


def fixed_p(rng, x, gids):
    Wow = scores_w(x[None], gids)
    n5w = null_scores_w(rng, x, gids, K)
    p, cnt, denom = minp_pooled_detail(Wow, n5w)
    se = sqrt(p * (1.0 - p) / denom) if 0 < p < 1 else 0.0
    return p, cnt, denom, se


def bh(pvals, q=Q):
    p = np.asarray(pvals, float)
    m = len(p)
    if m == 0:
        return np.zeros(0, bool)
    o = np.argsort(p)
    thr = q * np.arange(1, m + 1) / m
    ok = p[o] <= thr
    sig = np.zeros(m, bool)
    if ok.any():
        r = np.max(np.nonzero(ok)[0])
        sig[o[:r + 1]] = True
    return sig


def binom_upper(x, n, a=0.05):
    if n == 0:
        return float('nan')
    return float(min(1.0, sum(exp(lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1)
                                   + i * log(a) + (n - i) * log(1 - a))
                              for i in range(x, n + 1))))


def group_ranges(gids):
    n, out, i = len(gids), [], 0
    while i < n:
        j = i
        while j < n and gids[j] == gids[i]:
            j += 1
        out.append((i, j))
        i = j
    return out


def _fill(rng, pl, sl, st):
    blk = pl[sl].copy()
    if (blk > 0).sum() < 2:
        blk[:] = np.maximum(blk, rng.integers(1, 30, len(blk)))
    s = int(blk.sum())
    if s < 10:
        blk[0] += 10 - s
        s = int(blk.sum())
    pl[sl] = blk
    pl[st] = s


def plant_within_m(rng, v, gids, m):
    """Identical to K035 plant_within_m."""
    pl = rng.permutation(v).copy()
    ranges = group_ranges(gids)
    specs = []
    for _ in range(m):
        spec = 'A_within' if rng.random() < 0.5 else 'B_within'
        specs.append(spec)
        if spec == 'A_within':
            ch = [(a, b, 3) for a, b in ranges if (b - a) >= 5]
        else:
            ch = [(a, b, k) for a, b in ranges for k in range(2, min(10, b - a - 1) + 1)
                  if b - a >= k + 2]
        if not ch:
            return None, specs
        a, b, k = ch[int(rng.integers(0, len(ch)))]
        right = True if spec == 'A_within' else (rng.random() < 0.5)
        if right:
            st = int(rng.integers(a, b - k))
            _fill(rng, pl, slice(st + 1, st + 1 + k), st)
        else:
            st = int(rng.integers(a + k, b))
            _fill(rng, pl, slice(st - k, st), st)
    return pl, specs



def bh_insert(pmap, khid, p):
    keys = list(pmap)
    arr = np.array([p if k == khid else pmap[k] for k in keys])
    return bool(bh(arr)[keys.index(khid)])

rng = np.random.default_rng(SEEDS['power'])
power_rows, capped = [], False
reached = {s: 0 for s in POWER_STRATA}


def summarize():
    power = {}
    for s in POWER_STRATA:
        power[s] = {}
        for m in MS:
            rr = [r for r in power_rows if r['stratum'] == s and r['m'] == m]
            power[s][m] = dict(
                n=len(rr),
                p05=round(float(np.mean([r['p_D5w'] <= 0.05 for r in rr])), 4) if rr else None,
                bh_F1=round(float(np.mean([r['bh_F1'] for r in rr])), 4) if rr else None)
    return power


for j, (s, (khid, v, gids, n4, ng)) in enumerate(order):
    for m in MS:
        x, specs = plant_within_m(rng, v, gids, m)
        if x is None:
            continue
        p, cnt, denom, se = fixed_p(rng, x, gids)
        power_rows.append(dict(khipu_id=khid, okr=names[khid][0], inv=names[khid][1], n_pend=len(v),
                               stratum=s, m=m, specs=specs, p_D5w=p, cnt=cnt, denom=denom, se=se,
                               bh_F1=bh_insert(real_F1, khid, p)))
    reached[s] += 1
    if (j + 1) % 20 == 0:
        print('power', j + 1, '/', len(order), reached, round(time.time() - t0, 1), flush=True)
        json.dump(dict(stage='power', secs=round(time.time() - t0, 1), reached=reached,
                       power=summarize()), open(CKPT, 'w'), indent=1, default=float)
    if time.time() - t0 > WALL:
        capped = True
        print('power wall cap after', j + 1, 'khipus', reached, flush=True)
        break

power = summarize()
mstar, verdicts = {}, {}
for s in POWER_STRATA:
    ok = [m for m in MS if power[s][m]['n'] >= 30 and (power[s][m]['bh_F1'] or 0) >= 0.5]
    mstar[s] = min(ok) if ok else None
    verdicts[s] = (f'silence readable against >= {mstar[s]} within-group sums in {s}' if mstar[s] is not None
                   else f'not testable at m in {{2,3,4}} for {s}')

K035_REF = dict(small=dict(m_star=4, bh_power={'2': 0.2727, '3': 0.3932, '4': 0.6552}),
                mid=dict(m_star=4, bh_power={'2': 0.2377, '3': 0.3719, '4': 0.5583}))  # K038 OKR published
vs_k035 = {}
for s in POWER_STRATA:
    a, b = K035_REF[s]['m_star'], mstar[s]
    vs_k035[s] = ('confirms' if b == a else 'unreads (not testable at m<=4)' if b is None
                  else f'shifts ({a} -> {b})')

labels = dict(H1='REPLICATED' if mstar['small'] == 4 else 'NOT REPLICATED',
              H2='REPLICATED' if mstar['mid'] == 4 else 'NOT REPLICATED')
res = dict(
    n_eligible=len(data), n_pop=len(pop), thirds=[float(t1), float(t2)],
    counts={s: sum(1 for v in stratum.values() if v == s) for s in STRATA},
    design=dict(K=K, adaptive=False, q=Q, seeds=SEEDS, MS=list(MS), strata=list(POWER_STRATA), wall=WALL,
                p_construction='pooled_exchangeable (K033)', scope='D5w_F1_only_power',
                p_map='inherited from K123 KFG real scan (seed 6618), not recomputed',
                bh_level='plant p inserted in place of the khipu real p in K123 KFG F1 family (pop 440)',
                interleaved=True, smoke=SMOKE),
    consistency_with_K036=consistency,
    inherited_calibration=inherited_calibration,
    power=power, power_khipus_reached=reached, power_khipus_total={s: len(work[s]) for s in POWER_STRATA},
    power_capped=capped,
    m_star_small=mstar['small'], m_star_mid=mstar['mid'],
    decision=dict(excluded=False, labels=labels, gate_F1_inherited=True, m_star=mstar, verdicts=verdicts,
                  k035_reference=K035_REF, vs_k035=vs_k035),
    power_rows=power_rows, secs=round(time.time() - t0, 1))
json.dump(res, open(OUT, 'w'), indent=1, default=float)
print(json.dumps(dict(power=power, reached=reached, capped=capped, decision=res['decision'],
                      secs=res['secs']), indent=1, default=float))
print('secs', res['secs'], flush=True)
