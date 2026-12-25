"""Check the chronology and optional pinned article XML. No network or person-level inputs."""
import argparse
import csv
import hashlib
import re
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

PAPER_XML = 'b8063eb1a85768122e003912a99dcbe9c7fc9146d66ee8e3c948c5a369108048'

def extract(xml):
    raw = xml.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PAPER_XML
    paper = ET.fromstring(raw)
    def value(node):
        return ' '.join(''.join(node.itertext()).split())
    def field(i, pattern):
        p = paper.find(f'.//p[@id="Par{i}"]')
        match, = re.findall(pattern, value(p))
        return match
    def stamp(node):
        return date(*(int(node.findtext(k)) for k in ('year','month','day'))).isoformat()
    fields = {k:stamp(paper.find(f'.//history/date[@date-type="{k}"]'))
              for k in ('received','accepted')}
    fields['publication'] = stamp(paper.find('.//pub-date[@pub-type="epub"]'))
    pattern = r'approval # (HMO-\d+-\d+)'
    ref = field(74, pattern)
    assert ref == field(53, pattern)
    day, year = field(74, r'(\d+) February (\d{4})')
    targets = [[value(c) for c in row] for row in paper.findall('.//table-wrap[@id="Tab3"]//tr')]
    counts = [r[3] for r in targets if r[1:3]==['Target','NH']]
    assert len(counts) == 2 and counts[0] == counts[1]
    fields.update(reference_paper=ref, approval_paper=date(int(year),2,int(day)).isoformat(),
                  recruited=field(48,r'total of (\d+) children'),
                  included=field(49,r'final sample comprised (\d+) participants'),
                  ci_paper=field(51,r'CI group \(n = (\d+)\)'), nh_paper=counts[0],
                  age_max=field(49,r'aged 7\.04–([\d.]+) years'))
    return fields

def check(rows, paper):
    assert list(rows[0])==['id','field','value','unit','locator','source']
    assert [r['id'] for r in rows]==[f'{cat}{j:02d}' for cat,n in [('R',18),('P',10)] for j in range(1,n+1)]
    assert all(len(r)==6 and all(r.values()) for r in rows)
    v = {r['field']:r['value'] for r in rows}
    assert len(v)==len(rows)
    for row in rows:
        if row['id'].startswith('P'):
            url = 'https://doi.org/10.1038/s41598-025-24476-9'
        else:
            url = 'https://www.isrctn.com/' + ('' if row['id']=='R13' else 'pdf/') + 'ISRCTN14072313'
        assert row['source']==url
    if paper:
        assert paper=={r['field']:r['value'] for r in rows if r['id'].startswith('P')}
    # Manual ledger anchors are not independent retrieval of the registry.
    assert v['registry_id']=='ISRCTN14072313' and v['study_start']=='2020-05'
    dates={r['field']:date.fromisoformat(r['value']) for r in rows if r['unit']=='date'}
    for key,s in [('first_enrolment','10/08/2022'),('completion','09/01/2024'),
                  ('approval_registry','06/07/2021'),('registration','17/04/2025')]:
        assert dates[key].strftime('%d/%m/%Y')==s
    assert dates['registry_submission']==dates['registration']==dates['registry_last_edit']
    assert dates['last_enrolment']==dates['completion']
    assert dates['approval_paper']<dates['approval_registry']<dates['first_enrolment']<dates['completion']
    assert dates['completion']<dates['received']<dates['registration']<dates['accepted']<dates['publication']
    assert sorted(v['reference_registry'].split('-'))==sorted(v['reference_paper'].split('-'))
    assert v['ci_registry']==v['ci_paper']=='25' and v['nh_registry']==v['nh_paper']=='28'
    assert int(v['ci_registry'])+int(v['nh_registry'])==int(v['included'])
    assert v['target_at_registration']==v['enrolled']==v['included']=='53'
    assert int(v['recruited'])-int(v['included'])==3
    assert int(v['eligibility_upper_age'])==13 and int(v['ci_inclusion_upper_age'])==14
    assert int(v['ci_min_experience'])==4 and int(v['ipd_window'])==5
    assert 13 < float(v['age_max']) < 14
    deltas=tuple((dates['registration']-dates[event]).days for event in ('completion','received'))
    assert deltas==(464,15)
    return deltas

def main():
    if not __debug__:
        raise RuntimeError('Assertions must be active')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('xml',type=Path,nargs='?',help='Optional pinned article aws.xml')
    args=parser.parse_args()
    with open('data/registration.csv',encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    article=extract(args.xml) if args.xml else {}
    completion,received=check(rows,article)
    for key,change in [('registration','2024-04-17'),('ci_registry','28'),('reference_registry','0881-21-HMO')]:
        mutated=[dict(r,value=change) if r['field']==key else r for r in rows]
        try:
            check(mutated,article)
        except AssertionError:
            continue
        raise AssertionError('Undetected registration mutation: '+key)
    print('Registry: 18 manually transcribed fields. No automatic check against registry files.')
    print('Article:', '10 fields verified against pinned XML.' if article else 'Ledger only. No XML supplied.')
    print('Registration follows study completion by',completion,'days and article receipt by',received,'days.')
    print('Matching group counts and ethics reference tokens. Approval dates differ and precede first enrolment.')
    print('Three ledger mutations rejected. Chronology does not date the original analysis plan.')

if __name__=='__main__':
    main()
