"""Render the matched machine takes for the offline animation viewer.

Use the same 131 actual 1152 px poses and 235-frame edit as art/film.py.
No extraction from MP4. Holds and repeated walk cycles reuse the exact
studio exposure. Samples are indexed by the Blender scene frame.
"""
from pathlib import Path
import argparse,hashlib,json,wave
import numpy as np
from PIL import Image
import film
UNITS=('Devourer','Copperjaw')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):
    with wave.open(str(path),'rb')as w:
        assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==22050
        assert w.getnframes()==345450
        return np.frombuffer(w.readframes(345450),dtype='<i2').astype('f')
def sound(opt):
    mono=[]
    for name in UNITS:
        path=opt.cache/(name+'.wav')
        mono.append(read(path))
        clone=opt.output/(name+'.wav')
        clone.write_bytes(path.read_bytes())
        assert sha(path)==sha(clone)
    # Paired view, with machines at their respective side. The two mono solo
    # tracks are used unmodified. Keep a little crosstalk for headphones.
    a,b=mono
    signal=np.column_stack([.715*a+.213*b,.213*a+.715*b])
    peak=np.abs(signal).max()
    assert 1000<peak<31000
    p=opt.output/'Pair.wav'
    with wave.open(str(p),'wb')as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(22050)
        w.writeframes(np.rint(signal).astype('<i2').tobytes())
    with wave.open(str(p),'rb') as w:
        back=np.frombuffer(w.readframes(345450),dtype='<i2').reshape(-1,2)
    assert np.array_equal(back,np.rint(signal))
    return dict(milliseconds=round(235/15*1000),rate=22050,frames=345450,peak=int(abs(back).max()),
                tracks={name:sha(opt.output/(name+'.wav'))for name in (*UNITS,'Pair')})
def build(opt):
    opt.output.mkdir(parents=True,exist_ok=True)
    shots,cues=film.schedule()
    assert len(shots)==235
    for name in UNITS:
        doc=json.loads((opt.cache/(name+'-edit.json')).read_text())
        assert [tuple(item)for item in doc['full']]==shots
    script={}
    for i,offset in shots:
        if i in script:assert script[i]==offset%20
        script[i]=offset%20
    assert sorted(script)==film.FRAMES and len(script)==131
    data=dict(fps=15,steps=[i for i,_ in shots],poses=script,audio=sound(opt))
    (opt.output/'Cut.json').write_text(json.dumps(data,indent=1)+'\n')
    todo=list(script)
    # Deliver a small, representative set of pairs first to allow a pilot.
    pilot=[1,46,55,68,75,114,121,165,174,177,185,201,209,217]
    todo=pilot+([]if opt.pilot else [i for i in todo if i not in pilot])
    for f in todo:
        for name in UNITS:
            file=opt.output/name/('%03d.png'%f)
            file.parent.mkdir(parents=True,exist_ok=True)
            stamp=file.with_suffix('.json')
            frame=opt.cache/name/file.name
            original=opt.src/name/file.name
            rec=json.loads(original.with_suffix('.json').read_text())
            assert sha(original)==rec['rgba_sha256']
            assert rec['frame']==f and rec['unit']==name and rec['camera']=='Battle'
            proof=dict(frame=f,unit=name,source=sha(frame),raw=rec['rgba_sha256'],step=script[f])
            if stamp.exists():
                earlier=json.loads(stamp.read_text())
                assert earlier==dict(**proof,composite=sha(file))
                continue
            photo=film.compose(opt,name,f,script[f])
            assert photo.size==(1152,1152) and photo.mode=='RGB'
            photo.save(file,compress_level=3)
            with Image.open(file)as final:assert final.tobytes()==photo.tobytes()
            stamp.write_text(json.dumps(dict(**proof,composite=sha(file)),indent=2)+'\n')
        print('Pair',f,flush=True)
    print('PASS',len(todo),'matched pairs, three mixes, 15 fps, audio clock 22,050 Hz',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for field in ['src','cache','output']:p.add_argument(field,type=Path)
    p.add_argument('--pilot',action='store_true')
    build(p.parse_args())
