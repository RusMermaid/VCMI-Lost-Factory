"""Side-by-side pressure study, recorded on two animated Blender masters.
Retains the original measured idle clock. One 30 Hz exposure per half-frame.
Usage: python pump.py sound RAW OUT
       python pump.py film RAW OUT --oidn /path/to/oidnDenoise [--partial]
"""
from pathlib import Path
import argparse,sys,hashlib,wave,json,math,subprocess
import numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.signal import butter,sosfilt,resample_poly
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
from foley import Workshop,SR,band,envelope
from studio import denoise,byte,smooth
UNITS=['Devourer','Copperjaw']
FPS=30
N=int(SR*6.4)
PI=math.pi
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def read(file):return json.loads(file.read_text())
def store(file,rec):file.write_text(json.dumps(rec,indent=1)+'\n')
def db(v):return round(float(20*np.log10(max(v,1e-8))),3)
def cycle(x,n):
    y=x[:n].copy();y[:len(x)-n]+=x[n:]
    return y

class Vessel(Workshop):
    def __init__(self,rows,gilt):
        super().__init__('move',gilt)
        self.rng=np.random.default_rng(901337+int(gilt))
        self.uniform=self.rng.uniform
        self.pitch=.835 if gilt else .928
        self.x=np.zeros(N+2*SR)
        self.frames=N
        self.rows=rows[:48]
        assert len(rows)==97
    def chamber(self):
        # Measure pressure at each of the eleven separately keyed bubbles.
        # Small deformations excite a trapped air resonance under thick gel.
        coords=np.array([p['bubbles'] for p in self.rows])
        v=coords[:,:,3:].prod(axis=2)
        ex=np.argmax(v,axis=0)
        volume=v.mean(1)
        assert len(ex)==11
        for loop in range(4):
            off=loop*1.6
            for k,i in enumerate(ex):
                p=off+i/FPS
                a=self.uniform(.035,.081)*(1.48 if k in (0,5,9) else 1.)
                length=self.uniform(.079,.155)
                freq=116+(k*53)%147
                dst,t=self.section(p,length*2.2)
                phase=2*PI*freq*(t-.025*(1-np.exp(-t/.027)))
                dst+=a*envelope(t,.004,.008,length)*np.tanh(1.28*np.sin(phase)+.113*np.sin(2.84*phase))
                self.air(p,length,.77*freq,3.6*freq,.354*a,.046,.25,.406)
                self.note(p,'Blister %02d changes direction'%(k+1))
            seat=off+int(np.argmin(volume))/FPS
            self.note(seat,'Maximum compression inside sight glass')
            self.piston(seat,.24,.063,False)
            self.ring(seat+.006,134,.091,.161,'body')
            self.pin(seat+.049,.035)
            self.ooze(seat+.052,.458,.084)
            self.ooze(seat+.713,.403,.061)
            self.air(off+.04,1.24,164,515,.012,.301,.068,.734)
            self.steam(off+1.15,.299,.013)
    def engine(self):
        for loop in range(4):
            off=loop*1.6
            for side,weight in [('L',1.),('R',.512)]:
                values=[p['piston'+side]for p in self.rows]
                assert .251<min(values)<.255 and .559<max(values)<.563
                for j,i in enumerate([int(np.argmin(values)),int(np.argmax(values))]):
                    at=off+i/FPS
                    self.note(at,'Cylinder '+side+(' compression' if not j else ' exhaust'))
                    amp=weight*self.uniform(.873,1.112)
                    self.ring(at,159 if j else 194,.12*amp,.072,'body',.243)
                    self.drum(at,.088*amp,71.,.114)
                    self.pin(at+.011,.049*amp)
                    self.piston(at+.036,.44 if j else .39,.113*amp,not j)
                    if j:self.steam(at+.004,.356,.058*amp)
                    else:self.air(at+.074,.263,2500,6057,.016*amp,.244,.081)
                if side=='L':
                    self.rasp(off+.19,.623,.012)
                    self.ring(off+.773,836,.023,.066,'bolt')
                    self.rasp(off+.885,.647,.012,True)
                    self.whistle(off+1.1,.327,.018)
    def render(self):
        if self.gilt:self.engine()
        else:self.chamber()
        dry=cycle(self.x,N)
        pos=np.arange(N)/SR
        h=2*PI*pos/1.6
        flow=np.cos(h+.2)**2
        for f,a in ((47.5,.0061),(58.75,.0077),(112.5,.0036),(172.5,.0028)):
            dry+=a*np.sin(f*2*PI*pos+.61*np.sin(h+.682)+self.uniform(0,PI*2))*(.744+.205*flow)
        for lo,hi,g in [(63,208,.0102),(322,808,.00472),(1128,5513,.0038)]:
            w=self.rng.standard_normal(N)
            air=band(np.tile(w,2),lo,hi)[-N:]
            dry+=g*air/np.std(air)*(.704+.473*flow)
        assert self.gilt!=any('slime' in q for _,q in self.trace)
        return dry

def sound(src,out):
    out.mkdir(exist_ok=True,parents=True)
    ear=[];report={};notes={}
    for j,name in enumerate(UNITS):
        rows=read(src/name/'Measurements.json')
        v=Vessel(rows,j==1)
        raw=v.render()
        notes[name]=dict(sha256=rows[0]['master'],events=sorted(v.trace))
        # Keep the two plants discrete so a channel solo isolates one unit.
        filtered=band(np.tile(raw,2),190,5100)[-N:]
        for k in range(35):
            dt=.0041+.131*(k/35)**1.62+v.uniform(0,.0017)
            raw+=v.uniform(-.103,.097)*np.roll(filtered,round(SR*dt))*math.exp(-dt*14.7)
        ear.append(raw/np.std(raw))
    mix=np.stack(ear,axis=1)
    # A common wind and the stone floor are the only shared elements.
    rng=np.random.default_rng(928133)
    air=band(np.tile(rng.standard_normal(N),2),76,460)[-N:]
    mix+=.305*air[:,None]/np.std(air)
    time=np.arange(N)/SR
    mix+=.153*np.sin(2*PI*72.5*time+.117*np.sin(2*PI*time/1.6))[:,None]
    b=butter(4,[39,9340],fs=SR,btype='bandpass',output='sos')
    mix=sosfilt(b,np.tile(mix,(2,1)),axis=0)[-N:]
    win=np.mean(np.square(mix),axis=1)
    gain=np.clip((win.mean()/uniform_filter1d(win,int(.201*SR),mode='wrap'))**.22,.579,1.472)
    mix*=gain[:,None]
    mix*=.117/np.sqrt((mix*mix).mean())
    cap=maximum_filter1d(abs(mix).max(1),int(.012*SR),mode='wrap')
    mix*=np.minimum(1,.79/uniform_filter1d(cap,int(.007*SR),mode='wrap'))[:,None]
    mix=resample_poly(mix,320,147,axis=0,padtype='wrap')
    peak=abs(resample_poly(mix,4,1,axis=0,padtype='wrap')).max()
    mix*=min(.821/peak,1)
    peak=min(peak,.821)
    assert mix.shape==(307200,2)
    stats=dict(rate=48000,seconds=6.4,channels=2,rms=[db(v)for v in np.sqrt(np.mean(mix**2,axis=0))],
        correlation=round(float(np.corrcoef(mix.T)[0,1]),4),dBTP=db(peak))
    assert all(-24<v<-15 for v in stats['rms']) and abs(stats['rms'][0]-stats['rms'][1])<1.
    seam=abs(mix[0]-mix[-1]).max()
    assert seam<np.quantile(abs(np.diff(mix,axis=0)),.999)
    assert 0<stats['correlation']<.65
    path=out/'Pressure-and-Steam.wav'
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,48000,len(mix),'NONE','NONE'))
        f.writeframes(np.rint(mix*32767.).astype('<i2').tobytes())
    stats.update(sha256=sha(path),seam=round(float(seam),6))
    store(out/'Pressure-and-Steam-Audio.json',dict(audio=stats,voice=notes))
    print('PASS',stats,flush=True)

def plate(raw,cache,oidn,i,expected):
    path=raw/('%03d.png'%i)
    record=read(path.with_suffix('.json'))
    assert record['index']==i and record['sha256']==sha(path)
    for key in ('master','pose','unit','samples','size','angle'):
        assert record[key]==expected[key],(i,key)
    png=cache/path.name
    stamp=png.with_suffix('.json')
    if png.exists() and stamp.exists():
        rec=read(stamp)
        assert rec['sha256']==sha(png) and rec['source']==record['sha256']
        return png
    cache.mkdir(exist_ok=True,parents=True)
    im=Image.open(path)
    assert im.mode=='RGBA' and im.size==(960,960)
    rgb=Image.new('RGB',im.size,(15,15,15))
    rgb.paste(im,(0,0),im)
    pixels=np.array(rgb,dtype='f')
    med=np.array(rgb.filter(ImageFilter.MedianFilter(3)),dtype='f')
    clean=pixels+.535*smooth(52,160,np.abs(med-pixels).mean(2,keepdims=True))*(med-pixels)
    filtered=denoise(clean,oidn,1)
    finished=filtered+.087*np.clip(pixels-filtered,-32,32)
    image=Image.fromarray(byte(finished)).filter(ImageFilter.UnsharpMask(1.29,48,3))
    image.save(png,compress_level=3)
    store(stamp,dict(source=record['sha256'],sha256=sha(png)))
    print('Toned',record['unit'],i,flush=True)
    return png

def film(src,out,oidn,partial=False):
    check=read(out/'Pressure-and-Steam-Audio.json')
    measure=[read(src/n/'Measurements.json')for n in UNITS]
    assert all(check['voice'][n]['sha256']==measure[i][0]['master'] for i,n in enumerate(UNITS))
    folder=out/'Frames';folder.mkdir(parents=True,exist_ok=True)
    complete=[]
    for i in range(96):
        frames=[]
        for j,n in enumerate(UNITS):
            raw=src/n
            if partial and not (raw/('%03d.json'%i)).exists():continue
            path=plate(raw,out/n,oidn,i,measure[j][i])
            frames.append(path)
        if len(frames)!=2:continue
        child=folder/('%03d.png'%i)
        if not child.exists():
            board=Image.new('RGB',(1952,976),(6,6,6))
            for j,f in enumerate(frames):
                pic=Image.open(f)
                board.paste(pic,(8+976*j,8))
            board.save(child,compress_level=2)
        complete.append(i)
    print('Paired',len(complete),flush=True)
    if partial:return
    assert complete==list(range(96))
    audio=out/'Pressure-and-Steam.wav'
    assert sha(audio)==check['audio']['sha256']
    mp4=out/'Pressure-and-Steam.mp4'
    base=['ffmpeg','-nostdin','-y','-v','error','-threads','2','-framerate','30','-start_number','0','-i',str(folder/'%03d.png')]
    subprocess.run(base+['-i',str(audio),'-map','0:v','-map','1:a','-vf','loop=loop=1:size=96:start=0,settb=1/30,setpts=N',
        '-fps_mode','cfr','-r','30','-t','6.4','-c:v','libx264','-crf','13','-threads','2','-pix_fmt','yuv420p',
        '-preset','medium','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=Pressure and steam',
        '-metadata','comment=Private Factory fan project for RusMermaid. Blender, two separately performed sides.',str(mp4)],check=True)
    gif=out/'Pressure-and-Steam.gif'
    graph='[0:v]scale=1152:576:flags=lanczos,split[a][b];[a]palettegen=reserve_transparent=0:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4'
    subprocess.run(base+['-filter_complex_threads','1','-filter_complex',graph,'-loop','0','-final_delay','3',str(gif)],check=True)
    assert Image.open(gif).n_frames==96
    print('Wrote',mp4,gif,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    q=p.add_subparsers(dest='mode',required=True)
    for mode in ['sound','film']:
        a=q.add_parser(mode)
        a.add_argument('src',type=Path)
        a.add_argument('out',type=Path)
    a.add_argument('--oidn',type=Path,required=True)
    a.add_argument('--partial',action='store_true')
    args=vars(p.parse_args());globals()[args.pop('mode')](**args)
