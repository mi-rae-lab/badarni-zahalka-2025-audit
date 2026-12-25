"""Offline, non-destructive replay, external-source checks and Lean validation."""
import argparse,csv,hashlib,os,pathlib,re,shutil,subprocess,sys,tempfile
from importlib.metadata import version
from pathlib import Path

if not __debug__: raise RuntimeError('Run without -O')
root=Path(__file__).resolve().parent
os.chdir(root)
p=argparse.ArgumentParser()
p.add_argument('--full',action='store_true',help='also build Lean, audit axioms and reject a false theorem')
p.add_argument('--sources',type=Path,help='external folder with aws.pdf, aws.xml, supplement.docx')
p.add_argument('--manifest',action='store_true',help='maintainers only, refresh manifest')
opts=p.parse_args()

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
    assert run(['sha256sum','--quiet','-c','readings/frozen.sha256'])==b''
    for f in inventory():
        if f.endswith('.md'):
            path=Path(f)
            for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
                if link.startswith(('https://','http://')): continue
                dest=(path.parent/link.split('#')[0]).resolve()
                assert dest.is_relative_to(root) and dest.exists(),(path,link)
    for line in Path('requirements.txt').read_text().splitlines():
        a,b=line.split('==')
        assert version(a)==b,(a,b,version(a))
    assert sys.version_info[:2]==(3,14)
    rows=list(csv.DictReader(open('claims.csv')))
    assert len(set(r['id'] for r in rows))==len(rows)>=35
    for r in rows:
        assert len(r)==10 and all(r.values()) and Path(r['evidence']).is_file(),r
    print('Inventory, first readings, dependency pins, links and',len(rows),'claims passed.',flush=True)

if opts.manifest:
    Path('SHA256SUMS').write_text(digest())
    sys.exit()
check()
with tempfile.TemporaryDirectory() as tmp:
    w=Path(tmp)
    shutil.copytree('analysis',w/'analysis')
    shutil.copytree('data',w/'data')
    os.environ['MPLCONFIGDIR']=str(w/'mpl')
    print(run(['bash','analysis/run.sh'],cwd=w).decode().strip())
    for folder in ['results','figures','verification']:
        files=sorted((w/folder).iterdir())
        if folder!='verification':
            assert {a.name for a in files}==set(os.listdir(folder))
        for f in files:
            assert f.read_bytes()==(Path(folder)/f.name).read_bytes(),f.name
        print(folder,len(files),'regenerated files match byte for byte.')
    for name,a,b in [('erp','FN,FCz,Novel,CI','FN,FCz,Novel,NH'),('erp','PT,Pz','PT,FCz'),
                     ('erp','amp_uV','amp_ms'),('tests','10.66,1,51','10.66,1,50'),
                     ('correlations','.004,.001,.016','.004,.016,.001'),
                     ('groups','9.08,1.91','9.80,1.91')]:
        path=w/'data'/(name+'.csv')
        old=path.read_text()
        assert a in old
        path.write_text(old.replace(a,b,1))
        res=subprocess.run([sys.executable,'-B','analysis/audit.py'],cwd=w,capture_output=True)
        assert res.returncode!=0 and b'AssertionError' in res.stderr,(name,a)
        path.write_text(old)
    run([sys.executable,'-B','analysis/audit.py'],cwd=w)
    print('Six mutations rejected. Restored control passed.')
    if opts.sources:
        for script,args,log in [('sources',['aws.xml','supplement.docx'],'sources'),('figcheck',['aws.pdf'],'figures'),('visible',['aws.pdf'],'visible')]:
            out=run([sys.executable,'-B','analysis/'+script+'.py',*[opts.sources/a for a in args]])
            assert out==Path('verification/'+log+'.txt').read_bytes(),script
            print('External evidence log reproduced:',log,flush=True)
    if opts.full:
        src=Path('formal/Audit.lean').read_text()
        assert not re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',src)
        names=re.findall(r'^theorem (\w+)',src,re.M)
        assert len(names)==11
        formal=run(['bash','verification/formal.sh'],stderr=subprocess.STDOUT).decode()
        expected=Path('verification/lean.txt').read_text()
        for nm in names:
            line=f"'Audit.{nm}' depends on axioms: [propext, Classical.choice, Quot.sound]"
            assert line in formal and line in expected,(nm,formal)
        assert 'sorryAx' not in formal
        false=w/'Challenge.lean'
        false.write_text('import Audit\nexample : (53 : ℚ) / 113050 < 0.255 := by norm_num\n')
        run(['lake','env','lean',false],cwd='formal')
        false.write_text('import Audit\nexample : (53 : ℚ) / 113050 > 0.255 := by norm_num\n')
        res=subprocess.run(['lake','env','lean',false],cwd='formal',capture_output=True)
        assert res.returncode and any(s in res.stdout+res.stderr for s in (b'unsolved goals','⊢ False'.encode(),b'failed to prove')),res
        assert b'unknown module' not in res.stdout+res.stderr
        print('Lean built. All 11 axiom reports match. Negative control rejected.')
check()
print('All requested checks passed.')
