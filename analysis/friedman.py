"""Exact reference tails over all three-condition midrank tie configurations.

This conditions on each block's tie type, permuting labels independently within
blocks. Only the published within-condition *mean ranks* and counts enter.
No between-group result, effect-size estimator, or ERP value is used.
"""
from fractions import Fraction as F
from itertools import product, permutations
from math import ceil, floor
from collections import Counter
from functools import lru_cache
import csv

def read_targets():
    erp = list(csv.DictReader(open('data/erp.csv')))
    for site, group in product(('FCz','Pz'),('CI','NH')):
        block=[x for x in erp if x['site']==site and x['group']==group]
        n=int(block[0]['n'])
        assert [x['stimulus'] for x in block]==['Novel','Target','Standard']
        assert len({x['n'] for x in block})==1
        for rule in ('nearest','truncate'):
            bounds=[]
            for x in block:
                value=F(x['rank'])
                unit=F(1,10**len(x['rank'].split('.')[1]))
                lo=value-unit/2 if rule=='nearest' else value
                bounds.append(range(ceil(2*n*lo),floor(2*n*(lo+unit))+1))
            possible=[v for v in product(*bounds) if sum(v)==12*n]
            assert len(possible)==1 if rule=='nearest' else len(possible)<=1
            yield site,group,n,rule,possible[0] if possible else None

# Twice each midrank minus four. Independent choices for no ties, two low
# tied, two high tied. A complete tie contributes only (0,0,0).
steps=[sorted(set(permutations(x))) for x in [(-2,0,2),(-1,-1,2),(-2,1,1)]]
zero=(0,0,0)

@lru_cache(None)
def shifted(state,j):
    x,y,z=state
    return [tuple(sorted((x+a,y+b,z+c))) for a,b,c in steps[j]]

def add(dist,j):
    out=Counter()
    # Coordinate permutations preserve the next-step law and the squared norm.
    for state,m in dist.items():
        for target in shifted(state,j):
            out[target]+=m
    return out

def norm2(t):
    return sum(a*a for a in t)

def enumerate_configs(N):
    a=Counter({zero:1})
    for i in range(N+1):
        b=a
        for j in range(N-i+1):
            d=b
            for k in range(N-i-j+1):
                yield (i,j,k), d
                if k<N-i-j: d=add(d,2)
            if j<N-i: b=add(b,1)
        if i<N:a=add(a,0)

def brute_check():
    for (i,j,k), d in enumerate_configs(5):
        full=Counter()
        for seq in product(*([steps[0]]*i+[steps[1]]*j+[steps[2]]*k)):
            t=tuple(sorted(map(sum,zip(*seq)))) if seq else zero
            full[t]+=1
        assert d==full

def solve():
    brute_check()
    targets=list(read_targets())
    rows={k:[] for k in targets}
    for (i,j,k), dist in enumerate_configs(max(t[2] for t in targets)):
        total=6**i*3**(j+k)
        assert sum(dist.values())==total
        for rec in targets:
            site,g,n,rule,r=rec
            if not r or i+j+k>n: continue
            obs=tuple(sorted(v-4*n for v in r))
            if obs not in dist:continue
            # Friedman's statistic after correction for ties. Fixed tie types
            # make the denominator constant in this conditional null sample.
            q=F(norm2(obs),4*i+3*(j+k))
            p=F(sum(c for t,c in dist.items() if norm2(t)>=norm2(obs)),total)
            rows[rec].append((p,q,(i,j,k,n-i-j-k)))
    with open('results/friedman.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('site group n rule compatible_configs rank_sums_N_T_S Q_no_correction Q_low Q_high min_p max_p min_p_fraction max_p_fraction types_at_min types_at_max'.split())
        for (site,g,n,rule,r),v in rows.items():
            prefix=[site,g,n,rule,len(v)]
            if not v:
                assert rule=='truncate'
                w.writerow(prefix+['']*10)
                continue
            mn,mx=min(v),max(v)
            q=[x[1] for x in v]
            u=F(norm2(tuple(x-4*n for x in r)),4*n)
            fmt=lambda x:format(float(x),'.12g')
            join=lambda x:' '.join(map(str,x))
            w.writerow(prefix+[join([F(x,2) for x in r]),fmt(u),fmt(min(q)),fmt(max(q)),
                               fmt(mn[0]),fmt(mx[0]),mn[0],mx[0],join(mn[2]),join(mx[2])])
    print('Conditional rank enumeration and all tie configurations through five blocks checked.')

if __name__=='__main__':solve()
