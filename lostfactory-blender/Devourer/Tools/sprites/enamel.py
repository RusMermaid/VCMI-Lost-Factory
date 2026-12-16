"""Paint the native 51-pixel Factory medallions after resolving their
original Cycles reliefs. All marks are defined on the native grid.
"""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
from medals import place,stock,plates
from resolve import u8
import argparse,json,numpy as np,hashlib
def c(v):return np.array(tuple(bytes.fromhex(v)),dtype='f')
gold=[c(s['srgb'])for s in json.loads((Path(__file__).resolve().parents[1]/'blender/gold.json').read_text())]
silver=[c(s) for s in '150e0c 221e1e 3f3d40 645e5e 7a7b80 9497a1 bcbec7 edeff5 ffffff'.split()]
def native(tile,k):
    t=np.array(tile,dtype='f')
    base=stock()
    y,x=np.indices((51,51))
    hit=np.max(np.abs(t-base),axis=-1)
    # Hold the parchment exactly at the four edges.
    coverage=np.clip((hit-8.)/27.,0.,1.)
    coverage[(x<2)|(x>48)|(y<2)|(y>48)]=0
    blade=t-gaussian_filter(t,(.671,.671,0.))
    t+=(.43*coverage[:,:,None])*blade
    def point(i,j,color,weight=1.):
        if isinstance(color,str):color=c(color)
        t[j,i]=t[j,i]*(1-weight)+weight*color
    def marks(colour,pts,w=1.):
        for i,j in pts:point(i,j,colour,w)
    if k in ('MawBase','MawGilt'):
        rich=k=='MawGilt'
        # Keep the circular lens and the dark gasket legible against the shell.
        palette={'w':'fffbee','g':'ffce70','r':'e86b18','l':'ff9438','b':'392115','k':'1e140c','c':'835032',
                 's':'ffed9c' if rich else 'c0bdc5','d':'705833' if rich else '646168','m':'1a140c'}
        iris=['  dssdd ',' dbkkmcd','smcrlbkd','dkgggrbd','dkwwglkd','dkclrbmc',' dmkbbc ','  mddd  ']
        for j,line in enumerate(iris):
            for i,a in enumerate(line):
                if a!=' ':point(i+19,j+5,palette[a],.84 if j not in (0,7)else .61)
        # Front bevels on the four silhouette teeth and the two inner teeth.
        # Different metals for alternating teeth. Do not draw additional teeth.
        teeth=[[(30,15),(31,16),(32,17)],[(36,12),(36,13),(37,14),(38,16)],[(40,11),(41,12),(42,13)],[(43,12),(44,13),(45,15)],
               [(37,35),(36,36),(36,37)],[(30,34),(29,35),(28,36)],[(24,32),(23,33)]]
        for j,path in enumerate(teeth):
            metal=gold if rich or j in (0,2,5) else silver
            for i,(xx,yy)in enumerate(path):
                pick=[-2,-4,-6,-13] if metal is gold else [-1,-2,-3,-4]
                point(xx,yy,metal[pick[i%4]],.58)
        if rich:
            # Deep sight glass and ember behind the bite. The edge remains black.
            marks('ff8a21',[(19,25),(20,25),(21,24)],.74)
            marks('442315',[(21,26),(23,25),(24,23)],.54)
            marks(gold[-6],[(14,10),(15,9),(26,4),(28,4)],.79)
        else:
            marks('eb9554',[(27,6),(30,6),(34,8)],.62)
            marks(silver[6],[(12,23),(10,25),(20,32),(15,20)],.63)
        # Semicircular oil channel and a single bright hinge corner.
        hinge=gold if rich else silver
        marks(hinge[-2],[(9,26),(10,25)],.53)
        marks(hinge[-3],[(8,26),(7,28),(12,24)],.62)
        marks('110d0d',[(7,29),(11,30),(12,28)],.61)
    elif k=='MineGuard':
        # Foliage traces against the inset sapphire. The top of the relief is
        # clean above the lower eight rows covered by the interface caption.
        rim=((x-24.9)/21.89)**2+((y-23.22)/18.42)**2
        inlay=(rim<.654)&(t[:,:,2]>t[:,:,0]+8)
        t[inlay]=t[inlay]*[.74,.96,1.18]+[0,1.,7.]
        zone=np.clip(1.-abs(rim-.895)/.29,0,1)*(t[:,:,0]>t[:,:,2]+17)
        zone[:5,:]=0;zone[41:,:]=0
        g=np.rint(np.clip((t[:,:,0]*.72+t[:,:,1]*.28)/8.1,0,29)).astype(int)
        t+=zone[:,:,None]*(np.array(gold)[g]-t)*.64
        # Gilt tips, amber reflections within the bevel, and crescent highlights.
        for side in [-1,1]:
            for n,(xx,yy) in enumerate([(3,7),(8,8),(13,11),(17,14),(20,18),(21,22),(21,27),(18,31),(14,35),(10,38)]):
                ix=25+side*xx
                point(ix,yy,gold[27 if n in (0,2,4) else 21],.88 if side<0 else .66)
                point(ix,yy+1,gold[19],.67)
                point(ix-side,yy+1,gold[12],.51)
            for xx,yy in [(6,21),(7,21),(9,23)]:
                point(25+side*xx,yy,'feb15d',.72)
            xx=25+side*8
            marks('120c0b',[(xx,28),(xx+side,29)],.71)
            marks('abbfe6',[(25+side*6,17),(25+side*7,16)],.76)
            marks('a46b40',[(25+side*6,30),(25+side*11,26),(25+side*13,25)],.74)
            marks('e3ce93',[(25+side*6,29),(25+side*12,25)],.64)
        marks('100c09',[(23,26),(24,26),(25,26),(26,26),(27,26),(28,26)],.84)
        marks('eee5c7',[(16,11),(18,10),(20,10),(21,10),(24,10),(33,11)],.59)
        marks('ffef89',[(25,15),(25,16),(25,18),(25,19),(24,21),(26,21),(21,21),(29,21)],.85)
        marks('fffdca',[(25,19),(25,20),(25,21),(24,21),(26,21)],1.)
        marks('ffeabc',[(22,24),(23,24),(27,24)],.71)
        marks('ae6532',[(12,23),(13,22),(15,21),(11,28)],.69)
        # Slightly stronger shadow below the enamel makes the bright centre float.
        j=(y>=27)&(y<=31)&(x>=18)&(x<=31)
        t[j]*=[.83,.842,.927]
    return Image.fromarray(u8(t))
def build(src,ward,dst):
    dst.mkdir(exist_ok=True,parents=True)
    keys=[('Devourer-Bite-170','MawBase'),('Copperjaw-Bite-170','MawGilt'),('MineGuard','MineGuard')]
    sheet=Image.new('RGB',(53*len(keys),106),'#251505')
    for i,(source,name) in enumerate(keys):
        im=Image.open((ward if name=='MineGuard' else src)/(source+'.png'))
        tile=place(im,name=='MawGilt')
        final=native(tile,name)
        out=dst/(name+'.png');final.save(out,optimize=True)
        sheet.paste(tile,(53*i+1,1));sheet.paste(final,(53*i+1,54))
        print(name,hashlib.sha256(out.read_bytes()).hexdigest()[:12],flush=True)
    sheet.save(dst/'compare.png')
    sheet.resize((sheet.width*4,sheet.height*4),Image.Resampling.NEAREST).save(dst/'compare4.png')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('src','ward','dst'):p.add_argument(k,type=Path)
    build(**vars(p.parse_args()))
