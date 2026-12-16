"""A studio audition against actual DEF cels. No captured game audio.

Usage: python soundstage.py <Content> <Studio stills> <fresh folder> [--film]
Requires both 2560 reveal exposures for a final print. The original 30 s mono
cue sheet is unchanged. The playhead is driven by the audio sample count.
"""
from pathlib import Path
import sys, argparse, hashlib, subprocess, json, math, functools
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from listening import NAMES,PICKS,RATE,arrange,levels,track,face
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
import defio
FPS=30
WIDTH,HEIGHT=2240,1260
REEL=['DEVOUR','COPJAW']
R=Image.Resampling
X=1244
Y=534
W=884
S=3
WINDOW=(218-146,98,218+146,98+184)
ZOOM=((WINDOW[2]-WINDOW[0])*S,(WINDOW[3]-WINDOW[1])*S)
# Cell rate changes only at action boundaries. Each gunmetal foot plants
# four times during the .775 s move cue. Tail overlap is intentional.
BLOCKS=[
 (0.,.520,2),(.520,.929,20),
 (.929,1.704,0),(1.704,2.479,0),(2.479,3.254,0),(3.254,3.800,21),
 (3.800,4.005,2),(4.005,4.873,12),(4.873,5.649,2),
 (5.649,7.289,31),(7.289,8.049,2),
 (8.049,9.689,-31),(9.689,10.387,2),
 (10.387,11.038,4),(11.038,11.585,2),
 (11.585,12.165,3),(12.165,12.785,2),
 (12.785,14.313,5),(14.313,15.,22)]
assert all(e==a for (s,e,g),(a,b,q) in zip(BLOCKS,BLOCKS[1:]))
STAMPS=['STEP AND SUSPENSION','PRIMARY ATTACK','BITE AND LATCH','BITE AND EXHAUST','BRACE','IMPACT','FINAL FALL']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rline(d,x,y,z,fill):
    d.line((x,y,z,y),fill=fill,width=2)
    for q in (x,z):d.polygon([(q-5,y),(q,y-5),(q+5,y),(q,y+5)],fill=fill)
def handoff(t):
    return next(i for i,(_,end,_,_)in enumerate(PICKS)if t<end)
def create_panel(s,name,unit,pilot):
    with Image.open(s/(name+'-Reveal.png')) as im:
        assert im.width==im.height and (im.width>=2560 or pilot)
        assert im.width>=1224
        photo=im.convert('RGB').resize((1224,1224),R.LANCZOS)
    art=Image.new('RGB',(WIDTH,HEIGHT),'black')
    art.paste(photo,(0,(HEIGHT-1224)//2))
    d=ImageDraw.Draw(art)
    tone='#e1b663'if unit else '#ec995d'
    track(d,X,102,'RUSMERMAID    /    FACTORY  7B','tag',25,tone,3)
    d.text((X+W,95),'02   /   02'if unit else '01   /   02',font=face('meter',26),fill='#ae9984',anchor='rm')
    track(d,X-4,222,name,'head',117,'#fff2de',-1)
    rline(d,X,259,X+W,'#896340')
    rline(d,X,1128,X+W,'#73553b')
    track(d,X,1185,'ORIGINAL SOUNDS','body',20,'#dbc3a5',2)
    d.text((X+W,1178),'Private fan project   /   Studio timing',font=face('body',21),fill='#ac9681',anchor='rm')
    return art,tone
def wave_at(trackdata,unit,k,tone):
    lo,hi,cue,sounds=PICKS[k]
    if k==0:lo=0.
    a=round((lo+unit*15)*RATE)
    b=round((hi+unit*15)*RATE)
    signal=trackdata[a:b]
    im=Image.new('RGB',(W+2,284),'black')
    d=ImageDraw.Draw(im)
    track(d,0,55,cue,'cue',58,'#ffecd4',.5)
    d.text((W-2,35),STAMPS[k],anchor='rm',font=face('tag',23),fill=tone)
    x0=1;y=166
    for k in range(25):
        x=round(x0+(W-4)*k/24)
        d.line((x,y-86,x,y+86),fill='#251d17' if k%3==0 else '#140f0c')
    mags=levels(signal,220)
    def draw_wave(img,color):
        pens=ImageDraw.Draw(img)
        pens.line((x0,y,x0+W-5,y),fill=color)
        for j,h in enumerate(mags):
            if h<1:continue
            p=x0+4*j
            pens.line((p,y-h,p,y+h),fill=color,width=3)
    draw_wave(im,'#655045')
    lit=im.copy()
    draw_wave(lit,tone)
    return im,lit,a,b

class Print:
    def __init__(self,content,shots,unit,trackdata,pilot):
        self.i=unit
        self.name=NAMES[unit]
        self.art,self.tone=create_panel(shots,self.name,unit,pilot)
        self.cues=[wave_at(trackdata,unit,k,self.tone)for k in range(len(PICKS))]
        folder=content/'Sprites/devourer'
        path=folder/(REEL[unit]+'.def')
        pal,poses=defio.read(path)
        self.py={}
        for (g,k),(nm,data) in poses.items():
            tile=defio.rgba(pal,data)
            assert tile.size==(450,400)
            self.py.setdefault(g,[]).append(tile)
        self.purge=[]
        spec=json.loads((folder/'Purge.json').read_text())
        for png in spec['sequences'][0]['frames']:
            with Image.open(folder/'Purge'/png)as jet:self.purge.append(jet.convert('RGBA'))
        for g in {abs(g)for s,t,g in BLOCKS}:
            for k,im in enumerate(self.py[g]):
                box=im.getbbox()
                assert box and all(a>=b for a,b in zip(box[:2],WINDOW[:2])) and all(a<=b for a,b in zip(box[2:],WINDOW[2:])),(self.name,g,k,box)
        # Neutral local backlight for the pixel motion study.
        w,h=ZOOM[0]//S,ZOOM[1]//S
        y,x=np.indices((h,w),dtype=float)
        fog=np.exp(-((x-w*.5)/(w*.323))**2-((y-112.)/83.)**2)
        edge=np.minimum(np.minimum(x,w-1-x)/16,np.minimum(y,h-1-y)/11)
        fog*=np.clip(edge,0,1)
        base=fog[:,:,None]*np.array([87.,79.,69.])[None,None,:]
        self.foil=Image.fromarray(np.uint8(base))
        self.metadata=dict(def_sha256=sha(path),source_still=sha(shots/(self.name+'-Reveal.png')),unit=self.name,sequence=[])
    @functools.lru_cache(maxsize=192)
    def pixel(self,g,f,j):
        art=self.py[g][f].copy()
        if j>=0:art.alpha_composite(self.purge[j],(218-64,225-36))
        plate=self.foil.copy()
        cell=art.crop(WINDOW)
        plate.paste(cell,(0,0),cell)
        return plate.resize(ZOOM,R.NEAREST)
    def present(self,tick):
        t=tick/FPS
        k=handoff(t)
        start,end,g=next(i for i in BLOCKS if i[0]<=t<i[1])
        q=abs(g)
        n=len(self.py[q]);p=(t-start)/(end-start)
        f=(int((t-start)*14)%n if q==2 else min(n-1,int(n*p)))
        j=min(len(self.purge)-1,int(p*n*1.45))if g<0 else -1
        self.metadata['sequence'].append([tick,k,g,f,j])
        canvas=self.art.copy()
        canvas.paste(self.pixel(q,f,j),(X+(W-ZOOM[0])//2,Y-ZOOM[1]//2+8))
        bar,played,a,b=self.cues[k]
        sample=round((t+15*self.i)*RATE)
        x=max(0,min(W-1,round((W-1)*(sample-a)/(b-a))))
        wave=bar.copy();wave.paste(played.crop((0,0,x,bar.height)),(0,0))
        ImageDraw.Draw(wave).line((x,80,x,252),fill='#fdf2df',width=3)
        canvas.paste(wave,(X,836))
        txt=ImageDraw.Draw(canvas)
        txt.text((X,786),f'{k+1:02d}   /   07',font=face('meter',24),fill='#bea589',anchor='lm')
        txt.text((X+W,786),'SPRITE   3×',font=face('tag',21),fill='#cfbca1',anchor='rm')
        return canvas
def main():
    cmd=argparse.ArgumentParser(description=__doc__)
    for key in ('content','studio','out'):cmd.add_argument(key,type=Path)
    cmd.add_argument('--film',action='store_true')
    cmd.add_argument('--pilot',action='store_true')
    args=cmd.parse_args()
    out=args.out
    out.mkdir(exist_ok=True,parents=True)
    music,stream=arrange(args.content/'Sounds/devourer',out)
    if args.film:
        folder=out/'Gantry-Sounds.mp4'
        ff=['ffmpeg','-nostdin','-loglevel','error','-n','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{WIDTH}x{HEIGHT}','-framerate',str(FPS),'-i','pipe:0','-i',str(music),
        '-c:v','libx264','-preset','fast','-crf','13','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','44100','-movflags','+faststart',str(folder)]
        writer=subprocess.Popen(ff,stdin=subprocess.PIPE)
    chapters=[]
    for q in (0,1):
        subject=Print(args.content,args.studio,q,stream,args.pilot)
        check=[42,137,193,271,325,359,406]
        for t in (range(450)if args.film else check):
            frame=subject.present(t)
            if t in check:frame.save(out/(subject.name+'-'+str(handoff(t/FPS))+'.png'),compress_level=2)
            if args.film:writer.stdin.write(frame.tobytes())
        chapters.append(subject.metadata)
        print('PASS',subject.name,len(subject.metadata['sequence']),'studio times',flush=True)
        subject.pixel.cache_clear()
        del subject
    if args.film:
        writer.stdin.close()
        if writer.wait()!=0:raise RuntimeError('ffmpeg')
    log=dict(actors=chapters,source=sha(music),fps=FPS,raster=[WIDTH,HEIGHT],pilot=args.pilot,render=args.film)
    (out/'Soundstage.json').write_text(json.dumps(log,indent=1)+'\n')
if __name__=='__main__':main()
