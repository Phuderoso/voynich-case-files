#!/usr/bin/env python3
"""C135 POST-HOC (labelled, not registered): which seams carry the T1 (A vs B) G^2? Prints the 10 largest per-seam
G^2 contributions with A and B rates, and how many seams carry half of the total. Descriptive only; no p value.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, c135_seam_consistency as m
J, md, seam, use, Ds = m.ms_designs(); D = Ds['T1']; (Sm, Nm, el), = D.counts(J['lab']); B = D.blocks[0]
a = B['lab'] == B['strata'].index('A'); k = np.vstack([a, ~a]).astype(float)
Sk, Nk = k @ Sm, k @ Nm
per = np.array([m.g2_from(Sk[:, [i]], Nk[:, [i]]) for i in range(Sm.shape[1])])
G = J['G']; ids = np.flatnonzero(el)
vocab = {'^': 0, '$': 1}                       # rebuild the C134 glyph ids in the same insertion order
for (page, L, fol, segs, _) in m.ms_lines(m.ZL):
    for g, s_, off in segs:
        for x in g: vocab.setdefault(x, len(vocab))
assert len(vocab) == G, 'vocab rebuild mismatch'
glyphs = {v: k for k, v in vocab.items()}
order = np.argsort(-per); tot = per.sum(); cum = np.cumsum(per[order])
out = dict(total_G2=float(tot), n_seams=int(len(per)), seams_for_half=int(np.searchsorted(cum, tot / 2) + 1), top=[])
for i in order[:10]:
    s = int(ids[i]); l1, r1 = divmod(s, G)
    lab = glyphs[l1] + '.' + glyphs[r1]
    out['top'].append(dict(seam=lab, G2=float(per[i]), rate_A=float(Sk[0, i] / (Sk[0, i] + Nk[0, i])), n_A=int(Sk[0, i] + Nk[0, i]),
                           rate_B=float(Sk[1, i] / (Sk[1, i] + Nk[1, i])), n_B=int(Sk[1, i] + Nk[1, i])))
print(json.dumps(out, indent=1))
