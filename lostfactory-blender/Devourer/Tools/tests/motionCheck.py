"""Match actual on-screen VCMI colours to candidate DEF cels.
Uses the same one-pixel frame and an occlusion-tolerant score. A data hit
only identifies a distinct visual pose. Several groups can alias that pose.
"""
from pathlib import Path
import json,numpy as np,subprocess,sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
import defio
from PIL import Image
def base(offset):
    x,y=offset%17,offset//17
    # Unmirrored attacking side, native 800x600. Front cell of a two-cell stack.
    return -189+22*((y+1)%2)+44*x+29-44,-139+42*y
def main(a):
    m=json.loads(a.manifest.read_text())
    p,c=defio.read(a.file)
    assert defio.sha(a.file.read_bytes())==m['def_sha256']
    planes={}
    for r in m['frames']:
        g,i,f=r['group'],r['cel'],r['frame']
        if f not in planes:
            img=np.array(defio.rgba(p,c[(g,i)][1]))
            ys,xs=np.where(img[...,3]==255)
            planes[f]=(ys[::2],xs[::2],img[ys[::2],xs[::2],:3].astype('i2'))
    p0,q0=base(a.hex)
    def score(img,k,dx=0,dy=0):
        y,x,col=planes[k]
        j,i=y+q0+dy,x+p0+dx
        seen=(j>=0)&(j<img.shape[0])&(i>=0)&(i<img.shape[1])
        if seen.sum()<min(len(j)*.5,480):return 0.
        rgb=img[j[seen],i[seen]]
        return float((np.abs(rgb-col[seen]).max(1)<a.tolerance).mean())
    command=['ffmpeg','-v','error','-threads','1','-i',str(a.movie),'-vf','fps=30','-f','rawvideo','-pix_fmt','rgb24','-threads','1','pipe:1']
    proc=subprocess.Popen(command,stdout=subprocess.PIPE)
    frame=0;last=None
    tracks={};dx=dy=0
    while True:
        rgb=proc.stdout.read(800*600*3)
        if not rgb:break
        img=np.frombuffer(rgb,'u1').reshape(600,800,3)
        if not frame:
            q,dx,dy=max((score(img,1,x,y),x,y) for y in range(-15,16) for x in range(-7,8))
            print('Origin from battlefield and residual',p0,q0,dx,dy,'idle similarity',round(q,3))
        result=max((score(img,k,dx,dy),k)for k in planes)
        conf,which=result
        if conf>=a.min:
            tracks[which]=tracks.get(which,0)+1
            if which!=last:print('%.3f s  source %d  fit %.3f'%(frame/30.,which,conf))
            last=which
        frame+=1
    assert proc.wait()==0
    print(frame,'video frames',sorted(tracks.items()))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['file','manifest','movie']:p.add_argument(k,type=Path)
    p.add_argument('--hex',type=int,default=48)
    p.add_argument('--min',type=float,default=.43)
    p.add_argument('--tolerance',type=int,default=18)
    main(p.parse_args())
