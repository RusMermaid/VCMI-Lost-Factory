"""Match actual unscaled battle sprites in private screenshots or lossless video.

A row of 8 opaque palette indices nominates the pose and translation. A second
test checks all visible opaque RGB values at that translation. Neither a moving
selection outline nor nearby HP digits can count as an animated creature.
Excluded areas and ambiguous cels stay visible in the resulting statistics.

The program reads a game-ready DEF. It never needs a copy of a retail asset
or connects to the client. Use only captures made with the same installed DEF.
"""
from pathlib import Path
from collections import defaultdict,Counter
import argparse,sys,subprocess,hashlib,json,statistics,re
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
import defio

def runs(a):
    assert a.dtype==np.uint8 and a.flags.c_contiguous and a.ndim==2
    return np.ndarray((a.shape[0],a.shape[1]-7),dtype='<u8',buffer=a,strides=a.strides)

def picture(path):
    if path.suffix.lower()=='.png':
        rgb=np.array(Image.open(path).convert('RGB'),dtype=np.uint32)
        yield 0,(rgb[:,:,0]<<16)|(rgb[:,:,1]<<8)|rgb[:,:,2]
        return
    cmd=['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries','stream=width,height:packet=pts_time','-of','json',str(path)]
    info=json.loads(subprocess.check_output(cmd))
    w,h=[info['streams'][0][k] for k in ('width','height')]
    pts=sorted(round(float(d['pts_time'])*1000) for d in info['packets'])
    assert w<=4096 and h<=2160 and w>200 and h>=180 and pts
    cmd=['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(path),'-an','-vf','settb=1/1000,setpts=N*40','-enc_time_base','1:1000','-fps_mode','passthrough','-pix_fmt','bgr0','-threads','1','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE)as f:
        for i,stamp in enumerate(pts):
            b=f.stdout.read(w*h*4)
            assert len(b)==w*h*4,'incomplete frame'
            yield stamp-pts[0],np.frombuffer(b,'<u4').reshape(h,w)&0xffffff
        assert not f.stdout.read(1) and f.wait()==0

class Matcher:
    def __init__(self,path,both=True):
        self.hash=hashlib.sha256(path.read_bytes()).hexdigest()
        pal,cels=defio.read(path)
        pal=np.frombuffer(pal,'u1').reshape(256,3).astype('u4')
        code=(pal[:,0]<<16)|(pal[:,1]<<8)|pal[:,2]
        self.lookup=np.zeros(1<<24,'u1')
        self.lookup[code[8:]]=np.arange(8,256,dtype='u1')
        self.all=[]
        self.patterns=defaultdict(list)
        self.unique={}
        rng=np.random.default_rng(85386)
        for (g,i),(name,indices)in sorted(cels.items()):
            for view in (1,-1) if both else (1,):
                plane=np.ascontiguousarray(self.lookup[code[indices[:,::view]]])
                plane[indices[:,::view]<8]=0
                digest=hashlib.sha256(plane.tobytes()).digest()
                tag=(int(g),int(i))
                if digest in self.unique:
                    self.all[self.unique[digest]][0].append(tag)
                    continue
                k=len(self.all)
                self.unique[digest]=k
                ys,xs=np.nonzero(plane)
                self.all.append(([tag],view,ys,xs,plane[ys,xs]))
                b=runs(plane)
                # Delete words containing any transparent pixel. The eight
                # comparisons are explicit to avoid unsigned carry tricks.
                ok=plane[:,7:]>0
                for off in range(7):ok&=plane[:,off:off+b.shape[1]]>0
                y,x=np.nonzero(ok)
                vv=b[y,x]
                keys,first,cnt=np.unique(vv,return_index=True,return_counts=True)
                good=first[cnt==1]
                assert len(good)>=12
                for j in rng.choice(good,min(len(good),48),replace=False):
                    self.patterns[int(vv[j])].append((k,int(y[j]),int(x[j])))
        # Avoid words common to numerous cels.
        self.patterns={p:c for p,c in self.patterns.items()if len(c)<=12}
        assert len(self.patterns)>50
    def find(self,rgb,limit=.8,minimum=1250):
        h,w=rgb.shape
        plane=self.lookup[rgb]
        b=runs(plane)
        ok=plane[:,7:]>0
        np.logical_and(ok,plane[:,:-7]>0,out=ok)
        np.logical_and(ok,plane[:,3:w-4]>0,out=ok)
        ys,xs=np.nonzero(ok)
        counts=Counter()
        table=self.patterns
        for key,row,col in zip(b[ys,xs].tolist(),ys.tolist(),xs.tolist()):
            for k,y,x in table.get(key,()):
                counts[k,row-y,col-x]+=1
        accepted=[]
        for (k,y,x),support in counts.most_common(48):
            if support<5:break
            labels,view,yy,xx,indices=self.all[k]
            ax=x+xx
            ay=y+yy
            good=(ax>=0)&(ay>=0)&(ax<w)&(ay<h)
            samples=int(good.sum())
            if samples<minimum:continue
            matched=int((plane[ay[good],ax[good]]==indices[good]).sum())
            score=matched/samples
            if score<limit:continue
            cx,cy=x+225,y+200
            if any(abs(c['x']-x)<=16 and abs(c['y']-y)<=16 for c in accepted):continue
            accepted.append(dict(cels=labels,view=view,x=x,y=y,exact=matched,samples=samples,pixels=len(yy),anchors=support))
        return accepted

def summary(report,file):
    hits=[r for r in report['frames']if r['hits']]
    groups=defaultdict(set)
    unique=defaultdict(set)
    pixels=[]
    for f in hits:
        for hit in f['hits']:
            pixels.append(hit['exact']/hit['samples'])
            for g,c in hit['cels']:
                groups[g].add(c)
                if len(hit['cels'])==1:unique[g].add(c)
    out=dict(frames=len(report['frames']),matched=len(hits),median=round(statistics.median(pixels),6)if pixels else 0,
             groups={str(k):sorted(v)for k,v in sorted(groups.items())},
             unambiguous={str(k):sorted(v)for k,v in sorted(unique.items())})
    report['summary']=out
    print(file.name,'matches',len(hits),'/',len(report['frames']),'median',out['median'],'unique',
          ' '.join('%s=%s'%(k,len(v)) for k,v in out['unambiguous'].items()),flush=True)
    assert hits,'No exact sprite placement above cutoff'

def scan(matcher,file,a):
    report={'def':matcher.hash,'capture':hashlib.sha256(file.read_bytes()).hexdigest(),'frames':[]}
    previous=None
    for i,(t,rgb)in enumerate(picture(file)):
        if i%a.every:continue
        if previous is None or not np.array_equal(previous,rgb):
            hits=matcher.find(rgb,a.threshold,a.minimum)
        previous=rgb
        report['frames'].append(dict(frame=i,ms=t,hits=hits))
    if a.save:
        a.save.mkdir(parents=True,exist_ok=True)
    try:
        summary(report,file)
    finally:
        if a.save:
            (a.save/(file.stem+'-'+a.source.stem+'.json')).write_text(json.dumps(report,separators=(',',':'))+'\n')
    if a.require:
        missing=[g for g in a.require if str(g)not in report['summary']['unambiguous']]
        assert not missing,missing

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('captures',type=Path,nargs='+')
    p.add_argument('--save',type=Path)
    p.add_argument('--minimum',type=int,default=1250)
    p.add_argument('--threshold',type=float,default=.81)
    p.add_argument('--every',type=int,default=1)
    p.add_argument('--right-only',action='store_true')
    p.add_argument('--require',type=int,nargs='+')
    a=p.parse_args()
    matcher=Matcher(a.source,not a.right_only)
    for file in a.captures:scan(matcher,file,a)
if __name__=='__main__':main()
