"""Synthetic counterexamples and independent numerical controls. No participant data."""
from scipy import stats
from math import sqrt
import numpy as np
import mpmath as mp
import csv
mp.mp.dps=60
def inputs(name):
    with open('data/'+name+'.csv') as f:
        return {r['id']:r for r in csv.DictReader(f)}

reported={k:r['value'] for k,r in inputs('extra').items()}
groups=inputs('groups')
correlations=inputs('correlations')

def save(name,fields,rows):
    with open('results/'+name+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

# A hypothetical five-category outcome with the published accuracy U.
sizes=[1,3,14,16,19]
ci=[0,3,7,6,9]
nh=np.subtract(sizes,ci)
u=stats.mannwhitneyu(np.repeat(range(5),ci),np.repeat(range(5),nh),
                     method='asymptotic',use_continuity=False)
assert u.statistic==float(reported['accuracy.U']) and round(u.pvalue,3)==float(reported['accuracy.p'])
print('Hypothetical tied accuracy U %.1f, p %.10f'%u)

# A synthetic rank vector with one cross-group tie and the published speech U.
speech=np.r_[1:25,34.5,25:34,34.5,36:54]
assert stats.mannwhitneyu(speech[:25],speech[25:]).statistic==float(reported['speech.U'])
# Search deterministic permutations. Preserve only aggregate coefficients.
def scenario(target,seed):
    rng=np.random.default_rng(seed)
    std=np.linalg.norm(speech-27)*np.linalg.norm(np.arange(53)-26)
    for batch in range(500):
        ranks=(rng.standard_normal((1000,53))+(np.arange(53)>=25)*1.05).argsort(1).argsort(1)+1
        rp=(ranks-27)@(speech-27)/std
        ix=np.flatnonzero(abs(rp-target)<.0005)
        if len(ix):
            def within(s):
                z=ranks[ix,s].argsort(1).argsort(1)
                a=np.arange(z.shape[1])-(z.shape[1]-1)/2
                return (z@a)/(a@a)
            l,h=within(slice(0,25)),within(slice(25,None))
            ok=np.flatnonzero((abs(l)<.05)&(abs(h)<.05))
            if len(ok):
                i=ok[0]
                return target,seed,batch*1000+ix[i]+1,rp[ix[i]],l[i],h[i]
    raise ValueError('No synthetic rank example found')
rows=[scenario(float(correlations[key]['r']),seed) for key,seed in [('r368',141),('r400',212)]]
save('synthetic_ranks','target seed draw pooled_rho CI_rho NH_rho',rows)

# High precision regularized beta checks for F and correlation tails.
tails=[]
for x in csv.DictReader(open('data/tests.csv')):
    f,a,b=map(mp.mpf,[x['F'],x['df1'],x['df2']])
    y=mp.betainc(b/2,a/2,0,b/(b+f*a),regularized=True)
    tails.append([x['id'],mp.nstr(y,26),stats.f.sf(float(f),float(a),float(b))])
rcheck=[]
for x in csv.DictReader(open('data/correlations.csv')):
    a=mp.mpf(x['r'])
    n=int(x['n_scenario'])
    d=n-2
    p=lambda r:mp.betainc(mp.mpf(d)/2,mp.mpf('.5'),0,1-r*r,regularized=True)
    tails.append([x['id'],mp.nstr(p(a),26),2*stats.t.sf(float(a*mp.sqrt(d/(1-a*a))),d)])
    unit=mp.mpf(10)**(-len(x['r'].split('.')[1]))
    for rule,l,h in [('nearest',a-unit/2,a+unit/2),('truncate',a,a+unit)]:
        for m in sorted({n,n-1,n-2,n-3,25,28,53}):
            d=m-2
            rcheck.append([x['id'],rule,m,mp.nstr(p(h),15),mp.nstr(p(l),15)])
save('correlation_ranges','id rule n smaller_p larger_p',rcheck)
save('tail_checks','id mp_reference scipy',tails)
err=max(abs(float(a)-b)/float(a) for _,a,b in tails)
assert err<1e-11
print('Maximum relative tail error %.3g'%err)

# Alternative n for the supplementary Pz pooled statistic and nominal df.
rows=[]
wave=groups['dwaveP']
sd_c,sd_h=float(wave['CI_sd']),float(wave['NH_sd'])
delta=float(wave['NH_mean'])-float(wave['CI_mean'])
for c,h in [(25,28),(25,26),(24,27),(23,28)]:
    v=((c-1)*sd_c**2+(h-1)*sd_h**2)/(c+h-2)
    se=sqrt(v*(1/c+1/h))
    t=delta/se
    half=se*stats.t.ppf(.975,c+h-2)
    rows.append([c,h,c+h-2,t,2*stats.t.sf(t,c+h-2),delta-half,delta+half])
save('s4_counts','nCI nNH pooled_df t p low high',rows)
# Confidence-interval and p coherence under one unadjusted t comparison.
rows=[]
for x in csv.DictReader(open('data/sites.csv')):
    df=48 if x['id'][0]=='F' else 50
    a=abs(float(x['NH_minus_CI']))
    b=(float(x['hi95'])-float(x['lo95']))/2
    implied=b/stats.t.ppf(.975,df)
    rows.append([x['id'],df,implied,2*stats.t.sf(a/implied,df),x['p_text'],
                 x['SE'],b/float(x['SE']) if x['SE'] else ''])
save('pairwise','id assumed_df implied_SE implied_p text_p text_SE halfwidth_per_SE',rows)
# Additional identities. Inputs have different precision, so test the display ranges too.
def overall(name):
    a,b,c,d=(float(groups[name][k]) for k in ('CI_mean','CI_sd','NH_mean','NH_sd'))
    return (25*a+28*c)/53,sqrt((24*b*b+27*d*d+25*28/53*(a-c)**2)/52)
for name in ('age','IQ'):
    print(('Weighted mean and sample SD for '+name+' %.8f %.8f')%overall(name))
rt_t=float(reported['RT.t'])
rt_df=int(reported['RT.df'])
rt_gap=float(reported['RT.delta_ms'])/1000
print('RT t reference p and absolute pooled d',2*stats.t.sf(rt_t,rt_df),abs(rt_t)*sqrt(53/700))
print('Group F envelope p range',stats.f.sf(11.85,1,51),stats.f.sf(11.22,1,51))
for key,tt,df,md,se in [('RT',rt_t,rt_df,rt_gap,float(reported['RT.SE'])),('N1',-1.033,51,-6,5.82),('P2',-.304,51,-1.79,5.88),
                         ('early pooled',-1.843,51,-.578,.314),('early Welch',-1.805,41.94,-.578,.320)]:
    half=stats.t.ppf(.975,df)*se
    print(key,'p from t, interval from printed mean gap and SE',
          *[format(z,'.6g') for z in [2*stats.t.sf(abs(tt),df),md-half,md+half]])
for key,tt,df in [('early',4.183,51),('dwaveF',.02,50),('dwaveP',3.98,51)]:
    print('Levene reference at stated counts',key,stats.f.sf(tt,1,df))
# Exploratory Fisher-transform sensitivity for the two printed speech intervals.
for n,r,l,h in [(50,.3679,.091,.592),(52,.3998,.134,.612)]:
    lo,hi=np.tanh(np.arctanh(r)+np.array([-1,1])*stats.norm.ppf(.975)*sqrt(1.06/(n-3)))
    assert abs(lo-l)<.0005 and abs(hi-h)<.0005
    print('Hypothetical rank interval n=%d r=%.4f [%.8f, %.8f]'%(n,r,lo,hi))
