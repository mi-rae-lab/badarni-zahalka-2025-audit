"""Original summary plots, using aggregate rows only."""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np
from scipy import stats
Path('figures').mkdir(exist_ok=True)
ink='#132F46'
muted='#506578'
grid='#dce6eb'
teal='#007568'
rust='#B74722'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'xtick.color':muted,
                     'ytick.color':ink,'axes.labelcolor':muted,'font.size':12,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
                     'axes.spines.bottom':False})
def num(x):return f'{x:+.2f}'.replace('-','−')
def head(fig,title,sub):
    fig.text(.035,.933,title,weight='bold',size=22,va='center')
    fig.text(.035,.863,sub,size=13,color=muted)
def save(fig,name):
    fig.savefig('figures/'+name+'.png',dpi=160,facecolor='white',metadata={'Software':'Matplotlib'})
    plt.close(fig)
m={r['id']:r for r in csv.DictReader(open('results/means.csv'))}
fig=plt.figure(figsize=(12,6.65))
head(fig,'Pz latency depends on which summary you read','Peak latency in milliseconds   /   Cochlear implant group minus normal-hearing group')
ax=fig.add_axes([.24,.21,.54,.55])
ax.set_xlim(-94,84)
ax.set_ylim(-.55,5.55)
ax.set_xticks(range(-80,81,20))
ax.tick_params(axis='both',length=0,pad=8)
ax.set_yticks([])
ax.grid(axis='x',color=grid,lw=.85)
ax.axvline(0,color=ink,lw=1.35)
ax.axhspan(1.55,3.45,color='#eef5f7',zorder=-5)
ax.text(0,1.078,'Earlier in CI',transform=ax.transAxes,size=11,color=muted)
ax.text(1,1.078,'Later in CI',transform=ax.transAxes,ha='right',size=11,color=muted)
ax.text(1.08,1.078,'CI − NH',transform=ax.transAxes,weight='bold',size=12)
for i,(s,label) in enumerate(zip('NTS',['Novel','Target','Standard'])):
    y=4.5-2*i
    ax.text(-.38,y,label,transform=ax.get_yaxis_transform(),va='center',fontsize=14,weight='bold')
    for j,(series,c,mark,entry) in enumerate([('Text',rust,'s','PText'),('Table 3',teal,'o','P')]):
        r=m[entry+s+'.lat']
        x,l,h=map(float,[r['CI_minus_NH'],r['Welch95L'],r['Welch95U']])
        yy=y+.34-.68*j
        ax.errorbar(x,yy,xerr=[[x-l],[h-x]],fmt=mark,color=c,markersize=8,capsize=4,lw=2.2,capthick=1.5)
        ax.text(-.025,yy,series,ha='right',va='center',color=c,transform=ax.get_yaxis_transform(),weight='bold',size=11)
        ax.text(1.08,yy,num(x),va='center',color=c,transform=ax.get_yaxis_transform(),weight='bold',size=14)
fig.text(.035,.076,'Each bar is a separate 95% Welch interval from printed means and SDs, assuming 25 CI and 28 NH children.',size=11.8)
fig.text(.035,.031,'The two rows per stimulus describe the same study. The published rank tests answer a different question.',size=11.8,color=muted)
save(fig,'latency')
fig=plt.figure(figsize=(12,6.3))
head(fig,'Does the novelty gap exceed the target gap?','FCz novel minus Pz target   /   Each gap is CI minus NH, in µV')
ax=fig.add_axes([.09,.225,.58,.56])
x=np.linspace(-1,1,501)
g=list(csv.DictReader(open('data/erp.csv')))
a,b,c,d=[float(g[i]['sd_uV']) for i in [0,1,8,9]]
delta=float(m['FN.amp']['CI_minus_NH'])-float(m['PT.amp']['CI_minus_NH'])
v=(a*a+c*c-2*x*a*c)/25
w=(b*b+d*d-2*x*b*d)/28
df=(v+w)**2/(v*v/24+w*w/27)
half=stats.t.ppf(.975,df)*np.sqrt(v+w)
ax.set_xlim(-1,1)
ax.set_ylim(-8,4)
ax.set_yticks(range(-8,5,2))
ax.set_xticks([-1,-.5,0,.5,1])
ax.tick_params(length=0,pad=5)
ax.grid(axis='y',color=grid,zorder=-10)
ax.fill_between(x,delta-half,delta+half,color='#cde8e5',alpha=.88)
ax.plot(x,delta+half,color=teal)
ax.plot(x,delta-half,color=teal)
ax.axhline(delta,color=teal,lw=2.5)
ax.axhline(0,color=ink,lw=1.3)
for r in [0,.8]:
    i=abs(x-r).argmin()
    ax.plot([r]*2,[delta-half[i],delta+half[i]],color=ink,lw=1.5,marker='o',ms=5)
ax.set_xlabel('Assumed within-child correlation in each group',labelpad=10)
fig.text(.72,.71,'Fixed estimate',weight='bold',size=13)
fig.text(.72,.64,num(delta)+' µV',weight='bold',size=20,color=teal)
for i,r in enumerate([0,.8]):
    pt=next(z for z in csv.DictReader(open('results/contrast.csv')) if z['first']=='FN.amp' and float(z['rho'])==r)
    fig.text(.72,.52-.17*i,'ρ = '+str(r)+'   /   95% interval',size=12,color=muted)
    fig.text(.72,.46-.17*i,num(float(pt['lower']))+' to '+num(float(pt['upper'])),size=15,weight='bold')
fig.text(.035,.04,'Illustrative Welch intervals assume complete pairs and the Table 2 margins. The actual correlations are unknown.',size=11.5,color=muted)
save(fig,'contrast')
