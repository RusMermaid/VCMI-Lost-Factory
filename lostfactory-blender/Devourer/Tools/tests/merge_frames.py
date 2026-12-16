"""Verify every render pass before staging the final steam and material plates together.
Use --partial for a diagnostic export while remaining keyframes finish.
"""
from pathlib import Path
from PIL import Image
import argparse,hashlib,os,json,shutil

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def verify(path,key):
    raw=hashlib.sha256(Image.open(path).tobytes()).hexdigest() if path.name.endswith(".shadow.png") else digest(path)
    assert raw==key, 'plate digest mismatch '+str(path)

def stage(w,dry):
    root=w/'renders'
    final=w/'steam13'/'renders'
    for name in ['Devourer','Copperjaw']:
        src=root/name
        dst=final/name
        count=0
        total=0
        rig=w/'masters'/(name+'.json')
        shutil.copyfile(rig,w/'steam13'/'masters'/rig.name)
        optical=src/'optics.json'
        eye=json.loads(optical.read_text())
        assert eye['sha256']==digest(rig.with_suffix('.blend')) and eye['unit']==name
        assert set(eye['frames'])=={str(i) for i in range(1,281)}
        assert all(len(pair)==2 for pair in eye['frames'].values())
        if (dst/optical.name).exists():
            assert digest(dst/optical.name)==digest(optical)
        else:shutil.copyfile(optical,dst/optical.name)
        print(name,'projected double glass at every pose',digest(optical),flush=True)
        for i in range(25,46):
            plate=dst/('vent-%03d'%i)
            rec=json.loads(plate.with_suffix('.json').read_text())
            assert rec['unit']==name and rec['frame']==i and rec['samples']==8
            verify(plate.with_suffix('.png'),rec['sha256'])
        for i in range(1,281):
            stem='%03d'%i
            meta=src/(stem+'.json')
            if dry and not meta.exists(): continue
            j=json.loads(meta.read_text())
            assert j['unit']==name and j['frame']==i and j['camera']=='Battle'
            passes={p+'-'+stem+'.png':p+'_sha256' for p in ['annealed','gold','copper']}
            passes.update({stem+'.png':'rgba_sha256',stem+'.shadow.png':'shadow_hash'})
            for f,m in passes.items():verify(src/f,j[m])
            for f in [*(src/p for p in passes),meta]:
                to=dst/f.name
                if to.exists():
                    assert os.path.samefile(f,to) or digest(f)==digest(to), 'outdated '+str(to)
                else:
                    os.link(f,to)
                total+=f.stat().st_size
            count+=1
        print(name, count, 'checked poses plus 21 checked high vents',total,'bytes',flush=True)
        if not dry: assert count==280
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('work',type=Path)
    p.add_argument('--partial',action='store_true')
    a=p.parse_args()
    stage(a.work,a.partial)
