"""Measure a release-only effect in an actual VCMI window recording.

The cast and release have overlapping frontal poses. First select a comparison
frame by the upper chassis (out of range of the tested effect). Then try to
predict the new knee-level pixels using that frame and each native RGBA cel.
No validation frames are painted into the video or the game.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image

def read(movie,x,y):
    # 128 by 120 covers the complete 128 by 72 effect plus 48 rows above.
    offset=(x-64,y-84)
    assert min(offset)>=0
    cmd=['ffmpeg','-v','error','-threads','1','-i',str(movie),'-vf',f'fps=30,crop=128:120:{offset[0]}:{offset[1]}','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1']
    return np.frombuffer(subprocess.check_output(cmd),'u1').reshape(-1,120,128,3)

def shots(root):
    cfg=json.loads((root/'Purge.json').read_text())
    names=cfg['sequences'][0]['frames']
    active=[]
    for i,name in enumerate(names):
        img=np.array(Image.open(root/'Purge'/name).convert('RGBA'),dtype='f')
        if img[:,:,3].max()<80:continue
        j,k=np.where(img[:,:,3]>=50)
        if len(j)<16:continue
        rgb=img[j,k,:3]
        a=img[j,k,3,None]/255.
        active.append((i,48+j,k,rgb,a))
    return active

def measure(images,begin,end,control,fx,dx=0,dy=0):
    # Avoid both the enemy and selection highlights on neighbouring tiles.
    # Each reference is an in-battle recording of the same creature and terrain.
    upper=images[:,13:72:2,23:104:2,:].astype('i2')
    refs=np.arange(0,min(control,len(images)))
    observed=[]
    for k in range(begin,min(end,len(images))):
        ref=int(refs[np.argmin(np.abs(upper[refs]-upper[k]).mean(axis=(1,2,3)))])
        def rank(item):
            frame,y,x,col,a=item
            ground=images[ref,y+dy,x+dx,:].astype('f')
            target=images[k,y+dy,x+dx,:].astype('f')
            predicted=ground+(col-ground)*a
            before=np.abs(ground-target).mean(axis=1)
            after=np.abs(predicted-target).mean(axis=1)
            valid=(after<9)&(before>15)&(after<before*.36)
            # The hit count must include many RGB matches from both jets.
            return (int(valid.sum()),frame,int((valid & (x<64)).sum()),int((valid & (x>=64)).sum()),len(x))
        matches,f,left,right,total=max(map(rank,fx))
        observed.append((matches,k,ref,f,left,right,total))
    return observed
def inspect(p):
    x,y=p.at
    sequence=shots(p.effects)
    frames=read(p.movie,x,y)
    rows=measure(frames,round(30*p.start),round(30*p.end),round(30*p.control),sequence)
    best=max(rows)
    q,k,r,f,l,h,n=best
    print('Screen',p.movie.name,'SHA-256',hashlib.sha256(p.movie.read_bytes()).hexdigest())
    print('Native effect centered on',x,y,'with release search from',p.start,'to',p.end,'seconds')
    if p.align:
        # Optional diagnostic. The final measurement uses fixed tile coordinates.
        trial=[(max(measure(frames,k-1,k+2,round(30*p.control),sequence,u,v))[0],u,v) for u in range(-3,4) for v in range(-4,5)]
        print('Best offset',max(trial),'zero',q)
    changes={}
    for count,t,ref,j,a,b,n in rows:
        if count<20 or min(a,b)<5:continue
        changes[j]=max(changes.get(j,(0,)),(count,t,ref,j,a,b,n))
    for j in sorted(changes):
        count,t,ref,j,a,b,n=changes[j]
        print('%6.3f s minus reference %.3f s. Cel %02d  RGB fits %3d (left %3d, right %3d) of %3d'%(t/30,ref/30,j,count,a,b,n))
    print('Best frame',k,'reference',r,'effect',f,'matches',q,'of',best[-1])
    if p.inspect:
        tiles=[Image.fromarray(frames[t]) for t in [r,k]]
        proof=Image.new('RGB',(256,120),'#1c1916')
        for i,im in enumerate(tiles):proof.paste(im,(128*i,0))
        proof.resize((1024,480),Image.Resampling.NEAREST).save(p.inspect)
    if not p.align:
        assert len(changes)>=3 and q>60 and min(l,h)>12,'insufficient matches'
        print('PASS. Both jets match the release cels at the caster.')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for name in ['movie','effects']:a.add_argument(name,type=Path)
    a.add_argument('--at',type=int,nargs=2,required=True)
    for name in ['start','end','control']:a.add_argument('--'+name,type=float,required=True)
    a.add_argument('--inspect',type=Path)
    a.add_argument('--align',action='store_true')
    inspect(a.parse_args())
