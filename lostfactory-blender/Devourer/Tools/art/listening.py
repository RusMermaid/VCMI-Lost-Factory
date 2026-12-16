"""Make a sample reel from the 18 released WAV cues and the two studio renders.
Only original sounds are read. Input never comes from a game capture.
"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from scipy.io import wavfile
import argparse, csv, subprocess, hashlib
from functools import lru_cache

RATE=22050
FPS=24
SHAPE=(1600,900)
NAMES=['Devourer','Copperjaw']
# Seconds relative to the beginning of each 15 second performance. No music.
PICKS=[
 (0.25,3.8,'Walk',[('startMoving',.27),('move',.679),('move',1.454),('move',2.229),('endMoving',2.818)]),
 (3.8,5.4,'Bite',[('attack',.205)]),
 (5.4,7.8,'Devour',[('cast',.249),('latch',1.049)]),
 (7.8,10.2,'Release',[('cast',.249),('release',1.049)]),
 (10.2,11.4,'Defend',[('defend',.187)]),
 (11.4,12.6,'Hit',[('wince',.185)]),
 (12.6,15.,'Collapse',[('killed',.185)])]
def arrange(src,dst):
    unique={}
    music=np.zeros(30*RATE,dtype=np.int32)
    rows=[]
    for i,name in enumerate(NAMES):
        for start,end,cue,voices in PICKS:
            for tag,offset in voices:
                sound=Path(tag+'.wav')
                if tag not in ['latch','release']:sound=Path(name.lower())/sound
                f=src/sound
                rate,y=wavfile.read(f)
                assert rate==RATE and y.dtype=='int16' and y.ndim==1
                pos=round(RATE*(start+offset+i*15))
                assert pos+len(y)<=(end+i*15)*RATE
                music[pos:pos+len(y)]+=y
                unique[sound.as_posix()]=hashlib.sha256(f.read_bytes()).hexdigest()
                rows.append([name,cue,'%0.6f'%(pos/RATE),pos,len(y),sound.as_posix(),unique[sound.as_posix()]])
    assert len(set(unique.values()))==18 and np.max(np.abs(music))<32767
    path=dst/'Gantry-Sounds.wav'
    wavfile.write(path,RATE,np.int16(music))
    with open(dst/'Cue-sheet.csv','w',encoding='utf-8',newline='') as f:
        out=csv.writer(f)
        out.writerow(['Unit','Action','Seconds','First sample','Samples','File','SHA-256'])
        out.writerows(rows)
    print('18 original sounds,',len(rows),'instances, peak',int(np.max(np.abs(music))),'of 32767',flush=True)
    return path, music.astype(float)/32768.
FONT=Path('/usr/share/fonts/truetype/dejavu')
@lru_cache(maxsize=24)
def face(name,size):
    stem={'head':'SerifCondensed','tag':'SansCondensed-Bold','cue':'SerifCondensed-Italic','body':'Sans','meter':'SansMono'}[name]
    return ImageFont.truetype(str(FONT/('DejaVu'+stem+'.ttf')),size=size)
def track(draw,x,y,text,kind,size,tone,add):
    font=face(kind,size)
    for ch in text:
        draw.text((int(round(x)),y),ch,font=font,fill=tone,anchor='ls')
        x+=font.getlength(ch)+add
def artwork(cards,i):
    a=Image.new('RGB',SHAPE,'black')
    img=Image.open(cards/(NAMES[i]+'-Reveal.png')).convert('RGB')
    assert img.width>=1600 and img.height==img.width
    art=img.resize((932,932),Image.Resampling.LANCZOS)
    a.paste(art,(-20,-16))
    pen=ImageDraw.Draw(a)
    wheat='#e9cf87' if i else '#eda06c'
    track(pen,927,190,'GANTRY   /   FACTORY  7B','tag',20,wheat,4)
    track(pen,921,310,NAMES[i],'head',96,'#fff2dc',-2)
    pen.line((926,355,1501,355),fill='#7c583d',width=2)
    for x in [926,1501]:
        pen.polygon([(x-5,355),(x,350),(x+5,355),(x,360)],fill=wheat)
    track(pen,927,692,'ORIGINAL SOUND EFFECTS','body',17,'#dbc5a3',3)
    track(pen,927,733,'RusMermaid   /   Private fan project','body',19,'#ae9983',.6)
    return a
def levels(y,width):
    u=np.array([max(abs(k.min()),abs(k.max())) for k in np.array_split(y,width)])
    return np.rint(75*np.power(u,.663)).astype(int)
def printcue(bg,song,i,k):
    lo,hi,cue,_=PICKS[k]
    samples=song[round((lo+15*i)*RATE):round((hi+15*i)*RATE)]
    bright='#f5cb6b' if i else '#f69c60'
    a=bg.copy()
    pen=ImageDraw.Draw(a)
    track(pen,925,448,cue,'cue',50,'#f5e4d1',.02)
    track(pen,1407,444,'%02d / 07'%(k+1),'meter',20,'#b49e84',0)
    y=545;x0=926
    for j in range(13):
        x=x0+j*48
        pen.line((x,y+78,x,y+82+(4 if j%3==0 else 0)),fill='#84694f',width=1)
    bars=levels(samples,192)
    def wave(dest,color):
        ink=ImageDraw.Draw(dest)
        ink.line((x0,y,x0+575,y),fill=color,width=1)
        for j,h in enumerate(bars):
            if h<1:continue
            px=x0+3*j
            ink.line((px,y-h,px,y+h),fill=color,width=2)
    wave(a,'#715a46')
    b=a.copy();wave(b,bright)
    return a,b
def sample(cues,t):
    unit=min(1,int(t/15.))
    t-=15.*unit
    k=next(k for k,(_,end,_,_) in enumerate(PICKS) if t<end)
    a,b=cues[unit,k];left,right,_,_=PICKS[k]
    q=max(0.,min(1.,(t-left)/(right-left)))
    x=926+round(q*575)
    im=a.copy()
    if x>926:im.paste(b.crop((926,470,x,621)),(926,470))
    ink=ImageDraw.Draw(im)
    ink.line((x,470,x,617),fill='#faf0da',width=2)
    return im
def main():
    p=argparse.ArgumentParser()
    p.add_argument('sounds',type=Path);p.add_argument('cards',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--film',action='store_true')
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    audio,y=arrange(a.sounds,a.out)
    cues={}
    for i in [0,1]:
        bg=artwork(a.cards,i)
        for j in range(7):cues[i,j]=printcue(bg,y,i,j)
    for i in [0,1]:
        sample(cues,6.515+15*i).save(a.out/(NAMES[i]+'-Demo.png'))
    if a.film:
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','1','-f','rawvideo','-vcodec','rawvideo',
             '-s','1600x900','-pixel_format','rgb24','-framerate',str(FPS),'-i','pipe:0','-i',str(audio),
             '-c:v','libx264','-threads','1','-preset','veryfast','-crf','15','-tune','stillimage',
             '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
             '-movflags','+faststart','-c:a','aac','-b:a','168k','-ar','44100',
             '-metadata','title=Gantry sound effects | RusMermaid',str(a.out/'Gantry-Sounds.mp4')]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as handle:
            for j in range(30*FPS):
                handle.stdin.write(sample(cues,(j+.5)/FPS).tobytes())
            handle.stdin.close()
            assert handle.wait()==0
if __name__=='__main__':main()
