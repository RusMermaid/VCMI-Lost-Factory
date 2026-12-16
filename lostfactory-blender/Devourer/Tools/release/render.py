"""Regenerate selected creature poses or the two dwellings from the editable masters.
No game installation is needed. A completed output is accepted by rebuild.py --retake.
Keep the original kit, editable working masters and output in separate directories.
"""
from pathlib import Path
from collections import defaultdict
import argparse, hashlib, json, os, shutil, subprocess, sys

TOOLS=Path(__file__).resolve().parents[1]
UNITS=('Devourer','Copperjaw')
SITES=(('Gantry','Town'),('Gantry-Up','Town'),('Gantry','Map'))
MAP=set(range(1,46))|set(range(114,129))
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.path.insert(0,str(TOOLS/'sprites'))

def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def read(file):
    return json.loads(file.read_text(encoding='utf-8'))

def write(file,data):
    tmp=file.with_suffix('.part')
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    tmp.replace(file)

def indices(text):
    if text=='all':return list(range(1,281))
    chosen=set()
    for bit in text.split(','):
        span=bit.strip().split('-')
        if not 1<=len(span)<=2:raise ValueError(bit)
        a,b=int(span[0]),int(span[-1])
        if not 1<=a<=b<=280:raise ValueError('Expected poses from 1 to 280')
        chosen.update(range(a,b+1))
    return sorted(chosen)

def prepare(a):
    if not 0<=a.samples<=4096 or not 1<=a.threads<=512:raise ValueError('Invalid samples or threads')
    a.source=a.source.resolve()
    a.out=a.out.resolve()
    a.masters=(a.masters or a.source/'Masters').resolve()
    a.blender=shutil.which(a.blender)
    if not a.blender:raise FileNotFoundError('Point --blender at Blender 4.3.2')
    if a.out.is_relative_to(a.source) or a.out.is_relative_to(a.masters):
        raise ValueError('Use a separate output outside the kit and master folder')
    if a.subject=='works':
        if a.frames!='all':raise ValueError('Use --proof for a still of each of the three dwelling views')
        units=['Gantry','Gantry-Up']
        poses=[]
    else:
        units=list(UNITS) if a.subject=='both' else [a.subject]
        poses=indices('1,25' if a.proof else a.frames)
    stamp=a.out/'Plan.json'
    plan=dict(masters={n:digest(a.masters/(n+'.blend')) for n in units},poses=poses,
              samples=a.samples,proof=a.proof,subject=a.subject,kit=digest(a.source/'Files.sha256'))
    if a.resume:
        if not stamp.is_file() or read(stamp)!=plan:raise ValueError('Different source, poses or settings. Choose a fresh destination.')
        if (a.out/'Retake.json').exists():raise ValueError('This render is already finished')
    else:
        a.out.mkdir(exist_ok=False,parents=True)
        write(stamp,plan)
    return plan

def run(a,unit,lens,script,*args):
    master=a.masters/(unit+'.blend')
    if digest(master)!=read(a.out/'Plan.json')['masters'][unit]:
        raise ValueError('The master changed during this run')
    log=a.out/(unit+'-'+lens+'.log')
    print('Rendering',unit,lens,' | ',log,flush=True)
    command=[a.blender,'-b','--factory-startup','--disable-autoexec','-t',str(a.threads),str(master),
             '--python-exit-code','1','-P',str(TOOLS/script),'--',*map(str,args)]
    with log.open('a',encoding='utf-8') as stream:
        result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT,env=dict(os.environ,WORKS_THREADS=str(a.threads)))
    if result.returncode:
        raise RuntimeError('Blender reported an error in '+str(log)+'\n'+log.read_text(errors='replace')[-950:])

def unit_plates(a,unit,poses):
    import printkit
    raw=a.out/'Raw'
    orig=a.source/'Plates'/'Units'/unit
    groups=defaultdict(list)
    for i in poses:
        qty=a.samples or read(orig/('%03d.json'%i))['samples']
        groups[qty].append(i)
    for samples,frames in sorted(groups.items()):
        run(a,unit,str(samples)+'spp','blender/take.py',raw,'--frames',','.join(map(str,frames)),
            '--samples',samples,'--camera','Battle','--size',1664)
    run(a,unit,'glass','blender/focal.py',raw,*poses)
    steam=sorted(set(poses)&set(range(25,46)))
    if steam:
        run(a,unit,'overpressure','blender/venttake.py',raw,'--frames',*steam,'--size',1360,'--samples',8)
    shade=raw/'Shadows'
    travel=sorted(set(poses)&MAP)
    if travel:
        run(a,unit,'map-shadows','blender/mapshade.py',shade,*travel)
    patch=a.out/'Changed'
    for i in poses:
        printkit.record(unit,raw,patch,shade,i)
    for i in steam:
        for ext in ['png','json']:
            seg='vent-%03d.%s'%(i,ext)
            printkit.copy(raw/unit/seg,patch/unit)
    dst=a.out/'Units'/unit
    shutil.copytree(patch/unit,dst,dirs_exist_ok=True)
    # A retake can combine frames from two different revisions. Retain both
    # origins in the audit record instead of attributing every pose to one file.
    optics=read(orig/'optics.json')
    changed=read(raw/unit/'optics.json')
    optics['frames'].update(changed['frames'])
    optics['retake']={'frames':poses,'master':changed['sha256']}
    if len(poses)==280:optics['sha256']=changed['sha256']
    write(dst/'optics.json',optics)
    if travel:
        target=a.out/'Shadows'/unit
        info=read(target/'shadows.json')
        info.update(read(shade/unit/'shadows.json'))
        for i in travel:shutil.copyfile(shade/unit/('%03d.png'%i),target/('%03d.png'%i))
        write(target/'shadows.json',info)
    from resolve import part
    for i in poses:
        for root in [None,shade] if i in MAP else [None]:
            raw_cel=part(raw,unit,i,root)
            small=part(a.out/'Units',unit,i,a.out/'Shadows' if root else None)
            assert all((x==y).all() for x,y in zip(raw_cel[:3],small[:3])),(unit,i,'compaction mismatch')
    print('Checked',unit,len(poses),'battle poses,',len(travel),'map shadows,',len(steam),'relief jets.',flush=True)

def main(a):
    plan=prepare(a)
    if a.subject=='works':
        for unit,camera in SITES:
            run(a,unit,camera,'works/takes.py',a.out/'Raw','--camera',camera,'--samples',a.samples or 12,
                '--scale',8,'--frames','0' if a.proof else 'all')
        command=[sys.executable,'-B',str(TOOLS/'works/press.py'),'pack',str(a.out/'Raw'),str(a.out/'Works')]
        subprocess.run(command+(['--partial'] if a.proof else []),check=True)
        kind='works'
    else:
        for folder in ['Units','Shadows']:
            shutil.copytree(a.source/'Plates'/folder,a.out/folder,dirs_exist_ok=True)
        for n in plan['masters']:unit_plates(a,n,plan['poses'])
        kind='creatures'
    for unit,checksum in plan['masters'].items():
        assert checksum==digest(a.masters/(unit+'.blend'))
    ready=not (kind=='works' and a.proof)
    write(a.out/'Retake.json',dict(use=kind,complete=ready,plan=plan))
    if ready:print('Ready for rebuild.py',kind,'with --retake',a.out)
    else:print('Dwelling proof only. See Raw for three 8x views. All 85 exposures are required to build the dwelling DEFs.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable Python assertions before running these checks')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('subject',choices=[*UNITS,'both','works'])
    p.add_argument('out',type=Path,help='fresh render directory')
    p.add_argument('--source',type=Path,default=TOOLS.parent,help='path to the extracted kit')
    p.add_argument('--masters',type=Path,help='directory of working .blend copies, with original basenames')
    p.add_argument('--blender',default='blender',help='installed Blender executable')
    p.add_argument('--threads',type=int,default=2)
    p.add_argument('--frames',default='all',help='one-based poses, e.g. 1,46-49,118')
    p.add_argument('--samples',default=0,type=int,help='samples per pixel. Default follows each original exposure')
    p.add_argument('--proof',action='store_true',help='unit poses 1 and 25 or one exposure of each dwelling view')
    p.add_argument('--resume',action='store_true',help='resume the same unfinished job with exactly the same source')
    main(p.parse_args())
