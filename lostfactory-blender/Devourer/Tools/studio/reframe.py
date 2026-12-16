"""Edit the media in a private Devourer-Studio document locally.

Split the downloaded HTML into individual WebPs, sound and a shot list.
Reassemble the files with this kit's own HTML, JS and CSS. Do not execute
the input document. The original is never written to.
"""
import argparse,base64,hashlib,io,json,re,wave
from pathlib import Path
from PIL import Image
import drive as drivetrain
from gallery import ROOT,MODELS,WORKS,SHOTS,ROOMS,sha,b64,FRAMES,CLIP,MIXES,verify_mix,verify_rig,rig_hash,capture_rig
def ensure(ok,what):
    if not ok:raise ValueError(what)

def check_sound(data):
    with wave.open(io.BytesIO(data),'rb') as sound:
        ensure(sound.getnchannels()==2 and sound.getsampwidth()==2 and sound.getframerate()==48000,'Expected 16-bit 48 kHz stereo PCM')
        ensure(sound.getnframes()==432000,'Expected nine seconds')
        ensure(len(sound.readframes(432000))==432000*4,'Short sound data')

def asset_groups(index):
    ensure(set(index)=={'spin','drive','album','works','poses','edit','rig','chamber','gauges','pilot'},'Unexpected shot list')
    verify_rig(index['rig'])
    drivetrain.check(index['gauges'])
    pilot=index['pilot']
    ensure(type(pilot) is bool,'Unexpected mode')
    ensure(index['edit']==list(CLIP),'Unexpected frame schedule')
    used=set()
    for kind,views,roles,prefix in (
          ('spin',range(120),MODELS,'Turntable'),
          ('drive',range(0,90,3),WORKS,'Escalator'),
          ('chamber',range(96),MODELS,'Drives'),
          ('album',SHOTS,MODELS,'Studio'),
          ('works',ROOMS,WORKS,'Works'),
          ('poses',FRAMES,MODELS,'Motion')):
        rows=index[kind]
        ensure(0<len(rows)<=len(views),kind)
        if not pilot or kind=='poses':ensure([row[0]for row in rows]==list(views),kind)
        for point,a,b in rows:
            ensure(point in views,kind)
            for tag,label in zip((a,b),roles):
                ensure(re.fullmatch('[a-zA-Z0-9]{2,20}',tag)and tag not in used,tag)
                used.add(tag)
                caption=str(point).zfill(3) if type(point)is int else point
                yield tag,Path(prefix)/label/(caption+'.webp')

def split(document,folder,receipt):
    binary=document.read_bytes()
    meta=json.loads(receipt.read_text(encoding='utf8')) if receipt else None
    if meta:ensure(sha(binary)==meta['viewer'],'Expected another studio version')
    mark=b'<script id="dataset" type="application/json">'
    ensure(binary.count(mark)==1,'Missing index')
    data=json.loads(binary.split(mark,1)[1].split(b'</script>',1)[0])
    original=sha(binary)
    del binary
    media=data.pop('media')
    sound=base64.b64decode(data.pop('sound'),validate=True)
    check_sound(sound)
    if meta:ensure(meta['sound']==sha(sound),'Audio checksum mismatch')
    engine=data.pop('engine')
    drive_sound=base64.b64decode(engine['Pair'],validate=True)
    ensure(engine==drivetrain.layers(drive_sound),'Unmatched solo track')
    if meta:
        ensure(drivetrain.hashes(engine)==meta['engine'],'Drive audio changed')
        ensure(rig_hash(data['gauges'])==meta['gauges'],'Drive readings changed')
    tracks=data.pop('mixes')
    ensure(set(tracks)==set(MIXES),'Unexpected track list')
    audio={}
    for name in MIXES:
        signal=base64.b64decode(tracks[name],validate=True)
        verify_mix(signal,name)
        if meta:ensure(meta['mixes'][name]==sha(signal),'Audio changed for '+name)
        audio[name]=signal
    shots=list(asset_groups(data))
    if meta:ensure(meta['rig']==rig_hash(data['rig']),'Rig readings changed')
    ensure(set(tag for tag,p in shots)==set(media),'Inconsistent media table')
    folder.mkdir(exist_ok=False,parents=True)
    index=dict(original=original,shots=data,frames={})
    for key,rel in shots:
        n,raw=media[key]
        web=base64.b64decode(raw,validate=True)
        with Image.open(io.BytesIO(web),formats=['WEBP']) as im:
            ensure(im.size==(n,n) and im.n_frames==1,key)
        if meta:ensure(sha(web)==meta['sources'][key]['encoded'],key)
        index['frames'][key]=dict(edge=n,digest=sha(web))
        dest=folder/rel
        dest.parent.mkdir(exist_ok=True,parents=True)
        dest.write_bytes(web)
    (folder/'Steam-Works.wav').write_bytes(sound)
    (folder/'Pressure-and-Steam.wav').write_bytes(drive_sound)
    for name in MIXES:(folder/('Motion-'+name+'.wav')).write_bytes(audio[name])
    (folder/'Shots.json').write_text(json.dumps(index,indent=1)+'\n',encoding='utf8')
    print(len(shots),'stills and five tracks',folder)

def pack(folder,document,exact,fit=None,masters=None,chambers=None):
    proof=document.with_suffix('.json')
    ensure(not document.exists()and not proof.exists(),'Choose a new output basename')
    index=json.loads((folder/'Shots.json').read_text(encoding='utf8'))
    data=index['shots']
    ensure(bool(fit)==bool(masters),'Supply --fit and --masters together')
    if fit:data['rig'],origins=capture_rig(fit,masters,data['pilot'])
    if chambers:
        data['gauges']=drivetrain.from_audit(chambers)
        if masters:
            for who in MODELS:
                report=drivetrain.read(chambers/who/'Measurements.json')
                ensure(report[0]['master']==drivetrain.sha(masters/(who+'.blend')),'Unexpected chamber master '+who)
    track=(folder/'Steam-Works.wav').read_bytes()
    check_sound(track)
    engine=drivetrain.layers((folder/'Pressure-and-Steam.wav').read_bytes())
    mixes={}
    for name in MIXES:
        signal=(folder/('Motion-'+name+'.wav')).read_bytes()
        verify_mix(signal,name)
        mixes[name]=b64(signal)
    images={};sources={}
    expected=list(asset_groups(data))
    extras={f.relative_to(folder)for f in folder.rglob('*')if f.suffix.lower()=='.png'}-{f.with_suffix('.png')for k,f in expected}
    ensure(not extras,'Unmatched PNG names. Check the subfolder and filename '+str(sorted(extras)))
    for key,rel in expected:
        pre=index['frames'][key]
        saved=folder/rel
        png=saved.with_suffix('.png')
        source=png if png.exists()else saved
        content=source.read_bytes()
        changed=sha(content)!=pre['digest']
        n=pre['edge']
        with Image.open(io.BytesIO(content),formats=['WEBP','PNG'])as image:
            ensure(image.size==(n,n) and image.n_frames==1,(source,'Expected square',n))
            ensure(image.mode=='RGB' or image.convert('RGBA').getextrema()[-1]==(255,255),(source,'Composite transparency first'))
            if source==png:
                ensure(image.format=='PNG',source)
                stream=io.BytesIO()
                image.convert('RGB').save(stream,'WEBP',quality=94,method=4)
                coded=stream.getvalue()
            else:
                ensure(image.format=='WEBP',source)
                coded=content
        if changed:print('Retake',rel.as_posix())
        images[key]=[n,b64(coded)]
        sources[key]=dict(edge=n,original=sha(content),encoded=sha(coded))
    output={'media':images,'spin':data['spin'],'drive':data['drive'],'album':data['album'],'works':data['works'],'poses':data['poses'],'edit':data['edit'],'rig':data['rig'],'chamber':data['chamber'],'gauges':data['gauges'],'engine':engine,'mixes':mixes,'sound':b64(track),'pilot':data['pilot']}
    body=json.dumps(output,ensure_ascii=True,separators=(',',':'))
    ensure('<' not in body,'Unexpected content')
    template=(ROOT/'index.html').read_text(encoding='utf8')
    for tag,p in [('CSS','studio.css'),('JS','stage.js')]:
        template=template.replace('@@'+tag+'@@',(ROOT/p).read_text(encoding='utf8'))
    binary=template.replace('@@DATA@@',body).encode('utf8')
    if exact:ensure(sha(binary)==index['original'],'Studio or media changed')
    document.parent.mkdir(exist_ok=True,parents=True)
    document.write_bytes(binary)
    receipt=dict(viewer=sha(binary),rig=rig_hash(data['rig']),gauges=rig_hash(data['gauges']),engine=drivetrain.hashes(engine),sound=sha(track),mixes={k:sha(base64.b64decode(v))for k,v in mixes.items()},pilot=data['pilot'],count=len(images),sources=sources)
    if fit:receipt["masters"]=origins
    proof.write_text(json.dumps(receipt,indent=1)+'\n',encoding='utf8')
    print(len(images),'images',document,sha(binary))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='mode',required=True)
    s=sub.add_parser('split')
    for arg in ('html','folder'):s.add_argument(arg,type=Path)
    s.add_argument('--receipt',type=Path)
    c=sub.add_parser('pack')
    for arg in ('folder','html'):c.add_argument(arg,type=Path)
    c.add_argument('--exact',action='store_true')
    c.add_argument('--fit',type=Path,help='Folder with fresh meshcheck.py readings for both machines')
    c.add_argument('--masters',type=Path,help='Matching pair of Blender masters')
    c.add_argument('--chambers',type=Path,help='Fresh paired --audit results from pressure_camera.py')
    args=parser.parse_args()
    if args.mode=='split':split(args.html,args.folder,args.receipt)
    else:pack(args.folder,args.html,args.exact,args.fit,args.masters,args.chambers)
