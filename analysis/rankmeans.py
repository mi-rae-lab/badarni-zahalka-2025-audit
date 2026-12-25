"""Robustness check on the two synthetic examples in scenarios.py."""
import csv
import numpy as np
from scipy.stats import spearmanr, mannwhitneyu

speech = np.r_[1:25, 34.5, 25:34, 34.5, 36:54]
assert mannwhitneyu(speech[:25],speech[25:]).statistic == 9.5
cases = [
    (141, 15020, -1.91360733, .20, (5,13,20), (2.65235875,2.02279598,1.89079178),
     (6.40,10.55,4.93,4.40), .368),
    (212, 4028, -1.73429168, .05, (1,4,46), (2.12804820,8.05079431,10.17043311),
     (9.509,11.366,4.46,5.28), .400)]
with open('results/synthetic_ranks.csv') as f:
    previous=list(csv.DictReader(f))
assert len(previous)==len(cases)
for record,(seed, draw, base, slope, cuts, jumps, expected, rho) in zip(previous,cases):
    assert seed==int(record['seed']) and draw==int(record['draw'])
    # Synthetic rank vectors from scenarios.py, using the same generator.
    noise = np.random.default_rng(seed).standard_normal((draw,53))[-1]
    rank = (noise + (np.arange(53)>=25)*1.05).argsort().argsort() + 1
    # Strictly increasing map chosen by fitting four marginal moments.
    y = base + slope*rank + sum(h*(rank>c) for c,h in zip(cuts,jumps))
    assert np.array_equal(y.argsort().argsort() + 1, rank)
    ci, nh = y[:25], y[25:]
    moments = (ci.mean(), nh.mean(), ci.std(ddof=1), nh.std(ddof=1))
    assert np.max(abs(np.subtract(moments,expected))) < 1e-7
    assert abs(spearmanr(speech,y).statistic-rho) < .0005
    assert abs(spearmanr(speech,y).statistic-float(record['pooled_rho'])) < 1e-12
    assert max(abs(spearmanr(speech[:25],ci).statistic),
               abs(spearmanr(speech[25:],nh).statistic)) < .05
print('Both synthetic rank examples also admit the four Table 2 marginal moments.')
