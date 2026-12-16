"""Compare extracts from the pinned VCMI CDefFile and BitmapHandler with source art."""
import argparse,sys,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
from defio import read,sha
def match(src,decoder,manifests=None,draft=False):
    decoded={}
    for file in sorted(decoder.glob('*.bin')):
        stem,g,i=file.stem.split('.')
        if stem not in decoded:
            path=src/(stem+'.def')
            if len(stem)==4:path=src/'FX'/path.name
            if stem.startswith('AVGDREAD'):path=src.parent/'hota'/'factory'/'mapObjects'/'dwellings'/'AVGdread.def'
            if stem=='FLAGFAC8':path=src.parent/'hota/factory/mapObjects/dwellings/flagport/flagfac8.def'
            if stem.startswith('GANTRY'):path=src/'works'/('Gantry-Up.def' if '-UP' in stem else 'Gantry.def')
            sig=tuple(np.frombuffer(path.read_bytes()[:12],'<u4'))
            decoded[stem]=read(path,signature=sig)
            if manifests and (manifests/(stem+'.json')).exists():
                manifest=json.loads((manifests/(stem+'.json')).read_text())
                assert manifest['draft']==draft and sha(path.read_bytes())==manifest['def_sha256'],stem
        p,d=decoded[stem]
        name,indices=d.pop((int(g),int(i)))
        assert file.read_bytes()==p+indices.tobytes(),file
    for stem,(p,d) in decoded.items():
        assert not d,(stem,'missing engine-decoded frames')
    assert {'DEVOUR','COPJAW','ADEVOUR','ACOPJAW'}<=decoded.keys()
    for file in sorted(decoder.glob('*.rgba')):
        folder=src/'works'if file.stem.startswith('Gantry')else src
        original=Image.open(folder/(file.stem+'.png')).convert('RGBA')
        a=np.asarray(original)
        b=np.frombuffer(file.read_bytes(),np.uint8).reshape(a.shape)
        assert (a[:,:,3]==b[:,:,3]).all(),file
        assert (a[a[:,:,3]>0]==b[b[:,:,3]>0]).all(),file
    print('PASS all %s DEF frames (indices and palette)'%len(list(decoder.glob('*.bin'))))
    print('PASS all %s PNGs (alpha, visible RGB)'%len(list(decoder.glob('*.rgba'))))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src',type=Path);p.add_argument('decoder',type=Path);p.add_argument('--manifests',type=Path)
    p.add_argument('--draft',action='store_true')
    match(**vars(p.parse_args()))
