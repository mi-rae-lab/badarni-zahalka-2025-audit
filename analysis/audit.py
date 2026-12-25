"""Published aggregate checks and separate model-based sensitivity analyses."""
import csv
import math
import itertools
from pathlib import Path
from scipy import stats
import numpy as np
from math import sqrt

def read(name):
    with open('data/'+name+'.csv') as f:
        return list(csv.DictReader(f))

def export(name, header, rows):
    with open('results/'+name+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:
            w.writerow([format(x,'.12g') if isinstance(x,float) else x for x in row])

def validate():
    rows=read('erp')
    assert list(rows[0])=='id site stimulus group n amp_uV sd_uV lat_ms sd_ms rank prose_ms prose_sd'.split()
    assert len(rows)==12
    for x,(site,stim,g) in zip(rows,itertools.product(['FCz','Pz'],['Novel','Target','Standard'],['CI','NH'])):
        assert (x['site'],x['stimulus'],x['group'])==(site,stim,g)
        assert x['id']==site[0]+stim[0] and int(x['n'])==dict(CI=25,NH=28)[g]
        assert 0<float(x['amp_uV'])<20 and 350<float(x['lat_ms'])<650
    assert [x['id'] for x in read('sites')]==[r['id'] for r in rows[::2]]
    assert [int(x['df2']) for x in read('tests')]==[51]*5+[47,48,47,49,50,49,47,47,49]
    assert [x['caption_FDR'] for x in read('correlations')]==['.016','.025','.0125','','','']
    assert [(x['text_p'],x['text_FDR']) for x in read('correlations') if x['id']=='r553']==[('.004','.001')]
    assert [x['unit'] for x in read('groups')]==['score','score','years','estimate','s','components','percent','uV','uV','uV']
    assert [r['r'] for r in read('correlations')]==['.553','.368','.400','.512','.06','.043']

validate()
extra_rows=read('extra')
reported={r['id']:r['value'] for r in extra_rows}
assert len(reported)==len(extra_rows)
assert int(reported['cohort.included'])==25+28
Path('results').mkdir(exist_ok=True)
refs={}
twos=[]
marg={}
def interval(d,v1,v2,n,m,level=.95):
    df=(v1+v2)**2/(v1**2/(n-1)+v2**2/(m-1))
    se=sqrt(v1+v2)
    half=stats.t.ppf((1+level)/2,df)*se
    return d-half,d+half,2*stats.t.sf(abs(d)/se,df),se,df

def groups(key,a,b,x,y,n,m):
    d=a-x
    pooled=((n-1)*b*b+(m-1)*y*y)/(n+m-2)
    t=d/sqrt(pooled*(1/n+1/m))
    p=2*stats.t.sf(abs(t),n+m-2)
    lo,hi,wp,se,df=interval(d,b*b/n,y*y/m,n,m)
    l,h=interval(d,b*b/n,y*y/m,n,m,.90)[:2]
    coh=d/sqrt(pooled)
    for label,value in zip('diff pooledT pooledP welchLo welchHi lo90 hi90 d'.split(),[d,t,p,lo,hi,l,h,coh]):
        refs[key+'.'+label]=value
    twos.append([key,n,m,d,t,p,coh,lo,hi,wp,se,df,l,h,max(abs(l),abs(h))])
    marg[key]=(a,b,x,y,n,m)
    return pooled

erp=read('erp')
for c,h in zip(erp[::2],erp[1::2]):
    for suffix,mu,sd in [('amp','amp_uV','sd_uV'),('lat','lat_ms','sd_ms'),('text','prose_ms','prose_sd')]:
        key=c['id']+'.'+suffix
        if suffix=='text':
            if c['site']=='FCz': continue
            key='PText'+key[1]+'.lat'
        groups(key,*[float(r[z]) for r in (c,h) for z in (mu,sd)],25,28)
pooled={}
for x in read('groups'):
    pooled[x['id']]=groups(x['id'],*map(float,list(x.values())[3:7]),int(x['nCI']),int(x['nNH']))
export('means','id CI_n NH_n CI_minus_NH pooledT pooledP pooled_d Welch95L Welch95U WelchP SE df Welch90L Welch90U symmetric_margin_floor',twos)
frows=[]
for x in read('tests'):
    f,a,b=map(float,[x['F'],x['df1'],x['df2']])
    ef=f*a/(f*a+b)
    frows.append([x['id'],f,a,b,stats.f.sf(f,a,b),x['eta'],ef,x['lambda'],1-ef if a==2 else ''])
export('F_checks','id F numerator denominator tail printed_eta eta_if_univariate printed_lambda lambda_if_rank_one_df1_2',frows)
k=1/25+1/28
A,B=[marg[key] for key in ['forward','backward']]
fi=float(read('tests')[2]['F'])
a,b=A[0]-A[2],B[0]-B[2]
vd=(a-b)**2/k/fi
vs=2*(pooled['forward']+pooled['backward'])-vd
for label,v in dict(interaction=fi,group=(a+b)**2/k/vs,task=(A[0]-B[0]+A[2]-B[2])**2/k/vd,
                    sumVar=vs,diffVar=vd,cov=(vs-vd)/4).items():refs['digit.'+label]=v
cats=[]
for key in ('sex','language','ses'):
    u,a,v,b=(int(reported[key+'.'+c]) for c in ('CI_first','CI_second','NH_first','NH_second'))
    assert (u+a,v+b)==(25,28) and int(reported[key+'.df'])==1
    chi=53*(28*u-25*v)**2/(25*28*(u+v)*(53-u-v))
    p=stats.chi2.sf(chi,1)
    tbl=[[u,25-u],[v,28-v]]
    refs[key+'.chi'],refs[key+'.p']=chi,p
    cats.append([key,chi,p,stats.chi2_contingency(tbl,correction=True).pvalue,stats.fisher_exact(tbl).pvalue])
export('categorical','id Pearson_chisq Pearson_p Yates_p Fisher_two_sided',cats)
ranks=[]
behavior=[dict(id=key,U=reported[key+'.U'],p_U=reported[key+'.p']) for key in ('speech','accuracy')]
for x in read('sites')+behavior:
    key,u=x['id'],float(x['U'])
    z=(350-u)/sqrt(3150)
    p,p1=[2*stats.norm.sf((350-u-i)/sqrt(3150)) for i in (0,.5)]
    if len(key)==2:
        refs[key+'.lat.u0'],refs[key+'.lat.u1']=p,p1
        assert abs(p-float(x['p_U']))<.0005
    else:
        assert abs((325+u)/25-float(reported[key+'.CI_rank']))<.005
        assert abs((406+700-u)/28-float(reported[key+'.NH_rank']))<.005
    ranks.append([key,u,x['p_U'],p,p1,z/sqrt(53),z*z/(z*z+52),1-u/350,(325+u)/25,(406+700-u)/28])
export('ranks','id U printed_p normal normal_cc abs_r z2_over_z2plus52 abs_rank_biserial mean_if_CI_lower NH_if_CI_lower',ranks)
def rp(r,n):
    return 2*stats.t.sf(abs(r)*sqrt((n-2)/(1-r*r)),n-2)
cr=[]
for x in read('correlations'):
    key,r,n=x['id'],float(x['r']),int(x['n_scenario'])
    p=rp(r,n)
    refs[key+'.p']=p
    l,h=np.tanh(np.arctanh(r)+np.array([-1,1])*stats.norm.ppf(.975)/sqrt(n-3))
    cr.append([key,r,n,p,l,h,x['text_p'],x['text_FDR'],x['caption_FDR']])
export('associations','id r n Pearson_reference_p Fisher95L Fisher95U text_p text_FDR caption_FDR',cr)
for fam in [['r553'],['r368','r400']]:
    for key,q in zip(fam,stats.false_discovery_control([refs[x+'.p'] for x in fam]+[1]*(4-len(fam)))):
        refs[key+'.bh']=q
scenarios=[]
for family in [['r553'],['r368','r400'],['r553','r368','r400','r512','r060','r043']]:
    for m in sorted({len(family),max(len(family),4),8,16,32}):
        for extra in [0,1]:
            q=stats.false_discovery_control([refs[x+'.p'] for x in family]+[extra]*(m-len(family)))
            for key,v in zip(family,q):scenarios.append(['+'.join(family),m,extra,key,v])
export('bh','subset m filler key BH_reference',scenarios)
def holm(ps):
    order=np.argsort(ps)
    return np.minimum(1,np.maximum.accumulate(np.array(ps)[order]*np.arange(len(ps),0,-1)))[np.argsort(order)]
out=[]
site_inputs={r['id']:r for r in read('sites')}
focal=[float(site_inputs[key][field]) for field in ('p_text','p_U') for key in ('FN','PT')]
for family,ids,ps in [
    ('text',['FN','PT','FNlat','PTlat'],focal),
    ('Welch',['FN','PT','FNlat','PTlat'],[next(r[9] for r in twos if r[0]==key) for key in ('FN.amp','PT.amp','FN.lat','PT.lat')]),
    ('sixU',[r[0] for r in ranks[:6]],[float(r[2]) for r in ranks[:6]])]:
    out.extend([family,key,p,ph] for key,p,ph in zip(ids,ps,holm(ps)))
export('holm','family id p Holm',out)
sensitivity=[]
for x,y in [('FN.amp','PT.amp'),('FN.lat','PT.lat'),('FN.lat','PTextT.lat')]:
    a,b,c,d,n,m=marg[x]
    e,f,g,h,nn,mm=marg[y]
    delta=a-c-e+g
    for rho in [-1,-.75,-.5,-.25,0,.25,.5,.6,.7,.75,.8,.9,1]:
        assert (n,m)==(nn,mm)
        vc=b*b/n+f*f/nn-2*rho*b*f/n
        vh=d*d/m+h*h/mm-2*rho*d*h/m
        sensitivity.append([x,y,rho,delta,*interval(delta,vc,vh,n,m)])
export('contrast','first second rho difference lower upper approx_p SE approx_df',sensitivity)
export('python','key value',sorted(refs.items()))
reference={r['key']:float(r['value']) for r in csv.DictReader(open('results/r.csv'))}
assert refs.keys()==reference.keys()
for key in refs:
    assert math.isclose(refs[key],reference[key],rel_tol=1e-7,abs_tol=1e-7),key
print(len(refs),'Python/R quantities agree. Maximum absolute error %.3g'%max(abs(reference[k]-v) for k,v in refs.items()))
