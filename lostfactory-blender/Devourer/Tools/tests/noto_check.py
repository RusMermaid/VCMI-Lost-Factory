"""Read native-size labels in VCMI's SDL2 TrueType fallback.
Use local copies of the same VCMI font assets and shared libraries. The
glyph masks are generated in memory. This tool exports no font or screenshot.
"""
import ctypes as ct
import functools,hashlib,sys
from pathlib import Path
from PIL import Image
import numpy as np

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

class Surface(ct.Structure):
    _fields_=[('flags',ct.c_uint32),('format',ct.c_void_p),('w',ct.c_int),
              ('h',ct.c_int),('pitch',ct.c_int),('pixels',ct.c_void_p)]
class Label:
    def __init__(self,ttf,pt):
        self.ttf=ttf
        self.pt=pt
        assert sys.byteorder=='little'
        lib=ct.CDLL('libSDL2_ttf-2.0.so.0')
        self.lib=lib
        lib.TTF_OpenFont.argtypes=[ct.c_char_p,ct.c_int]
        lib.TTF_OpenFont.restype=ct.c_void_p
        lib.TTF_SetFontHinting.argtypes=[ct.c_void_p,ct.c_int]
        lib.TTF_SetFontHinting.restype=None
        lib.TTF_CloseFont.argtypes=[ct.c_void_p]
        lib.TTF_CloseFont.restype=None
        lib.TTF_RenderUTF8_Blended.argtypes=[ct.c_void_p,ct.c_char_p,ct.c_uint32]
        lib.TTF_RenderUTF8_Blended.restype=ct.POINTER(Surface)
        lib.SDL_FreeSurface.argtypes=[ct.POINTER(Surface)]
        lib.SDL_FreeSurface.restype=None
        assert lib.TTF_Init()==0
        self.font=lib.TTF_OpenFont(bytes(ttf),pt)
        assert self.font
        lib.TTF_SetFontHinting(self.font,2) # TTF_HINTING_MONO
    def close(self):
        if self.font:
            self.lib.TTF_CloseFont(self.font)
            self.lib.TTF_Quit()
            self.font=None
    @functools.lru_cache(maxsize=3000)
    def render(self,word):
        assert isinstance(word,str) and 1<=len(word)<160 and self.font
        buf=self.lib.TTF_RenderUTF8_Blended(self.font,word.encode('utf8'),0xffffffff)
        assert buf
        try:
            q=buf.contents
            assert 0<q.h<80 and 0<q.w<=q.pitch//4<5000
            raw=ct.string_at(q.pixels,q.pitch*q.h)
            return np.frombuffer(raw,'u1').reshape(q.h,q.pitch)[:,3:q.w*4:4].astype('f')/255
        finally:
            self.lib.SDL_FreeSurface(buf)
    def locate(self,screen,word,window):
        """Small search window, normalized match in an antialiased field."""
        glyph=self.render(word)
        h,w=glyph.shape
        left,top,right,bottom=window
        assert 0<=left<right<=screen.shape[1] and 0<=top<bottom<=screen.shape[0]
        assert w<=right-left and h<=bottom-top,(word,h,w,window)
        a=screen[top:bottom,left:right]
        parts=np.lib.stride_tricks.sliding_window_view(a,(h,w))
        a0=glyph-np.mean(glyph)
        center=parts-np.mean(parts,axis=(2,3),keepdims=True)
        scale=np.sqrt(np.sum(center*center,axis=(2,3))*np.sum(a0*a0))
        table=np.sum(a0*center,axis=(2,3))/np.maximum(1.e-6,scale)
        y,x=np.unravel_index(np.argmax(table),table.shape)
        return round(float(table[y,x]),5),int(left+x+w),int(top+y)
    def score(self,im,word,r,y):
        arr=self.render(word)
        h,w=arr.shape
        return self.locate(im,word,(r-w,y,r,y+h))[0]
def load(file):
    with Image.open(file)as photo:
        assert photo.size==(800,600)
        return np.asarray(photo.convert('L')).astype('f')


class Register:
    """Right-aligned numeric values. Include the unprinted left margin so an
    accidental suffix hit cannot identify 19 as 9. The best candidate and
    its next best neighbour must be measurably different.
    """
    def __init__(self,font,words,width):
        self.words=words
        self.width=width
        self.font=font
        planes=[]
        for s in words:
            p=font.render(str(s))
            assert width>=p.shape[1]
            a=np.pad(p,((0,0),(width-p.shape[1],0)))
            v=a.ravel()-np.mean(a)
            planes.append(v/np.linalg.norm(v))
        self.glyphs=np.stack(planes)
    def read(self,img,r,y,min_score=.93,margin=.025):
        w=self.width
        h=self.glyphs.shape[1]//w
        raw=img[y:y+h,r-w:r].ravel()
        v=raw-np.mean(raw)
        score=self.glyphs@(v/max(1.e-6,np.linalg.norm(v)))
        a,b=map(int,np.argsort(-score)[:2])
        result=self.words[a],round(float(score[a]),5),round(float(score[a]-score[b]),5)
        assert score[a]>=min_score and score[a]-score[b]>=margin,(r,y,result,self.words[b])
        return result
