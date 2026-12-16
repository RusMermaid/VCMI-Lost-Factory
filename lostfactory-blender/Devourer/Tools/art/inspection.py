"""Two unscaled studio poses at a shared frame in the film edit.
Use the original Cycles frame folders and the caches made by film.py.
"""
from pathlib import Path
from argparse import ArgumentParser
from PIL import Image
from film import compose, schedule, SIZE

def pair(opt):
    poses={n:phase % 20 for n,phase in schedule()[0]}
    if opt.frame not in poses:
        raise ValueError('Choose a Blender frame used by the workshop film.')
    out=Image.new('RGB',(2*SIZE,SIZE))
    for i,k in enumerate(('Devourer','Copperjaw')):
        im=compose(opt,k,opt.frame,poses[opt.frame])
        assert im.size==(SIZE,SIZE) and im.mode=='RGB'
        out.paste(im,(i*SIZE,0))
        assert out.crop((i*SIZE,0,(i+1)*SIZE,SIZE)).tobytes()==im.tobytes()
    opt.out.parent.mkdir(parents=True,exist_ok=True)
    out.save(opt.out,compress_level=6)
    print(opt.frame,out.size,opt.out.name)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ['src','cache','out']:p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--frame',type=int,default=174)
    pair(p.parse_args())
