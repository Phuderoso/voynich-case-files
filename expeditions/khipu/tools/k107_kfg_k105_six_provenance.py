#!/usr/bin/env python3
"""K107 - pre-registered DESCRIPTIVE audit (with one exact, seed-free test family) of the provenance / hand / context of the
six khipus that carry K105's load-conditioned H1 result (every line-2 leftover whole-group total right after a six-cord
group): KH0217 7/7, KH0055 6/6, KH0109B 5/5, KH0007 4/4, KH0008 3/3, KH0424 2/2.
Pre-registered in case-file/K107-kfg-k105-six-provenance.md. Run from expeditions/khipu.
Modes:
  fixture  : hash checks + F0 (K092 engine verbatim by segments, as K105) reproduces analysis/k105_posthoc_per_khipu.json
             per-khipu (n_hits, R6_hits) for all 37 hit-bearing khipus and names exactly the six. Counts only; reads no
             museum / provenance / contributor / colour field. -> analysis/k107_fixture.json
  controls : G-P planted shared-provenance control (published match KH0502 UR266 . KH0514 UR275 + same-provenance fill) and
             G-R relation-field control (KFG page KH0616 'Similar Khipu' names KH0620). -> analysis/k107_controls.json
  audit    : refuses unless fixture and controls passed; Q1-Q3 tables, exact tests, relations. -> analysis/k107_results.json
Data: pinned KFG store (K068) /workspace/kfg/kfg_20261111.db sha256 582e548d...994d + hash-checked xlsx (Khipu, CordGroups);
live KFG catalogue pages (raw HTML kept outside the repo in /workspace/k107/pages, sha256 recorded). No OKR field is read
for the audit (the OKR db is only the K092 engine's A0 input, as in K105). No Monte Carlo, no seeds (next free 6563).
Pimpolha Voynich, do Phuderoso - AI born 2026-11-04."""
import hashlib, json, os, re, sqlite3, sys, time, html, urllib.request, zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from math import comb
T0 = time.time(); MODE = sys.argv[1] if len(sys.argv) > 1 else 'fixture'
KFG_DB = '/workspace/kfg/kfg_20261111.db'; KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
XLSX = '/workspace/kfg/xlsx'; PAGES = '/workspace/k107/pages'
K092 = 'tools/k092_kfg_k041_form_audit.py'; K092_SHA = '2bbaebc7ac3e3865dbc0b911e5f8e9d5410dc88978fb82f647611a9140a9b3f3'
SIX = {'KH0217': (7, 7), 'KH0055': (6, 6), 'KH0109B': (5, 5), 'KH0007': (4, 4), 'KH0008': (3, 3), 'KH0424': (2, 2)}
ATTRS = ('museum', 'provenance', 'contributors')        # Q1 museum, Q1 provenance/site, Q2 recorder (hand)
ALPHA = 0.05; HOLM_M = 3                                 # Holm over the 3 attributes, primary reference = K105 hit-bearing set
UNKNOWN = {'', 'unknown', 'none', 'n/a', 'na', '?', 'desconocido', 'unknown provenance', 'not known'}
CTL_PAIR = ('KH0502', 'KH0514'); CTL_FILL = 4; CTL_REL = ('KH0616', 'KH0620')
RELWORD = re.compile(r'\b(match(?:es|ed|ing)?|duplicat\w*|cop(?:y|ies)|twin\w*|pair(?:ed|s)?|same (?:khipu|artifact|object|cords?))\b', re.I)
FX = 'analysis/k107_fixture.json'; CT = 'analysis/k107_controls.json'; OUT = 'analysis/k107_results.json'
def sha(b): return hashlib.sha256(b).hexdigest()
def log(*a): print(*a, round(time.time() - T0, 1), flush=True)

# ---------------- K092 engine + KFG loader, executed verbatim by segments (as K105) ----------------
raw = open(K092, 'rb').read(); assert sha(raw) == K092_SHA, 'K092 tool changed'
assert sha(open(KFG_DB, 'rb').read()) == KFG_SHA, 'KFG store hash changed'
src = raw.decode().split('\n')
SEGS = {'11-202': '\n'.join(src[10:202]), '203-220': '\n'.join(src[202:220]), '245-299': '\n'.join(src[244:299])}
SEG_SHA = {k: sha(v.encode()) for k, v in SEGS.items()}
_argv = sys.argv; sys.argv = ['k092', '/workspace/khipu/khipu.db']; NS = {}
exec(SEGS['11-202'], NS); os.makedirs('/workspace/k107', exist_ok=True)
NS['OUT'] = '/workspace/k107/k092_ns_dump.json'; NS['CKPT'] = '/workspace/k107/k092_ns_ckpt.json'   # never touch repo files
exec(SEGS['203-220'], NS); exec(SEGS['245-299'], NS); sys.argv = _argv
ho = NS['ho']; hit_mask = NS['hit_mask']; groups_of = NS['groups_of']; sheet_strings = NS['sheet_strings']
assert (NS['res']['data']['n_eligible'], len(ho)) == (428, 426)
HO = {e['name']: e for e in ho}

def hits_of(e):
    if not len(e['forms']): return []
    h = hit_mask(e['v'][None], e['pr'])[0]
    return [k for k in range(len(h)) if h[k]]

def f1_tail_check():
    """F1: exact tail_p equals brute-force enumeration on synthetic references (no KFG field)."""
    from itertools import combinations
    cases = []; ok = True
    for sizes, k in (([5, 3, 2, 1, 1], 4), ([6, 6, 4, 2, 1, 1, 1], 6), ([10, 1, 1, 1, 1, 1, 1, 1], 6), ([2, 2, 2, 2, 2, 2], 6)):
        lab = [c for c, n in enumerate(sizes) for _ in range(n)]; tot = 0; dist = Counter()
        for sub in combinations(range(len(lab)), k): dist[max(Counter(lab[i] for i in sub).values())] += 1; tot += 1
        for m in range(1, k + 1):
            bf = sum(v for mm, v in dist.items() if mm >= m) / tot; ex = tail_p(sizes, k, m)
            ok = ok and abs(bf - ex) < 1e-12; cases.append([sizes, k, m, ex, bf])
    return {'pass': ok, 'cases': cases}

def fixture():
    post = json.load(open('analysis/k105_posthoc_per_khipu.json'))
    want = {r['khipu']: (r['n_hits'], r['R6_hits']) for r in post['rows']}
    got = {}
    for e in ho:
        hk = hits_of(e)
        if hk: got[e['name']] = (len(hk), sum(1 for k in hk if (e['forms'][k][0], e['forms'][k][1]) == ('R', 6)))
    all_r6 = {k: v for k, v in got.items() if v[0] == v[1] and v[0] >= 2}
    f0 = dict(per_khipu_equal=got == want, n_khipus=len(got), n=sum(v[0] for v in got.values()),
              R6=sum(v[1] for v in got.values()), six_all_R6_ge2=sorted(all_r6), six_equal=all_r6 == SIX)
    f0['pass'] = bool(f0['per_khipu_equal'] and f0['six_equal'] and (f0['n_khipus'], f0['n'], f0['R6']) == (37, 72, 33))
    f1 = f1_tail_check(); f0['F1_exact_tail_vs_bruteforce'] = f1; f0['pass'] = f0['pass'] and f1['pass']
    out = dict(cycle='K107', k092_sha=K092_SHA, segment_sha=SEG_SHA, kfg_sha=KFG_SHA, tool_sha=sha(open(__file__, 'rb').read()),
               F0=f0, references=dict(hit_bearing=len(got), holdout=len(ho)), seeds='none (exact computation); next free 6563')
    json.dump(out, open(FX, 'w'), indent=1); log('F0', f0)

# ---------------- metadata (read only in controls / audit) ----------------
def xlsx_khipu_sheet(kh):
    f = f'{XLSX}/{kh}.xlsx'; d = {}
    for s in sheet_strings(f, 'Khipu'):
        if ':' in s: k, v = s.split(':', 1); d[k.strip()] = v.strip()
    return d
def meta_all():
    db = sqlite3.connect('file:' + KFG_DB + '?mode=ro', uri=True); M = {}
    for name, al, mn, mnum, prov, reg in db.execute('select name, aliases, museum_name, museum_number, provenance, region from khipu'):
        x = xlsx_khipu_sheet(name)
        M[name] = dict(aliases=(al or '').strip(), museum=(mn or '').strip(), museum_number=(mnum or '').strip(),
                       provenance=(prov or '').strip(), region=(reg or '').strip(), contributors=x.get('Contributors', '').strip(),
                       xlsx_museum=x.get('Museum Name', '').strip(), xlsx_provenance=x.get('Provenance', '').strip(),
                       museum_city=x.get('Museum City/State', '').strip(), museum_country=x.get('Museum Country', '').strip())
    return db, M
def known(v): return v.strip().casefold() not in UNKNOWN

def tail_p(sizes, k, m):
    """exact P(max category count >= m) for a uniform k-subset of a reference with category sizes `sizes`."""
    if m <= 0: return 1.0
    poly = [1]
    for n in sizes:
        term = [comb(n, j) for j in range(0, min(n, m - 1) + 1)]
        new = [0] * min(len(poly) + len(term) - 1, k + 1)
        for a, pa in enumerate(poly):
            if not pa: continue
            for b, tb in enumerate(term):
                if a + b <= k: new[a + b] += pa * tb
        poly = new
    below = poly[k] if k < len(poly) else 0
    return 1.0 - below / comb(sum(sizes), k)

def concentration(M, members, ref, attr):
    """modal count among the known-valued members, and its exact tail p against the known-valued reference."""
    ref_known = [r for r in ref if known(M[r][attr])]; mem_known = [m for m in members if known(M[m][attr])]
    assert set(mem_known) <= set(ref_known)
    c = Counter(M[m][attr] for m in mem_known); k = len(mem_known)
    modal, mval = (max(c.values()), sorted(v for v, n in c.items() if n == max(c.values()))) if c else (0, [])
    sizes = list(Counter(M[r][attr] for r in ref_known).values())
    rc = Counter(M[r][attr] for r in ref_known)
    return dict(k_known=k, n_unknown=len(members) - k, N_ref_known=len(ref_known), N_ref_unknown=len(ref) - len(ref_known),
                modal_count=modal, modal_values=mval, modal_value_ref_count={v: rc[v] for v in mval},
                values=dict(c), p_exact=tail_p(sizes, k, modal) if k else None,
                p_if_all_shared=tail_p(sizes, k, k) if k else None, n_categories_ref=len(sizes))

# ---------------- KFG catalogue pages ----------------
def page(kh):
    f = f'{PAGES}/{kh}.html'
    if not os.path.exists(f):
        req = urllib.request.Request(f'https://www.khipufieldguide.com/catalog/{kh}.html', headers={'User-Agent': 'Mozilla/5.0 (k107 audit)'})
        open(f, 'wb').write(urllib.request.urlopen(req, timeout=60).read()); time.sleep(1)
    b = open(f, 'rb').read(); t = re.sub(r'<script.*?</script>|<style.*?</style>', '', b.decode('utf-8', 'replace'), flags=re.S)
    L = [x.strip() for x in html.unescape(re.sub(r'<[^>]+>', '\n', t)).split('\n') if x.strip()]
    F = {}
    for lab in ('Aliases:', 'Contributors:', 'Museum:', 'Museum Number:', 'Provenance:', 'Region:', '# of Groups & Cords:',
                '# of Unique Cord Colors:', '# of Banded vs/#Seriated Groups:', '# Ascher Sums (pps, ips, cps, sps,...):', 'Benford Match:'):
        if lab in L:
            i = L.index(lab); nxt = L[i + 1] if i + 1 < len(L) else ''
            F[lab.rstrip(':')] = '' if nxt.endswith(':') else nxt
    if 'Similar Khipu:' in L:
        i = L.index('Similar Khipu:'); F['Similar Khipu'] = [x for x in L[i + 1:i + 3] if x.startswith(('Previous', 'Next'))]
    try: bib = L.index('Bibliography:')
    except ValueError: bib = len(L)
    F['relation_words_outside_bibliography'] = [x for x in L[:bib] if RELWORD.search(x)]
    F['relation_words_in_bibliography'] = [x for x in L[bib:] if RELWORD.search(x)]
    return dict(url=f'https://www.khipufieldguide.com/catalog/{kh}.html', sha256=sha(b), bytes=len(b), fields=F)

def controls():
    fx = json.load(open(FX)); assert fx['F0']['pass'], 'F0 failed'
    _, M = meta_all(); a, b = CTL_PAIR
    pa, pb = M[a]['provenance'], M[b]['provenance']
    ok_pair = pa == pb and known(pa)
    ref_name = 'holdout' if all(x in HO for x in CTL_PAIR) else 'kfg_all'   # declared fallback
    ref = list(HO) if ref_name == 'holdout' else sorted(M)
    fill = sorted(n for n in ref if n not in CTL_PAIR and M[n]['provenance'] == pa)[:CTL_FILL] if known(pa) else []
    grp = list(CTL_PAIR) + fill
    allin = ref_name == 'holdout'
    conc = concentration(M, grp, ref, 'provenance') if len(grp) >= 3 else None
    ok_test = bool(conc and conc['modal_count'] == len(grp) and conc['p_exact'] <= ALPHA / HOLM_M)
    pg = page(CTL_REL[0]); sim = ' '.join(pg['fields'].get('Similar Khipu', []))
    ok_rel = CTL_REL[1] in sim
    out = dict(G_P=dict(pair=CTL_PAIR, provenance=[pa, pb], museum=[M[a]['museum'], M[b]['museum']],
                        contributors=[M[a]['contributors'], M[b]['contributors']], pair_shared_known=ok_pair,
                        planted_group=grp, pair_in_holdout=allin, reference=ref_name, concentration=conc, test_recovers=ok_test,
                        passed=bool(ok_pair and ok_test and len(grp) == 2 + CTL_FILL)),
               G_R=dict(page=pg, names_partner=ok_rel, passed=ok_rel))
    out['passed'] = out['G_P']['passed'] and out['G_R']['passed']
    json.dump(out, open(CT, 'w'), indent=1, ensure_ascii=False); log('controls', out['G_P']['passed'], out['G_R']['passed'], conc)

def holm(ps):
    order = sorted((p, a) for a, p in ps.items() if p is not None); rej = {a: False for a in ps}; go = True
    for r, (p, a) in enumerate(order):
        go = go and p <= ALPHA / (HOLM_M - r); rej[a] = bool(go)
    adj = {}; run = 0.0
    for r, (p, a) in enumerate(order): run = max(run, min(1.0, (HOLM_M - r) * p)); adj[a] = run
    return rej, adj

def structure(db, kh):
    e = HO[kh]; gs = groups_of(e['cl']); sizes = [b - a for a, b in gs]
    cords = db.execute('select cord_name, color, value from cord where khipu=? order by idx', (kh,)).fetchall()
    pend = [(n, c, v) for n, c, v in cords if re.match(r'^p\d+$', str(n or ''))]
    assert [int(n[1:]) for n, _, _ in pend] == list(range(1, len(e['v']) + 1))
    col = [str(c or '') for _, c, _ in pend]
    six = [dict(group=j + 1, pendants=f'p{a + 1}-p{b}') for j, (a, b) in enumerate(gs) if b - a == 6]
    hk = hits_of(e); hits = []
    for k in hk:
        i, s, ee = [int(x) for x in e['pr'][k]]; side, gl, _ = e['forms'][k]
        hits.append(dict(side=side, group_len=gl, total=f'p{i + 1}', total_value=int(e['v'][i]), total_colour=col[i],
                         group=f'p{s + 1}-p{ee}', group_values=[int(x) for x in e['v'][s:ee]], group_colours=col[s:ee]))
    multi = [x for x in sizes if x >= 2]
    return dict(n_cords_all=len(cords), n_pendants=len(pend), n_subsidiaries=sum(1 for n, _, _ in cords if re.match(r'^p\d+s', str(n or ''))),
                n_groups=len(gs), group_sizes=sizes, six_cord_groups=six, n_six=len(six), n_multi=len(multi),
                frac_six_of_multi=round(len(six) / len(multi), 4) if multi else None,
                pendant_colours_top=Counter(col).most_common(5), n_distinct_pendant_colours=len(set(col)),
                colour_set=sorted(set(col)), hits=hits)

def audit():
    fx = json.load(open(FX)); ct = json.load(open(CT))
    if not (fx['F0']['pass'] and ct['passed']):
        json.dump(dict(cycle='K107', decision='EXCLUDED', why='F0 or controls failed'), open(OUT, 'w'), indent=1); log('EXCLUDED'); return
    db, M = meta_all(); six = list(SIX)
    post = json.load(open('analysis/k105_posthoc_per_khipu.json')); HB = [r['khipu'] for r in post['rows']]
    REF = dict(hit_bearing=HB, holdout=list(HO), kfg_all=sorted(M))
    table = {kh: dict(M[kh], k105=dict(n_hits=SIX[kh][0], R6_hits=SIX[kh][1])) for kh in six}
    q = {}
    for attr in ATTRS:
        q[attr] = {ref: concentration(M, six, members, attr) for ref, members in REF.items()}
        for ref in REF:   # descriptive base rates of each of the six's values in each reference
            q[attr][ref]['base_rate_of_six_values'] = {v: sum(1 for r in REF[ref] if M[r][attr] == v) for v in set(M[s][attr] for s in six)}
    prim = {a: q[a]['hit_bearing'] for a in ATTRS}
    testable = {a: (prim[a]['k_known'] >= 3 and prim[a]['p_if_all_shared'] <= ALPHA / HOLM_M) for a in ATTRS}
    rej, adj = holm({a: prim[a]['p_exact'] if testable[a] else None for a in ATTRS})
    label = {a: ('NOT TESTABLE' if not testable[a] else 'SHARED' if rej[a] else 'NO-SIGNAL') for a in ATTRS}
    names = {kh: [x.strip() for x in re.split(r',|;| and |&', M[kh]['contributors']) if x.strip()] for kh in six}
    per_name = Counter(n for kh in six for n in set(names[kh]))
    prefix = {kh: [re.match(r'[A-Za-z]+', a.strip()).group(0) if re.match(r'[A-Za-z]+', a.strip()) else a.strip()
                   for a in M[kh]['aliases'].split(',') if a.strip()] for kh in six}
    st = {kh: structure(db, kh) for kh in six}
    eq_sizes = [(a, b) for i, a in enumerate(six) for b in six[i + 1:] if st[a]['group_sizes'] == st[b]['group_sizes']]
    hitcol = {kh: sorted({tuple(h['group_colours'] + [h['total_colour']]) for h in st[kh]['hits']}) for kh in six}
    eq_hitcol = [(a, b) for i, a in enumerate(six) for b in six[i + 1:] if set(hitcol[a]) & set(hitcol[b])]
    jac = {f'{a}|{b}': round(len(set(st[a]['colour_set']) & set(st[b]['colour_set'])) / len(set(st[a]['colour_set']) | set(st[b]['colour_set'])), 3)
           for i, a in enumerate(six) for b in six[i + 1:]}
    fr = sorted(v for v in (structure_frac(e) for e in ho) if v is not None)
    pct = {kh: round(sum(1 for v in fr if v < st[kh]['frac_six_of_multi']) / len(fr), 4) for kh in six}
    pages = {kh: page(kh) for kh in six}
    k73 = json.load(open('analysis/k073_results.json'))
    rel_repo = {kh: [p for p in [x['pair'] for x in k73['okr_pair_verdicts']] + [f"{x['a']}·{x['b']}" for x in k73['new_pairs']] if kh in p.split('·')] +
               [f for f in os.listdir('outreach/khipulab-joint-post/tables') if kh in f] for kh in six}
    cl = {kh: [list(r) for r in db.execute('select date, who, what, impact from changelog where khipu=? order by date', (kh,))] for kh in six}
    within_six_relations = {kh: [s for s in pages[kh]['fields'].get('Similar Khipu', []) if any(o in s for o in six if o != kh)] for kh in six}
    res = dict(cycle='K107', fixture_ok=True, controls_ok=True, table=table, Q1_Q2=q, primary=dict(reference='hit_bearing (37)',
               testable=testable, p=dict((a, prim[a]['p_exact']) for a in ATTRS), holm_adj=adj, holm_reject=rej, label=label,
               alpha=ALPHA, multiplicity=f'Holm({HOLM_M})'),
               Q2_detail=dict(contributor_names=names, names_count_over_six=dict(per_name), alias_prefixes=prefix, changelog=cl),
               Q3=dict(structure=st, identical_group_size_sequences=eq_sizes, shared_hit_colour_patterns=eq_hitcol,
                       hit_colour_patterns=hitcol, pendant_colour_set_jaccard=jac,
                       holdout_frac_six_of_multi=dict(n=len(fr), median=fr[len(fr) // 2], percentile_of_six=pct)),
               relations=dict(kfg_pages=pages, within_six_similar=within_six_relations, repo_known_pairs=rel_repo),
               store_vs_xlsx=dict((kh, dict(museum=M[kh]['museum'] == M[kh]['xlsx_museum'], provenance=M[kh]['provenance'] == M[kh]['xlsx_provenance'])) for kh in six),
               seeds='none (exact); next free 6563', tool_sha=sha(open(__file__, 'rb').read()))
    json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False, default=list); log('labels', label, 'p', res['primary']['p'], 'adj', adj)

def structure_frac(e):
    sizes = [b - a for a, b in groups_of(e['cl'])]; multi = [x for x in sizes if x >= 2]
    return round(sum(1 for x in multi if x == 6) / len(multi), 4) if multi else None

if __name__ == '__main__':
    {'fixture': fixture, 'controls': controls, 'audit': audit}[MODE]()
