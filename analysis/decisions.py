"""Regression checks for selected ledger verdicts and their quantitative premises.

These checks protect explicit links. Human-readable prose and scientific
judgments still require reading the evidence and assumptions.
"""
import csv
from fractions import Fraction as F
from pathlib import Path

def read(file):
    with open(file) as stream:
        return list(csv.DictReader(stream))

def check(rows, base):
    def data(name):
        return read(base/'results'/(name+'.csv'))
    def log(name):
        return (base/'verification'/(name+'.txt')).read_text()
    def claim(key,verdict,file,conditions):
        row=rows[key]
        assert row['verdict']==verdict and row['evidence']==file and conditions, key
    def number(name,field,sign):
        return F(name[field]) * sign > 0
    def check_pair(k,score):
        return [r for r in data('contrast') if r['second']==k and F(r['rho'])==F(score)][0]
    conflict='internal conflict'
    uncertain='unresolved'
    conditional='conditional mismatch'
    bounds='conditional bound'
    compatible='compatible model'
    m={r['id']:r for r in data('means')}
    c0,c8=(check_pair('PT.amp',z) for z in ('0','.8'))
    claim('Q1',uncertain,'results/contrast.csv',
          c0['difference']==c8['difference']=='-2.293' and F(c0['approx_p'])>F('.05')>F(c8['approx_p']))
    limits=data('equivalence')
    claim('Q2',uncertain,'results/equivalence.csv',len(limits)==3 and all(
        F(4)<F(z['conservative_low'])<F(z['margin_infimum'])<F(z['conservative_high']) for z in limits))
    sites=data('within_site')
    f=[r for r in sites if r['site']=='FCz']
    z=[r for r in sites if r['site']=='Pz' and r['nCI']=='25' and r['nNH']=='28']
    claim('Q4',bounds,'results/within_site.csv',len(f)==5 and {r['gap'] for r in f}=={'-4.74'}
          and max(F(r['rational_p_ceiling']) for r in f)==F('.01792580'))
    claim('Q5',uncertain,'results/within_site.csv',len(z)==1 and
          F(z[0]['p_rho_minus1'])>F('.05')>F(z[0]['p_rho_plus1']))
    peaks=[x for x in data('four_peaks') if x['within_site']=='0.5']
    claim('Q6',uncertain,'results/four_peaks.csv',len(peaks)==3 and
          all(x['gap']=='-2.423' for x in peaks) and F(peaks[0]['Welch_p'])>F('.05')>F(peaks[-1]['Welch_p']))
    claim('L5',conflict,'results/enclosures.csv',m['PT.lat']['CI_minus_NH']=='37.13'
          and m['PTextT.lat']['CI_minus_NH']=='-15.93')
    for key,q in [('B4','digit_group'),('D7','sex_chi'),('D2','age_total')]:
        rec=[x for x in data('enclosures') if x['quantity']==q]
        source='results/categorical.csv' if key=='D7' else 'results/enclosures.csv'
        claim(key,conditional,source,
              {r['rule'] for r in rec}=={'nearest','truncate'} and all(
               r['status']=='excluded' and F(r['upper'])<F(r['compared_with']) for r in rec))
    sex=next(r for r in data('categorical') if r['id']=='sex')
    assert F(sex['Pearson_chisq'])<F('.00047') and F(sex['Pearson_p'])>F('.982')
    a=data('all_observed')
    claim('W4',bounds,'results/all_observed.csv',len(a)==6 and a[0]['case']=='printed'
          and F(a[0]['rational_p_ceiling'])==F('.04846965') and number(a[0],'envelope95_high',-1)
          and all(F(r['p_ceiling'])>F('.05') and number(r,'envelope95_high',1) for r in a[1:]))
    u=sorted([max(F(r['rational_p_ceiling']) for r in f),F(a[0]['rational_p_ceiling'])])
    assert 2*u[0]<F('.05')<2*u[1] and max(2*u[0],u[1])<F('.05')
    c=next(x for x in data('associations') if x['id']=='r553')
    claim('C3',conditional,'results/associations.csv',F(c['text_FDR'])<F(c['text_p'])<F(c['caption_FDR']))
    fr=[x for x in data('friedman') if x['rule']=='nearest' and (x['group'],x['site'])!=('CI','FCz')]
    claim('L8',bounds,'results/friedman.csv',len(fr)==3 and max(F(r['max_p_fraction']) for r in fr)<F('.000214'))
    claim('L9',uncertain,'verification/rankmoments.txt',all(p in log('rankmoments') for p in ['0.042265','0.155861']))
    claim('E9',compatible,'verification/ocular.txt','p = 0.672252' in log('ocular'))
    claim('C8',compatible,'analysis/rankmeans.py',len(data('synthetic_ranks'))==2 and all(
          abs(F(r[g+'_rho']))<F('.05') for r in data('synthetic_ranks') for g in ('CI','NH')))
    claim('G2','graphical evidence','WAVEFORMS.md',
          (Path('verification')/'waveforms.txt').read_text().count('opposite smaller 125/125')==4)
