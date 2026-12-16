"""Package editable RGBA plates. Five untrimmed 8x exposures are retained
for the hall, campaign and flagport graphics. Motion is stored immediately
after the same Lanczos reduction used by game.py, before sharpening, steam,
palette fitting or contact shadows. This route is verified against the full
render path. Apply --sign after intentionally painting on a compact plate.
"""
from pathlib import Path
import sys,argparse,json,hashlib,shutil
from PIL import Image
from game import read,put,HALL_POSE
TAGS={'Gantry-Town':30,'Gantry-Up-Town':30,'Gantry-Map':25}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sign(file):
    meta=file.with_suffix('.json')
    rec=json.loads(meta.read_text())
    assert rec['stage']=='before grade'
    image=Image.open(file)
    assert tuple(rec['size'])==image.size and image.mode=='RGBA'
    rec.update(sha256=sha(file),bounds=image.getbbox(),edited=True)
    put(meta,rec)
    print(file.name,rec['sha256'])
def copy(a,b):
    if not b.is_file() or sha(b)!=sha(a):shutil.copyfile(a,b)
def pack(source,out,partial=False):
    assert source.resolve()!=out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    ledger={}
    digest={}
    for tag,n in TAGS.items():
        first,info=read(source,tag,True)
        for ext in ('.png','.json')+(('.shadow.png',) if tag=='Gantry-Map'else()):
            dest=out/(tag+ext);copy(source/dest.name,dest)
            digest[dest.name]=sha(dest)
        size=tuple(info['size'])
        plates=Path('plates')/tag
        (out/plates).mkdir(exist_ok=True,parents=True)
        ledger[tag]=[]
        for j in range(n):
            file=plates/('%02d.png'%j)
            src=source/file
            meta=src.with_suffix('.json')
            if partial and not meta.exists():continue
            record=json.loads(meta.read_text())
            assert record['frame']==j and record['pose']==1+30*j/n
            assert record['master_sha256']==info['master_sha256'] and record['sha256']==sha(src)
            if j==HALL_POSE and tag.endswith('-Town'):
                # Preserve this full plate for the separate hall card.
                (out/'hall').mkdir(exist_ok=True)
                for origin in (src,meta):
                    p=out/'hall'/(tag+origin.suffix)
                    copy(origin,p)
                    digest[p.relative_to(out).as_posix()]=sha(p)
            to=out/file
            desc=to.with_suffix('.json')
            if not desc.exists():
                plate=Image.open(src)
                assert plate.mode=='RGBA' and plate.size==first.size
                if j==0:assert first.tobytes()==plate.tobytes()
                art=plate.resize(size,Image.Resampling.LANCZOS)
                art.save(to,compress_level=8)
                data=dict(record,source_size=plate.size,source_sha256=record['sha256'],size=size,
                          bounds=art.getbbox(),stage='before grade',sha256=sha(to))
                put(desc,data)
            saved=json.loads(desc.read_text())
            assert saved['source_sha256']==record['sha256'] and saved['sha256']==sha(to)
            assert not saved.get('edited') and saved['master_sha256']==record['master_sha256']
            ledger[tag].append(j)
            digest[file.as_posix()]=saved['sha256']
        print(tag,len(ledger[tag]),'checked',flush=True)
    if not partial:assert sum(map(len,ledger.values()))==85
    put(out/'Workshop.json',dict(plates=ledger,sha256=digest,complete=all(len(ledger[k])==n for k,n in TAGS.items())))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    q=p.add_subparsers(dest='cmd',required=True)
    a=q.add_parser('pack');a.add_argument('source',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--partial',action='store_true')
    q.add_parser('sign').add_argument('file',type=Path)
    args=vars(p.parse_args());globals()[args.pop('cmd')](**args)
