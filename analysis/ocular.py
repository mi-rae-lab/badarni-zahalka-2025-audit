#!/usr/bin/env python3
"""One hypothetical half-unit measurement model for the eye-removal summaries."""
from fractions import Fraction as Q
from math import sqrt
import csv
from scipy.stats import t


def moments(freq):
    # Counts of hypothetical two-block averages 2, 2.5 and 3.
    n = sum(freq)
    x = [Q(2), Q(5,2), Q(3)]
    mean = sum(a*f for a, f in zip(x, freq))/n
    var = sum((a-mean)**2*f for a, f in zip(x, freq))/(n-1)
    return n, mean, var


def main():
    print("Hypothetical eye-removal block averages | values 2, 2.5, 3")
    print("An integer count per NH child would require an integer between "
          f"{28*2.155:.3f} and {28*2.17:.3f}.")
    a, b = [23, 1, 4], [22, 0, 3]
    n, u, v = moments(a)
    m, w, z = moments(b)
    print(f"NH {a} | mean {float(u):.6f} | SD {sqrt(v):.6f}")
    print(f"CI {b} | mean {float(w):.6f} | SD {sqrt(z):.6f}")
    df = n+m-2
    pooled = ((n-1)*v+(m-1)*z)/df
    se = sqrt(pooled*(Q(1,n)+Q(1,m)))
    diff = float(u-w)
    test = diff/se
    half = t.ppf(.975, df)*se
    print(f"t({df}) = {test:.6f} | p = {2*t.sf(abs(test), df):.6f} | "
          f"d = {diff/sqrt(pooled):.6f} | 95% interval "
          f"[{diff-half:.6f}, {diff+half:.6f}]")
    with open('data/groups.csv') as f:
        group = next(x for x in csv.DictReader(f) if x['id']=='ocular')
    with open('data/extra.csv') as f:
        reported = {x['id']:x['value'] for x in csv.DictReader(f)}
    assert [n,m,df]==[int(group['nNH']),int(group['nCI']),int(reported['ocular.df'])]
    for key, observation in zip(('NH_mean','NH_sd','CI_mean','CI_sd'), (u,sqrt(v),w,sqrt(z))):
        assert round(float(observation),2)==float(group[key])
    for key, observation in zip(('t','p','d','lo','hi'),
            (test, 2*t.sf(abs(test),df), diff/sqrt(pooled), diff-half, diff+half)):
        assert round(observation,3 if key=='p' else 2)==float(reported['ocular.'+key])
    print("Existence example only. Blockwise scoring is unverified.")


if __name__ == "__main__":
    main()
