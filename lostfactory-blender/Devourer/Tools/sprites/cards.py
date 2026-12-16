"""Small and large creature cards. The portrait kit provides the RGB565
convention. The rig, palette decisions and Badlands painting are new.
"""
from pathlib import Path
import argparse,hashlib,json
from swatch import match
import numpy as np
from PIL import Image,ImageFilter
from badlands import paint
from effigy import portrait as queue_portrait,shade_table
from highlights import relief
from resolve import graded,smooth,u8
R=Image.Resampling
# Use the separate hand-inked grid for the battle queue.
PORTRAIT={
    'Devourer':((.727,.598,.446),(.973,.5,.5)),
    'Copperjaw':((.727,.598,.446),(.973,.5,.5))
}
FACE={'Devourer':(.84,.425,.477),'Copperjaw':(.904,.447,.483)}
def crop(art,params,small,scale=1):
    w,h=((32,32) if small else (58,64))
    span,u,v=params
    l=art.width*(u-span*w/h*.5);t=art.height*(v-span*.5)
    box=tuple(round(a) for a in (l,t,l+art.width*span*w/h,t+art.height*span))
    return art.crop(box).resize((scale*w,scale*h),R.LANCZOS)
def card(art,params,small,up,detail=False):
    im=crop(art,params,small)
    a=np.asarray(im.getchannel('A'),dtype='f')/255.
    # Preserve the narrow black contour, particularly on the 32-pixel icon.
    colour=graded(im,up,1.15 if small else .686,.78 if small else .398).astype('f')
    if not small:
        if detail:
            full=crop(art,params,False,3)
            colour=relief(u8(colour),None,full,a>.765,up)
        c=Image.fromarray(u8(colour)).filter(ImageFilter.UnsharpMask(.914,26,3))
        plated=Image.fromarray(u8(np.asarray(c)*.988))
        plated.putalpha(im.getchannel('A'))
        under=paint().resize(plated.size,R.LANCZOS).filter(ImageFilter.UnsharpMask(.758,59,3))
        out=Image.alpha_composite(under.convert('RGBA'),plated).convert('RGB')
    else:
        colour*=smooth(.058,.86,a)[...,None]
        colour=u8((colour-8)*1.03)
        out=Image.fromarray(colour).filter(ImageFilter.UnsharpMask(.728,67,3))
    if detail:out=ink(out,up)
    levels=np.array([31,63,31])
    channels=np.rint(np.asarray(out)/255.*levels)*255/levels
    final=Image.fromarray(u8(channels))
    if small:
        alpha=a>.268
        final.putalpha(Image.fromarray(np.uint8(alpha)*255))
    return final
def ink(image,up,focus=None,lamp=None):
    """Keep the one-pixel mechanical details that the game portrait loses.

    Coordinates are registered to the two close portrait camera views only.
    Dots keep the render. The colours come from the same workshop swatches
    as the separate hand-drawn 32-pixel portraits.
    """
    palette=shade_table()
    pixels=np.array(image,'f')
    def glaze(x,y,rows,amount=1.):
        for j,row in enumerate(rows.strip().split()):
            for i,ch in enumerate(row):
                if ch=='.':continue
                q=pixels[y+j,x+i]
                q+=amount*(np.asarray(palette[ch][:3],'f')-q)
    # A bent retaining clip, a polished rim and the arc behind convex glass.
    rim=(('..GHFa. .H310C. G2...13 E1...0D C2...1E .c212G. ..dGA..') if up else
         ('..6752. .83103. 72...12 51...03 22...14 .12135. ..242..'))
    x,y=tuple(map(round,focus)) if focus else ((29,27) if up else (28,29))
    if focus:
        # On the closer lens the rim is foreshortened. Keep two opposite
        # corners in shadow, expose one curved edge and a stroke of hot glass.
        rim=('...HGd. .hI21C. G210V2B 31...13 D2...2F .103G2. .bDA1..' if up else
             '...775. .68113. 7311U23 41...13 31...25 .10352. .2421..')
        glaze(x-3,y-3,rim,.748)
        glaze(x-3,y-4,'...FGEd. .JG..ai0 J.1...b1 .1...dE. .0...c0. .D..1H.. ..eFE...' if up else
                        '...8752. .87..731 7.1...42 .1...74. .0...41. .3..16.. ..452...',.638)
        glaze(x-1,y-1,'TYS WXY UTS',.944)
    else:
        glaze(x-3,y-3,rim,.8)
        glaze(x-1,y-1,'jYS WXU TVS',.93)
    # Clear orange glass rather than another gold stripe. A slit at its
    # right keeps the handle, cage, heat source and foot from merging.
    x,y=tuple(map(round,lamp)) if lamp else ((54,24) if up else (53,26))
    trim=('..d.. .G0e. DiaeF dkife ' if up else '..3.. .403. df3d2 2fif3 ')
    glaze(x-2,y-6,trim,.855)
    glaze(x-2,y-2,'eVUTE gWXYe jWWUh eYVTd hVUSA',.867)
    glaze(x-2,y+3,'CdCfD .AaB.' if up else '2dfb3 .121.',.856)
    if lamp:
        # Keep the hanging light optically narrower than the teeth.
        glaze(x-3,y-3,'F.....G e.....B f.....c b.....H c.....E b.....B' if up else '3.....4 3.....1 2.....4 1.....3 2.....2 2.....3',.51)
        # One dark rail inside the glazing, a pale mullion on the hot
        # side and a cap highlight keep the lantern clear of the housing.
        if up:
            cage='..HEA.. ..dhe.. .HKGfe. d.B1.gc ehTVcHI hgXXeVG gkXWcUE bhVUcTE aFEDebe .dGHF0. ...1...'
        else:
            cage='..831.. ..fdc.. .djidb. 3.11.2c 1gTVbhi 4iXXdVf 3fXWbUd 2gVUbTd 1cbdbcc .1ghc0. ...1...'
        glaze(x-3,y-6,cage,.851)
        if up and x==47:
            # The raking light grazes each inner curve. Maintain a dark
            # root. The blackened band which carries the cutters stays dark.
            glaze(27,46,'....G ...I. ..JF. .JH.. .HD.. HI... CE...',.711)
            glaze(34,48,'..K ..I .JF .IH .GE GFC DH.',.752)
            glaze(39,48,'..H. ..J. .JG. .IE. GID. FF.. CJ..',.746)
            glaze(44,45,'..J ..H .ID .HF .GF HED EF.',.638)
            glaze(25,37,'II. .J. .H. .FE ..C ..D',.64)
            glaze(30,35,'GH. .KI .JG .IJ ..I ..F ..C',.69)
            glaze(36,33,'GJ. .KH .IJ .HJ ..I ..F ..E',.71)
            glaze(42,32,'IG. JJ. .KK .HH .GH ..F ..E',.65)
            glaze(29,41,'TCU VTS TR. ...',.541)
            glaze(9,34,'....GH.. ..IE2cG. .I1ce1f. I.cjd.fB HgfFe.b. C2de..e. .Eb1bF.. ..ceh...',.57)
            glaze(31,56,'..31...3354. 521.123.11..',.763)
            glaze(21,22,'..JJ. .I... H.... G....',.632)
        if not up and x==45:
            # Retain the matrix of the real side window. Only some of the
            # gas beads and the wet ridges are overpainted on its visible edge.
            glaze(0,25,'..wvu. .xuvst x..rxv wvs.t. vv...t xwvwv. ..t..w',.751)
            glaze(0,32,'u..wv. s..su. tv.... .w.s.u x.xt.t vuw..s ..s..r',.631)
            glaze(9,35,'..575. .82..5 62...6 4.52.3 31.2.4 .1712. ..452.',.691)
            # Breaks in the lip and long, irregular reflections preserve the
            # original number of teeth on the near and far side of the jaw.
            glaze(24,30,'...85. ..84.. ...3.. ...5.. ...IF. ....I. ....H. ....F. .....C',.706)
            glaze(40,30,'8.. 98. .6. .IH .GF .IG ..F ..D',.694)
            glaze(34,31,'38. .96 .87 .56 .46 ..6 ..4 ..3',.569)
            glaze(26,45,'...H ..H. .JG. .G.. EH.. .B..',.745)
            glaze(32,46,'...7 ..8. .96. .84. 86.. 62..',.757)
            glaze(38,47,'..H. .IH. .FG. .GF. IF.. BE..',.744)
            glaze(8,30,'..7523. .84...5 7.....1',.494)
            glaze(24,53,'5.... .55.. ...7. ...34',.56)
            glaze(34,56,'...4...765. 36..22.1...',.736)
        return Image.fromarray(u8(pixels))
    if up:
        glaze(24,38,'.I... F..TR .UkVS .TTU. ..S..',.67)
        glaze(4,36,'.12a. 2E.H1 B...d 2...E .BE5.',.656)
        glaze(31,32,'..Fi.G .beB1. a.2...',.505)
    else:
        glaze(4,32,'.vww.. uxxvwv wvt.u. v..sw. .t..u. ...w..',.57)
        glaze(5,34,'xv.. ..t. ...s',.95)
        glaze(10,36,'v. .s .v',.71)
        glaze(4,39,'..u.. s..uu .stt.',.783)
        glaze(16,39,'.654. 72.13 4...3 2..03 .123.',.578)
    return Image.fromarray(u8(pixels))

def recruit(src,seps,name,shot,pen=True):
    """RGB565 landscape and black metal, with full Factory register on metal.

    Register surface coverage by the original master, viewpoint, animation
    pose, lens origin, projected pupil, suspended lamp and sha256 of each
    source pass. Outer bands of the lamp and eye are overpainted at 1×.
    """
    up=name=='Copperjaw'
    plates=src/shot/name
    info=json.loads((plates/'Recruit.json').read_text())
    def checked(f,sha,mode,dim):
        assert sha==hashlib.sha256(f.read_bytes()).hexdigest(),f
        im=Image.open(f)
        assert im.size==tuple(dim) and im.mode==mode
        return im
    plate=checked(plates/'Recruit.png',info['sha'],'RGBA',(696,768))
    size=(58,64)
    im=plate.resize(size,R.LANCZOS)
    full=plate.resize((174,192),R.LANCZOS)
    a=np.asarray(im.getchannel('A'),dtype='f')/255.
    raw=graded(im,up,.405 if up else .444,.384)
    # Preserve contrast within native pixels, especially at narrow bevels.
    colour=relief(raw,None,full,a>.716,up)
    c=Image.fromarray(u8(colour)).filter(ImageFilter.UnsharpMask(.815,31,3))
    lut=np.interp(np.arange(256),[0,38,76,126,181,225,255],
        [6,41,78,129,181,226,255] if up else [4,33,65,116,177,230,255])
    body=Image.fromarray(u8(lut[np.asarray(c)]))
    body.putalpha(im.getchannel('A'))
    under=paint().resize(size,R.LANCZOS).filter(ImageFilter.UnsharpMask(.698,62,3))
    out=Image.alpha_composite(under.convert('RGBA'),body).convert('RGB')
    levels=np.array([31,63,31])
    quant=u8(np.rint(np.asarray(out)/255.*levels)*255/levels)
    if seps:
        root=seps/shot/name
        verify=json.loads((root/'Separations.json').read_text())
        for k in ('unit','source','shot','camera','setup','focus','lamp'):
            assert info[k]==verify[k],k
        def layer(k):
            part=checked(root/(k+'-001.png'),verify[k],'L',(348,384))
            return np.asarray(part.resize(size,R.LANCZOS),dtype='f')/255.
        masks=(layer('gold'),np.clip(layer('copper')+layer('annealed'),0.,1.))
        count=match(quant,masks,a>.68,up,portrait=True)
        assert min(count)>15
    out=Image.fromarray(quant)
    if pen:out=ink(out,up,info['focus'],info['lamp'])
    return out

def make(src,dst,mini=None,proof=None,faces=None,recruits=None,separations=None,angles='AB'):
    dst.mkdir(exist_ok=True,parents=True)
    sheet=Image.new('RGB',(2*105,68),(86,50,31))
    for i,(n,opt) in enumerate(PORTRAIT.items()):
        if not recruits:image=Image.open((faces/n/'001.png') if faces else src/(n+'-Reveal-RGBA.png')).convert('RGBA')
        if faces:assert image.size==(696,696)
        for small in (False,True):
            if small:
                art=queue_portrait(bool(i))
            elif recruits:
                art=recruit(recruits,separations,n,angles[i])
            else:
                art=card(image,FACE[n] if faces else opt[int(small)],small,bool(i),faces is not None)
            art.save(dst/(n.lower()+('-small.png' if small else '-large.png')),optimize=True)
            sheet.paste(art,(i*105+(64 if small else 2),2),art if small else None)
    if proof:
        sheet.resize((sheet.width*5,sheet.height*5),R.NEAREST).save(proof)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src',type=Path);p.add_argument('dst',type=Path)
    p.add_argument('--proof',type=Path);p.add_argument('--mini',type=Path,help=argparse.SUPPRESS)
    p.add_argument('--faces',type=Path,help='Dedicated 696 px portrait plates, using the Portrait camera')
    p.add_argument('--recruits',type=Path,help='Dedicated 696 by 768 Recruit plates with measured eye and lamp seats.')
    p.add_argument('--separations',type=Path,help='Matching 348 by 384 surface separations, same source and angle.')
    p.add_argument('--angles',default='AB',choices=['AA','AB','BA','BB'])
    make(**vars(p.parse_args()))
