"""Check existing editor screenshots and paired VCMI random maps.
No game assets, random maps, coordinates of generated objects or raw images
are copied to the result. All inputs are private and read-only.
"""
from pathlib import Path
import json,re,zipfile,hashlib,argparse
from PIL import Image
import numpy as np
def digest(v):return hashlib.sha256(v).hexdigest()
def parse(data):
    # VCMI's writer can label the owner on a separate comment line.
    return json.loads(re.sub(rb'(?m)^[ \t]*//[^\r\n]*',b'',data))
def entries(z):
    a=parse(z.read('objects.json'))
    return a if type(a)is list else list(a.values())
def editor(fixture,off,on):
    with zipfile.ZipFile(fixture) as z:items=entries(z)
    views={}
    for title,folder in [('stock',off),('overlay',on)]:
        views[title]={}
        for k in ['map','red','blue','mask','plain','gantry','serpent']:
            view=Image.open(folder/(k+'.png')).convert('RGB')
            assert view.size==(1024,768)
            views[title][k]=np.asarray(view,dtype='i2')
    rectangles=[]
    for v in items:
        if v.get('type')=='creatureGeneratorCommon'and v.get('subtype')=='hota.factory:factoryLevel7-2':
            assert v['l']==0 and v['template']['mask']==['VVV','VVV','VBA']
            rectangles.append((263+32*(v['x']-2),60+32*(v['y']-2)))
    assert rectangles==[(551,252),(583,508)]
    assert any(t.get('type')=='cactus' and (t.get('x'),t.get('y'))==(10,6)for t in items)
    def passability(v):
        m=v['mask'];plain=v['plain']
        observed=[]
        for x,y in rectangles:
            result=[]
            for dy in range(3):
                s=''
                for dx in range(3):
                    i=x+32*dx;j=y+32*dy
                    a,b=[z[j+3:j+29,i+3:i+29] for z in [plain,m]]
                    if np.array_equal(a,b):s+='V'
                    else:
                        # Qt draws a red or yellow overlay at quarter opacity.
                        colour=np.mean(b-.75*a,axis=(0,1))
                        if np.max(abs(colour-[64,0,0]))<1:s+='B'
                        else:
                            assert np.max(abs(colour-[50,50,0]))<1,colour
                            s+='A'
                result.append(s)
            observed.append(result)
        # A separate cactus on the first building's transparent row.
        assert observed==[['VBV','VVV','VBA'],['VVV','VVV','VBA']],observed
        return observed
    a,b=views.values()
    layout=passability(a);assert passability(b)==layout
    boxes={}
    for k in views['stock']:
        d=np.any(a[k]!=b[k],axis=2)
        rect=[]
        for x,y in rectangles:
            loc=d[y:y+96,x:x+96]
            r,c=np.nonzero(loc)
            assert len(r)>2400,(k,len(r))
            rect.append(dict(changed=int(len(r)),extent=[int(c.min()),int(r.min()),int(c.max()+1),int(r.max()+1)]))
            loc[:]=False
        if k in ['blue','red']:
            # The editor's top row is a transient numeric object handle.
            d[340:359,865:1022]=False
            assert np.array_equal(a[k][360:486,766:1021],b[k][360:486,766:1021])
        if k=='gantry':
            for x,y,X,Y in [(0,474,260,740),(767,512,837,582)]:
                assert d[y:Y,x:X].sum()>1100
                d[y:Y,x:X]=False
        assert not d.any(),(k,d.sum())
        boxes[k]=rect
    assert not np.array_equal(a['red'][403:422,868:1022],a['blue'][403:422,868:1022])
    return dict(mapSHA256=digest(fixture.read_bytes()),extent=[96,96],mapChanges=boxes,observedPassability=layout,
                extraBlockedCell='Cactus at 10, 6',inspectorEqualExceptHandle=True,serpentariumPreviewEqual=True,
                captures={tag:{k:digest((root/(k+'.png')).read_bytes())for k in a}for tag,root in [('stock',off),('overlay',on)]})
def drawing(source):
    with zipfile.ZipFile(source)as z:
        data={p:digest(z.read(p))for p in z.namelist() if p!='header.json'}
        header=parse(z.read('header.json'))
        header.pop('creationDateTime')
        objects=entries(z)
        assert set(data)=={'surface_terrain.json','objects.json'}
        data['headerExceptTime']=digest(json.dumps(header,sort_keys=True,separators=(',',':')).encode())
    dependencies={i['modId'] for i in header['mods']}
    assert 'hota.factory'in dependencies and 'devourer'not in dependencies
    towns=[t['subtype']for t in objects if t.get('type')=='town']
    assert towns==['factory','factory']
    seen={'gantry':0,'serpentarium':0}
    for t in objects:
        if t.get('type')!='creatureGeneratorCommon':continue
        sub=t['subtype'].removeprefix('hota.factory:')
        if sub not in ('factoryLevel7','factoryLevel7-2'):continue
        b=sub.endswith('-2')
        ob=t['template']
        assert ob['mask']==['VVV','VVV','VBA']
        assert ob['visitableFrom']==['---','+-+','+++']
        assert ob['animation']=='hota/factory/mapObjects/dwellings/'+('AVGdread'if b else'AVGcoatl')
        assert not ob.get('editorAnimation')
        seen['gantry' if b else 'serpentarium']+=1
    assert sum(seen.values())>=12 and min(seen.values())>0,seen
    return dict(checksums=data,**seen)
def compare(a,b,seeds):
    rows=[]
    for i in seeds:
        file=f'Draw-{i:04}.vmap'
        x,y=[drawing(p/file)for p in (a,b)]
        assert x==y,(i,x,y)
        rows.append(dict(seed=i,**x))
    return dict(maps=rows,gantry=sum(r['gantry']for r in rows),serpentarium=sum(r['serpentarium']for r in rows))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['fixture','stock','overlay','maps0','maps1','out']:p.add_argument(name,type=Path)
    p.add_argument('--seeds',type=int,nargs='+',default=list(range(41,57)))
    a=p.parse_args()
    visual=editor(a.fixture,a.stock,a.overlay)
    print('PASS 2 editor selections, catalog preview and both masks',flush=True)
    draws=compare(a.maps0,a.maps1,a.seeds)
    print('PASS',len(draws['maps']),'map pairs',draws['gantry'],'Gantries',draws['serpentarium'],'Serpentariums',flush=True)
    with a.out.open('x')as stream:json.dump(dict(editor=visual,rmg=draws),stream,indent=1);stream.write('\n')
if __name__=='__main__':main()
