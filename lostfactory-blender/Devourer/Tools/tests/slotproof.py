"""Compare the original and enabled 7A/7B recruitment widgets and Hall.

Read full-resolution 800 x 600 PNG screenshots from two isolated English
VCMI clients. Only frame indices, digests and measurements enter the result.
Inputs are private and are not required by the mod. Names beginning off-
and on- are matched captures of the same stock-identifier map. Names starting
stock- and day- show the building sequence, one new structure per day.
"""
from pathlib import Path
from PIL import Image
import numpy as np,struct
import argparse,json,hashlib
def read(p):return np.asarray(Image.open(p).convert("RGB"))
def box(a,rect):
    x,y,w,h=rect
    return a[y:y+h,x:x+w]
def cuts(path):
    # Stock and custom battle DEFs can have shared offsets and frame aliases.
    data=path.read_bytes()
    def seq(p,n):
        return struct.unpack_from('<'+'I'*n,data,p)
    typ,w,h,k=seq(0,4)
    assert (typ,w,h)==(66,450,400) and 1<=k<=64
    palette=np.frombuffer(data[16:784],dtype='u1').reshape(256,3)
    p=784
    for j in range(k):
        key,count,_,_=seq(p,4)
        assert count<200
        p+=16+13*count
        offsets=seq(p,count)
        p+=4*count
        for i,off in enumerate(offsets):
            size,encoding,x,y,width,height,left,top=seq(off,8)
            assert encoding==1 and x==w and y==h and width>0 and height>0 and left+width<=w and top+height<=h
            base=off+32
            plate=np.empty((height,width),'u1')
            for n,skip in enumerate(seq(base,height)):
                pos=base+skip
                raw=bytearray()
                while len(raw)<width:
                    c,sz=struct.unpack_from('<BB',data,pos)
                    pos+=2
                    if c==255:
                        raw+=data[pos:pos+sz+1]
                        pos+=sz+1
                    else:raw+=bytes([c])*(sz+1)
                assert len(raw)==width
                plate[n]=np.frombuffer(raw,'u1')
            yield key,i,palette[plate],plate>7,left,top
def candidates(img,path):
    matches=[]
    for key,i,pixels,opaque,l,t in cuts(path):
        yy,xx=np.nonzero(opaque)
        ay=yy+t-155;ax=xx+l-170
        keep=(ax>=0)&(ay>=0)&(ax<img.shape[1])&(ay<img.shape[0])
        matched=int((img[ay[keep],ax[keep]]==pixels[yy[keep],xx[keep]]).all(1).sum())
        matches.append([matched,int(keep.sum()),len(xx),key,i])
    return sorted(matches,reverse=True)

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(args):
    result={'canvas':[800,600],'clip':[170,155,100,130],'screens':{},'portraits':[],'other7A':[],'hall':[]}
    def source(folder,k):
        path=folder/(k+'.png')
        result['screens'][k]=digest(path)
        a=read(path)
        assert a.shape==(600,800,3),(path.name,a.shape)
        return a
    def portrait(row,pic,x,kind):
        file=(args.battle if kind.startswith('COUA') else args.sprites)/(kind+'.def')
        # CCreaturePic clips a double-wide at 170,155. The Factory recruitment
        # background defines a 100 x 130 window. Compare only opaque indices.
        frame=box(pic,(x,81,100,130))
        eligible=candidates(frame,file)
        exact=[dict(group=g,frame=i,visible=n,body=count) for match,n,count,g,i in eligible if match==n and n>1400]
        assert exact,(row,kind,eligible[:3])
        print(row,kind,len(exact),'exact matches,',exact[0]['visible'],'visible opaque pixels',flush=True)
        result['portraits'].append(dict(screen=row,creature=kind,x=x,y=81,defHash=digest(file),matches=exact))
    for name,items in (('7a',[(350,'COUATL')]),('7aup',[(290,'COUATR'),(410,'COUATL')])):
        old=source(args.control,'off-'+name)
        new=source(args.active,'on-'+name)
        outside=np.zeros(old.shape[:2],bool)
        outside[18:406,158:641]=True
        for left,bird in items:
            portrait('off-'+name,old,left,bird)
            portrait('on-'+name,new,left,bird)
            outside[81:211,left:left+100]=False
        mismatches=int(((old!=new).any(2)&outside).sum())
        assert mismatches==0,(name,mismatches)
        result['other7A'].append(dict(screen=name,xywh=[158,18,483,388],compared=int(outside.sum()),different=mismatches))
    for name,items in (('recruit',[(350,'DEVOUR')]),('up-recruit',[(290,'COPJAW'),(410,'DEVOUR')])):
        pic=source(args.active,'on-'+name)
        for left,unit in items:portrait('on-'+name,pic,left,unit)
    for day,prefix in [(1,''),(2,'d2-'),(3,'d3-')]:
        tag='Gantry'+('-Up'if day==3 else'')
        tilefile=args.works/(tag+'-hall.png')
        card=read(tilefile)
        assert card.shape==(70,150,3)
        for page in (['hall'] if day==1 else ['hall','price']):
            key=prefix+page
            reference=source(args.control,'stock-'+key)
            image=source(args.construct,'day-'+key)
            compare=np.zeros(image.shape[:2],bool)
            compare[:550]=True
            positions=[(616,453,150,70)]
            if page=='price':
                positions.append((328,90,150,70))
                # The 7B recruitment description names the new machines.
                compare[205:236,260:541]=False
            exact=0;badge=0
            for r in positions:
                x,y,w,h=r
                compare[y:y+h,x:x+w]=False
                pix=box(image,r)
                visible=np.ones(pix.shape[:2],bool)
                if day==1:
                    # A red unavailable cross covers part of the locked tile. Use the
                    # difference between the two stock states to locate it.
                    locked=box(reference,r)
                    openTile=box(read(args.control/'stock-d2-hall.png'),r)
                    cross=(locked!=openTile).any(2)
                    assert 80<int(cross.sum())<=256 and not cross[:54].any()and not cross[:,:134].any()
                    assert (pix[cross]==locked[cross]).all()
                    badge=int(cross.sum())
                    visible=~cross
                exact+=int((pix[visible]==card[visible]).all(1).sum())
                assert np.array_equal(pix[visible],card[visible]),(tag,key,r)
            mismatches=int(((image!=reference).any(2)&compare).sum())
            assert mismatches==0,(tag,key,mismatches)
            print(tag,key,'art',exact,'unchanged surrounding pixels',int(compare.sum()),flush=True)
            result['hall'].append(dict(screen=key,art=tag,artHash=digest(tilefile),locations=positions,stockMarker=badge,exact=exact,other=int(compare.sum()),different=mismatches))
    assert len(result['portraits'])==9 and sum(r['exact']+r['stockMarker']for r in result['hall'])==73500
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_text(json.dumps(result,indent=1)+'\n')
    print('PASS 7A, 7B, Hall and both construction dialogs')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for f in ['control','active','construct','battle','sprites','out']:p.add_argument(f,type=Path)
    p.add_argument('--works',type=Path)
    args=p.parse_args()
    args.works=args.works or args.sprites/'works'
    verify(args)
