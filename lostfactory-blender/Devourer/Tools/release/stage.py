"""Combine the combat overlay, the two creatures' renders and the workshop.

Give the combat directory (lostfactory with mod.json), the directory that game.py
populated (lostfactory), the root produced by compile_art.py (Sprites & manifests),
and a new directory called lostfactory. No in-place modifications or symlinks.
An installed copy is also a valid base for an art rebuild.
"""
import argparse,sys,shutil
from pathlib import Path
import package as spec
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'works'))
from game import config

def category(name):
    if name.startswith((spec.A+'works/',spec.F,spec.BORDER)) or name==spec.C+'works.json':
        return 'building'
    if name.startswith(spec.A) and (name.endswith('.def') or
             name in {spec.A+'A'+stem+s+'.png' for stem in spec.UNITART for s in ('L','R')}):
        return 'unit'
    return 'core'

def assemble(base,building,creatures,out,study=False):
    assert out.name=='lostfactory' and not out.exists()
    assert not any(p.resolve() in out.resolve().parents for p in (base,building,creatures))
    paths=sorted(set(spec.expected())|spec.ADDITIONAL)
    kinds=spec.Counter(category(k) for k in paths)
    assert kinds=={'core':131,'building':13,'unit':8}
    files={}
    for k in paths:
        source=category(k)
        f={'core':base/k,'building':building/k,
           'unit':(base/k if study else creatures/k[len('Content/'):])}[source]
        assert f.is_file() and not f.is_symlink(),str(f)
        if not study and source=='unit' and f.suffix=='.def':
            receipt=spec.jsonfile(creatures/'manifests'/(f.stem+'.json'))
            assert receipt['draft'] is False and receipt['definition']==f.name
            assert receipt['def_sha256']==spec.sha(f.read_bytes())
        files[k]=f
    out.mkdir(parents=True)
    for k,f in files.items():
        (out/k).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(f,out/k)
    config(out)
    for k,f in files.items():
        if k not in ('mod.json',spec.C+'english.json',spec.C+'russian.json',spec.C+'works.json'):
            assert f.read_bytes()==(out/k).read_bytes(),k
    print('Merged',dict(kinds),'files',flush=True)
    if study:
        print('STUDY ONLY',len(spec.inventory(out)),spec.settings(out))
    else:
        spec.verify(out)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('base','building','creatures','out'):p.add_argument(k,type=Path)
    p.add_argument('--study',action='store_true',help='diagnose an incomplete private fixture. Never package a study')
    assemble(**vars(p.parse_args()))
