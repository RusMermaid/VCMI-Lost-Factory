"""Split our format-1 creature DEFs into indexed PNGs and rebuild them.
Preserve the palette order and original frame size in the sprite editor.
No engine files or existing owner paths are modified by this tool.
"""
import argparse,json,struct
from pathlib import Path
from PIL import Image
import numpy as np
import defio

def export(src,root):
    data=src.read_bytes()
    signature=struct.unpack_from('<3I',data)
    pal,frames=defio.read(src,signature)
    assert pal[:24]==defio.RESERVED
    dst=root/src.stem.lower()
    dst.mkdir(parents=True,exist_ok=False)
    (dst/'palette.act').write_bytes(pal)
    listing=dict(filename=src.name,signature=signature,sha256=defio.sha(data),palette_sha256=defio.sha(pal),frames=[])
    for (group,cel),(name,a) in sorted(frames.items()):
        f=dst/('%02d'%group)/('%03d.png'%cel)
        f.parent.mkdir(exist_ok=True)
        im=Image.fromarray(a)
        im.putpalette(pal)
        assert im.mode=='P'
        transparency=bytes(defio.ALPHA)
        im.save(f,transparency=transparency,compress_level=7)
        listing['frames'].append(dict(group=group,number=cel,pcx=name,
            png=f.relative_to(dst).as_posix(),sha256=defio.sha(a.tobytes())))
    (dst/'index.json').write_text(json.dumps(listing,indent=2)+'\n')
    print('Exported',dst,len(frames),'cels')
    return dst

def assemble(src,out,identical):
    idx=json.loads((src/'index.json').read_text())
    kind,w,h=idx['signature']
    assert Path(idx['filename']).name==idx['filename']
    pal=(src/'palette.act').read_bytes()
    if len(pal)!=768 or pal[:24]!=defio.RESERVED:raise ValueError('Preserve the 256-colour ACT palette and reserved slots 0 through 7.')
    groups={};changes=0
    for row in idx['frames']:
        group,number=row['group'],row['number']
        file=src/('%02d'%group)/('%03d.png'%number)
        assert file.relative_to(src).as_posix()==row['png']
        with Image.open(file)as cel:
            if cel.size!=(w,h) or cel.mode!='P':
                raise ValueError(f'{file} needs {w} by {h} pixels in indexed mode.')
            if bytes(cel.getpalette())!=pal:raise ValueError(f'{file} has a changed palette. Disable palette optimisation and preserve all 256 entries.')
            a=np.asarray(cel).copy()
        assert a.any()
        if kind==67 and np.any(a>=224):raise ValueError(f'{file} uses a reserved owner colour.')
        groups.setdefault(group,[])
        assert len(groups[group])==number
        groups[group].append((row['pcx'],a))
        changes+=int(defio.sha(a.tobytes())!=row['sha256'])
    dest=out/idx['filename'].lower()
    out.mkdir(exist_ok=True,parents=True)
    if dest.exists():raise FileExistsError(f'Use a fresh destination. {dest} already exists.')
    digest=defio.encode(dest,pal,groups,kind)
    reproduced,frames=defio.read(dest,tuple(idx['signature']))
    assert pal==reproduced and len(frames)==len(idx['frames'])
    for g,entries in groups.items():
        for j,(pcx,a) in enumerate(entries):
            q,b=frames[g,j]
            assert pcx==q and (a==b).all()
    if identical:assert idx['sha256']==digest and changes==0
    print('PASS',dest,len(frames),'frames,',changes,'edited, match to original',digest==idx['sha256'],digest)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    subs=p.add_subparsers(required=True,dest='action')
    split=subs.add_parser('export')
    split.add_argument('source',type=Path);split.add_argument('root',type=Path)
    pack=subs.add_parser('build')
    pack.add_argument('source',type=Path);pack.add_argument('root',type=Path)
    pack.add_argument('--unchanged',action='store_true')
    args=p.parse_args()
    if args.action=='export':export(args.source,args.root)
    else:assemble(args.source,args.root,args.unchanged)
