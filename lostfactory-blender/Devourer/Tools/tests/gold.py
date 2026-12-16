"""Verify the register in finished DEFs and test the two metal/slime silhouettes.

Pass --control with a privately decoded Juggernaut RGBA reference to verify the
32 gold RGB triplets. Pass --bronze with the private Automaton and Dreadnought plates to test all 27 copper swatches. This verifier writes only counts and hashes to standard output.
"""
import sys,json,argparse,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
import defio,swatch
def check(control,bronze):
    register=[tuple(map(int,q)) for q in swatch.GOLD]
    assert len(set(register))==32
    print('Gold register',hashlib.sha256(swatch.GOLD.tobytes()).hexdigest())
    print('Copper register',hashlib.sha256(swatch.COPPER.tobytes()).hexdigest())
    if bronze:
        coverage=np.zeros(len(swatch.COPPER),dtype='int64')
        for path in bronze:
            p=np.array(Image.open(path).convert('RGBA'))
            whole=p[p[...,3]==255,:3]
            n=np.array([np.count_nonzero((whole==q).all(axis=-1))for q in swatch.COPPER])
            print('  copper',path.name,int(np.count_nonzero(n)),'swatches,',int(n.sum()),'samples')
            coverage+=n
        assert np.all(coverage>0)
        print('PASS reference 27/27 copper triplets')
    if not control:return
    p=np.array(Image.open(control).convert('RGBA'))
    whole=p[p[...,3]==255,:3]
    n=[np.count_nonzero((whole==q).all(axis=-1))for q in register]
    assert min(n)>0
    print('PASS reference',control.name,'32/32 RGB triplets,',sum(n),'opaque samples')
def count(folder,atlas,stem,draft):
    data=json.loads((atlas/(stem+'.json')).read_text())
    assert draft or not data['draft']
    path=folder/data['definition']
    assert defio.sha(path.read_bytes())==data['def_sha256']
    pal,frames=defio.read(path,tuple(data['signature']))
    swatch.embedded(pal)
    rgb=np.frombuffer(pal,'u1').reshape(256,3).astype(int)
    r,g,b=rgb.T
    # Slime is lime-to-olive. Exclude the eight control indices, neutral
    # reflections, steel-blue highlights and intervals close to grey.
    lime=(g>r+2)&(g>b+28)&(r>b+7)&(g>56)&(np.arange(256)>=8)
    use=np.zeros(256,dtype='int64')
    results=[]
    for line in data['frames']:
        idx=frames[line['group'],line['cel']][1]
        n=np.bincount(idx.ravel(),minlength=256)
        use+=n
        assert n[8:].sum()==line['pixels']
        mapped=n[8:40].sum()
        assert mapped>=line['gold_pixels']>0,(stem,line['frame'],mapped,line['gold_pixels'])
        bronze=n[40:67].sum()
        assert bronze>=line['copper_pixels']>0,(stem,line['frame'],bronze,line['copper_pixels'])
        results.append([line['frame'],n[8:].sum(),line['gold_pixels'],mapped,n[lime].sum(),line['copper_pixels'],bronze])
    actual=np.asarray(results)
    counts=actual[:,4]
    n=np.count_nonzero(use[8:40])
    nc=np.count_nonzero(use[40:67])
    assert n>=24 and nc>=20,(stem,n,nc)
    if data['unit']=='Copperjaw':
        assert counts.max()==0,(stem,counts.max(),rgb[lime&(use>0)])
    else:
        assert counts.max()>0 and (counts/actual[:,1]).max()<.25
    print('PASS',stem,len(frames),'frames, 32+27 exact indexed swatches,',n,'gold,',nc,'copper used')
    print('  frame 1 counts [frame, body, gold coverage, register, lime, copper coverage, register]',actual[actual[:,0]==1][0].tolist())
    print('  ALL frames, opaque gold coverage',int(actual[:,2].sum()),'copper',int(actual[:,5].sum()),'lime range',int(counts.min()),int(counts.max()))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--control',type=Path)
    p.add_argument('--bronze',type=Path,nargs='+')
    p.add_argument('--sprites',type=Path)
    p.add_argument('--manifest',type=Path)
    p.add_argument('--draft',action='store_true')
    p.add_argument('--stems',nargs='+',default=['DEVOUR','COPJAW','ADEVOUR','ACOPJAW'])
    o=p.parse_args()
    check(o.control,o.bronze)
    if o.sprites:
        assert o.manifest
        for s in o.stems:count(o.sprites,o.manifest,s,o.draft)
