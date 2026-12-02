#!/usr/bin/env python3
"""C138 (new family F-REPL step 1: independent replication of an outside pre-registration).
Question: does the line-reset of word-edge coupling registered on OSF (doi 10.17605/osf.io/bc5zr, 'Replication of
line-bounded word-edge coupling...', registered 2026-11-01, H1) replicate with OUR OWN code on the same three files?
H1 (OSF wording): in Currier B, edge coupling across a line break is far below that across an ordinary space
 (R_line below the midpoint M_line), in every transcription. We re-implement from the registration text only; we have
 not seen the authors' code or results (their project node is private). Differences from their plan are listed in
 case-file/C138-osf-line-reset.md.
DATA: T0 ZL3b-n (bf5b6d4a...), T1 IT2a-n (7f27a8b0...), T2 RF1b-e (e7d3238e..., sha matches the OSF registration).
 Currier language ($L) and hand ($H) from the ZL3b page headers, by page. Paragraph text only (P loci).
 Paragraph starts: '<%>' in T0/T1; T2 has none, so ZL3b's paragraph-start loci (page.line) are carried over (OSF rule).
 Separators: '.' space, ',' uncertain space, '<->' drawing gap; line break = last word of line i -> first word of line
 i+1, same page, consecutive P lines, line i+1 not a paragraph start and line i not ending a paragraph ('<$>').
 '[a:b]' -> a; '{}' and "'" removed; '@nnn;' high-ascii codes and any non [a-z] token -> unreadable; a pair with an
 unreadable word is dropped (share printed).
GLYPHS (primary, OSF rule): cth ckh cph cfh ch sh iin in ee collapsed to one symbol; H5 variant: raw EVA characters.
STATISTICS: edge excess(class) = plug-in MI(last glyph; next first glyph) - mean MI under P 200 permutations of the next
 first glyphs within the class. R_line = excess(line) / excess(space).
INTERVAL: 95% percentile interval from a paragraph-block bootstrap (B 1000; each replicate recomputes both excesses with
 P_B 50 permutations).
CALIBRATION (planted controls, our own construction): each transcription's own Currier B paragraph/line/word-count
 structure is refilled from its own valid B word pool by an edge Markov sampler: first glyph f ~ P(f | last glyph of
 the previous word) estimated from that transcription's real B space pairs, then a uniform pool word starting with f.
 RULE: the rule runs through line breaks. PAUSE: each line's first word is a uniform pool word. 10 seeds each.
 M_line = (mean R_line RULE + mean R_line PAUSE) / 2. G-SEP: mean RULE - mean PAUSE >= 4 pooled sd (OSF rule).
 G-REC (our addition, planted recovery with the same interval, B 200, P_B 20): >= 9/10 PAUSE intervals wholly below
 M_line, and <= 1/10 RULE intervals wholly below M_line. A transcription failing either gate: H1 NOT TESTABLE there.
DECISION (per transcription): interval wholly below M_line -> SUPPORTED; wholly above -> REFUTED; else INCONCLUSIVE.
 Overall H1: REPLICATED if SUPPORTED in all three; REFUTED if REFUTED in any; else INCONCLUSIVE / PARTIAL.
 Conjunction over transcriptions (intersection-union), so no multiplicity correction is needed for the 'all' claim.
SECONDARY (decision per OSF H4/H5, reported, not part of the primary verdict): per hand with >= 2000 space and >= 300
 line pairs in Currier B (interval vs that transcription's M_line); raw glyphs (calibration re-run with raw glyphs).
EXPLORATORY: Currier A R_line; R_unc and R_gap where marked.
Seeds: 11943 (real permutations + bootstrap), 11944 (calibration sims), 11945 (sim intervals). Next free 11946.
Run: python3 tools/c138_osf_line_reset.py struct; then 'run ZL3b', 'run IT2a', 'run RF1b' (separate processes, same seeds
 per transcription), then 'merge' -> analysis/C138_results.json.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, re, json, time
import numpy as np
from collections import OrderedDict, defaultdict
T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)
FILES = OrderedDict([('ZL3b', 'data/ZL3b-n.txt'), ('IT2a', 'data/IT2a-n.txt'), ('RF1b', 'data/RF1b-e.txt')])
P, B, PB, NSIM, BS, PBS = 200, 1000, 50, 10, 200, 20
S_REAL, S_SIM, S_SIMCI = 11943, 11944, 11945
GLY = re.compile(r'cth|ckh|cph|cfh|ch|sh|iin|in|ee|.')
LOC = re.compile(r'<(f\w+)\.(\d+),([@+=*&~-])(\w+)>\s*(.*)')

def meta():
    M = {}
    for raw in open(FILES['ZL3b'], encoding='latin-1'):
        m = re.match(r'<(f\w+)>\s*<!(.*)>', raw)
        if m:
            d = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); M[m.group(1)] = (d.get('L', '?'), d.get('H', '?'))
    starts = set()
    for raw in open(FILES['ZL3b'], encoding='latin-1'):
        m = LOC.match(raw.rstrip('\n'))
        if m and m.group(4).startswith('P') and '<%>' in m.group(5): starts.add((m.group(1), m.group(2)))
    return M, starts

def toks(t):
    t = re.sub(r'<!.*?>', '', t); t = t.replace('<->', ' G ')
    t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'@\d+;', '?', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = t.replace('{', '').replace('}', '').replace("'", '').replace('!', '').strip()
    parts = re.split(r'(\.|,| G )', t); words, seps = [], []
    for i, p in enumerate(parts):
        if i % 2 == 0:
            p = p.strip()
            if p == '' and i > 0: words.append(None)
            elif p != '': words.append(p if re.fullmatch(r'[a-z]+', p) else None)
        else: seps.append({'.': 'space', ',': 'unc'}.get(p, 'gap'))
    # align: words/seps counts
    if len(words) != len(seps) + 1:  # malformed (leading/trailing separator): fall back to drop
        words = [w for w in words]; seps = seps[:max(0, len(words) - 1)]
    return words, seps

def parse(name, M, starts):
    """-> list of paragraphs: dict(page, lang, hand, lines=[(words, seps)])"""
    paras, cur, prev = [], None, None
    for raw in open(FILES[name], encoding='latin-1'):
        m = LOC.match(raw.rstrip('\n'))
        if not m or not m.group(4).startswith('P'): continue
        page, ln, t = m.group(1), m.group(2), m.group(5)
        is_start = ('<%>' in t) if name != 'RF1b' else ((page, ln) in starts)
        if cur is None or cur['page'] != page or is_start or (prev is not None and prev):
            cur = {'page': page, 'lang': M.get(page, ('?', '?'))[0], 'hand': M.get(page, ('?', '?'))[1], 'lines': []}
            paras.append(cur)
        cur['lines'].append(toks(t)); prev = ('<$>' in t) if name != 'RF1b' else False
    return paras

def segs(w, raw):
    return list(w) if raw else GLY.findall(w)

def pairs(paras, raw=False):
    """-> dict class -> list of (last, first, para_index); plus dropped counts"""
    out = defaultdict(list); drop = defaultdict(int)
    for pi, p in enumerate(paras):
        for li, (ws, ss) in enumerate(p['lines']):
            for i, s in enumerate(ss):
                a, b = ws[i], ws[i + 1] if i + 1 < len(ws) else None
                if a and b: out[s].append((segs(a, raw)[-1], segs(b, raw)[0], pi))
                else: drop[s] += 1
            if li + 1 < len(p['lines']):
                a = ws[-1] if ws else None; nb = p['lines'][li + 1][0]; b = nb[0] if nb else None
                if a and b: out['line'].append((segs(a, raw)[-1], segs(b, raw)[0], pi))
                else: drop['line'] += 1
    return out, drop

def mi(x, y, kx, ky):
    j = np.bincount(x * ky + y, minlength=kx * ky).astype(float).reshape(kx, ky); n = j.sum()
    px, py = j.sum(1), j.sum(0); nz = j > 0
    return float((j[nz] / n * np.log2(j[nz] * n / np.outer(px, py)[nz])).sum())

class Cls:
    def __init__(self, prs, enc):
        self.x = np.array([enc[a] for a, b, _ in prs], int); self.y = np.array([enc[b] for a, b, _ in prs], int)
        self.g = np.array([g for _, _, g in prs], int); self.k = len(enc)
    def excess(self, rng, perms, idx=None):
        x, y = (self.x, self.y) if idx is None else (self.x[idx], self.y[idx])
        if len(x) < 2: return float('nan')
        m = mi(x, y, self.k, self.k); nul = [mi(x, rng.permutation(y), self.k, self.k) for _ in range(perms)]
        return m - float(np.mean(nul))

def rline(pr, rng, perms=P, boot=0, pb=PB, classes=('line',)):
    syms = sorted({s for c in pr for a, b, _ in pr[c] for s in (a, b)}); enc = {s: i for i, s in enumerate(syms)}
    C = {c: Cls(pr[c], enc) for c in pr if len(pr[c])}
    sp = C['space'].excess(rng, perms); res = {'n': {c: len(pr[c]) for c in pr}, 'exc_space': sp}
    for c in classes:
        if c in C:
            e = C[c].excess(rng, perms); res['exc_' + c] = e; res['R_' + c] = e / sp
    if boot:
        groups = np.unique(np.concatenate([C[c].g for c in ('space', 'line')]))
        byg = {c: defaultdict(list) for c in ('space', 'line')}
        for c in ('space', 'line'):
            for i, g in enumerate(C[c].g): byg[c][g].append(i)
        Rb = []
        for _ in range(boot):
            gs = rng.choice(groups, len(groups), replace=True)
            ix = {c: np.array([i for g in gs for i in byg[c].get(g, [])], int) for c in ('space', 'line')}
            es = C['space'].excess(rng, pb, ix['space']); el = C['line'].excess(rng, pb, ix['line'])
            Rb.append(el / es)
        Rb = np.array(Rb); res['ci'] = [float(np.percentile(Rb, 2.5)), float(np.percentile(Rb, 97.5))]
    return res

def simulate(paras, pr_space, rng, mode, raw=False):
    """refill the Currier B structure; returns pairs dict (space + line only)"""
    pool = [w for p in paras for ws, _ in p['lines'] for w in ws if w]
    byf = defaultdict(list)
    for w in pool: byf[segs(w, raw)[0]].append(w)
    trans = defaultdict(lambda: defaultdict(int))
    for a, b, _ in pr_space: trans[a][b] += 1
    T = {a: (list(d.keys()), np.array(list(d.values()), float) / sum(d.values())) for a, d in trans.items()}
    def nxt(prev):
        la = segs(prev, raw)[-1]
        if la not in T: return pool[rng.integers(len(pool))]
        ks, pv = T[la]; f = ks[rng.choice(len(ks), p=pv)]
        if f not in byf: return pool[rng.integers(len(pool))]
        L = byf[f]; return L[rng.integers(len(L))]
    out = defaultdict(list)
    for pi, p in enumerate(paras):
        prev = None
        for li, (ws, _) in enumerate(p['lines']):
            n = len(ws); line = []
            for i in range(n):
                if prev is None or (i == 0 and mode == 'PAUSE'): w = pool[rng.integers(len(pool))]
                else: w = nxt(prev)
                if i == 0 and li > 0: out['line'].append((segs(prev, raw)[-1], segs(w, raw)[0], pi))
                elif i > 0: out['space'].append((segs(prev, raw)[-1], segs(w, raw)[0], pi))
                line.append(w); prev = w
    return out

def calibrate(paras, prs, raw, seed_sim, seed_ci, ci=True):
    rs = np.random.default_rng(seed_sim); rc = np.random.default_rng(seed_ci); R = {'RULE': [], 'PAUSE': []}; sims = {}
    for mode in ('RULE', 'PAUSE'):
        sims[mode] = [simulate(paras, prs['space'], rs, mode, raw) for _ in range(NSIM)]
        R[mode] = [rline(s, rc, perms=P)['R_line'] for s in sims[mode]]
    mR, mP = float(np.mean(R['RULE'])), float(np.mean(R['PAUSE']))
    psd = float(np.sqrt((np.var(R['RULE'], ddof=1) + np.var(R['PAUSE'], ddof=1)) / 2)); M = (mR + mP) / 2
    out = {'R_RULE': R['RULE'], 'R_PAUSE': R['PAUSE'], 'M_line': M, 'sep_sd': (mR - mP) / psd if psd > 0 else float('inf')}
    out['G_SEP'] = out['sep_sd'] >= 4
    if ci:
        below = {m: sum(1 for s in sims[m] if rline(s, rc, perms=PBS, boot=BS, pb=PBS)['ci'][1] < M) for m in sims}
        out['rec_PAUSE_below'] = below['PAUSE']; out['fp_RULE_below'] = below['RULE']
        out['G_REC'] = below['PAUSE'] >= 9 and below['RULE'] <= 1
    return out

def decide(ci, M):
    return 'SUPPORTED' if ci[1] < M else ('REFUTED' if ci[0] > M else 'INCONCLUSIVE')

def main(mode, only=None):
    if mode == 'merge':
        res = {'tool': 'c138_osf_line_reset.py', 'mode': 'run'}
        for n in FILES: res[n] = json.load(open(f'analysis/C138_results_{n}.json'))[n]
        dec = [res[n]['H1'] for n in FILES]
        res['H1_overall'] = ('REPLICATED' if all(d == 'SUPPORTED' for d in dec) else
                             'REFUTED' if any(d == 'REFUTED' for d in dec) else
                             'NOT TESTABLE' if all(d == 'NOT TESTABLE' for d in dec) else 'INCONCLUSIVE / PARTIAL')
        log('H1 overall', res['H1_overall'], dec); json.dump(res, open('analysis/C138_results.json', 'w'), indent=1, default=float); return
    M, starts = meta(); res = {'tool': 'c138_osf_line_reset.py', 'mode': mode}
    for name in FILES:
        if only and name != only: continue
        paras = parse(name, M, starts)
        Bp = [p for p in paras if p['lang'] == 'B']; Ap = [p for p in paras if p['lang'] == 'A']
        prB, dB = pairs(Bp); r = {'paras_B': len(Bp), 'pairs_B': {c: len(v) for c, v in prB.items()}, 'dropped_B': dict(dB)}
        hands = defaultdict(list)
        for p in Bp: hands[p['hand']].append(p)
        r['hands'] = {h: {c: len(v) for c, v in pairs(ps)[0].items()} for h, ps in sorted(hands.items())}
        log(name, json.dumps(r))
        if mode == 'struct': res[name] = r; continue
        cal = calibrate(Bp, prB, False, S_SIM, S_SIMCI); r['cal'] = cal
        log(name, 'cal', {k: v for k, v in cal.items() if not k.startswith('R_')})
        rng = np.random.default_rng(S_REAL)
        real = rline(prB, rng, boot=B, classes=('line', 'unc', 'gap')); r['real'] = real
        ok = cal['G_SEP'] and cal['G_REC']
        r['H1'] = decide(real['ci'], cal['M_line']) if ok else 'NOT TESTABLE'
        log(name, 'H1', r['H1'], 'R_line', round(real['R_line'], 4), 'CI', [round(c, 4) for c in real['ci']], 'M', round(cal['M_line'], 4))
        r['H4'] = {}
        for h, ps in sorted(hands.items()):
            ph, _ = pairs(ps)
            if len(ph.get('space', [])) >= 2000 and len(ph.get('line', [])) >= 300:
                rh = rline(ph, rng, boot=B); r['H4'][h] = {'R_line': rh['R_line'], 'ci': rh['ci'], 'n': rh['n'],
                    'dec': decide(rh['ci'], cal['M_line']) if ok else 'NOT TESTABLE'}
                log(name, 'hand', h, r['H4'][h]['dec'], round(rh['R_line'], 4), [round(c, 4) for c in rh['ci']])
        prR, _ = pairs(Bp, raw=True); calR = calibrate(Bp, prR, True, S_SIM, S_SIMCI, ci=False)
        rr = rline(prR, rng, boot=B); okR = calR['G_SEP']
        r['H5'] = {'R_line': rr['R_line'], 'ci': rr['ci'], 'M_line_raw': calR['M_line'], 'sep_sd': calR['sep_sd'],
                   'dec': decide(rr['ci'], calR['M_line']) if okR else 'NOT TESTABLE'}
        log(name, 'H5 raw', r['H5']['dec'], round(rr['R_line'], 4), [round(c, 4) for c in rr['ci']])
        prA, _ = pairs(Ap); ra = rline(prA, rng, classes=('line', 'unc', 'gap')); r['explor_A'] = ra
        log(name, 'A (explor)', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in ra.items()})
        res[name] = r
    if mode == 'run' and only: json.dump(res, open(f'analysis/C138_results_{only}.json', 'w'), indent=1, default=float)
    log('done')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'struct', sys.argv[2] if len(sys.argv) > 2 else None)
