"""Private rehearsal of the three Gantry DEFs, one GIF per animation.
The two town layers share one origin and one ground line. Presentation time
is 4.5 seconds per load. The engine drives the real client's timing.
"""
from pathlib import Path
import sys,hashlib,json,argparse
from PIL import Image
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from worksframe import indices,defio

SCENES=(
    ('Gantry','Gantry-Town',(202,189),(10,29),5,30),
    ('Gantry-Up','Gantry-Up-Town',(202,189),(10,10),5,30),
    ('AVGdread','Gantry-Map',(110,110),(7,7),7,25),
)
INK=(31,27,25)
RED=(218,14,19)
def digest(v):return hashlib.sha256(v).hexdigest()
def colours(palette):
    ramp=np.arange(256,dtype='u1').reshape(16,16)
    foreground=defio.rgba(palette,ramp,RED)
    mat=Image.new('RGB',(16,16),INK)
    mat.paste(foreground,(0,0),foreground)
    look=np.array(mat).reshape((256,3))
    assert tuple(look[0])==INK and np.all(look[8:]==palette[8:])
    return look.tobytes()
def sequence(root,dest,stem,title,size,delta,z,n):
    file,=root.rglob(stem+'.def')
    grid,palette=indices(file)
    assert len(grid)==n and len({k.tobytes()for k in grid})==n
    out=dest/(title+'-DEF.gif')
    assert not out.exists()
    w,h=size;cw,ch=grid.shape[2],grid.shape[1]
    x,y=delta
    assert w>=x+cw and h>=y+ch
    ink=colours(palette)
    data=[]
    for cel in grid:
        tile=Image.new('P',size,0)
        tile.paste(Image.frombytes('P',(cw,ch),cel.tobytes()),delta)
        tile.putpalette(ink)
        data.append(tile.resize((w*z,h*z),Image.Resampling.NEAREST))
    ms=4500//n
    assert n*ms==4500 and ms%10==0
    data[0].save(out,format='GIF',save_all=True,append_images=data[1:],loop=0,
                 duration=ms,optimize=False,disposal=1,comment=b'RusMermaid | DEF proof | one load in 4.5 s')
    records=[]
    with Image.open(out)as g:
        assert g.info['loop']==0 and g.n_frames==n and g.size==(w*z,h*z)
        for i,cel in enumerate(grid):
            g.seek(i)
            assert g.info['duration']==ms
            rgb=g.convert('RGB')
            assert rgb.tobytes()==data[i].convert('RGB').tobytes()
            a=np.asarray(rgb)[::z,::z]
            native=Image.new('RGB',(cw,ch),INK)
            source=defio.rgba(palette,cel,RED)
            native.paste(source,(0,0),source)
            assert a[y:y+ch,x:x+cw].tobytes()==native.tobytes()
            records.append(digest(native.tobytes()))
    assert len(set(records))==n
    print('PASS',out.name,n,'exact exposures',w*z,h*z,'duration',ms*n,flush=True)
    return dict(file=file.name,def_sha256=digest(file.read_bytes()),movie=out.name,gif_sha256=digest(out.read_bytes()),
                native=[cw,ch],offset=delta,scale=z,matte=INK,flag=RED,frame_ms=ms,RGB_sha256=records)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('content',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    report=[sequence(args.content,args.output,*v)for v in SCENES]
    with (args.output/'Works-loops.json').open('x',encoding='utf8')as out:
        json.dump(report,out,indent=2)
        out.write('\n')
