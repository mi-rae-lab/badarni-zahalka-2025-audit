#!/usr/bin/env python3
"""Reconcile the six aggregate input CSVs against pinned JATS and OOXML.

Run from the audit repository root with two arguments, the PMC XML and DOCX.
The S1 block works in memory and emits only group-level summaries.
"""
import argparse
import csv
import hashlib
import io
import re
import statistics
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

XML_SHA = 'b8063eb1a85768122e003912a99dcbe9c7fc9146d66ee8e3c948c5a369108048'
DOCX_SHA = '06a39dbfeadc29183512fe52ba591a83bb21c06072a4ed45b3b34b2f022fc51a'
NUM = r'(-?(?:\d+(?:\.\d+)?|\.\d+))'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def source(path, fingerprint):
    buf = path.read_bytes()
    require(hashlib.sha256(buf).hexdigest() == fingerprint, 'Unexpected source SHA-256')
    return buf


def tidy(text):
    text = text.replace('−', '-').replace('–', '-').replace('μ', 'µ')
    return re.sub(r'\s+', ' ', text.replace('\u2009', '')).strip()


def txt(node):
    return tidy(''.join(node.itertext()))


def compact(text):
    return re.sub(r'\s+', '', text)


def wt(node):
    # Include current text and insertions. Deleted runs use w:delText.
    return tidy(''.join(t.text or '' for t in node.iter('t')))


def match(regex, text):
    obj = re.search(regex, text, flags=re.I)
    require(obj is not None, 'Expected aggregate source structure missing')
    return obj.groups()


def mu_sd(cell):
    return match('^' + NUM + r'\(' + NUM + r'\)$', compact(cell))


def mean_pairs(text, count):
    pairs = re.findall('M=' + NUM + r'(?:s|ms|µV)?,SD=' + NUM, compact(text))
    require(len(pairs) == count, 'Unexpected number of group summaries')
    return pairs


def standard(value, *, source_field=False):
    """Compare decimal places as well as values, including inequality bounds.

    Drop source-only equality signs, significance stars and optional leading
    zeros. Decimal equality alone would lose consequential trailing zeros.
    """
    value = str(value)
    if source_field:
        value = value.strip().rstrip('*').removeprefix('=')
    if re.fullmatch('<?' + NUM, value):
        return (value.startswith('<'), D(value.removeprefix('<')).as_tuple())
    return value


class Data:
    """Check every requested field and guard row coverage against omission."""
    def __init__(self, name):
        self.name = name
        with (Path('data') / (name + '.csv')).open(encoding='utf-8-sig', newline='') as fh:
            reader = csv.DictReader(fh)
            self.items = {}
            require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames),
                    'Missing or duplicate CSV headers in ' + name)
            for row in reader:
                key = row['id'] + ('.' + row['group'] if name == 'erp' else '')
                require(key not in self.items and None not in row and None not in row.values(),
                        'Malformed CSV in ' + name)
                self.items[key] = row
        self.done = {}

    def check(self, key, **fields):
        row = self.items[key]
        for column, expected in fields.items():
            require(standard(row[column]) == standard(expected, source_field=True),
                    f'Check failed in {self.name}, {key}, {column}')
            self.done[key, column] = expected

    def reject_mutation(self, key, column, replacement):
        """Challenge one already-checked input in memory, then restore it."""
        row = self.items[key]
        saved, expected = row[column], self.done[key, column]
        try:
            row[column] = replacement
            self.check(key, **{column: expected})
        except ValueError as exc:
            require(str(exc) == f'Check failed in {self.name}, {key}, {column}',
                    'Unexpected source check error')
        else:
            raise ValueError(f'Mutation accepted in {self.name}, {key}, {column}')
        finally:
            row[column] = saved
        self.check(key, **{column: expected})

    def report(self, exclusions):
        # Descriptive audit labels and scenario names are not published values.
        target = {(key, col) for key, row in self.items.items()
                  for col in row if col not in exclusions}
        require(set(self.done) == target, 'Coverage changed for ' + self.name)
        n = sum(bool(self.items[key][col]) for key, col in self.done)
        print(f'{self.name}.csv  {len(self.items)} rows, {n} populated fields, '
              f'{len(self.done) - n} blank fields verified. Excluded columns {sorted(exclusions)}')


def additional(par, supplement):
    """Check aggregate prose transcriptions outside the five central tables."""
    extra = Data('extra')

    def put(index, outcome, names, values):
        paragraph = f'Par{index}' if isinstance(index, int) else index
        for name, value in zip(names.split(), values, strict=True):
            extra.check(outcome + '.' + name, paragraph=paragraph, value=value)

    def extract(index, outcome, names, pattern):
        text = par[index] if isinstance(index, int) else supplement
        put(index, outcome, names, match(pattern, text))

    # "first" and "second" follow the explicit category order in each group.
    for outcome, first, second in [('sex', 'F', 'M'), ('language', 'Hebrew', 'Arabic'),
                                   ('ses', 'medium', 'high')]:
        pair = r'(\d+)' + first + r'/(\d+)' + second
        extract(11, outcome, 'CI_first CI_second NH_first NH_second df chi p',
                'CI:' + pair + ';NH:' + pair + r';χ²\((\d+)\)=' + NUM + ',p=' + NUM)

    t_test = r't\((\d+)\)=' + NUM + ',p=' + NUM
    tests = re.findall(t_test, par[11])
    for name, test in zip(('age','IQ'), tests, strict=True):
        put(11, name, 'df t p', test)
    extract(12, 'speech', 'CI_rank NH_rank U p',
            r'CIgroup\(MeanRank=' + NUM + r'\)comparedtotheNHgroup\(MeanRank=' + NUM
            + ';U=' + NUM + ',p([<=][.0-9]+)')
    extract(13, 'digit', 'group_eta', r'maineffectofgroupwasalsoobserved\([^)]*\)[^)]*?η²p=' + NUM)
    extract(18, 'RT', 'df t p', t_test)
    effect = 'd=' + NUM + r',95%ConfidenceInterval=?\[' + NUM + ',' + NUM + r'\]'
    extract(18, 'RT', 'd lo hi', effect)
    extract(18, 'RT', 'delta_ms SE', r'meandifferenceof(\d+)ms\(SE=' + NUM)
    extract(19, 'accuracy', 'U p NH_rank CI_rank',
            'U=' + NUM + ',p=' + NUM + r'\)\.TheNHgroupdemonstratedahighermeanrank\('
            + NUM + r'\)comparedtotheCIgroup\(' + NUM + r'\)')
    for index, key in ((25,'dwaveF'), (26,'dwaveP')):
        extract(index, key, 'df t p', r't\((\d+)\)=' + NUM + ',p([<=][.0-9]+)')
        extract(index, key, 'd', r'effectsize\(d=' + NUM)
    extract(48, 'cohort', 'recruited', r'Atotalof(\d+)childrenwereinitiallyrecruited')
    extract(49, 'cohort', 'included rate_percent', r'finalsamplecomprised(\d+)participants\(a'
            + NUM + '%participationrate')
    extract(49, 'age', 'min max total_mean total_sd',
            'aged' + NUM + '-' + NUM + r'years\(M=' + NUM + ',SD=' + NUM)
    extract(50, 'power', 'f alpha percent', r'\(f=' + NUM + r'\)atα=' + NUM + r'with(\d+)%power')
    proportions = 'standard_percent target_percent novel_percent'
    extract(59, 'stimulus', proportions,
            r'(\d+)%standardtones,(\d+)%targettones,and(\d+)%novelsounds')
    extract('Fig1S', 'supplement', proportions,
            r'standard1000Hzpuretones\((\d+)%[^)]*\),target2000Hzpuretones[^()]+\((\d+)%'
            r'[^)]*\),andnovelenvironmentalsounds[^()]+\((\d+)%')
    extract(59, 'stimulus', 'duration_ms ramp_ms min_isi_ms max_isi_ms',
            r'lasted(\d+)millisecondswith(\d+)-millisecondrise/falltimes,whiletheinter-stimulus'
            r'intervalvariedrandomlybetween(\d+)and(\d+)milliseconds')
    extract(61, 'response', 'low_ms high_ms', r'pressoccurringbetween(\d+)and(\d+)ms')
    extract(62, 'eeg', 'scalp', r'collectedfrom(\d+)scalplocations')
    extract(62, 'eeg', 'sample_hz', r'sampledatarateof(\d+)Hz')
    channels = match(r'scalplocations:([A-Za-z0-9,]+)\.', par[62])[0].replace(',and', ',').split(',')
    require(len(channels) == len(set(channels)) and {'P7','P8','FCz','Pz'} <= set(channels),
            'Unexpected scalp list')
    print('JATS Par62 distinct named scalp locations', len(channels))
    extract(63, 'eeg', 'resampled_hz rereference',
            r'downsampledto(\d+)Hz\d*andre-referencedofflinetotheaverageof(\d+)electrodes')
    for key, test in zip(('ocular', 'trials'), re.findall(t_test + ',' + effect, par[64]), strict=True):
        put(64, key, 'df t p d lo hi', test)
    extract(64, 'interpolation', 'mean sd low high', 'interpolated,averaging' + NUM
            + r'electrodes\(SD:' + NUM + r';range:(\d+)-(\d+)electrodes')
    extract(65, 'peak', 'low_ms high_ms', r'P3quantification,a(\d+)-(\d+)mspost-stimulus')
    extract(65, 'peak', 'halfwidth_ms', r'meanactivitywithin±(\d+)msaroundlocalmaxima')
    extract(67, 'outlier', 'percent_approx', r'approximately(\d+)%ofvaluesasoutliers')
    extract(67, 'missing', 'percent', r'Missingdatarateswereminimal\((<\d+)%')
    return extra


def s1(table, par):
    # Never emit raw rows or their combinations. Only group statistics leave this function.
    rows = table.findall('tr')
    columns = [wt(c) for c in rows[0].findall('tc')]
    require(len(columns) == 8 and 'Testing' in columns[2] and '1st' in columns[3]
            and '2nd' in columns[4] and 'duration' in columns[5], 'Unexpected S1 layout')
    sex, manufacturer = Counter(), Counter()
    ages = [[], [], [], []]
    for row in rows[1:]:
        c = row.findall('tc')
        sex[wt(c[1]).upper()] += 1
        for i in range(4):
            ages[i].append(D(wt(c[2 + i])))
        maker = re.sub('[^a-z]', '', wt(c[6]).lower())
        for prefix in ('cochlear', 'medel', 'advanced'):
            if maker.startswith(prefix):
                manufacturer[prefix] += 1
                break
    n = len(ages[0])
    require(n == sum(manufacturer.values()) == sum(sex.values()) == 25,
            'Unexpected S1 count')
    print('S1 aggregate counts  n=%d F=%d M=%d Cochlear=%d MED-EL=%d Advanced Bionics=%d'
          % (n, sex['F'], sex['M'], manufacturer['cochlear'], manufacturer['medel'],
             manufacturer['advanced']))
    printed_sex = match(r'CI:(\d+)F/(\d+)M', par[11])
    printed_makers = re.findall(r'%,n=(\d+)', par[52])
    require([int(i) for i in printed_sex] == [sex['F'],sex['M']] and
            [int(i) for i in printed_makers] == [manufacturer[k] for k in ('cochlear','medel','advanced')],
            'S1 and narrative group counts differ')
    counts = match(r'(\d+)receivedsimultaneousimplantationand(\d+)underwentsequential', par[51])
    print('Main methods counts  simultaneous=%s sequential=%s' % counts)
    reported = [mean_pairs(par[11],4)[0]]
    reported.extend(re.findall('was'+NUM+r'years\(SD='+NUM,par[51]))
    require(len(reported)==3, 'Missing narrative age summaries')
    print('S1 years, sample SD. Bounds allow half of each displayed unit, including trailing zeros as printed.')
    print('Mean error <= average half-unit. SD error <= Euclidean norm of half-units / sqrt(n-1),'
          ' by centering contraction and the reverse triangle inequality.')
    radii = []
    for title, values in zip(('testing', 'first implant', 'second implant', 'duration'), ages):
        half = [D('.5').scaleb(x.as_tuple().exponent) for x in values]
        radii.append(half)
        m = statistics.mean(values)
        sd = statistics.stdev(values)
        r = statistics.mean(half)
        e = (sum(x*x for x in half) / (n-1)).sqrt()
        print(f'  {title}: range {min(values)} to {max(values)}, mean {m:.6f} '
              f'[{m-r:.6f}, {m+r:.6f}], SD {sd:.9f} [{sd-e:.9f}, {sd+e:.9f}]')
        if len(radii) <= len(reported):
            rm,rs = [D(v) for v in reported[len(radii)-1]]
            compatible_m = abs(m-rm) <= r + D('.5').scaleb(rm.as_tuple().exponent)
            compatible_s = abs(sd-rs) <= e + D('.5').scaleb(rs.as_tuple().exponent)
            print(f'    Published mean {rm} and SD {rs}. Overlap with rounding bounds '
                  f'mean={compatible_m}, SD={compatible_s}. Overlap alone does not establish consistency.')
    d = [b-a for a,b in zip(ages[1], ages[2])]
    err = [x+y for x,y in zip(radii[1], radii[2])]
    print('S1 second minus first, as printed  negative=%d equal=%d positive=%d'
          % (sum(v < 0 for v in d), sum(v == 0 for v in d), sum(v > 0 for v in d)))
    print('S1 allowing display precision  strictly negative=%d includes zero=%d strictly positive=%d'
          % (sum(v < -e for v,e in zip(d,err)), sum(abs(v) <= e for v,e in zip(d,err)),
             sum(v > e for v,e in zip(d,err))))
    print('Equal displayed ages do not prove same-day surgery.')
    for j in (1, 2):
        ok = sum(abs(t - a - dur) <= rt + ra + rd
                 for t,a,dur,rt,ra,rd in zip(ages[0], ages[j], ages[3],
                                               radii[0], radii[j], radii[3]))
        print(f'S1 duration compatible with testing age minus implant {j} age within displayed precision: '
              f'{ok}/{n}. This is a possible definition only.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('jats', type=Path)
    ap.add_argument('supplement', type=Path)
    args = ap.parse_args()
    root = ET.fromstring(source(args.jats, XML_SHA))
    with zipfile.ZipFile(io.BytesIO(source(args.supplement, DOCX_SHA))) as z:
        doc = ET.fromstring(z.read('word/document.xml'))
    for node in doc.iter():
        node.tag = node.tag.split('}')[-1]
    tabs = doc.findall('.//tbl')
    require(len(tabs) == 4, 'Expected four supplementary tables')
    paragraphs = ' '.join(wt(x) for x in doc.findall('body/p'))
    par = {int(p.get('id')[3:]): compact(txt(p)) for p in root.findall('.//body//p')
           if (p.get('id') or '').startswith('Par')}
    tables = {t.get('id'): [[txt(c) for c in row] for row in t.findall('.//tr')]
              for t in root.findall('.//table-wrap')}
    t1, t2, t3 = [tables['Tab' + str(i)] for i in (1,2,3)]
    require([len(x) for x in (t1,t2,t3)] == [8,13,13], 'Unexpected main table layout')
    nominal = {g: match(r'n=(\d+)', c)[0] for g,c in zip(('NH','CI'), t2[0][3:5])}
    require(nominal == {'NH':'28','CI':'25'}, 'Unexpected header sample sizes')
    erp, sites, groups, tests, corr = map(Data, ('erp','sites','groups','tests','correlations'))

    print('Scope: aggregate numeric transcription and table alignment, JATS Tables 1-3, '
          'selected Results and Methods, Figs 1/5 captions, DOCX early means, S4 and S1 summaries.')
    print('This checks published values, not original analyses, actual effective n, '
          'correlation method choices, figure pixels or individual records.')
    print('Pinned JATS SHA-256 verified', XML_SHA)
    print('Pinned DOCX SHA-256 verified', DOCX_SHA)
    print('Numeric comparisons preserve printed decimal places, signs and inequalities.')
    extra = additional(par, compact(paragraphs))

    # Table 1. Preserve the malformed p cells explicitly and corroborate via prose.
    span_test = re.findall(r'F\((\d+),(\d+)\)=' + NUM + r',p([=<][.0-9]+),η²p=' + NUM,
                           par[13] + par[14] + par[15])
    require(len(span_test) == 5, 'Expected five span tests')
    for pos,(key, i) in enumerate(zip(('task','group','interaction','forward','backward'), (1,2,3,4,6))):
        row = t1[i]
        require(key in row[0].lower(), 'Unexpected Table 1 row')
        d1,d2 = compact(row[4]).split(',')
        pv = row[5]
        if key in ('group','forward'):
            require(pv == '<0 0.001', 'Malformed Table 1 cell changed')
            pv = span_test[pos][3]
        tests.check(key, source='T1', F=row[3], df1=d1, df2=d2, p=pv, eta=row[7], **{'lambda':''})
        a,b,f,p,e = span_test[pos]
        tests.check(key, F=f, df1=a, df2=b, p=p)
        if key != 'group':
            tests.check(key, eta=e)
        else:
            print('T1 group eta', row[7], 'versus prose', e)
        if i >= 4:
            require(row[1] == 'CI' and t1[i+1][0] == 'NH', 'Unexpected span group order')
            ci, nh = mu_sd(row[2]), mu_sd(t1[i+1][1])
            groups.check(key, CI_mean=ci[0], CI_sd=ci[1], NH_mean=nh[0], NH_sd=nh[1])
            print('T1', key, 'reported difference and interval', row[6])
    print('T1 group and forward p cells contain "<0 0.001". CSV values verified against prose instead.')
    print('T1 narrative gives forward NH minus CI', *match('meandifference='+NUM+r',95%Confidence\.Iinterval\['+NUM+','+NUM, par[14]+par[15]))

    # Tables 2 and 3. The pairwise T2 rows have uneven leading cells.
    for site, base, pi, li, order in [('FCz',0,25,29,'SNT'), ('Pz',6,26,30,'NTS')]:
        tag = site[0]
        require(t2[base+1][0].lower() == site.lower(), 'Unexpected site in T2')
        for i,key in enumerate(('stim','group','inter'),1):
            row = t2[base+i]
            f,d1,d2 = match('^'+NUM+r'\**\((\d+),(\d+)\)$', compact(row[5]))
            tests.check(key+tag, source='T2', F=f, df1=d1, df2=d2, p=row[6], eta=row[7], **{'lambda':''})
        mv = re.findall('Lambda='+NUM+r',F\('+NUM+','+NUM+r'\)='+NUM+',p([<=][.0-9]+)', par[pi])
        names = ['stimFtext','interFtext'] if tag == 'F' else ['stimPtext']
        require(len(mv)==len(names), 'Unexpected Wilks test count')
        for key,(lam,d1,d2,f,p) in zip(names,mv):
            tests.check(key, source='p4', F=f, df1=d1, df2=d2, p=p, eta='', **{'lambda':lam})
        contrasts = re.findall('meandifference='+NUM+'µV,(?:SE='+NUM+',)?p='+NUM+
                               r',95%ConfidenceInterval\['+NUM+','+NUM+r'\]', par[pi])
        lats = mean_pairs(par[li],6)
        ustats = re.findall('U='+NUM+',p='+NUM+'(?:,η²p='+NUM+')?', par[li])
        require(len(contrasts)==3 and len(ustats)==3, 'Unexpected contrast or U count')
        for i, stim in enumerate(('Novel','Target','Standard')):
            key = tag+stim[0]
            j = order.index(stim[0])
            row = t2[base+4+i]
            require(stim in row[-6], 'Unexpected stimulus order T2')
            diff,se,p,lo,hi = contrasts[i]
            sites.check(key, NH_minus_CI=diff, lo95=lo, hi95=hi, SE=se, p_text=p, p_table=row[-2])
            for k,g in enumerate(('NH','CI')):
                amp, sd = mu_sd(row[-5+k])
                tr = t3[base+1+2*i+k]
                if tr[0]:
                    current_site = tr[0]
                if tr[1]:
                    current_stim = tr[1]
                require((current_site,current_stim,tr[2]) == (site,stim,g), 'Unexpected T3 order')
                erp.check(key+'.'+g, site=site, stimulus=stim, group=g, n=nominal[g],
                          amp_uV=amp, sd_uV=sd, lat_ms=tr[5], sd_ms=tr[6], rank=tr[4],
                          prose_ms=lats[2*j+1-k][0], prose_sd=lats[2*j+1-k][1])
                erp.check(key+'.'+g, n=tr[3])
                if k == 0:
                    sites.check(key, U=tr[7], p_U=tr[8], eta_U=tr[9])
            u,pu,eta = ustats[j]
            sites.check(key, U=u, p_U=pu)
            if eta:
                sites.check(key, eta_U=eta)
    for key, value in zip(('stimF','interF'),re.findall('η²p='+NUM, par[20])):
        tests.check(key, eta=value)
    for key,(d1,d2,f,p,e) in zip(('groupP','interP'), re.findall(
            r'F\((\d+),(\d+)\)='+NUM+',p='+NUM+',η²p='+NUM, par[26])):
        tests.check(key, df1=d1, df2=d2, F=f, p=p, eta=e)

    # Demographic, task, preprocessing and early component summaries.
    def pair(key, ci, nh):
        groups.check(key, CI_mean=ci[0], CI_sd=ci[1], NH_mean=nh[0], NH_sd=nh[1])
    for key in ('forward','backward','age','IQ','RT','ocular','trials','early'):
        groups.check(key, nCI=nominal['CI'], nNH=nominal['NH'])
    print('Eight non-wave group rows use the T2 nominal group n as a scenario.'
          ' Only S4 provides both difference-wave sample sizes.')
    dem = mean_pairs(par[11],4)
    pair('age', *dem[:2])
    pair('IQ', *dem[2:])
    pair('RT', *mean_pairs(par[18],2))
    pair('forward', *reversed(mean_pairs(par[14],2)))
    pair('backward', *reversed(mean_pairs(par[15],2)))
    comp = re.findall(NUM+'±'+NUM+r'%?\((NH|CI)\)', par[64])
    require([c[2] for c in comp] == ['NH','CI','NH','CI'], 'Unexpected preprocessing order')
    pair('ocular', comp[1], comp[0])
    pair('trials', comp[3], comp[2])
    pair('early', *mean_pairs(paragraphs,2))
    # The CSVs use a controlled unit vocabulary ("uV" for either micro sign).
    # Score and estimate are descriptions of the reported measures.
    require('DigitSpanscores' in par[55] and 'estimatedFull-ScaleIQ' in par[55]
            and 'years(M=' in par[49] and 'eye-relatedcomponents' in par[64],
            'Missing score, age or component context')
    require(len(re.findall('M=' + NUM + 's,SD=', par[18])) == 2
            and par[64].count('%(') == 2
            and len(re.findall('M=' + NUM + 'µV,SD=', compact(paragraphs))) == 2,
            'Unexpected measurement unit in Results or supplement')
    for key, unit in [('forward','score'), ('backward','score'), ('age','years'),
                      ('IQ','estimate'), ('RT','s'), ('ocular','components'),
                      ('trials','percent'), ('early','uV'), ('dwaveF','uV'), ('dwaveP','uV')]:
        groups.check(key, unit=unit)

    # S2s and S3s have additional aggregate results not represented in CSV.
    for table_no in (2,3):
        for r in tabs[table_no-1].findall('tr')[4-table_no:]:
            print('Supplement table', table_no, *[wt(c) for c in r.findall('tc')])
    s4 = [[wt(c) for c in r.findall('tc')] for r in tabs[3].findall('tr')]
    require(len(s4)==5 and 'µV' in s4[0][4], 'Unexpected S4 size or units')
    for key,site,i,pi in [('dwaveP','Pz',1,26),('dwaveF','FCz',3,25)]:
        nh,ci = s4[i:i+2]
        require((nh[0],nh[2],ci[2]) == (site,'NH','CI'), 'Unexpected S4 order')
        groups.check(key, nNH=nh[3], nCI=ci[3])
        pair(key,mu_sd(ci[4]),mu_sd(nh[4]))
        pair(key,*reversed(mean_pairs(par[pi],2)))
        df,t,p = match(r't\((\d+)\)='+NUM+',p([=<][.0-9]+)', par[pi])
        require([standard(v, source_field=True) for v in (t,df,p)] == [standard(v) for v in nh[6:9]],
                'S4 and narrative t, df or p differ')
        lev = match('for'+site+r"\(Levene'stest:F="+NUM+',p='+NUM, compact(paragraphs))
        print('S4',site,nh[1],'NH-CI difference, t, df, p, interval',*nh[5:],
              'Levene F, p',*lev,'pooled df from n',int(nh[3])+int(ci[3])-2)

    # Six text coefficients and p values, three intervals, one text FDR,
    # and three FDR values in the figure captions.
    corr_rows = re.findall(r'\(r(s?)='+NUM+',p='+NUM+'(?:,pFDR='+NUM+
                           r')?(?:,(?:95%)?ConfidenceInterval\['+NUM+','+NUM+r'\])?\)', par[33])
    ids = ['r368','r400','r553','r512','r060','r043']
    require(len(corr_rows)==len(ids), 'Unexpected correlation block')
    cap = re.findall(r'\(r='+NUM+',FDRp='+NUM+r'\)', par[16]+par[34])
    require(len(cap)==3, 'Unexpected FDR caption count')
    captions = dict(zip(['r553','r368','r400'],cap))
    for key,(suffix,r,p,fdr,lo,hi) in zip(ids,corr_rows):
        cap_r,cap_fdr = captions.get(key,(r,''))
        if key == 'r400':
            require((cap_r, r) == ('0.4', '0.400'), 'Unexpected precision in Figure 5c or Par33')
            print('Figure 5c uses r=0.4. The CSV follows Par33 r=0.400 for precision bounds.')
        else:
            require(standard(cap_r) == standard(r), 'Caption and narrative coefficient differ')
        corr.check(key, r=r, text_p=p, text_FDR=fdr, caption_FDR=cap_fdr, lo=lo, hi=hi)
    print('Correlation n_scenario and labels are interpretations. JATS uses rs for',
          ', '.join(k for k,row in zip(ids,corr_rows) if row[0]), 'and r for the rest.')

    erp.report({'id'})
    sites.report({'id'})
    groups.report({'id','location'})
    tests.report({'id'})
    corr.report({'id','pair','scope','n_scenario','method'})
    extra.report({'id'})
    corr.reject_mutation('r400', 'r', '.4')
    groups.reject_mutation('RT', 'unit', 'ms')
    extra.reject_mutation('sex.NH_first', 'value', '12')
    print('Three in-memory mutations rejected and restored: r precision, RT unit and NH sex count.')
    s1(tabs[0], par)
    print('All specified aggregate transcription checks passed.')


if __name__ == '__main__':
    main()
