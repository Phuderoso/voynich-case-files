#!/usr/bin/env python3
"""C135 - F-SPACE step 2: seam-level consistency of the scribe's CERTAIN-space rate across strata.
For each glyph seam (l1 . r1), is P(certain space '.' | seam), commas HELD OUT (junctions '.' vs no gap only), the
same across Currier A/B (T1), sections within A (T2A) and within B (T2B), and hands within language x section (T3)?
Statistic: sum over eligible (block, seam) cells of the likelihood-ratio G^2 of the stratum x {space, join} table.
Null: stratum labels permuted across folio-units (unit = folio x stratum) within block, so every junction of a unit
moves together (folio clustering kept in the null).  Gates on Latin / Italian controls with planted seam drift.

Usage:
  python3 tools/c135_seam_consistency.py struct OUT.json   design counts only (units, junctions per stratum; no rate by stratum)
  python3 tools/c135_seam_consistency.py gates OUTDIR      controls only (gates priced before the freeze; no manuscript statistic)
  python3 tools/c135_seam_consistency.py run OUTDIR        gates on controls FIRST, then the manuscript, one frozen run
Seeds 11928 (Latin design + plants), 11929 (Italian design + plants), 11930 (manuscript permutations),
11931 (manuscript-plant power check), 11932 (descriptives); 11933 reserved.  Next free 11934.
Imports the C134 parser / junction table unchanged (tools/c134_space_propensity.py sha256 6c3e5187...).
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, os, json, math, time, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c134_space_propensity as c134                     # unchanged C134 instrument (parser, junctions, controls)
from c134_space_propensity import N, S, C, ZL, IT, CORP, headers, ms_lines, ctrl_lines, junctions, sha, holm

C134_SHA = '6c3e51879cc113b08dbd791b5d91a5fbfd012e2a5f853da8363fe7190da50b60'
CONTROLS = [('latin_caesar', 'pg218.txt', 11928), ('italian_dante', 'pg1012.txt', 11929)]
SEED_PERM, SEED_MSPLANT, SEED_DESC = 11930, 11931, 11932
ALPHA = 0.05
MIN_CELL_TOT, MIN_CELL_EACH = 20, 5        # eligible (block, seam) cell: pooled n >= 20, spaces >= 5, joins >= 5
MIN_STRAT_UNITS, MIN_STRAT_JUNC = 3, 500   # a stratum enters a block only with >= 3 units and >= 500 junctions
R_MS, R_SIM = 2000, 200
LADDER = [(0.0, 200), (0.05, 100), (0.10, 200)]
DELTA_POW = 0.10                           # registered modest effect: flip prob 0.10 at a random half of eligible seams
N_MSPLANT = 100
TESTS = ['T1', 'T2A', 'T2B', 'T3']
T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)

# ------------------------------------------------------------------ manuscript junctions with page metadata
def ms_table(path=ZL):
    meta = headers(path); lines = ms_lines(path); J = junctions(lines)
    pages = []; seen = {}
    for (page, *_r) in lines:
        if page not in seen: seen[page] = len(pages); pages.append(page)
    pg = np.array(pages)[J['page']]
    md = {k: np.array([meta.get(p, {}).get(k) or '' for p in pg]) for k in ('L', 'I', 'H')}
    return J, md

def design(test, md, fol):
    """returns per-junction (unit key, block, stratum) for the test; '' block = junction not in the test."""
    L, I, H = md['L'], md['I'], md['H']; n = len(L)
    blk = np.full(n, '', object); st = np.full(n, '', object)
    if test == 'T1':  ok = np.isin(L, ['A', 'B']); blk[ok] = 'all'; st[ok] = L[ok]
    elif test == 'T2A': ok = L == 'A'; blk[ok] = 'A'; st[ok] = I[ok]
    elif test == 'T2B': ok = L == 'B'; blk[ok] = 'B'; st[ok] = I[ok]
    elif test == 'T3':
        ok = np.isin(L, ['A', 'B']) & (H != '') & (H != '@')
        blk[ok] = np.char.add(np.char.add(L[ok].astype(str), '/'), I[ok].astype(str)); st[ok] = H[ok]
    unit = np.array([f'{b}|{s}|{f}' if b else '' for b, s, f in zip(blk, st, fol)], object)
    uniq, inv = np.unique(unit.astype(str), return_inverse=True)
    codes = {u: i for i, u in enumerate(x for x in uniq if x)}
    remap = np.array([codes.get(u, -1) for u in uniq]); uinfo = [tuple(u.split('|')[:2]) for u in uniq if u]
    return remap[inv], uinfo

# ------------------------------------------------------------------ core statistic
class Design:
    """units x seams count matrices per block, strata filter, eligible cells.
    ucode: int unit code per junction (-1 = not in the test); uinfo[code] = (block, stratum)."""
    def __init__(self, ucode, uinfo, seam, lab, use):
        self.blocks = []; self.dropped = []
        keep = use & (ucode >= 0) & ((lab == S) | (lab == N)); nU = len(uinfo)
        ujun = np.bincount(ucode[keep], minlength=nU)
        ub = np.full(nU + 1, -1); ui = np.full(nU + 1, -1)        # index nU = sentinel for code -1
        for b in sorted(set(x[0] for x in uinfo)):
            units = [u for u in range(nU) if uinfo[u][0] == b and ujun[u] > 0]
            strata = sorted(set(uinfo[u][1] for u in units)); good = []
            for s_ in strata:
                us = [u for u in units if uinfo[u][1] == s_]; nj = int(ujun[us].sum())
                if len(us) >= MIN_STRAT_UNITS and nj >= MIN_STRAT_JUNC: good.append(s_)
                else: self.dropped.append(dict(block=b, stratum=s_, units=len(us), junctions=nj))
            if len(good) < 2:
                self.dropped.append(dict(block=b, reason='< 2 qualifying strata', strata=good)); continue
            units = [u for u in units if uinfo[u][1] in good]
            self.blocks.append(dict(name=b, units=units, strata=good, lab=np.array([good.index(uinfo[u][1]) for u in units]),
                                    ujun=np.array([int(ujun[u]) for u in units])))
            for i, u in enumerate(units): ub[u] = len(self.blocks) - 1; ui[u] = i
        code = np.where(ucode >= 0, ucode, nU)
        self.ublock = ub[code]; self.uidx = ui[code]; self.keep = keep & (self.ublock >= 0); self.seam = seam

    def counts(self, lab):
        """per block: (Smat, Nmat) units x seams, and eligible seam mask."""
        out = []; nseam = int(self.seam.max()) + 1
        for bi, B in enumerate(self.blocks):
            m = self.keep & (self.ublock == bi); ui = self.uidx[m]; sm = self.seam[m]; isS = (lab[m] == S).astype(float)
            key = ui * nseam + sm
            Sm = np.bincount(key, isS, len(B['units']) * nseam).reshape(-1, nseam)
            Tm = np.bincount(key, None, len(B['units']) * nseam).reshape(-1, nseam)
            Ssum, Tsum = Sm.sum(0), Tm.sum(0)
            el = (Tsum >= MIN_CELL_TOT) & (Ssum >= MIN_CELL_EACH) & (Tsum - Ssum >= MIN_CELL_EACH)
            out.append((Sm[:, el], (Tm - Sm)[:, el], el))
        return out

def g2_from(Sk, Nk):
    """Sk, Nk: (..., k, seams) stratum totals -> G^2 summed over seams (last two axes)."""
    T = Sk + Nk; Ss = Sk.sum(-2, keepdims=True); Ns = Nk.sum(-2, keepdims=True); Tt = Ss + Ns
    with np.errstate(divide='ignore', invalid='ignore'):
        Es = T * Ss / Tt; En = T * Ns / Tt
        a = np.where(Sk > 0, Sk * np.log(Sk / Es), 0.0); b = np.where(Nk > 0, Nk * np.log(Nk / En), 0.0)
    return 2 * (a + b).sum((-2, -1))

def perm_test(D, cnt, R, rng, return_null=False):
    """observed G (sum over blocks) and permutation null: labels permuted across units within block."""
    obs = 0.0; null = np.zeros(R)
    for B, (Sm, Nm, el) in zip(D.blocks, cnt):
        k = len(B['strata']); lab = B['lab']; n = len(lab)
        oh = np.zeros((k, n)); oh[lab, np.arange(n)] = 1
        obs += g2_from(oh @ Sm, oh @ Nm)
        for r0 in range(0, R, 500):
            rr = min(500, R - r0)
            perms = np.argsort(rng.random((rr, n)), 1); pl = lab[perms]
            OH = np.zeros((rr, k, n)); OH[np.arange(rr)[:, None], pl, np.arange(n)[None, :]] = 1
            null[r0:r0 + rr] += g2_from(OH @ Sm, OH @ Nm)
    p = (1 + (null >= obs - 1e-9).sum()) / (R + 1)
    out = dict(G=float(obs), null_mean=float(null.mean()), null_sd=float(null.std()), p=float(p),
               null_q=[float(x) for x in np.percentile(null, [5, 50, 95, 99])],
               frac_null_ties=float((np.abs(null - obs) < 1e-9).mean()))
    if return_null: out['null'] = null
    return out

def plant(D, lab0, delta, rng):
    """in each block: one target stratum (prob. proportional to its junctions); at a random half of the block's
    eligible seams, each target-stratum junction's space/join label is flipped with probability delta."""
    lab = lab0.copy()
    if delta == 0: return lab
    cnt = D.counts(lab0)
    for B, (_, _, el) in zip(D.blocks, cnt):
        w = np.array([B['ujun'][B['lab'] == j].sum() for j in range(len(B['strata']))], float)
        tgt = rng.choice(len(w), p=w / w.sum()); bi = D.blocks.index(B); tu = np.flatnonzero(B['lab'] == tgt)
        es = np.flatnonzero(el); ch = rng.choice(es, len(es) // 2, replace=False)
        m = np.flatnonzero(D.keep & (D.ublock == bi) & np.isin(D.uidx, tu) & np.isin(D.seam, ch))
        fl = m[rng.random(len(m)) < delta]
        lab[fl] = np.where(lab[fl] == S, N, S)
    return lab

def struct_of(D, lab):
    out = []
    for B in D.blocks:
        out.append(dict(block=B['name'], strata={s_: dict(units=int((B['lab'] == j).sum()), junctions=int(B['ujun'][B['lab'] == j].sum()))
                                                 for j, s_ in enumerate(B['strata'])}))
    cnt = D.counts(lab)
    return dict(blocks=out, eligible_cells=[int(el.sum()) for (_, _, el) in cnt], dropped=D.dropped,
                distinct_arrangements=[float(math.lgamma(len(B['lab']) + 1) - sum(math.lgamma((B['lab'] == j).sum() + 1) for j in range(len(B['strata'])))) / math.log(10)
                                       for B in D.blocks])

# ------------------------------------------------------------------ controls matched to each test's unit design
def control_parse(fname):
    lines = ctrl_lines(fname); J = junctions(lines); G = J['G']
    return dict(nlines=len(lines), J=J, per_line=np.bincount(J['line'], None, len(lines)), seam=J['ctx'][:, 1] * G + J['ctx'][:, 2])

def control_design(P, D, rng):
    """fresh matched design: the manuscript units of the test (block, stratum, junction count) are laid over
    consecutive control lines in a RANDOM unit order (re-drawn every simulation), so labels are exchangeable."""
    J = P['J']; units = [(bi, int(B['lab'][i]), B['ujun'][i]) for bi, B in enumerate(D.blocks) for i in range(len(B['units']))]
    need = sum(u[2] for u in units); scale = min(1.0, 0.98 * len(J['lab']) / need)
    order = rng.permutation(len(units)); line_unit = np.full(P['nlines'], -1); li = 0; pl = P['per_line']
    for o in order:
        tgt = units[o][2] * scale; got = 0
        while got < tgt and li < P['nlines']: line_unit[li] = o; got += pl[li]; li += 1
    ucode = line_unit[J['line']]; uinfo = [(str(u[0]), str(u[1])) for u in units]
    Dc = Design(ucode, uinfo, P['seam'], J['lab'], ~J['excl'])
    return Dc, J['lab'], dict(scale=float(scale), junctions_used=int((ucode >= 0).sum()), lines_used=int((line_unit >= 0).sum()))

def gates_for(test, D):
    res = {}
    for name, fname, seed in CONTROLS:
        rng = np.random.default_rng([seed, TESTS.index(test)]); P = control_parse(fname)
        Dc, lab0, info = control_design(P, D, rng); info.update(file=fname, sha256=sha(os.path.join(CORP, fname)), ladder=[])
        info['struct_first_design'] = struct_of(Dc, lab0)
        for delta, nsim in LADDER:
            rej = 0; ps = []
            for _ in range(nsim):
                Dc, lab0, _ = control_design(P, D, rng)          # fresh random design every simulation
                lab = plant(Dc, lab0, delta, rng); r = perm_test(Dc, Dc.counts(lab), R_SIM, rng)
                rej += r['p'] <= ALPHA; ps.append(r['p'])
            info['ladder'].append(dict(delta=delta, nsim=nsim, rej=rej / nsim, median_p=float(np.median(ps))))
            log(f'  {test} {name} delta={delta:.2f} n={nsim}: rej {rej/nsim:.3f}')
        Lr = {d['delta']: d['rej'] for d in info['ladder']}
        info['gates'] = {'G-FPR (rej at delta 0 <= 0.10)': Lr[0.0] <= 0.10, f'G-POW (rej at delta {DELTA_POW} >= 0.80)': Lr[DELTA_POW] >= 0.80}
        res[name] = info
    res['pass'] = all(all(res[n]['gates'].values()) for n, _, _ in CONTROLS)
    return res

def ms_designs(path=ZL):
    J, md = ms_table(path); G = J['G']; seam = J['ctx'][:, 1] * G + J['ctx'][:, 2]
    use = ~J['excl'] & np.isin(md['L'], ['A', 'B'])
    out = {}
    for t in TESTS:
        uc, ui = design(t, md, J['fol']); out[t] = Design(uc, ui, seam, J['lab'], use)
    return J, md, seam, use, out

def run(outdir, gates_only=False, struct_only=None):
    os.makedirs(outdir, exist_ok=True)
    R = dict(cycle='C135', tool_sha256=sha(os.path.abspath(__file__)), c134_sha256=sha(os.path.join(HERE, 'c134_space_propensity.py')),
             zl_sha256=sha(ZL), started=time.strftime('%Y-%m-%d %H:%M:%S %Z'), gates={}, struct={})
    assert R['c134_sha256'] == C134_SHA, 'C134 tool changed'
    J, md, seam, use, Ds = ms_designs()
    for t in TESTS: R['struct'][t] = struct_of(Ds[t], J['lab']); log(t, json.dumps(R['struct'][t]))
    if struct_only: json.dump(R, open(struct_only, 'w'), indent=1); return
    for t in TESTS:
        if not Ds[t].blocks: R['gates'][t] = dict(pass_=False, structural='NOT TESTABLE (structure: < 2 qualifying strata)'); continue
        g = gates_for(t, Ds[t]); R['gates'][t] = g; log(t, 'gates pass' if g['pass'] else 'gates FAIL')
    json.dump(R, open(os.path.join(outdir, 'C135_gates.json' if gates_only else 'C135_results.json'), 'w'), indent=1, default=float)
    if gates_only: return
    # ---------------- manuscript (frozen)
    R['manuscript'] = {}; ps = []
    for t in TESTS:
        D = Ds[t]
        if not D.blocks: R['manuscript'][t] = dict(verdict='NOT TESTABLE (structure)'); ps.append(1.0); continue
        rng = np.random.default_rng([SEED_PERM, TESTS.index(t)])
        r = perm_test(D, D.counts(J['lab']), R_MS, rng); r['excess_ratio'] = r['G'] / r['null_mean']
        rp = np.random.default_rng([SEED_MSPLANT, TESTS.index(t)]); hit = 0
        for _ in range(N_MSPLANT):
            lab = plant(D, J['lab'], DELTA_POW, rp); hit += perm_test(D, D.counts(lab), R_SIM, rp)['p'] <= ALPHA
        r['ms_plant_power'] = hit / N_MSPLANT
        r['per_stratum'] = per_stratum(D, J['lab'])
        R['manuscript'][t] = r; ps.append(r['p']); log(t, json.dumps({k: v for k, v in r.items() if k != 'per_stratum'}))
    hp = holm(ps)
    for t, h in zip(TESTS, hp):
        m = R['manuscript'][t]; m['holm'] = h
        if 'G' not in m: continue
        if not R['gates'][t]['pass']: m['verdict'] = 'NOT TESTABLE (control gates)'
        elif h <= ALPHA: m['verdict'] = 'DRIFT (seam-level certain-space rate differs between strata beyond folio-to-folio variation)'
        elif m['ms_plant_power'] >= 0.80: m['verdict'] = f'NO DRIFT DETECTED; drift of delta {DELTA_POW} at half the seams EXCLUDED'
        else: m['verdict'] = 'NO DRIFT DETECTED; NOT EXCLUDED (manuscript-plant power < 0.80)'
    # ---------------- registered descriptives (not in Holm)
    R['descriptive'] = descriptives(J, md, seam, use, Ds)
    R['finished'] = time.strftime('%Y-%m-%d %H:%M:%S %Z')
    json.dump(R, open(os.path.join(outdir, 'C135_results.json'), 'w'), indent=1, default=float)
    log('verdicts', json.dumps({t: R['manuscript'][t].get('verdict') for t in TESTS}))

def per_stratum(D, lab):
    out = []
    for B, (Sm, Nm, el) in zip(D.blocks, D.counts(lab)):
        row = dict(block=B['name'], eligible_seams=int(el.sum()), strata={})
        for j, s_ in enumerate(B['strata']):
            m = B['lab'] == j; s = float(Sm[m].sum()); n = float(Nm[m].sum())
            row['strata'][s_] = dict(units=int(m.sum()), spaces=int(s), joins=int(n), space_rate_eligible=s / max(s + n, 1))
        out.append(row)
    return out

def descriptives(J, md, seam, use, Ds):
    out = {}; rng = np.random.default_rng(SEED_DESC)
    # D1 transcriber doubt: comma vs (space or join) rate per seam across strata, same null
    lab1 = np.where(J['lab'] == C, S, N)
    for t in ('T1',):
        uc, ui = design(t, md, J['fol']); D = Design(uc, ui, seam, lab1, use)
        out[f'D1_comma_rate_{t}'] = perm_test(D, D.counts(lab1), R_MS, rng)
    # D2 four-glyph context (l2 l1 . r1 r2) instead of the seam, T1
    G = J['G']; c = J['ctx']; k4 = ((c[:, 0] * G + c[:, 1]) * G + c[:, 2]) * G + c[:, 3]; _, k4 = np.unique(k4, return_inverse=True)
    uc, ui = design('T1', md, J['fol']); D = Design(uc, ui, k4, J['lab'], use)
    out['D2_context4_T1'] = perm_test(D, D.counts(J['lab']), R_MS, rng)
    # D3 T1 decomposition: per-seam log odds ratio B vs A (0.5 corrected), inverse-variance common shift + residual Q
    D = Ds['T1']; (Sm, Nm, el), = D.counts(J['lab']); B = D.blocks[0]; a = B['lab'] == B['strata'].index('A'); b = ~a
    sa, na, sb, nb = Sm[a].sum(0) + .5, Nm[a].sum(0) + .5, Sm[b].sum(0) + .5, Nm[b].sum(0) + .5
    lor = np.log(sb / nb) - np.log(sa / na); v = 1 / sa + 1 / na + 1 / sb + 1 / nb; w = 1 / v
    mu = (w * lor).sum() / w.sum(); Q = (w * (lor - mu) ** 2).sum()
    out['D3_T1_logOR_B_vs_A'] = dict(common_shift=float(mu), se=float(w.sum() ** -0.5), Q=float(Q), df=int(len(lor) - 1),
                                     frac_seams_B_higher=float((lor > 0).mean()), n_seams=int(len(lor)))
    # D4 IT2a concordance (Takahashi's spaces; no comma mark, so his '.' includes ZL's doubtful gaps)
    try:
        J2, md2, seam2, use2, Ds2 = ms_designs(IT)
        out['D4_IT2a'] = {t: (perm_test(Ds2[t], Ds2[t].counts(J2['lab']), R_MS, rng) if Ds2[t].blocks else 'NOT TESTABLE (structure)') for t in TESTS}
    except Exception as e: out['D4_IT2a'] = f'NOT TESTABLE ({e})'
    return out

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'struct': run('/tmp/c135_struct', struct_only=sys.argv[2])
    elif mode == 'gates': run(sys.argv[2], gates_only=True)
    elif mode == 'run': run(sys.argv[2])
