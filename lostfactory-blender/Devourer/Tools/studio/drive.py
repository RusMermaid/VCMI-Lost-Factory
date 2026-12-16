"""Measure the two working side mechanisms from their 30 Hz Blender cameras.

One 96-exposure visual loop takes 3.2 seconds. The stereo soundtrack varies
over two loops. Derive the solo tracks losslessly from its two channels.
"""
from pathlib import Path
import base64,hashlib,io,json,math,wave

ROLES=('Devourer','Copperjaw')
def layers(track):
    with wave.open(io.BytesIO(track),'rb')as f:
        if f.getframerate()!=48000 or f.getnchannels()!=2 or f.getsampwidth()!=2 or f.getnframes()!=307200:
            raise ValueError('Expected 6.4 seconds of 48 kHz, stereo 16-bit sound')
        raw=f.readframes(f.getnframes())
        if len(raw)!=307200*4:raise ValueError('Incomplete audio')
    result={}
    for i,role in enumerate(ROLES):
        mono=bytearray(len(raw)//2)
        mono[::2]=raw[i*2::4]
        mono[1::2]=raw[1+i*2::4]
        buffer=io.BytesIO()
        with wave.open(buffer,'wb')as f:
            f.setparams((1,2,48000,307200,'NONE','NONE'))
            f.writeframes(mono)
        result[role]=base64.b64encode(buffer.getvalue()).decode('ascii')
    result['Pair']=base64.b64encode(track).decode('ascii')
    return result

def hashes(sounds):
    return {k:hashlib.sha256(base64.b64decode(t,validate=True)).hexdigest()for k,t in sounds.items()}

def check(table):
    if not isinstance(table,list)or len(table)!=96:raise ValueError('Expected 96 paired exposures')
    for i,row in enumerate(table):
        if len(row)!=4 or not all(type(v)in (float,int)and math.isfinite(v)for v in row):
            raise ValueError('Invalid mechanism data')
        height,angle,l,r=row
        if not (0<height<10 and 0<=angle<360 and 0<l<1 and 0<r<1):raise ValueError('Invalid linkage position')
        if row!=table[i%48]:raise ValueError('The two idle revolutions differ')
    for y in zip(*table):
        if max(y)==min(y):raise ValueError('No motion')

def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def capture(root,masters,rows):
    data=[read(root/name/'Measurements.json')for name in ROLES]
    assets=root/'Film'
    sound_meta=read(assets/'Pressure-and-Steam-Audio.json')
    track=assets/'Pressure-and-Steam.wav'
    if sha(track)!=sound_meta['audio']['sha256']:raise ValueError('Unmatched drive sound')
    recorded={r[0]for r in rows}
    for name,series in zip(ROLES,data):
        master=sha(masters/(name+'.blend'))
        if len(series)!=97 or sound_meta['voice'][name]['sha256']!=master:
            raise ValueError('Unmatched drive '+name)
        for i,r in enumerate(series):
            assert r['master']==master and r['unit']==name and r['index']==i and r['size']==960
            assert r['pose']==1+(i%48)*.5 and r['samples']==24
            if i not in recorded:continue
            src=root/name/('%03d.png'%i)
            png=assets/name/src.name
            meta=read(src.with_suffix('.json'))
            detail=read(png.with_suffix('.json'))
            assert all(meta[k]==r[k]for k in ('master','angle','pose','unit','size','samples'))
            assert sha(src)==meta['sha256']==detail['source'] and sha(png)==detail['sha256']
    return calibrated(data),layers(track.read_bytes())

def from_audit(root):
    data=[read(root/name/'Measurements.json')for name in ROLES]
    for role,series in zip(ROLES,data):
        if len(series)!=97 or not all(r['unit']==role and r['index']==i and r['pose']==1+.5*(i%48)
                and r['master']==series[0]['master']for i,r in enumerate(series)):
            raise ValueError('Use the 97 indexed measurements from pressure_camera.py --audit')
    return calibrated(data)

def calibrated(data):
    table=[]
    for d,c in zip(*data):
        assert len(d['bubbles'])==11 and 'bubbles'not in c
        mean=sum(point[2]for point in d['bubbles'])/len(d['bubbles'])
        table.append([round(mean,6),round(c['crank']%360,3)%360,
                      round(c['pistonL'],6),round(c['pistonR'],6)])
    assert table.pop()==table[0]
    check(table)
    return table
