"""Dependency-free cross-check of worst-case contrasts and even-df t tails.

The even-df tail is evaluated via integration by parts with exact rational
arguments. This uses a different recurrence from the full pipeline's expansion.
"""
from fractions import Fraction as F
from math import isqrt
import csv

def load(name):
    with open('data/'+name+'.csv') as f:
        return list(csv.DictReader(f))

def upper_root(x):
    scale=10**12
    y=F(isqrt(x.numerator*scale**2//x.denominator)+1,scale)
    assert (y-F(1,scale))**2<=x<y*y
    return y

def integral(m,x):
    # I_m(x) = integral from 0 to x of (1-z*z)^m dz.
    result=x
    for i in range(1,m+1):
        result=(x*(1-x*x)**i+2*i*result)/(2*i+1)
    return result

def bound(num,variance,df):
    x=num/upper_root(num*num+df*variance)
    m=df//2-1
    assert 0<x<1 and df==2*(m+1)
    return 1-integral(m,x)/integral(m,F(1))

def out(x):
    # Exact upward rounding to 8 places.
    return format(F(-(-x*10**8//1),10**8),'.8f')

a={(r['id'],r['group']):r for r in load('erp')}
b={r['id']:r for r in load('groups')}
eps=F(1,100)
def row(site,x,y):
    result=[]
    for group in ('CI','NH'):
        if site=='wave':
            d=F(b[x][group+'_mean'])-F(b[y][group+'_mean'])
            sx,sy=F(b[x][group+'_sd']),F(b[y][group+'_sd'])
        else:
            d=F(a[x,group]['amp_uV'])-F(a[y,group]['amp_uV'])
            sx,sy=F(a[x,group]['sd_uV']),F(a[y,group]['sd_uV'])
        result.append((d,sx+eps,sy+eps))
    return result

def gaps():
    for site,x,y in [('FCz','FN','FS'),('Pz','PT','PS')]:
        (c,cx,cy),(h,hx,hy)=row(site,x,y)
        n=50 if site=='FCz' else 52
        for nc,nh in [(nc,n-nc) for nc in range(n-28,26)]+[(25,28)]:
            v=(cx+cy)**2/nc+(hx+hy)**2/nh
            df=2*((min(nc,nh)-1)//2)
            p=bound(abs(c-h)-4*eps,v,df)
            if site=='FCz':
                assert c-h+4*eps<=F('-4.70') and v<F('3.322') and p<F('0.018')
            yield [site,nc,nh,df,out(v),out(p)]
    (c,cx,cy),(h,hx,hy)=row('wave','dwaveF','dwaveP')
    assert [int(b[key][g]) for key in ('dwaveF','dwaveP') for g in ('nCI','nNH')]==[25,27,25,28]
    hy=hy*upper_root(F(27,26))
    # Equivalent form with one extra NH observation.
    v=(cx+cy)**2/25+(hx+hy)**2/28+hx*hx/(27*28)
    p=bound(abs(c-h)-4*eps,v,24)
    assert c-h+4*eps==F('-5.37') and v<F('6.672') and p<F('.04847')
    yield ['wave_printed',25,27,24,out(v),out(p)]
with open('results/compact.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['contrast','paired_CI','paired_NH','df','upper_variance','upper_p'])
    w.writerows(gaps())
print('Rational recurrence checked the two within-site contrasts and printed wave counts.')
