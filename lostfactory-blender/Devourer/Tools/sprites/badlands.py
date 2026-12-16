"""Original 58 × 64 background study for the two recruiting portraits.
A desert smelter at left, two sandstone shelves and a pale morning sky.
"""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from functools import lru_cache
from resolve import smooth,u8
def rgb(h):return np.array(list(bytes.fromhex(h)),np.float32)
@lru_cache(maxsize=2)
def paint(S=8):
    W,H=58*S,64*S
    y,x=np.mgrid[0:H,0:W]/S
    rng=np.random.default_rng(716262)
    def field(w,h):
        return np.asarray(Image.fromarray(rng.normal(size=(h,w)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
    def blend(a,b,u):return rgb(a)+(rgb(b)-rgb(a))*np.clip(u,0,1)[...,None]
    def layer(a,m):
        nonlocal art
        art+=np.clip(m,0,1)[...,None]*(a-art)
    grain=field(70,80)
    art=blend('9bced9','d5e9e4',.11+y/34+.027*field(3,4))
    # Slightly wind-sculpted banks, with the sun behind the canvas.
    for px,py,w,h in [(38,2.72,6.4,2.11),(53.6,15.9,9.84,3.12),(23.8,19.6,4.11,1.93),(1.6,3.4,3.9,1.58)]:
        xx=(x-px+.68*(y-py))/w;yy=(y-py)/h
        q=xx*xx+yy*yy-.137*field(25,21)-.077*field(100,25)
        layer(blend('fffef3','d9edec',.42+.34*yy),.865*smooth(1.25,.37,q))
    # Pale dunes under two dry canyons. All heights specified in portrait pixels.
    layer(blend('fbdb9a','c58353',(y-40)/22),smooth(39.2,40.17,y))
    for outline,left,right,shine,shadow in [
        ([(0,31),(5,33),(9,36),(17,36),(25,27),(31,29),(35,25),(38,24),(41,25),(43,31),(47,30),(50,27),(55,26),(58,27)],'dfb788','b67e5c','f6cb94','95725c'),
        ([(0,45),(23,49),(39,40),(44,36),(46,31),(47,26),(51,21),(54,19),(57,18.85),(58,16.9)],'d7ac85','99705e','f2c696','886054'),
        ([(0,53),(13,52),(23,57),(31,52),(36,50),(41,49),(44,51),(47,50),(51,46),(55,46),(57,47),(58,47)],'bc7043','854d38','eaab64','763b26')]:
        fac=field(20,8)+.42*field(49,13)+.175*field(111,54)
        roof=np.interp(x+np.clip(.24*fac,-1.2,1.2),*np.array(outline).T)
        height=y-roof
        shade=.4+.27*fac+.113*field(18,51)+.081*field(5,131)+.133*field(63,65)
        terrace=blend(left,right,shade)
        terrace+=np.exp(-((height-.42)/.667)**2)[...,None]*(rgb(shine)-terrace)*.823
        terrace+=(.161*field(4,48)+.082*grain)[...,None]*(rgb(shadow)-rgb(shine))
        bright=smooth(1.4,.37,height)
        midart=art.copy()
        cover=smooth(-.56,.49,height+.34*field(44,57))
        if left!='bc7043':
            cover*=smooth(44.5,38,y+.97*field(6,6))
        layer(terrace,cover)
    # Windblown horizontal strata and soft dust.
    dune=(5.6*field(10,171)+4.9*field(69,77)+2.8*grain)*smooth(40,48,y)
    art+=dune[...,None]*[.95,.807,.58]
    for h,f in [(43,.49),(47,.29),(53,.49),(55,.32),(60,.3)]:
        t=np.exp(-((y-h+.124*field(12,4))/.474)**2)*f*smooth(47,30,x)
        layer(rgb('ffdf9a'),t)
    distant=Image.fromarray(u8(art))
    # A compact smelter and exhaust flue, with eroded casting seams.
    tower=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(tower)
    def poly(data,c):d.polygon([(round(a*S),round(b*S)) for a,b in data],fill='#'+c)
    def rect(x1,y1,x2,y2,c):poly([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],c)
    poly([(3.5,43),(3.6,33),(6.5,28.8),(7.6,27),(7.9,22),(9.23,19.6),(10.7,22.3),(11.2,27),(15.5,32.9),(14.5,41.7),(11.4,43)],'946f4b')
    poly([(3.4,34.41),(4.8,31.52),(8.4,27.53),(8.3,21.6),(9.7,21.48),(10.56,26.7),(8.67,34.59)],'b18d64')
    poly([(11.03,27.2),(16.2,32.08),(15.8,35.1),(14.4,35.2),(14.3,42.1),(11.1,42.7),(10.1,33.8)],'755541')
    rect(3.27,33.37,15.39,34.19,'896649');rect(4.16,34.3,4.86,42.5,'c7a17c')
    rect(6,37.3,9.57,42.6,'674f3b');rect(6.8,37.5,7.74,42.5,'543b2e')
    rect(7.52,24.4,11.11,25.19,'8c6b52');rect(8.31,19.26,10.63,20.86,'8d725c')
    rect(9.23,21.14,9.8,24.57,'dfb382')
    for i in (6.,8.9,12.4):rect(i,31.25,i+.71,32.05,'755541')
    tower=tower.filter(ImageFilter.GaussianBlur(.49*S))
    distant.paste(tower,(0,0),tower)
    art=np.asarray(distant,dtype='f').astype(float)
    layer(rgb('e5d3a8'),.217*smooth(16,12,x)*smooth(47,39,y)*smooth(15,20,y))
    path=x-(9.31+.046*(21-y)+.876*np.sin(.469*y)+.348*field(13,15))
    width=(22-y)*.263+.147
    mask=smooth(20.6,18.3,y)*smooth(1.316,.173,(path/np.maximum(1.05,width))**2+.266*field(21,22)+.194*grain)
    p=blend('909093','fffefa',.524+.231*field(22,19)+.187*grain+.17*path/np.maximum(2.3,width))
    layer(p,mask*.929)
    art+=smooth(1.49,.33,np.abs((x-9.4)/7.4))[...,None]*7.3*grain[...,None]
    return Image.fromarray(u8(art)).filter(ImageFilter.GaussianBlur(.164*S))
if __name__=='__main__':
    import sys
    paint().save(sys.argv[1])
