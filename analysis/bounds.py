"""Closed display intervals. Only Fraction comparisons decide exclusions."""
from fractions import Fraction as Q
from math import ceil,floor
from itertools import product
import csv

class Box:
    def __init__(self,l,h=None):
        self.l,self.h=Q(l),Q(l if h is None else h)
        assert self.l<=self.h
    def __add__(x,y):
        y=box(y)
        return Box(x.l+y.l,x.h+y.h)
    __radd__=__add__
    def __neg__(x): return Box(-x.h,-x.l)
    def __sub__(x,y): return x+-box(y)
    def __rsub__(x,y): return -x+y
    def __mul__(x,y):
        vals=[a*b for a,b in product(x.ends(),box(y).ends())]
        return Box(min(vals),max(vals))
    __rmul__=__mul__
    def __truediv__(x,y):
        y=box(y)
        assert y.l>0
        return x*Box(1/y.h,1/y.l)
    def __rtruediv__(x,y):return box(y)/x
    def sq(x):return Box(0 if x.l<=0<=x.h else min(x.l*x.l,x.h*x.h),max(x.l*x.l,x.h*x.h))
    def ends(x):return (x.l,x.h)
    def disjoint(x,y):return x.h<y.l or y.h<x.l
    def display(x):
        return [format(Q(floor(x.l*10**8),10**8),'.8f'),format(Q(ceil(x.h*10**8),10**8),'.8f')]
def box(x):return x if isinstance(x,Box) else Box(x)
def printed(s):
    v=Q(s)
    u=Q(1,10**len(s.partition('.')[2]))
    if mode=='nearest':return Box(v-u/2,v+u/2)
    return Box(v,v+u) if v>=0 else Box(v-u,v)
def save(id,x,target=None):
    y=printed(target) if target else None
    rows.append([mode,id,*x.display(),target or '',('excluded' if x.disjoint(y) else 'open') if y else ''])
def data(name):return list(csv.DictReader(open('data/'+name+'.csv')))
def pool(a,b,n=25,m=28):return ((n-1)*a.sq()+(m-1)*b.sq())/(n+m-2)
def rep(a,b,n,m):return (a-b).sq()/(Q(1,n)+Q(1,m))
rows=[]
k=Q(53,700)
reported={r['id']:r['value'] for r in data('extra')}
tests={r['id']:r for r in data('tests')}
span={name:tests[name]['F'] for name in ('interaction','task','forward','backward','group')}
assoc=next(r for r in data('correlations') if r['id']=='r553')
group_rows={r['id']:r for r in data('groups')}
erp=data('erp')
pz_target=next(r for r in erp if r['id']=='PT' and r['group']=='CI')
for mode in ['nearest','truncate']:
    assert Q(reported['interpolation.low'])<=Q(reported['interpolation.high'])<printed(reported['interpolation.mean']).l
    G={x['id']:list(map(printed,list(x.values())[3:7])) for x in data('groups')}
    x,y,z,w=G['forward']
    u,v,r,s=G['backward']
    F,B=x-z,u-r
    vf,vb=pool(y,w),pool(v,s)
    vd=(F-B).sq()/(k*printed(span['interaction']))
    vs=2*(vf+vb)-vd
    group=(F+B).sq()/(k*vs)
    save('digit_group',group,span['group'])
    assert group.h<13 and group.l>10
    save('digit_task',(x-u+z-r).sq()/(k*vd),span['task'])
    save('digit_forward',F.sq()/(k*vf),span['forward'])
    save('digit_backward',B.sq()/(k*vb),span['backward'])
    forced_vs=(F+B).sq()/(k*printed(span['group']))
    save('digit_interaction_if_group_true',(F-B).sq()/(k*(2*(vf+vb)-forced_vs)),span['interaction'])
    save('digit_total_variance',vf+vb)
    save('digit_variance_if_both_F',(forced_vs+vd)/2)
    x,y,z,w=G['age']
    save('age_total',(25*x+28*z)/53,reported['age.total_mean'])
    save('age_total_var',(51*pool(y,w)+Q(700,53)*(x-z).sq())/52)
    save('reported_total_var',printed(reported['age.total_sd']).sq())
    for name in ('age','RT','IQ','dwaveF','dwaveP','early','ocular','trials'):
        t='-1.843' if name=='early' else reported[name+'.t']  # Supplement Table 2s, pooled.
        m=int(group_rows[name]['nNH'])
        x,y,z,w=G[name]
        st=rep(x,z,25,m)/pool(y,w,25,m)
        save(name+'_t2',st)
        save(name+'_printed_t2',printed(t).sq())
        if name=='dwaveP':assert st.disjoint(printed(t).sq())
    for name in ('sex','language','ses'):
        x,y=(int(reported[name+'.'+g+'_first']) for g in ('CI','NH'))
        t=reported[name+'.chi']
        chi=Box(Q(53*(28*x-25*y)**2,700*(x+y)*(53-x-y)))
        save(name+'_chi',chi,t)
        assert chi.disjoint(printed(t))
    for a in data('tests'):
        d=printed(a['F'])
        h=printed(a['df1']) if '.' in a['df1'] else Box(a['df1'])
        e=int(a['df2'])
        # monotonicity of u/(u+e) for positive u
        eta=Box(*[u/(u+e) for u in (d*h).ends()])
        save(a['id']+'_eta_if_same_test',eta,a['eta'])
        if a['id']=='group':save('group_prose_eta',eta,reported['digit.group_eta'])
        if a['lambda']:
            save(a['id']+'_lambda_if_rank_one_2',e/(2*d+e),a['lambda'])
        if a['id']=='interP':
            # For df1=2 the tail squared is rational. Use a disjointness check.
            p2=(Box(e)/(e+2*d))
            p2=Box(p2.l**e,p2.h**e)
            assert p2.disjoint(printed(a['p']).sq())
            save('interP_tail_squared',p2)
            save('interP_report_squared',printed(a['p']).sq())
    assert printed(assoc['text_FDR']).h<printed(assoc['text_p']).l
    save('BH_min_possible_from_raw',printed(assoc['text_p']),assoc['text_FDR'])
    save('Fig1_slope',printed(assoc['r'])*printed(pz_target['sd_uV'])/printed(group_rows['forward']['CI_sd']))
    for j,site in enumerate(data('sites')):
        c,h=erp[2*j:2*j+2]
        save(site['id']+'_NH_CI',printed(h['amp_uV'])-printed(c['amp_uV']),site['NH_minus_CI'])
        if j>=3:
            assert all(c[x]==erp[2*j-5][y] and h[x]==erp[2*j-6][y]
                       for x,y in [('prose_ms','lat_ms'),('prose_sd','sd_ms')])
            tc=printed(c['lat_ms'])-printed(h['lat_ms'])
            pc=printed(c['prose_ms'])-printed(h['prose_ms'])
            assert tc.disjoint(pc)
            save(site['id']+'_table_ms',tc)
            save(site['id']+'_text_ms',pc)
with open('results/enclosures.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('rule quantity lower upper compared_with status'.split())
    w.writerows(rows)

# Conditional integer-score lattice: sum and sum of squares must share parity.
mode='nearest'
def integers(b):return range(ceil(b.l),floor(b.h)+1)
def totals(n,x,y):
    return [(i,j) for i in integers(n*x) for j in integers((n-1)*y.sq()+Q(i*i,n)) if (i-j)%2==0]
a=[]
for row in data('groups')[:2]:
    x,y,z,w=map(printed,list(row.values())[3:7])
    a.extend([totals(25,x,y),totals(28,z,w)])
assert all(len(t)==1 for t in a)
(u,v),(w,x),(y,z),(s,t)=[l[0] for l in a]
vf=(v+x-Q(u*u,25)-Q(w*w,28))/51
vb=(z+t-Q(y*y,25)-Q(s*s,28))/51
f,b=Q(u,25)-Q(w,28),Q(y,25)-Q(s,28)
cross=Q(u*y,25)+Q(w*s,28)+51*(vf+vb-(f-b)**2/(k*printed(span['interaction'])))/2
assert list(integers(cross))==[5594]
cov=(5594-Q(u*y,25)-Q(w*s,28))/51
vd=vf+vb-2*cov
vs=vf+vb+2*cov
# Existence certificate only. Synthetic (forward, backward, multiplicity) bins.
bins=[[(6,9,1),(6,11,1),(6,12,1),(7,8,1),(8,8,4),(9,7,4),(9,8,4),(9,11,2),(10,8,1),(10,10,1),(11,8,2),(12,14,1),(12,15,1),(14,16,1)],
      [(9,7,3),(9,8,2),(10,11,4),(11,8,1),(11,9,4),(11,10,1),(12,14,1),(13,10,4),(13,11,1),(14,10,1),(14,11,1),(14,14,2),(15,12,3)]]
def moments(bins):
    return [sum(k*fun(i,j) for i,j,k in bins) for fun in (lambda i,j:1,lambda i,j:i,lambda i,j:j,lambda i,j:i*i,lambda i,j:j*j,lambda i,j:i*j)]
assert list(map(moments,bins))==[[25,u,y,v,z,2170],[28,w,s,x,t,3424]]
values=[f*f/k/vf,b*b/k/vb,(f-b)**2/k/vd,(Q(u-y,25)+Q(w-s,28))**2/k/vd,(f+b)**2/k/vs]
with open('results/lattice.csv','w') as file:
    out=csv.writer(file,lineterminator='\n')
    out.writerow(['hypothetical_integer_model','exact_F','F','reported_F','nearest_compatible'])
    for name,val in zip(['forward','backward','interaction','task','group'],values):
        target=span[name]
        out.writerow([name,val,format(val,'.10f'),target,not printed(target).disjoint(Box(val))])
print('Exact rational display checks and synthetic integer certificate passed.')

# If one peak per child is selected at a sample on a zero-aligned 500 Hz grid.
period_ms=Q(1000,int(reported['eeg.resampled_hz']))
with open('results/grid.csv','w') as file:
    out=csv.writer(file,lineterminator='\n')
    out.writerow('rule id group version n compatible_n_within_two'.split())
    for mode in ['nearest','truncate']:
        for x in data('erp'):
            n=int(x['n'])
            for col in ['lat_ms','prose_ms']:
                ns=[str(m) for m in range(n-2,n+1) if integers(printed(x[col])*m/period_ms)]
                out.writerow([mode,x['id'],x['group'],col,n,'|'.join(ns) or 'none'])

# Additional tests that require the same n, unadjusted t and pooled sample SD.
for mode in ['nearest','truncate']:
    assert (printed(reported['RT.t']).sq()*k).disjoint(printed(reported['RT.d']).sq())
    assert not integers(28*printed(group_rows['ocular']['NH_mean']))
    assert not (25*printed(group_rows['ocular']['CI_mean'])).disjoint(Box(53))
    assert not printed(group_rows['ocular']['CI_sd']).sq().disjoint(Box((115-Q(53**2,25))/24))
print('RT pooled d and NH integer ocular-count exclusions passed for both policies.')
