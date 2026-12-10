"""C158 condition 3 (Kryptos, 2026-12-10): null-only size-gate pass probability. No data is read.
H0 (calibrated test): the N shuffled-reference E values and the 160 unplanted shuffled held-out E values are iid from one
continuous distribution. C157 convention (tools/c154_generator_strat.py pup, imported unchanged by C157):
p_up(x) = (1 + #{ref >= x}) / (N + 1); hit iff p_up <= ALPHA_H = 0.0125; gate passes iff hits / 160 <= SIZE_BAR = 0.025.
hit iff #{ref >= x} <= k*, k* = floor(ALPHA_H (N+1) - 1) -> x above the (k*+1)-th largest reference value.
Tail mass above that order statistic U ~ Beta(k*+1, N-k*); given the shared reference, hits ~ Binomial(160, U);
so hits ~ BetaBinomial(160, k*+1, N-k*). Exact, then checked by Monte Carlo with the literal pup rule."""
import json, sys, math
import numpy as np
from scipy.stats import betabinom, binom

ALPHA_H, SIZE_BAR, NH = 0.0125, 0.025, 160
def kstar(N):  # largest k with (1+k)/(N+1) <= ALPHA_H, exact integer arithmetic (0.0125 = 1/80)
    return max(k for k in range(N + 1) if 80 * (1 + k) <= (N + 1))
def maxhits(bar=SIZE_BAR):
    return max(h for h in range(NH + 1) if h / NH <= bar)
def calc(N, bar=SIZE_BAR):
    k = kstar(N); a, b = k + 1, N - k; h = maxhits(bar); d = betabinom(NH, a, b)
    p = float(d.cdf(h))
    return dict(N=N, kstar=k, hit_rule=f'x > {k + 1}-th largest of {N} reference values', U_beta=[a, b],
                exact_alpha=a / (N + 1), max_hits_pass=h, mean_hits=float(d.mean()), var_hits=float(d.var()),
                var_if_binomial=float(NH * a / (N + 1) * (1 - a / (N + 1))),
                P_pass=p, P_fail=1 - p, P_pass_binomial_no_overdispersion=float(binom(NH, a / (N + 1)).cdf(h)),
                P_both_levels_bonferroni_lower=max(0.0, 1 - 2 * (1 - p)), P_both_if_independent=p * p,
                P_both_if_identical=p, P_hits_ge_5=1 - float(d.cdf(4)), P_hits_ge_6=1 - float(d.cdf(5)),
                pmf_0_10=[float(d.pmf(i)) for i in range(11)])
def mc(N, reps=200000, seed=158):
    rng = np.random.default_rng(seed); h = maxhits(); k = kstar(N); passes = 0; hits_all = np.empty(reps, int)
    for r in range(reps):
        ref = rng.random(N); x = rng.random(NH)
        cnt = np.searchsorted(np.sort(ref), x, side='left'); ge = N - cnt  # #{ref >= x}
        hits = int(np.sum((1 + ge) / (N + 1) <= ALPHA_H)); hits_all[r] = hits; passes += hits <= h
    return dict(reps=reps, seed=seed, P_pass_mc=passes / reps, mean_hits_mc=float(hits_all.mean()), var_hits_mc=float(hits_all.var()))

if __name__ == '__main__':
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
    R = dict(convention='p_up = (1 + #{ref >= x}) / (N + 1) <= 0.0125; pass iff hits/160 <= 0.025 (<= 4 hits)',
             threshold_prechosen='P_pass >= 0.90 per level AND 1 - 2(1 - P_pass) >= 0.80 (both levels, Bonferroni)',
             registered={str(N): calc(N) for N in (200, 400)},
             mc={str(N): mc(N, reps) for N in (200, 400)})
    # C157 sanity: P(fail at both levels) under perfect / zero correlation
    p2 = R['registered']['200']['P_fail']; R['c157_both_fail_range'] = [p2 * p2, p2]
    # paper table (informational only; not adopted unless the registered design misses the threshold)
    R['paper_table'] = [dict(N=N, bar=bar, max_hits=maxhits(bar), P_pass=calc(N, bar)['P_pass'], mean=calc(N, bar)['mean_hits'])
                        for N in (200, 400, 800, 1000) for bar in (0.025, 0.03125, 0.0375)]
    p = R['registered']['400']['P_pass']
    R['meets_threshold_400'] = bool(p >= 0.90 and 1 - 2 * (1 - p) >= 0.80)
    json.dump(R, open('analysis/C158_null_size_calc.json', 'w'), indent=1); print(json.dumps(R, indent=1))
