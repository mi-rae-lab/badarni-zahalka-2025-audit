"""Read the released XLSX, check it against source CSVs, optionally recalculate disposable copies."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import csv
import math
import os
from concurrent.futures import ThreadPoolExecutor
import subprocess
import xml.etree.ElementTree as ET

SHEETS = ('Summary Guide Demographics Amplitude Latency DigitSpan EEG Correlation FDR '
          'Equivalence Covariance Waves Precision Inputs Checks').split()
BOOK = Path('workbook/Independent_Verification.xlsx')
RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
if not __debug__:
    raise RuntimeError('Assertions are required')


def layout(z):
    rel = {item.get('Id'): item.get('Target')
           for item in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    sheets = ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')
    assert [s.get('name') for s in sheets] == SHEETS
    return {('xl/' + rel[s.get(RID)] if not rel[s.get(RID)].startswith('/')
             else rel[s.get(RID)][1:]): s.get('name') for s in sheets}


def read_book(file):
    values, formulas = {}, {}
    with ZipFile(file) as z:
        assert z.testzip() is None
        assert not any('externalLinks/' in p or p.endswith('.bin') for p in z.namelist())
        strings = [''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for part, sheet in layout(z).items():
            for cell in ET.fromstring(z.read(part)).iterfind('.//{*}c'):
                key = sheet + '!' + cell.get('r')
                f, value, kind = cell.find('{*}f'), cell.findtext('{*}v'), cell.get('t', 'n')
                assert kind != 'e', (file.name, key, value)
                if f is not None:
                    assert value is not None and '#REF!' not in (f.text or ''), key
                    formulas[key] = f.text or ''
                if kind == 'inlineStr':
                    value = ''.join(cell.find('{*}is').itertext())
                if value is None:
                    continue
                if kind == 's':
                    value = strings[int(value)]
                elif kind in ('n', 'b'):
                    value = float(value)
                    assert math.isfinite(value), key
                values[key] = value
    return values, formulas


def same(a, b, location, tol=1e-10):
    if isinstance(b, (int, float)):
        assert isinstance(a, (int, float)) and abs(a-b) <= tol, (location, a, b)
    else:
        assert a == b, (location, a, b)


def rows(name):
    with Path(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def inputs(values, formulas):
    expected = {}
    def field(col, i, value):
        expected['Inputs!' + col + str(i)] = value
    def section(data, start, columns, keys):
        for i, row in enumerate(data, start):
            for col, k in zip(columns, keys.split(), strict=True):
                v = row[k]
                field(col, i, v if k in ('id', 'group', 'p', 'p_table') else float(v) if v else None)

    section(rows('data/erp'), 8, 'BCDEFGHIJK', 'id group n amp_uV sd_uV lat_ms sd_ms prose_ms prose_sd rank')
    section(rows('data/groups'), 24, 'BCDEFGH', 'id nCI nNH CI_mean CI_sd NH_mean NH_sd')
    section([r for r in rows('data/tests') if r['source']=='T1'], 45, 'BCDEFG', 'id F df1 df2 eta p')
    section(rows('data/correlations'), 54, 'DEFGHK', 'n_scenario r text_p text_FDR caption_FDR id')
    section(rows('data/sites'), 65, 'GHIJK', 'id U p_U p_text p_table')
    extras = {r['id']: float(r['value']) for r in rows('data/extra') if r['value'].replace('.','',1).isdigit()}
    for i, term in enumerate(['sex','language','ses'], 38):
        for col, suffix in zip('CDEFGHK','CI_first CI_second NH_first NH_second chi p df'.split()):
            field(col, i, extras[term+'.'+suffix])
    keys = ('age.total_mean age.total_sd interpolation.mean interpolation.sd interpolation.low '
            'interpolation.high eeg.scalp eeg.rereference stimulus.standard_percent stimulus.target_percent '
            'stimulus.novel_percent supplement.standard_percent supplement.target_percent supplement.novel_percent '
            'dwaveF.df dwaveP.df digit.group_eta')
    for i, k in enumerate(keys.split(), 65):
        field('C', i, extras[k])
    for k, expected_value in expected.items():
        assert k not in formulas, k
        same(values.get(k), expected_value, k)
    return len(expected)


def references():
    def keyed(name):
        return {r['key']: float(r['value']) for r in rows('results/' + name)}
    python = keyed('python')
    r = keyed('r') | keyed('independent')
    for row in rows('results/within_site'):
        for label, col in zip(('gap','selimit','tlow','pupper'), ('gap','SE_ceiling','t_floor','p_ceiling')):
            key = '.'.join([row['site'],row['nCI'],row['nNH'],label])
            python[key] = float(row[col])
    for row in rows('results/contrast'):
        if (row['first'], row['second']) == ('FN.amp','PT.amp'):
            for label, col in zip(('gap','se','df','p'), ('difference','SE','approx_df','approx_p')):
                python['amp.' + row['rho'] + '.' + label] = float(row[col])
    for row in rows('results/all_observed'):
        for label, col in zip(('var','t','p'), ('variance_ceiling','t_floor','p_ceiling')):
            python['obs.' + row['case'] + '.' + label] = float(row[col])
    return python, r


def baseline(values, formulas):
    count = inputs(values, formulas)
    python, r = references()
    seen = set()
    for i in range(8, 161):
        def address(col):
            return 'Checks!' + col + str(i)
        key = values[address('B')]
        assert key not in seen, key
        seen.add(key)
        for col in 'CFG':
            assert address(col) in formulas
        for col, ref in [('D',python[key]), ('E',r[key])]:
            same(values[address(col)], ref, key, 1e-10)
            same(values[address('C')], ref, key, 1e-6)
        source = values[address('H')]
        assert source in formulas and formulas[address('C')].replace('$','') == source, source
        same(values[source], values[address('C')], key)
        same(values[address('G')], 'Match', key)
    same(values['Checks!E163'], 0, 'flags')
    same(values['Checks!G163'], len(seen), 'count')
    for i, ref in enumerate([-4.15, -1.857, 37.13, -15.93, 12, r['digit.group'], 53/113050, 10], 8):
        cell = 'Summary!D'+str(i)
        assert cell in formulas
        same(values[cell], ref, cell)
    for k, result in [('EEG!H14','100%'), ('EEG!H8','Outside'), ('FDR!F8','No'),
                      ('Precision!J20','Excluded'), ('Precision!J21','Excluded'),
                      ('Waves!K16','Differs'), ('Waves!K17','Agrees')]:
        assert k in formulas
        same(values[k], result, k)
    return count, len(seen)


def disposable(dst, changes):
    # Never edit the distribution. Remove every formula cache, even on the unaltered control.
    changed = set()
    with ZipFile(BOOK) as src, ZipFile(dst, 'w', ZIP_DEFLATED) as out:
        sheets = layout(src)
        for part in src.namelist():
            raw = src.read(part)
            if part in sheets:
                tree = ET.fromstring(raw)
                for c in tree.iterfind('.//{*}c'):
                    key = sheets[part] + '!' + c.get('r')
                    v = c.find('{*}v')
                    if c.find('{*}f') is not None:
                        c.remove(v)
                        c.attrib.pop('t', None)
                    elif key in changes:
                        changed.add(key)
                        if changes[key] is None:
                            c.remove(v)
                        else:
                            v.text = str(changes[key])
                raw = ET.tostring(tree, encoding='utf-8', xml_declaration=True)
            out.writestr(part, raw)
    assert set(changes) == changed


def recalculate(values, formulas):
    k = 1/25 + 1/28
    v = (24*(1.91**2+2.56**2) + 27*(2.05**2+2.00**2))/51
    f = (-2.67-.86)**2 / (2*k*v - (-2.67+.86)**2/10)
    cases = {
        'control': ({}, {}),
        'latency': ({'Inputs!I16':487.79}, {'Summary!D10':37.13,'Summary!D11':-14.93,'Summary!D12':11}),
        'interaction': ({'Inputs!C47':10}, {'Summary!D13':f}),
        'blank': ({'Inputs!E8':None}, {'Summary!D8':'n.a.'}),
        'zero': ({'Inputs!E8':0}, {'Summary!D8':-10.55}),
        'rho': ({'Guide!C11':.8,'Guide!C12':.8}, {'Summary!D19':references()[1]['amp.0.8.p']}),
        'margin': ({'Guide!C15':4.2}, {'Equivalence!K15':'Inside'}),
    }
    with TemporaryDirectory() as temp:
        w = Path(temp)
        (w/'out').mkdir()
        for name, (edits, _) in cases.items():
            disposable(w/(name+'.xlsx'), edits)
        def calculate(src):
            profile = w/('profile-' + src.stem)
            (profile/'user').mkdir(parents=True)
            (profile/'user'/'registrymodifications.xcu').write_text(
                '<oor:items xmlns:oor="http://openoffice.org/2001/registry">'
                '<item oor:path="/org.openoffice.Office.Calc/Formula/Load">'
                '<prop oor:name="OOXMLRecalcMode" oor:op="fuse"><value>0</value></prop>'
                '</item></oor:items>')
            subprocess.run(['soffice', '-env:UserInstallation='+profile.as_uri(), '--headless',
                            '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', w/'out', src],
                           check=True, stdout=subprocess.PIPE, timeout=240)
        with ThreadPoolExecutor(max_workers=min(len(cases), os.cpu_count() or 1)) as workers:
            list(workers.map(calculate, sorted(w.glob('*.xlsx'))))
        for name, (_, expected) in cases.items():
            actual, cells = read_book(w/'out'/(name+'.xlsx'))
            assert cells.keys() == formulas.keys(), name
            if name == 'control':
                baseline(actual, cells)
                for key in formulas:
                    same(actual[key], values[key], key, 1e-6)
            for key, value in expected.items():
                same(actual[key], value, (name, key), 1e-8)
    print('LibreOffice recalculated all formulas from empty caches. Baseline and six changed copies passed.')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--office', action='store_true')
    args = p.parse_args()
    values, formulas = read_book(BOOK)
    n, m = baseline(values, formulas)
    print(f'XLSX. {len(SHEETS)} tabs, {n} source fields, {len(formulas)} formulas and {m} Python/R comparisons passed.')
    if args.office:
        recalculate(values, formulas)
