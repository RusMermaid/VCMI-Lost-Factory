"""Rebuild private fan art from the Creator Kit, without an installed game.
Use a new destination per run. Never writes to the installed mod folder.
"""
import os,sys,hashlib,shutil,json,argparse,subprocess
from pathlib import Path
tools=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(tools/'release'))
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
os.environ.setdefault('PYTHONDONTWRITEBYTECODE','1')
import package as check
def task(file,*args):
    print('\nRunning',file,flush=True)
    subprocess.run([sys.executable,'-B',str(tools/file),*map(str,args)],check=True)
def prepare(source,dst):
    if dst.exists():raise FileExistsError('Choose an unused output folder')
    mod=source.resolve().parents[1]/'lostfactory'
    assert mod.is_dir() and not dst.resolve().is_relative_to(mod.resolve())
    paths=check.inventory(mod)
    fresh=dst/'lostfactory'
    for name in paths:
        (fresh/name).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(mod/name,fresh/name)
    return fresh
def detail(plates,mod,dst):
    items=plates/'Badges'
    temp=dst/'Details'
    task('sprites/enamel.py',items,items,temp)
    task('sprites/valve.py',items,temp)
    task('sprites/cards.py',plates,temp,'--recruits',plates/'Recruits','--separations',plates/'Separation',
         '--angles','AB','--proof',temp/'recruits-proof.png')
    jobs={'MineGuard','MawBase','MawGilt','valve'}
    jobs|={k.lower()+'-'+v for k in check.NAMES for v in ('large','small')}
    for n in jobs:shutil.copyfile(temp/(n+'.png'),mod/check.A/(n+'.png'))
    task('sprites/relief.py',mod)
def audio(mod,dst):
    task('sprites/foley.py',mod/'Content','--screen',dst/'Audio')
def works(plates,mod,dst):
    task('works/game.py',plates/'Works',mod,dst/'Workprints')
def creatures(source,plates,mod,dst):
    root=dst/'Battle'
    task('sprites/compile_art.py','--plates',plates/'Units','--rig',source/'Masters','--map-shadows',plates/'Shadows','--output',root)
    for k in check.expected():
        if k.startswith(check.A) and Path(k).suffix in ('.def','.png'):
            path=root/k[len('Content/'):]
            if path.is_file():shutil.copyfile(path,mod/k)
def indexed(source,mod,dst,exact):
    import edit_cels
    for name in check.expected():
        if not name.endswith('.def'):continue
        folder=source/'Indexed'/Path(name).stem.lower()
        out=dst/'Saved'
        edit_cels.assemble(folder,out,exact)
        shutil.copyfile(out/Path(name).name.lower(),mod/name)
def viewer(mod,dst):
    art=dst/'Landscape.png'
    task('desk/mesa.py',art)
    task('desk/build.py',mod,dst/'Devourer-Start.html',art,'--receipt',dst/'Viewer.json','--frame-audit',dst/'Audit.json')
def main(action,out,source,exact,retake=None):
    if retake:
        plan=json.loads((retake/'Retake.json').read_text())
        if not plan['complete']:raise ValueError('Finish the render run before using its plates')
        if action not in ('all',plan['use']):raise ValueError('Use this retake with '+plan['use']+' or all')
    mod=prepare(source,out)
    original=source.resolve().parents[1]/'lostfactory'
    plates=source/'Plates'
    if action=='indexed':indexed(source,mod,out,exact)
    if action in ('all','details'):detail(plates,mod,out)
    if action in ('all','audio'):audio(mod,out)
    if action in ('all','works'):works(retake if retake and plan['use']=='works' else plates,mod,out)
    if action in ('all','creatures'):creatures(source,retake if retake and plan['use']=='creatures' else plates,mod,out)
    diff=[k for k in check.inventory(mod) if check.sha((mod/k).read_bytes())!=check.sha((original/k).read_bytes())]
    (out/'Changes.json').write_text(json.dumps(diff,indent=2)+'\n')
    if diff:print(len(diff),'files changed',*diff,sep='\n')
    else:print('All files match the source mod exactly')
    if exact and diff:raise SystemExit('Strict comparison found a difference. See Changes.json')
    if action in ('all','viewer'):viewer(mod,out)
    if action in ('all','package'):
        check.make(mod,out/'LostFactory.zip')
        check.sums(out/'LostFactory.zip',out/'Content.sha256')
    print('Completed',action,'in',out,flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable Python assertions before running these checks')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['details','audio','indexed','creatures','works','viewer','package','all'])
    p.add_argument('out',type=Path,help='a new output folder')
    p.add_argument('--source',type=Path,default=tools.parent,help='kit root, containing Masters, Indexed and Plates')
    p.add_argument('--retake',type=Path,help='completed render.py output, with Retake.json')
    p.add_argument('--exact',action='store_true',help='stop if generated files differ from the repository’s lostfactory folder')
    main(**vars(p.parse_args()))
