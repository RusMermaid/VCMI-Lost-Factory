"""Measure candidate ability strings against the installed TINY bitmap type
and the SDL 2 TrueType fallback. Read in memory only. No glyphs extracted.
"""
from pathlib import Path
import struct,zlib,ctypes as ct,itertools,re,json,argparse
def read_bitmap(source):
    with source.open('rb') as f:
        assert f.read(3)==b'LOD'
        f.seek(8);n=struct.unpack('<I',f.read(4))[0];f.seek(92)
        for _ in range(n):
            name,start,length,_,packed=struct.unpack('<16s4I',f.read(32))
            if name.rstrip(b'\0').lower()!=b'tiny.fnt':continue
            f.seek(start);raw=f.read(packed or length)
            raw=zlib.decompress(raw)if packed else raw
            assert len(raw)==length
            return [sum(struct.unpack_from('<iii',raw,32+12*i))for i in range(256)]
    raise ValueError('No bitmap font')
def make(ttf,font):
    lib=ct.CDLL('libSDL2_ttf-2.0.so.0')
    lib.TTF_OpenFont.argtypes=[ct.c_char_p,ct.c_int];lib.TTF_OpenFont.restype=ct.c_void_p
    lib.TTF_SizeUTF8.argtypes=[ct.c_void_p,ct.c_char_p,ct.POINTER(ct.c_int),ct.POINTER(ct.c_int)]
    assert lib.TTF_Init()==0
    handle=lib.TTF_OpenFont(str(ttf).encode(),9)
    assert handle
    def size(s):
        width=ct.c_int()
        assert lib.TTF_SizeUTF8(handle,s.encode('utf8'),ct.byref(width),None)==0
        return width.value
    def face(s):
        return sum(sum(font[ord(v)]for v in items) if ascii else size(''.join(items))
                   for ascii,items in itertools.groupby(s,lambda q:ord(q)<128))
    return face,size
def split(s,fn,span=137):
    out=[]
    for p in s.split('\n'):
        words=p.split()
        while words:
            row=words.pop(0)
            while words and fn(row+' '+words[0])<=span:
                row+=' '+words.pop(0)
            out.append((row,fn(row)))
    return out
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('bitmap',type=Path)
    parser.add_argument('ttf',type=Path)
    parser.add_argument('config',type=Path)
    parser.add_argument('--samples',nargs='+')
    opts=parser.parse_args()
    fns=make(opts.ttf,read_bitmap(opts.bitmap))
    def read(k):return json.loads((opts.config/(k+'.json')).read_text(encoding='utf8'))
    if opts.samples:
        for line in opts.samples:
            print(line,[f(line)for f in fns])
    else:
        for lang in ('english','russian'):
            tables=read(lang)
            terms={'devouring':tables.get('devourer.script.devouring.description',read('scripts')['devouring']['description'])}
            terms.update({k:v for k,v in tables.items()if k.startswith('devourer.status.')})
            for k,v in terms.items():
                text=v.replace('$'+'{val}','30').replace('{','').replace('}','')
                sizes=[split(text,f) for f in fns]
                print(lang,k,sizes[0],'fallback',[n for w,n in sizes[1]],flush=True)
