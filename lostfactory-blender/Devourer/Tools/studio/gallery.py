"""Build a standalone model viewer from private, original studio renders.

All media lives inside the resulting document. The game and its data are not
accessed. Compression occurs at the actual render size, including the cut at
the midpoint of a two-up Gantry studio plate. A --pilot omits missing pairs.
"""
from pathlib import Path
import argparse,base64,hashlib,io,json,wave,math
from PIL import Image
import drive as drivetrain
ROOT=Path(__file__).resolve().parent
MODELS=('Devourer','Copperjaw')
WORKS=('Gantry','Gantry-Up')
SHOTS=('Reveal','Plan','Side','Front','Intake','Regulator','Rear','Mouth','Valve','Lens','Lamp','Wireframe')
ROOMS=('Town','Front','Rear')
FRAMES=(*range(1,25),*range(46,85),*range(114,129),*range(165,218))
CLIP=(*range(1,25),*range(46,55),*(list(range(55,75))*3),*range(75,85),*range(114,129),
      *range(1,25),*range(165,185),*(list(range(185,201))*2),*range(201,218),*range(1,25))
MIXES=(*MODELS,'Pair')
def verify_mix(v,k):
    with wave.open(io.BytesIO(v),'rb')as f:
        if (f.getnchannels()!= (2 if k=='Pair'else 1) or f.getsampwidth()!=2 or
            f.getnframes()!=345450 or f.getframerate()!=22050 or len(f.readframes(345450))!=690900*f.getnchannels()):
            raise ValueError('Expected 235 frames at 15 fps in 22,050 Hz 16-bit PCM for '+k)
def sha(v):
    return hashlib.sha256(v).hexdigest()
def b64(v):
    return base64.b64encode(v).decode('ascii')
def verify_rig(table):
    if set(table)!=set(MODELS):raise ValueError("Expected two rig histories")
    for unit,readings in table.items():
        if set(readings)!={str(f)for f in FRAMES}:raise ValueError('Unexpected rig poses for '+unit)
        for f,(lift,spread,tilt,contact) in readings.items():
            if not all(type(v)in(int,float)and math.isfinite(v)for v in (lift,spread,tilt)):
                raise ValueError('Expected numeric readings for '+unit+' '+f)
            if not (-100<lift<200 and 0<=spread<=180 and -180<=tilt<=180 and type(contact)is int and 0<=contact<=15):
                raise ValueError('Unexpected rig readings for '+unit+' '+f)
def capture_rig(folder,masters,pilot):
    table={};origins={}
    for unit in MODELS:
        report=json.loads((folder/(unit+'-fit.json')).read_text(encoding='utf8'))
        assert report['unit']==unit and report['master']==sha((masters/(unit+'.blend')).read_bytes())
        assert not report['sample']
        if not pilot:assert not report['readingsOnly']and not report['crossings']and len(report['poses'])==559
        assert report['columns']==['frame','hullZ','sole.F.L','sole.F.R','sole.B.L','sole.B.R',
                    'upperDegrees','lowerDegrees','lampX','lampY','lampZ','lampWatts','lampSwing']
        frames={int(line[0]):line for line in report['poses']if int(line[0])==line[0]}
        assert sorted(frames)==list(range(1,281))
        base=frames[1][1]
        series={}
        for k in FRAMES:
            r=frames[k]
            contact=sum((1<<i)for i,x in enumerate(r[2:6])if x<=.005)
            series[str(k)]=[round(100*(r[1]-base)/base,1),round(r[6]+r[7],1),round(r[-1],1),contact]
        origins[unit]=report['master']
        table[unit]=series
    verify_rig(table)
    return table,origins
def rig_hash(table):
    return sha(json.dumps(table,sort_keys=True,separators=(',',':')).encode('ascii'))
def build(a):
    a.cache.mkdir(exist_ok=True,parents=True)
    assets={}
    records={}
    def put(name,src,quality,half=None,minimum=1):
        raw=src.read_bytes()
        primary=sha(raw)
        key=primary+'-'+str(quality)+('-'+str(half) if half is not None else '')
        path=a.cache/(key+'.webp')
        with Image.open(io.BytesIO(raw)) as image:
            w,h=image.size
            assert image.mode in ('RGB','RGBA')
            if image.mode=='RGBA':assert image.getextrema()[3]==(255,255)
            assert w==h*(1 if half is None else 2)
            assert a.pilot or h>=minimum
            if not path.exists():
                if half is not None:image=image.crop((half*h,0,half*h+h,h))
                out=io.BytesIO()
                image.convert('RGB').save(out,'WEBP',quality=quality,method=4)
                path.write_bytes(out.getvalue())
        coded=path.read_bytes()
        with Image.open(io.BytesIO(coded)) as im:
            assert im.size==(h,h) and im.format=='WEBP'
            im.load()
        assert name not in assets
        records[name]=dict(original=primary,edge=h,quality=quality,encoded=sha(coded))
        assets[name]=[h,b64(coded)]
        return name
    def strip(root,species,n,step,prefix,places,quality,resolution):
        result=[]
        for k in range(0,n,step):
            key=str(k).zfill(places)
            files=[root/s/(key+'.png') for s in species]
            if a.pilot and any(not f.is_file() for f in files):continue
            row=[k]
            for f,side in zip(files,'ab'):
                tag=put(prefix+key+side,f,quality,minimum=resolution)
                if prefix=='d':
                    record=json.loads(f.with_suffix('.json').read_text())
                    assert record['sha256']==records[tag]['original']
                    assert record['entry']['tick']==k
                assert records[tag]['edge']==resolution
                row.append(tag)
            result.append(row)
        assert len(result)==len(range(0,n,step)) or a.pilot
        assert len(result)>0
        for side in (1,2):
            assert len(set(records[r[side]]['original'] for r in result))==len(result)
        print(prefix,len(result),'frames x2',flush=True)
        return result
    angles=strip(a.angles,MODELS,120,1,'r',3,86,896)
    plant=strip(a.drive,WORKS,90,3,'d',2,86,1120)
    chamber=strip(a.chambers/'Film',MODELS,96,1,'p',3,88,960)
    gauges,engine=drivetrain.capture(a.chambers,a.masters,chamber)
    photos=[]
    for shot in SHOTS:
        pair=[a.photos/(n+'-'+shot+'.png') for n in MODELS]
        if a.pilot and any(not f.is_file() for f in pair):continue
        minimum={'Reveal':2560,'Wireframe':2160}.get(shot,1920)
        photos.append([shot]+[put(shot+s,f,92 if shot!='Wireframe' else 94,minimum=minimum) for f,s in zip(pair,'ab')])
        print(shot,flush=True)
    works=[]
    for shot in ROOMS:
        f=a.photos/('Steam-Works-'+shot+'.png')
        if a.pilot and not f.is_file():continue
        works.append([shot]+[put('works'+shot+s,f,92,i,1376) for i,s in enumerate('ab')])
    plan=json.loads((a.scenes/'Cut.json').read_text())
    assert tuple(plan['steps'])==CLIP and plan['fps']==15
    poses=[]
    for frame in FRAMES:
        row=[frame]
        for side,unit in zip('ab',MODELS):
            key='m'+str(frame).zfill(3)+side
            file=a.scenes/unit/('%03d.png'%frame)
            rec=json.loads(file.with_suffix('.json').read_text())
            assert rec['frame']==frame and rec['unit']==unit and rec['step']==plan['poses'][str(frame)]
            row.append(put(key,file,87,minimum=1152))
            assert records[key]['original']==rec['composite'] and records[key]['edge']==1152
        poses.append(row)
    print('Action',len(poses),'pairs and',len(CLIP),'frames',flush=True)
    audio={}
    for title in MIXES:
        track=(a.scenes/(title+'.wav')).read_bytes()
        verify_mix(track,title)
        assert sha(track)==plan['audio']['tracks'][title]
        audio[title]=b64(track)
    if not a.pilot:
        assert len(assets)==784
        assert len(set(v['encoded'] for v in records.values()))==784
        for shot,left,right in photos+works:assert assets[left][0]==assets[right][0]
    assert photos and works
    with wave.open(str(a.foley),'rb') as sound:
        assert sound.getnchannels()==2 and sound.getsampwidth()==2
        assert sound.getnframes()==9*sound.getframerate() and sound.getframerate()==48000
    track=a.foley.read_bytes()
    rig,masters=capture_rig(a.fit,a.masters,a.pilot)
    data=dict(media=assets,spin=angles,drive=plant,album=photos,works=works,poses=poses,edit=CLIP,rig=rig,chamber=chamber,gauges=gauges,engine=engine,mixes=audio,sound=b64(track),pilot=a.pilot)
    body=json.dumps(data,separators=(',',':'),ensure_ascii=True)
    assert '<' not in body
    shell=(ROOT/'index.html').read_text(encoding='utf-8')
    for tag,fill in [('CSS',(ROOT/'studio.css').read_text(encoding='utf-8')),
                     ('JS',(ROOT/'stage.js').read_text(encoding='utf-8')),('DATA',body)]:
        marker='@@'+tag+'@@'
        assert shell.count(marker)==1
        shell=shell.replace(marker,fill)
    document=shell.encode('utf-8')
    a.out.parent.mkdir(exist_ok=True,parents=True)
    a.out.write_bytes(document)
    manifest=dict(viewer=sha(document),rig=rig_hash(rig),gauges=rig_hash(gauges),engine=drivetrain.hashes(engine),masters=masters,sound=sha(track),mixes=plan['audio']['tracks'],pilot=a.pilot,count=len(records),sources=records)
    receipt=a.receipt or a.cache/(a.out.stem+'-source.json')
    receipt.parent.mkdir(exist_ok=True,parents=True)
    receipt.write_text(json.dumps(manifest,indent=1)+'\n')
    print('Studio',len(assets),len(document),sha(document),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('photos','angles','drive','chambers','scenes','foley','out','cache','fit','masters'):p.add_argument('--'+key,required=True,type=Path)
    p.add_argument('--receipt',type=Path)
    p.add_argument('--pilot',action='store_true')
    build(p.parse_args())
