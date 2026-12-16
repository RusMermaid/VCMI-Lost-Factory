"""Measure actual launcher window pixels against a 7B DEF.
Use an unscaled RGB screenshot or lossless video of a stationary window.
Does not need background assets. Focus on common, opaque moving details so
that the stock empty area, ownership flag, shadow and selection cannot
accidentally count as evidence of stepped motion.
"""
from pathlib import Path
import argparse,sys,subprocess,hashlib,json
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
import defio
TOWN={'Gantry':(71,153,150),'Gantry-Up':(71,182,169),'AVGdread':(67,96,96),
      'ADEVOUR':(67,96,64),'ACOPJAW':(67,96,64)}
def indices(file):
    kind,w,h=TOWN[file.stem]
    colours,items=defio.read(file,(kind,w,h))
    palette=np.frombuffer(colours,dtype='u1').reshape(256,3)
    return np.array([q for (g,j),(nm,q) in sorted(items.items())]),palette
def stream(path):
    if path.suffix=='.png':
        yield np.asarray(Image.open(path).convert('RGB'));return
    p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams'][0]
    w,h=p['width'],p['height']
    expected=None
    if p['codec_name']=='h264':
        # Allow lossless RGB recordings only with a simultaneous, pre-encode
        # rawvideo framehash export. Never infer losslessness from the codec.
        assert p['pix_fmt']=='gbrp' and p['r_frame_rate']=='25/1'
        rows=path.with_suffix('.frames').read_text().splitlines()
        assert '#hash: SHA256'in rows and '#codec_id 0: rawvideo'in rows and '#tb 0: 1/25'in rows
        assert f'#dimensions 0: {w}x{h}' in rows
        expected=[]
        for line in rows:
            if line.startswith('#'):continue
            fields=[cell.strip()for cell in line.split(',')]
            assert len(fields)==6 and list(map(int,fields[:5]))==[0,len(expected),len(expected),1,w*h*3]
            expected.append(bytes.fromhex(fields[-1]))
        assert expected
    else:assert p['codec_name'] in ('ffv1','huffyuv','png','rawvideo')
    frame=0
    with subprocess.Popen(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(path),'-an','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-'],stdout=subprocess.PIPE)as f:
        while True:
            data=f.stdout.read(w*h*3)
            if not data:break
            if expected is not None:
                assert hashlib.sha256(data).digest()==expected[frame],('recording pixel mismatch',frame)
                frame+=1
            yield np.frombuffer(data,dtype='u1').reshape(h,w,3)
        assert f.wait()==0
        if expected is not None:assert frame==len(expected)
def ascode(p):
    r,g,b=p.astype('u4').transpose(2,0,1)
    return (r<<16)|(g<<8)|b
def position(u,v,frame,shape,step=29):
    height,width=shape
    area=ascode(frame)
    scores=np.zeros((frame.shape[0]-height+1,frame.shape[1]-width+1),'i4')
    ys,xs=np.where(v)
    rng=np.random.default_rng(10420)
    for k in rng.choice(len(xs),min(len(xs),step),replace=False):
        x,y=xs[k],ys[k]
        scores+=area[y:y+scores.shape[0],x:x+scores.shape[1]]==u[y,x]
    cy,cx=np.unravel_index(scores.argmax(),scores.shape)
    assert scores[cy,cx]>=max(8,step//3),'Cannot locate sprite'
    return int(cx),int(cy)
def measure(file,record,save=None,anchor=None,cycle=False,offset=(0,0)):
    frames,palette=indices(file)
    n,h,w=frames.shape
    stable=(frames>=8).all(axis=0)
    varying=np.any(frames[1:]!=frames[0],axis=0)
    motion=stable&varying
    fit=stable&~varying
    # If static parts are sparse use pixels with little luminance variation.
    if fit.sum()<32:fit=stable&(np.max(frames,axis=0)-np.min(frames,axis=0)<4)
    codes=np.array([ascode(palette[p]) for p in frames])
    history=[];detected=set();unique=[];pictures=[]
    for j in range(n):
        key=hashlib.sha256(codes[j][motion].tobytes()).digest()
        if key not in unique:unique.append(key)
        pictures.append(unique.index(key))
    loss=[];mov=[];mins=[];nframes=0
    candidates=np.array([pictures.index(i) for i in range(len(unique))])
    table=codes[candidates][:,motion]
    for k,frame in enumerate(stream(record)):
        if anchor is None:anchor=position(codes[0],fit,frame,(h,w),56)
        x,y=anchor
        cc=ascode(frame[y:y+h,x:x+w])
        if motion.any():
            hits=(table==cc[motion]).sum(axis=1)
            idx=int(hits.argmax());actual=int(candidates[idx])
            mov.append(round(float(hits[idx]/motion.sum()),6))
            if len(hits)>1:mins.append(int(np.sort(hits)[-1]-np.sort(hits)[-2]))
        else:
            idx=actual=0
        mask=frames[actual]>=8
        loss.append(round(float(np.mean(cc[mask]==codes[actual][mask])),6))
        if not history or history[-1][0]!=actual:history.append([actual,k])
        detected.add(idx)
        nframes+=1
    assert nframes>0
    calls=[u[0] for u in history]
    skips=[int((b-a-1)%n) for a,b in zip(calls,calls[1:])]
    result={'kind':file.stem,'resource_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
            'evidence':record.name,'evidence_sha256':hashlib.file_digest(record.open('rb'),'sha256').hexdigest(),
            'origin':[int(c+d)for c,d in zip(anchor,offset)],'exposures':nframes,'definition_frames':n,
            'moving_region':int(motion.sum()),'unique_positions':len(unique),'seen':len(detected),
            'median_all_visible_match':round(float(np.median(loss)),6),'median_moving_match':round(float(np.median(mov)),6) if mov else None,
            'worst_moving_match':min(mov) if mov else None,'min_winning_margin':min(mins) if mins else None,
            'unseen':[int(q)for q in candidates if pictures[q]not in detected],
            'missed_samples':sum(skips) if len(unique)==n else None,'transitions':history}
    print(json.dumps({k:v for k,v in result.items() if k not in ('resource_sha256','evidence_sha256','transitions')},ensure_ascii=False),flush=True)
    print('First transitions',calls[:n+3],flush=True)
    if save:
        save.parent.mkdir(exist_ok=True,parents=True)
        save.write_text(json.dumps(result,indent=1)+'\n')
    assert result['median_all_visible_match']>.70
    if cycle:
        assert n==len(unique)==len(detected)
        assert len(calls)>n and sum(skips)<=(len(calls)-1)*.40
        assert min(mov)>.68
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('file','record'):p.add_argument(k,type=Path)
    p.add_argument('--save',type=Path)
    p.add_argument('--anchor',nargs=2,type=int)
    p.add_argument('--cycle',action='store_true')
    p.add_argument('--offset',nargs=2,type=int,default=(0,0))
    measure(**vars(p.parse_args()))
