"""Offline, non-destructive replay, external-source checks and Lean validation."""
import argparse,csv,hashlib,os,re,shutil,subprocess,sys,tempfile
from importlib.metadata import version
from pathlib import Path

if not __debug__: raise RuntimeError('Run without -O')
root=Path(__file__).resolve().parent
os.chdir(root)
p=argparse.ArgumentParser()
p.add_argument('--core',action='store_true',help='standard-library subset, Python 3.12+')
p.add_argument('--full',action='store_true',help='also build Lean, audit axioms and reject a false theorem')
p.add_argument('--office',action='store_true',help='recalculate the workbook and six edits with LibreOffice')
p.add_argument('--sources',type=Path,help='external folder with aws.pdf, aws.xml, supplement.docx')
p.add_argument('--manifest',action='store_true',help='maintainers only, refresh manifest')
opts=p.parse_args()
if opts.core and (opts.office or opts.full or opts.sources or opts.manifest):
    p.error('--core runs alone')
if opts.manifest and (opts.office or opts.full or opts.sources):
    p.error('--manifest runs alone')
os.environ['AUDIT_PYTHON']=sys.executable
os.environ['OPENBLAS_NUM_THREADS']='1'


def inventory():
    for directory,dirs,files in os.walk('.'):
        dirs[:]=[d for d in dirs if d not in ('.lake','.git','.venv','__pycache__')]
        for item in files:
            path=Path(directory)/item
            if path!=Path('SHA256SUMS'):
                assert not path.is_symlink(),path
                yield path.as_posix()
def digest():
    return ''.join(hashlib.sha256(Path(f).read_bytes()).hexdigest()+'  '+f+'\n' for f in sorted(inventory()))
def run(args,cwd=root,**kw):
    return subprocess.run(args,cwd=cwd,check=True,stdout=subprocess.PIPE,**kw).stdout
def check():
    assert digest()==Path('SHA256SUMS').read_text(),'Manifest differs'
    frozen=Path('readings/frozen.sha256').read_text()
    assert frozen==''.join(hashlib.sha256(Path(f).read_bytes()).hexdigest()+'  '+f+'\n'
                           for f in ['readings/a.md','readings/b.md'])
    for f in inventory():
        if f.endswith('.md'):
            path=Path(f)
            for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
                if link.startswith(('https://','http://')): continue
                dest=(path.parent/link.split('#')[0]).resolve()
                assert dest.is_relative_to(root) and dest.exists(),(path,link)
    if opts.core:
        assert sys.version_info>=(3,12)
    else:
        for line in Path('requirements.txt').read_text().splitlines():
            a,b=line.split('==')
            assert version(a)==b,(a,b,version(a))
        assert sys.version_info[:2]==(3,14)
    with open('claims.csv') as stream:
        reader=csv.DictReader(stream)
        assert reader.fieldnames=='id locator claim reported check assumption verdict alternative impact_and_needed_evidence evidence'.split()
        rows=list(reader)
    ids={g+str(i) for g,n in zip('QDEAGWLBCR',[6,11,9,11,2,4,9,7,8,5]) for i in range(1,n+1)}
    assert len(rows)==len(ids) and {r['id'] for r in rows}==ids
    grades={'reproduced','reference calculation','compatible model','internal conflict',
            'conditional mismatch','conditional bound','graphical evidence','unresolved',
            'raw data needed','new evidence needed'}
    for r in rows:
        assert len(r)==10 and all(r.values()) and r['verdict'] in grades,r
        file=Path(r['evidence'])
        assert file.is_file() and file.resolve().is_relative_to(root),r
    print('Inventory, frozen readings, links and',len(rows),'claims passed.',flush=True)
    return {r['id']:r for r in rows}

if opts.manifest:
    Path('SHA256SUMS').write_text(digest())
    sys.exit()
claims=check()
sheet_check = run([sys.executable,'-B','analysis/check_workbook.py',*(['--office'] if opts.office else [])])
if opts.office:
    assert sheet_check == Path('verification/workbook.txt').read_bytes()
else:
    assert sheet_check == Path('verification/workbook.txt').read_bytes().splitlines(keepends=True)[0]
print(sheet_check.decode().strip(),flush=True)
with tempfile.TemporaryDirectory() as tmp:
    w=Path(tmp)
    shutil.copytree('analysis',w/'analysis')
    shutil.copytree('data',w/'data')
    os.environ['MPLCONFIGDIR']=str(w/'mpl')
    print(run([sys.executable,'-B','analysis/registry.py'],cwd=w).decode().strip(),flush=True)
    if opts.core:
        (w/'results').mkdir()
        for name in ['bounds','compact','friedman','rankcheck','rankmoments']:
            out=run([sys.executable,'-B','analysis/'+name+'.py'],cwd=w)
            if name=='rankmoments':
                assert out==Path('verification/rankmoments.txt').read_bytes()
            print(out.decode().strip(),flush=True)
        assert {p.stem for p in (w/'results').glob('*.csv')}=={'grid','lattice','enclosures','compact','friedman'}
        for path in (w/'results').iterdir():
            assert path.read_bytes()==(root/'results'/path.name).read_bytes(),path.name
        print('Core replay passed. Five CSVs and one log match. No R, external sources, rendering or Lean run.')
        sys.exit()
    print(run(['bash','analysis/run.sh'],cwd=w).decode().strip())
    for folder in ['results','figures','verification']:
        files=sorted((w/folder).iterdir())
        if folder=='verification':
            assert {p.stem for p in files}=={'scenarios','countermodels','ocular','rankmoments'}
        else:
            assert {a.name for a in files}==set(os.listdir(folder))
        for f in files:
            assert f.read_bytes()==(Path(folder)/f.name).read_bytes(),f.name
        print(folder,len(files),'regenerated files match byte for byte.')
    shutil.copyfile('verification/waveforms.txt',w/'verification/waveforms.txt')
    print(run([sys.executable,'-B','analysis/atlas.py'],cwd=w).decode().strip(),flush=True)
    plates = list((w/'plates').iterdir())
    assert len(plates) == 33 and {f.name for f in plates} == set(os.listdir('plates'))
    for f in plates:
        assert f.read_bytes()==(root/'plates'/f.name).read_bytes(),f.name
    print('All 33 chart tables and graphics match byte for byte.')
    surface=run(['Rscript','analysis/verify_surface.R'],cwd=w)
    assert surface==Path('verification/surface.txt').read_bytes()
    print(surface.decode().strip(),flush=True)
    from analysis.decisions import check as decisions
    decisions(claims,w)
    for key in ['Q4','W4','B4','G2']:
        try:
            decisions({**claims,key:{**claims[key],'verdict':'reproduced'}},w)
        except AssertionError as err:
            assert err.args==(key,),err
        else:
            raise AssertionError('Undetected verdict substitution for '+key)
    print('Selected quantitative premises passed. Four incorrect verdict changes rejected.',flush=True)
    for name,a,b in [('erp','FN,FCz,Novel,CI','FN,FCz,Novel,NH'),('erp','PT,Pz','PT,FCz'),
                     ('erp','amp_uV','amp_ms'),('tests','10.66,1,51','10.66,1,50'),
                     ('correlations','.004,.001,.016','.004,.016,.001'),
                     ('groups','9.08,1.91','9.80,1.91'),('groups','p3,s,.73','p3,ms,.73'),
                     ('correlations','53,Spearman,.400,','53,Spearman,.4,'),
                     ('extra','sex.NH_first,Par11,10','sex.NH_first,Par11,12'),
                     ('extra','speech.U,Par12,9.500','speech.U,Par12,8.500')]:
        path=w/'data'/(name+'.csv')
        old=path.read_text()
        assert a in old
        path.write_text(old.replace(a,b,1))
        res=subprocess.run([sys.executable,'-B','analysis/audit.py'],cwd=w,capture_output=True)
        assert res.returncode!=0 and b'AssertionError' in res.stderr,(name,a)
        path.write_text(old)
    run([sys.executable,'-B','analysis/audit.py'],cwd=w)
    print('Ten data mutations rejected. Restored control passed.')
    if opts.sources:
        for script,args,log in [('sources',['aws.xml','supplement.docx'],'sources'),('figcheck',['aws.pdf'],'figures'),('visible',['aws.pdf'],'visible'),
                                ('waveforms',['aws.pdf','supplement.docx'],'waveforms'),
                                ('registry',['aws.xml'],'registry')]:
            out=run([sys.executable,'-B','analysis/'+script+'.py',*[opts.sources/a for a in args]])
            assert out==Path('verification/'+log+'.txt').read_bytes(),script
            print('External evidence log reproduced:',log,flush=True)
    if opts.full:
        src=Path('formal/Audit.lean').read_text()
        assert not re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',src)
        names=re.findall(r'^theorem (\w+)',src,re.M)
        assert len(names)==len(set(names))==17
        queries=Path('formal/Check.lean').read_text().splitlines()
        assert queries[0]=='import Audit' and sorted(queries[1:])==sorted('#print axioms Audit.'+nm for nm in names)
        formal=run(['bash','verification/formal.sh'],stderr=subprocess.STDOUT).decode()
        expected=Path('verification/lean.txt').read_text()
        for nm in names:
            line=f"'Audit.{nm}' depends on axioms: [propext, Classical.choice, Quot.sound]"
            assert formal.splitlines().count(line)==expected.splitlines().count(line)==1,(nm,formal)
        assert 'sorryAx' not in formal
        false=w/'Challenge.lean'
        false.write_text('import Audit\nexample : (53 : ℚ) / 113050 < 0.255 := by norm_num\n')
        run(['lake','env','lean',false],cwd='formal')
        false.write_text('import Audit\nexample : (53 : ℚ) / 113050 > 0.255 := by norm_num\n')
        res=subprocess.run(['lake','env','lean',false],cwd='formal',capture_output=True)
        assert res.returncode and any(s in res.stdout+res.stderr for s in (b'unsolved goals','⊢ False'.encode(),b'failed to prove')),res
        assert b'unknown module' not in res.stdout+res.stderr
        print('Lean built. All 17 axiom reports match. Negative control rejected.')
check()
print('All requested checks passed.')
