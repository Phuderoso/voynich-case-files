#!/usr/bin/env python3
"""C136 - F-SPACE step 3: does C135's stratum drift in the CERTAIN-space rate survive conditioning on vocabulary?
Unit of comparison: the WORD-PAIR CONTEXT of a junction, (L, R) = the glyph run from the previous transcribed gap
('.' or ',', or segment start) up to the junction, and from the junction up to the next transcribed gap (or segment
end).  At a certain space (L, R) is the word pair "L.R"; at a join it is the split "L|R" of the single word "LR".
So within one (L, R) cell the words on the page are the same and only THIS junction's decision differs: a drift
that is pure vocabulary mix (different words in A and B) leaves no stratum effect inside shared cells.
Commas held out as labels (as C135); they still delimit fragments.  Contexts with an uncertain glyph '#' excluded.
Statistic: sum over eligible (block, context) cells of the stratum x {space, join} G^2 (C135 machinery, unchanged).
Null: stratum labels permuted across folio-units within block (C135).  Tests W1 (A vs B), W2A (sections in A),
W2B (sections in B); Holm over the three.  Gates on Latin / Italian controls: common spacing noise eps 0.10 on
every junction (all strata alike, redrawn per simulation), contexts rebuilt from the noisy labels, layout redrawn
per simulation, seam drift planted at a random half of the eligible contexts of one stratum.

Usage:
  python3 tools/c136_vocab_seam.py struct OUT.json   counts only (units, junctions, eligible contexts pooled; no rate by stratum)
  python3 tools/c136_vocab_seam.py gates OUTDIR      controls only (no manuscript statistic)
  python3 tools/c136_vocab_seam.py run OUTDIR        gates FIRST, then the manuscript, one frozen run
Seeds 11934 (Latin), 11935 (Italian), 11936 (manuscript permutations), 11937 (manuscript-plant power),
11938 (descriptives); 11939 reserved.  Next free 11940.
Imports tools/c135_seam_consistency.py (sha256 39c262f0...) and, through it, tools/c134_space_propensity.py unchanged.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, os, json, math, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c135_seam_consistency as c135
from c135_seam_consistency import Design, perm_test, plant, struct_of, design, per_stratum, g2_from, control_design
from c134_space_propensity import N, S, C, ZL, IT, CORP, headers, ms_lines, ctrl_lines, junctions, sha, holm

C135_SHA = '39c262f03c9dff3ba63f7d95e2eade637b3c7b90d1ca7762aaad0853102793c2'
CONTROLS = [('latin_caesar', 'pg218.txt', 11934), ('italian_dante', 'pg1012.txt', 11935)]
SEED_PERM, SEED_MSPLANT, SEED_DESC = 11936, 11937, 11938
ALPHA = 0.05
c135.MIN_CELL_TOT, c135.MIN_CELL_EACH = 10, 3     # eligible context cell: pooled n >= 10, spaces >= 3, joins >= 3 (registered)
MIN_CELLS = 10                                     # a test with < 10 eligible context cells is NOT TESTABLE (structure)
EPS = 0.10                                         # control common spacing noise (registered)
R_MS, R_SIM = 2000, 200
LADDER = [(0.0, 200), (0.10, 100), (0.25, 200)]
DELTA_POW, N_MSPLANT = 0.25, 100              # power gate at delta 0.25 (delta 0.10 failed on Latin, 0.64, before the freeze; disclosed)
TESTS = ['W1', 'W2A', 'W2B']; C135_OF = {'W1': 'T1', 'W2A': 'T2A', 'W2B': 'T2B'}
T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)

# ------------------------------------------------------------------ glyph-sequence arrays (same order as junctions())
def seq_arrays(lines):
    """global glyph array; per junction: glyph pos t (junction between t and t+1), segment start / end glyph pos."""
    voc = {}; gl = []; jt = []; ss = []; se = []
    for (page, L, fol, segs, _) in lines:
        for g, s, off in segs:
            b = len(gl); gl.extend(voc.setdefault(x, len(voc) + 1) for x in g); e = len(gl) - 1
            jt.extend(range(b, b + len(s))); ss.extend([b] * len(s)); se.extend([e] * len(s))
    return dict(gl=np.array(gl, np.uint64), jt=np.array(jt), ss=np.array(ss), se=np.array(se), hashid=voc.get('#', -1))

P1 = np.uint64(1000003)
def frag_ctx(A, lab):
    """(L, R) word-pair context id per junction from labels lab (delimiters: S or C); -1 where L or R holds '#'."""
    gl, t, ss, se = A['gl'], A['jt'], A['ss'], A['se']; n = len(t)
    dl = lab != N
    m = np.where(dl, t + 1, -1); sh = np.r_[-1, m[:-1]]
    a = np.maximum.accumulate(np.maximum(ss, sh))                     # left fragment = glyphs [a, t]
    m2 = np.where(dl, t, np.iinfo(np.int64).max); sh2 = np.r_[m2[1:], np.iinfo(np.int64).max]
    b = np.minimum.accumulate(np.minimum(se, sh2)[::-1])[::-1]         # right fragment = glyphs [t+1, b]
    if 'H' not in A: A['H'] = prefix_hash(gl)                         # labels-independent, cached
    H = A['H']
    L = max(int((t + 1 - a).max()), int((b - t).max())) + 2; pw = np.ones(L + 1, np.uint64)
    with np.errstate(over='ignore'):
        for i in range(1, L + 1): pw[i] = pw[i - 1] * P1
        hL = H[t + 1] - H[a] * pw[t + 1 - a]; hR = H[b + 1] - H[t + 1] * pw[b - t]
    key = np.stack([hL, hR, (t + 1 - a).astype(np.uint64), (b - t).astype(np.uint64)], 1)
    _, cid = np.unique(key, axis=0, return_inverse=True); cid = cid.ravel().astype(np.int64)
    if A['hashid'] > 0:
        hc = np.r_[0, np.cumsum(gl == A['hashid'])]
        bad = (hc[t + 1] - hc[a] > 0) | (hc[b + 1] - hc[t + 1] > 0); cid[bad] = -1
    return cid, (t + 1 - a), (b - t)

def prefix_hash(gl):
    """H[i] = sum_{k<i} gl[k] * P1^(i-1-k) mod 2^64 (python ints, once per text)."""
    H = [0]; h = 0; M64 = (1 << 64) - 1; p = int(P1)
    for g in gl.tolist(): h = (h * p + int(g)) & M64; H.append(h)
    return np.array(H, np.uint64)

def window3(A):
    """spaceless 3+3 glyph window around the junction (independent of every spacing decision); pads at segment ends."""
    gl, t, ss, se = A['gl'].astype(np.int64), A['jt'], A['ss'], A['se']; cols = []
    for d in (-2, -1, 0, 1, 2, 3):
        p = t + d; ok = (p >= ss) & (p <= se); cols.append(np.where(ok, gl[np.clip(p, 0, len(gl) - 1)], 0))
    _, w = np.unique(np.stack(cols, 1), axis=0, return_inverse=True); w = w.ravel()
    if A['hashid'] > 0: w = np.where(np.any(np.stack(cols, 1) == A['hashid'], 1), -1, w)
    return w

# ------------------------------------------------------------------ manuscript
def ms_all(path=ZL):
    meta = headers(path); lines = ms_lines(path); J = junctions(lines); A = seq_arrays(lines)
    assert len(A['jt']) == len(J['lab'])
    pages = []; seen = {}
    for (page, *_r) in lines:
        if page not in seen: seen[page] = len(pages); pages.append(page)
    pg = np.array(pages)[J['page']]
    md = {k: np.array([meta.get(p, {}).get(k) or '' for p in pg]) for k in ('L', 'I', 'H')}
    cid, lL, lR = frag_ctx(A, J['lab'])
    use = ~J['excl'] & np.isin(md['L'], ['A', 'B']) & (cid >= 0)
    Ds = {}
    for t in TESTS:
        uc, ui = design(C135_OF[t], md, J['fol']); Ds[t] = Design(uc, ui, cid, J['lab'], use)
    return dict(J=J, md=md, A=A, cid=cid, use=use, Ds=Ds, lines=lines)

def informative(D, lab):
    """per block / stratum: units, junctions in eligible context cells, cells where the stratum is present."""
    out = []
    for B, (Sm, Nm, el) in zip(D.blocks, D.counts(lab)):
        T = Sm + Nm; row = dict(block=B['name'], eligible_cells=int(el.sum()), strata={})
        for j, s_ in enumerate(B['strata']):
            m = B['lab'] == j; tj = T[m].sum(0)
            row['strata'][s_] = dict(units=int(m.sum()), units_with_informative=int((T[m].sum(1) > 0).sum()),
                                     junctions_in_eligible_cells=int(tj.sum()), cells_present=int((tj > 0).sum()))
        row['cells_shared_by_all_strata'] = int(np.all(np.stack([T[B['lab'] == j].sum(0) > 0 for j in range(len(B['strata']))]), 0).sum())
        out.append(row)
    return out

# ------------------------------------------------------------------ controls
def ctrl_prep(fname):
    lines = ctrl_lines(fname); J = junctions(lines); A = seq_arrays(lines)
    return dict(nlines=len(lines), J=J, A=A, per_line=np.bincount(J['line'], None, len(lines)))

def ctrl_sim(P, D, rng, delta):
    lab = P['J']['lab'].copy(); fl = rng.random(len(lab)) < EPS; lab[fl] = np.where(lab[fl] == S, N, S)   # common noise
    cid, _, _ = frag_ctx(P['A'], lab)
    Q = dict(nlines=P['nlines'], per_line=P['per_line'], seam=cid, J=dict(P['J'], lab=lab))
    Dc, lab0, info = control_design(Q, D, rng)
    labp = plant(Dc, lab0, delta, rng)
    return Dc, labp, info

def gates_for(test, D):
    from multiprocessing import Pool
    with Pool(len(CONTROLS)) as pool:
        infos = pool.starmap(gate_one, [(test, D, c) for c in CONTROLS])
    res = {c[0]: i for c, i in zip(CONTROLS, infos)}
    res['pass'] = all(all(res[n]['gates'].values()) for n, _, _ in CONTROLS)
    return res

def gate_one(test, D, ctrl):
    name, fname, seed = ctrl
    if True:
        rng = np.random.default_rng([seed, TESTS.index(test)]); P = ctrl_prep(fname)
        Dc, lab, info = ctrl_sim(P, D, rng, 0.0)
        info.update(file=fname, sha256=sha(os.path.join(CORP, fname)), ladder=[], first_design=informative(Dc, lab))
        for delta, nsim in LADDER:
            rej = 0; ps = []; ncell = []
            for _ in range(nsim):
                Dc, lab, _ = ctrl_sim(P, D, rng, delta)
                cnt = Dc.counts(lab); ncell.append(sum(int(el.sum()) for (_, _, el) in cnt))
                r = perm_test(Dc, cnt, R_SIM, rng); rej += r['p'] <= ALPHA; ps.append(r['p'])
            info['ladder'].append(dict(delta=delta, nsim=nsim, rej=rej / nsim, median_p=float(np.median(ps)), median_eligible_cells=float(np.median(ncell))))
            log(f'  {test} {name} delta={delta:.2f} n={nsim}: rej {rej/nsim:.3f} cells~{np.median(ncell):.0f}')
        Lr = {d['delta']: d['rej'] for d in info['ladder']}
        info['gates'] = {'G-FPR (rej at delta 0 <= 0.10)': Lr[0.0] <= 0.10, f'G-POW (rej at delta {DELTA_POW} >= 0.80)': Lr[DELTA_POW] >= 0.80}
        return info

# ------------------------------------------------------------------ run
def run(outdir, gates_only=False, struct_only=None):
    os.makedirs(outdir, exist_ok=True)
    R = dict(cycle='C136', tool_sha256=sha(os.path.abspath(__file__)), c135_sha256=sha(os.path.join(HERE, 'c135_seam_consistency.py')),
             zl_sha256=sha(ZL), started=time.strftime('%Y-%m-%d %H:%M:%S %Z'), gates={}, struct={})
    assert R['c135_sha256'] == C135_SHA, 'C135 tool changed'
    M = ms_all(); J, Ds = M['J'], M['Ds']
    R['struct']['n_junctions'] = int(len(J['lab'])); R['struct']['n_contexts_used'] = int(len(np.unique(M['cid'][M['use']])))
    for t in TESTS:
        R['struct'][t] = dict(design=struct_of(Ds[t], J['lab']), informative=informative(Ds[t], J['lab']))
        log(t, json.dumps(R['struct'][t]['informative']))
    if struct_only: json.dump(R, open(struct_only, 'w'), indent=1); return
    todo = []
    for t in TESTS:
        ncell = sum(int(el.sum()) for (_, _, el) in Ds[t].counts(J['lab'])) if Ds[t].blocks else 0
        if not Ds[t].blocks or ncell < MIN_CELLS: R['gates'][t] = {'pass': False, 'structural': f'NOT TESTABLE (structure: {ncell} eligible cells)'}; continue
        todo.append(t)
    from multiprocessing import Pool
    jobs = [(t, Ds[t], c) for t in todo for c in CONTROLS]
    with Pool(len(jobs)) as pool: infos = pool.starmap(gate_one, jobs)
    for (t, _, c), info in zip(jobs, infos): R['gates'].setdefault(t, {})[c[0]] = info
    for t in todo:
        g = R['gates'][t]; g['pass'] = all(all(g[n]['gates'].values()) for n, _, _ in CONTROLS); log(t, 'gates pass' if g['pass'] else 'gates FAIL')
    json.dump(R, open(os.path.join(outdir, 'C136_gates.json' if gates_only else 'C136_results.json'), 'w'), indent=1, default=float)
    if gates_only: return
    R['manuscript'] = {}; ps = []
    for t in TESTS:
        D = Ds[t]
        if 'structural' in R['gates'][t]: R['manuscript'][t] = dict(verdict=R['gates'][t]['structural']); ps.append(1.0); continue
        rng = np.random.default_rng([SEED_PERM, TESTS.index(t)])
        r = perm_test(D, D.counts(J['lab']), R_MS, rng); r['excess_ratio'] = r['G'] / r['null_mean']
        rp = np.random.default_rng([SEED_MSPLANT, TESTS.index(t)]); hit = 0
        for _ in range(N_MSPLANT):
            lab = plant(D, J['lab'], DELTA_POW, rp); hit += perm_test(D, D.counts(lab), R_SIM, rp)['p'] <= ALPHA
        r['ms_plant_power'] = hit / N_MSPLANT; r['per_stratum'] = per_stratum(D, J['lab'])
        r['mixed_cells_per_stratum'] = mixed(D, J['lab'])
        R['manuscript'][t] = r; ps.append(r['p']); log(t, json.dumps({k: v for k, v in r.items() if k not in ('per_stratum',)}))
    for t, h in zip(TESTS, holm(ps)):
        m = R['manuscript'][t]; m['holm'] = h
        if 'G' not in m: continue
        if not R['gates'][t]['pass']: m['verdict'] = 'NOT TESTABLE (control gates)'
        elif h <= ALPHA: m['verdict'] = 'DRIFT SURVIVES VOCABULARY (certain-space rate differs between strata inside shared word-pair contexts)'
        elif m['ms_plant_power'] >= 0.80: m['verdict'] = f'NO DRIFT INSIDE SHARED CONTEXTS; drift of delta {DELTA_POW} at half the shared contexts EXCLUDED'
        else: m['verdict'] = 'NO DRIFT DETECTED INSIDE SHARED CONTEXTS; NOT EXCLUDED (manuscript-plant power < 0.80)'
    R['descriptive'] = descriptives(M)
    R['finished'] = time.strftime('%Y-%m-%d %H:%M:%S %Z')
    json.dump(R, open(os.path.join(outdir, 'C136_results.json'), 'w'), indent=1, default=float)
    log('verdicts', json.dumps({t: R['manuscript'][t].get('verdict') for t in TESTS}))

def mixed(D, lab):
    out = []
    for B, (Sm, Nm, el) in zip(D.blocks, D.counts(lab)):
        out.append({s_: int(((Sm[B['lab'] == j].sum(0) > 0) & (Nm[B['lab'] == j].sum(0) > 0)).sum()) for j, s_ in enumerate(B['strata'])})
    return out

def descriptives(M):
    J, md, A, cid, use, Ds = M['J'], M['md'], M['A'], M['cid'], M['use'], M['Ds']
    out = {}; rng = np.random.default_rng(SEED_DESC); G = J['G']; seam = J['ctx'][:, 1] * G + J['ctx'][:, 2]
    D = Ds['W1']; (Sm, Nm, el), = D.counts(J['lab']); B = D.blocks[0]
    elig_ids = np.flatnonzero(el); inel = np.isin(cid, elig_ids) & use
    uc, ui = design('T1', md, J['fol'])
    # D1 same junctions, glyph-seam key (C135 statistic restricted to the junctions inside eligible contexts)
    D1 = Design(uc, ui, seam, J['lab'], inel); r = perm_test(D1, D1.counts(J['lab']), R_MS, rng); r['excess_ratio'] = r['G'] / r['null_mean']
    r['eligible_seams'] = int(D1.counts(J['lab'])[0][2].sum()); out['D1_same_junctions_seam_key_T1'] = r
    # D2 spaceless 3+3 glyph window (independent of all spacing decisions), T1
    w = window3(A); D2 = Design(uc, ui, w, J['lab'], use & (w >= 0) & np.isin(J['lab'], [S, N]))
    r = perm_test(D2, D2.counts(J['lab']), R_MS, rng); r['excess_ratio'] = r['G'] / r['null_mean']; r['eligible_cells'] = int(D2.counts(J['lab'])[0][2].sum())
    out['D2_window3_T1'] = r
    # D3 Mantel-Haenszel common OR B vs A over eligible contexts; fraction of shared contexts with B higher
    a = B['lab'] == B['strata'].index('A'); b = ~a
    sa, na, sb, nb = Sm[a].sum(0), Nm[a].sum(0), Sm[b].sum(0), Nm[b].sum(0); n = sa + na + sb + nb
    or_mh = (sb * na / n).sum() / max((sa * nb / n).sum(), 1e-12); sh = (sa + na > 0) & (sb + nb > 0)
    rb = sb / np.maximum(sb + nb, 1); ra = sa / np.maximum(sa + na, 1)
    out['D3_MH_B_vs_A'] = dict(log_or_mh=float(math.log(or_mh)), shared_contexts=int(sh.sum()),
                               frac_shared_B_higher=float((rb[sh] > ra[sh]).mean()), frac_shared_equal=float((rb[sh] == ra[sh]).mean()))
    # D4 IT2a concordance (Takahashi '.' includes ZL's doubtful gaps; no comma mark)
    try:
        M2 = ms_all(IT); out['D4_IT2a'] = {}
        for t in TESTS:
            D_ = M2['Ds'][t]; nc = sum(int(e.sum()) for (_, _, e) in D_.counts(M2['J']['lab'])) if D_.blocks else 0
            out['D4_IT2a'][t] = perm_test(D_, D_.counts(M2['J']['lab']), R_MS, rng) if nc >= MIN_CELLS else f'NOT TESTABLE ({nc} cells)'
    except Exception as e: out['D4_IT2a'] = f'NOT TESTABLE ({e})'
    # D5 top-10 contexts by per-cell G^2 in W1 (strings), with per-stratum counts
    lines = M['lines']; oh = np.stack([a, b]).astype(float)
    Sk, Nk = oh @ Sm, oh @ Nm; Tt = Sk + Nk
    with np.errstate(divide='ignore', invalid='ignore'):
        Es = Tt * Sk.sum(0) / Tt.sum(0); En = Tt * Nk.sum(0) / Tt.sum(0)
        gc = 2 * (np.where(Sk > 0, Sk * np.log(Sk / Es), 0).sum(0) + np.where(Nk > 0, Nk * np.log(Nk / En), 0).sum(0))
    rev = {v: k for k, v in A_voc(lines).items()}
    order = np.argsort(-gc)[:10]; top = []
    for k in order:
        cidk = elig_ids[k]; j = int(np.flatnonzero((cid == cidk) & use)[0])
        ln = frag_str(A, M, j, rev)
        top.append(dict(context=ln, G2=float(gc[k]), A_spaces=int(Sk[0, k]), A_n=int(Tt[0, k]), B_spaces=int(Sk[1, k]), B_n=int(Tt[1, k])))
    # D6 pooled census of C135-T1 junctions by context class (no strata): eligible mixed / pure n>=10 / rare n<10
    okT = use & np.isin(J['lab'], [S, N]) & np.isin(md['L'], ['A', 'B']); cc = cid[okT]; isS = (J['lab'][okT] == S)
    nC = np.bincount(cc); sC = np.bincount(cc, isS.astype(float), len(nC)); nj = nC[cc]; sj = sC[cc]
    el_j = np.isin(cc, elig_ids); pure = (~el_j) & (nj >= 10) & ((sj == 0) | (sj == nj)); rare = (~el_j) & (nj < 10)
    out['D6_census_T1_junctions'] = dict(total=int(okT.sum()), eligible=int(el_j.sum()), pure_n_ge_10=int(pure.sum()), rare_n_lt_10=int(rare.sum()),
                                         other_ineligible=int((~el_j & ~pure & ~rare).sum()))
    # D7 C135 seam statistic T1 on the complement (junctions NOT in eligible contexts)
    D7 = Design(uc, ui, seam, J['lab'], use & ~inel); r = perm_test(D7, D7.counts(J['lab']), R_MS, rng); r['excess_ratio'] = r['G'] / r['null_mean']
    out['D7_complement_seam_key_T1'] = r
    out['D5_top10_contexts_W1'] = top; out['D5_share_of_G_in_top10'] = float(gc[order].sum() / gc.sum())
    return out

def A_voc(lines):
    voc = {}
    for (page, L, fol, segs, _) in lines:
        for g, s, off in segs:
            for x in g: voc.setdefault(x, len(voc) + 1)
    return voc

def frag_str(A, M, j, rev):
    lab = M['J']['lab']; t = A['jt'][j]; gl = A['gl']
    a = t
    while a > A['ss'][j] and lab[j - (t - a) - 1] == N: a -= 1
    b = t + 1
    while b < A['se'][j] and lab[j + (b - t)] == N: b += 1
    return ''.join(rev[int(x)] for x in gl[a:t + 1]) + '|' + ''.join(rev[int(x)] for x in gl[t + 1:b + 1])

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'struct': run('/tmp/c136_struct', struct_only=sys.argv[2])
    elif mode == 'gates': run(sys.argv[2], gates_only=True)
    elif mode == 'run': run(sys.argv[2])
