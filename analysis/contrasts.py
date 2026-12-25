"""Second review. All contrasts are CI minus NH, never per ear or trial."""
import csv
from fractions import Fraction as Q
from math import comb, isqrt, sqrt, isclose
from scipy.stats import t

def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))

def export(name, fields, rows):
    with open('results/'+name+'.csv','w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(fields.split())
        for r in rows:
            out.writerow([format(v,'.12g') if isinstance(v,float) else v for v in r])

def sqrt_bounds(x):
    d=10**18
    v=isqrt(x.numerator*d*d//x.denominator)
    assert Q(v,d)**2<=x<Q(v+1,d)**2
    return Q(v,d),Q(v+1,d)

def upper_p(t2, df):
    # Under the Student reference, u=t/sqrt(df+t^2) makes the two-sided
    # tail proportional to the integral of (1-u^2)^(df/2-1) from u to 1.
    # Reduce odd df by one for a conservative bound. No floating quadrature.
    degree=df//2-1
    nu=2*(degree+1)
    x=sqrt_bounds(t2/(nu+t2))[0]
    def area(y):
        return sum((-1)**j*comb(degree,j)*y**(2*j+1)/(2*j+1) for j in range(degree+1))
    p=1-area(x)/area(Q(1))
    assert 0<=p<=1 and abs(float(p)-2*t.sf(sqrt(t2),nu))<1e-12
    return p

def ceiling(z):
    return format(Q(-(-z*10**8//1),10**8),'.8f')

cells={(x['id'],x['group']):x for x in read('data/erp.csv')}
groups={x['id']:x for x in read('data/groups.csv')}
def gap(x,y):
    return sum(sign*(Q(cells[x,g]['amp_uV'])-Q(cells[y,g]['amp_uV']))
               for g,sign in [('CI',1),('NH',-1)])

refs={}
within=[]
for site,x,y,counts in [('FCz','FN','FS',[(i,50-i) for i in range(22,26)]+[(25,28)]),
                         ('Pz','PT','PS',[(24,28),(25,27),(25,28)])]:
    for n,m in counts:
        d=gap(x,y)
        sig=[(Q(cells[x,g]['sd_uV']),Q(cells[y,g]['sd_uV'])) for g in ('CI','NH')]
        vmax=sum((a+b+Q('.02'))**2/h for (a,b),h in zip(sig,[n,m]))
        vmin=sum(max(0,abs(a-b)-Q('.02'))**2/h for (a,b),h in zip(sig,[n,m]))
        t2=(abs(d)-Q('.04'))**2/vmax
        df=min(n,m)-1
        p=2*t.sf(sqrt(t2),df)
        bound=upper_p(t2,df)
        if site=='FCz':
            assert t2>Q('2.57')**2 and bound<Q('.018')
        end=[]
        for rho in [-1,1]:
            v=[float((a-rho*b)**2/h) for (a,b),h in zip(sig,[n,m])]
            dfw=sum(v)**2/(v[0]**2/(n-1)+v[1]**2/(m-1))
            end.append(2*t.sf(abs(float(d))/sqrt(sum(v)),dfw))
        key=f'{site}.{n}.{m}.'
        refs.update({key+l:z for l,z in zip(['gap','selimit','tlow','pupper'],
                                              [float(d),sqrt(vmax),sqrt(t2),p])})
        within.append([site,n,m,float(d),sqrt(vmin),sqrt(vmax),sqrt(t2),df,p,
                       df-df%2,ceiling(bound),*end])
export('within_site','site nCI nNH gap SE_floor SE_ceiling t_floor min_df p_ceiling even_df rational_p_ceiling p_rho_minus1 p_rho_plus1',within)

# Compare with the original audit's diagonal scenarios, not a third copy of inputs.
for r in read('results/contrast.csv'):
    y=r['second']
    if y not in ('PT.amp','PT.lat','PTextT.lat') or r['rho'] not in ('-1','0','0.8','1'):continue
    label={'PT.amp':'amp','PT.lat':'lat','PTextT.lat':'prose'}[y]
    for field,out in zip(['difference','SE','approx_df','approx_p'],['gap','se','df','p']):
        refs[label+'.'+r['rho']+'.'+out]=float(r[field])

def wave_variance(group,n,m,k):
    x=(Q(groups['dwaveF'][group+'_sd'])+Q('.01'))**2*Q(n-1,k-1)
    y=(Q(groups['dwaveP'][group+'_sd'])+Q('.01'))**2*Q(m-1,k-1)
    return x/n+y/m+Q(2*k,n*m)*sqrt_bounds(x*y)[1]

def waves(key,ci,nh):
    f,p=groups['dwaveF'],groups['dwaveP']
    delta=sum(s*(Q(f[g+'_mean'])-Q(p[g+'_mean'])) for g,s in [('CI',1),('NH',-1)])
    var=wave_variance('CI',*ci)+wave_variance('NH',*nh)
    t2=(abs(delta)-Q('.04'))**2/var
    df=min(ci[2],nh[2])-1
    pref=2*t.sf(sqrt(t2),df)
    cert=upper_p(t2,df)
    if key=='printed':
        assert var<Q('6.672') and t2>Q('2.079')**2 and cert<Q('.04847')
    if key in ('printed','alt'):
        for label,z in [('var',float(var)),('t',sqrt(t2)),('p',pref)]:
            refs['obs.'+key+'.'+label]=z
    halfwidth=t.ppf(.975,df)*sqrt(var)
    return [key,*ci,*nh,float(delta),float(var),sqrt(t2),df,pref,df-df%2,ceiling(cert),
            float(delta)-.04-halfwidth,float(delta)+.04+halfwidth]
rows=[waves('printed',(25,25,25),(27,28,27))]
# Complete overlap range conditional on each candidate allocation with pooled df 49.
for mCI in (23,24,25):
    mNH=51-mCI
    for k in range(27+mNH-28,min(27,mNH)+1):
        key='alt' if (mCI,k)==(24,26) else 'df49'
        rows.append(waves(key,(25,mCI,mCI),(27,mNH,k)))
export('all_observed','case FCz_CI Pz_CI overlap_CI FCz_NH Pz_NH overlap_NH gap variance_ceiling t_floor min_df p_ceiling even_df rational_p_ceiling envelope95_low envelope95_high',rows)
assert rows[0][-1]<0<min(row[-1] for row in rows[1:])
# Compare two distinct integrations, including upward rounding at 8 places.
compact=read('results/compact.csv')
assert len(compact)==len(within)+1
for small,big in zip(compact,within):
    assert (small['contrast'],int(small['paired_CI']),int(small['paired_NH']))==tuple(big[:3])
    assert int(small['df'])==big[9] and small['upper_p']==big[10]
assert compact[-1]['contrast']=='wave_printed' and compact[-1]['upper_p']==rows[0][-3]

# Symmetric equivalence margin infima. Scenarios, not thresholds selected for a decision.
margin=[]
for n,m in [(25,28),(25,27),(24,28)]:
    a,b=cells['PT','CI'],cells['PT','NH']
    d=Q(a['amp_uV'])-Q(b['amp_uV'])
    x,y=Q(a['sd_uV']),Q(b['sd_uV'])
    v,w=float(x**2/n),float(y**2/m)
    df=(v+w)**2/(v*v/(n-1)+w*w/(m-1))
    h=t.ppf(.95,df)*sqrt(v+w)
    # At least min(n,m)-1 and at most n+m-2. Monotone critical values.
    lo=float(abs(d)-Q('.002'))+t.ppf(.95,n+m-2)*sqrt((x-Q('.01'))**2/n+(y-Q('.01'))**2/m)
    hi=float(abs(d)+Q('.002'))+t.ppf(.95,min(n,m)-1)*sqrt((x+Q('.01'))**2/n+(y+Q('.01'))**2/m)
    assert 4<lo<abs(float(d))+h<hi<4.3
    margin.append([n,m,df,float(d)-h,float(d)+h,abs(float(d))+h,lo,hi])
export('equivalence','nCI nNH df lower90 upper90 margin_infimum conservative_low conservative_high',margin)

# Kronecker correlation model on (FN,FS,PT,PS). Compute directly from
# variances of the two differences and their cross-covariance in Python.
four=[]
for r in (0, .5, .8):
    for theta in (0, .5, .8):
        z=float(gap('FN','FS')-gap('PT','PS'))
        variances=[]
        for group,n in [('CI',25),('NH',28)]:
            a,b,c,d=(float(cells[key,group]['sd_uV']) for key in ('FN','FS','PT','PS'))
            vf=a*a+b*b-2*r*a*b
            vp=c*c+d*d-2*r*c*d
            cov=theta*(a*c+b*d-r*(a*d+b*c))
            variances.append((vf+vp-2*cov)/n)
        total=sum(variances)
        df=total**2/sum(v*v/k for v,k in zip(variances,[24,27]))
        p=2*t.sf(abs(z)/sqrt(total),df)
        key=f'four.{int(10*r)}.{int(10*theta)}.'
        for l,v in [('gap',z),('se',sqrt(total)),('df',df),('p',p)]:
            refs[key+l]=v
        four.append([r,theta,z,sqrt(total),df,p])
export('four_peaks','within_site cross_site gap SE df Welch_p',four)

rvalues=read('results/independent.csv')
other={x['key']:float(x['value']) for x in rvalues}
assert len(other)==len(rvalues)==len(refs)==122 and other.keys()==refs.keys()
for k,z in refs.items():
    assert isclose(z,other[k],rel_tol=1e-7,abs_tol=1e-12),k
print('Additional Python/R keys',len(refs),'maximum absolute discrepancy %.3g'%max(abs(z-other[k]) for k,z in refs.items()))
