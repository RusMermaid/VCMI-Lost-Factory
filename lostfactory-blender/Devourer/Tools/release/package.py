"""Small, reproducible, launcher-importable LostFactory.zip.

Usage: python package.py verify path/to/mod-root
       python package.py make path/to/mod-root delivery/LostFactory.zip
       python package.py check delivery/LostFactory.zip /installed/Mods/lostfactory
       python package.py sums delivery/LostFactory.zip files.sha256

This tool verifies the two 7B patch targets, exact resource inventory, the
supported DEF groups and actual frame data. It does not copy any game files.
Change the locked values here only for an intentional new project version.
"""
import argparse,io,sys,hashlib,struct,json,wave
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from collections import Counter
from PIL import Image
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
import defio,swatch
A='Content/Sprites/devourer/'
C='Content/config/devourer/'
L='Content/scripts/devourer/'
S='Content/Sounds/devourer/'
F='Content/Sprites/hota/factory/'
MAP=F+'mapObjects/dwellings/'
HALL=F+'town/townhall/town-hall.json'
BORDER='Content/Data/devourer/works/'
PUZZLE='Content/Data/hota/factory/puzzle-map/PUZFAC'
PATCHES={32:(138,155,11351),40:(96,137,5865),41:(96,124,7402),42:(80,87,2680),44:(120,137,3527),47:(106,145,4546)}
ZIPROOT='lostfactory/'
ADDITIONAL={
    'screenshots/Lost-Factory-Devourer-Reveal.png',
    'screenshots/Lost-Factory-Copperjaw-Reveal.png',
    'Content/Sounds/glider/glider/attack.wav',
    'Content/Sounds/glider/glider/defend.wav',
    'Content/Sounds/glider/glider/endMoving.wav',
    'Content/Sounds/glider/glider/killed.wav',
    'Content/Sounds/glider/glider/move.wav',
    'Content/Sounds/glider/glider/startMoving.wav',
    'Content/Sounds/glider/glider/wince.wav',
    'Content/Sounds/glider/sapper/attack.wav',
    'Content/Sounds/glider/sapper/auger.wav',
    'Content/Sounds/glider/sapper/defend.wav',
    'Content/Sounds/glider/sapper/endMoving.wav',
    'Content/Sounds/glider/sapper/killed.wav',
    'Content/Sounds/glider/sapper/move.wav',
    'Content/Sounds/glider/sapper/startMoving.wav',
    'Content/Sounds/glider/sapper/wince.wav',
    'Content/Sprites/glider/AGLIDE.def',
    'Content/Sprites/glider/AGLIDEL.png',
    'Content/Sprites/glider/AGLIDER.png',
    'Content/Sprites/glider/AGLSAP.def',
    'Content/Sprites/glider/AGLSAPL.png',
    'Content/Sprites/glider/AGLSAPR.png',
    'Content/Sprites/glider/GLIDE.def',
    'Content/Sprites/glider/GLSAP.def',
    'Content/Sprites/glider/drilling.png',
    'Content/Sprites/glider/flying.png',
    'Content/Sprites/glider/frederick-specialty-large.png',
    'Content/Sprites/glider/frederick-specialty-small.png',
    'Content/Sprites/glider/glider-large.png',
    'Content/Sprites/glider/glider-small.png',
    'Content/Sprites/glider/mechanical.png',
    'Content/Sprites/glider/sapper-large.png',
    'Content/Sprites/glider/sapper-small.png',
    'Content/Sprites/glider/todd-specialty-large.png',
    'Content/Sprites/glider/todd-specialty-small.png',
    'Content/config/glider/ability.json',
    'Content/config/glider/airframes.json',
    'Content/config/glider/bonuses.json',
    'Content/config/glider/factory.json',
    'Content/config/glider/lostFactoryHeroes.json',
    'Content/config/glider/manufactory.json',
    'Content/config/glider/scripts.json',
    'Content/scripts/battleAction/gliderFlight.lua',
    'Content/scripts/battleEvent/gliderFuse.lua',
    'Content/scripts/spells/gliderPlace.lua',
    'Content/translation/english.json',
    'Content/translation/russian.json',
    'screenshots/Combined-Battle.png',
    'screenshots/Copperjaw-EN.png',
    'screenshots/Copperjaw-RU.png',
    'screenshots/Copperjaw-Studio.png',
    'screenshots/Devourer-EN.png',
    'screenshots/Devourer-RU.png',
    'screenshots/Devourer-Studio.png',
    'screenshots/Glider-EN.png',
    'screenshots/Glider-RU.png',
    'screenshots/Glider-Studio.png',
    'screenshots/Sapper-Glider-Chokepoint.png',
    'screenshots/Sapper-Glider-EN.png',
    'screenshots/Sapper-Glider-RU.png',
    'screenshots/Sapper-Glider-Studio.png',
}

CUES=('move','startMoving','endMoving','attack','defend','wince','cast','killed')
TARGETS=('hota.factory:hotaDreadnought','hota.factory:hotaJuggernaut')
NAMES=('Devourer','Copperjaw')
UNITART=('DEVOUR','COPJAW')
CYCLE={0:10,1:21,2:24,3:10,4:11,5:23,7:7,8:7,11:15,12:15,13:15,18:20,20:9,21:10,22:1,24:17,25:1,30:24,31:24,32:24}
assert sum(CYCLE.values())==288
def sha(d):return hashlib.sha256(d).hexdigest()
def jsonfile(f):return json.loads(f.read_text(encoding='utf8'))
def expected():
    files={'mod.json':None}
    for k in ('creatures','factory','scripts','works','valve','english','russian'):
        files[C+k+'.json']=None
    for k in ('bite','hold','pressure','return','strike'):
        files[L+k+'.lua']=None
    for n,stem in zip(NAMES,UNITART):
        files[A+stem+'.def']=(66,450,400,CYCLE)
        files[A+'A'+stem+'.def']=(67,96,64,{0:37})
        for side in ('R','L'):files[A+'A'+stem+side+'.png']=(96,64)
        files[A+n.lower()+'-large.png']=(58,64)
        files[A+n.lower()+'-small.png']=(32,32)
        for k in CUES:files[S+n.lower()+'/'+k+'.wav']=None
    for k in ('MawBase','MawGilt','MineGuard','Mechanical','Flying','King1','King3'):
        files[A+k+'.png']=(51,51)
    files[BORDER+'AssemblyHall.png']=(800,600)
    files[A+'valve.png']=(48,36)
    files[A+'Purge.json']=None
    files[A+'ReleaseMist.json']=None
    for k in ['pause']+['%02d'%i for i in range(8,26)]:
        files[A+'Purge/'+k+'.png']=(128,72)
    files[S+'latch.wav']=files[S+'release.wav']=None
    for stem,dim in [('Gantry',(153,150)),('Gantry-Up',(182,169))]:
        files[A+'works/'+stem+'.def']=(71,*dim,{0:30})
        files[A+'works/'+stem+'-bonus.png']=(58,64)
        files[A+'works/'+stem+'-hall.png']=(150,70)
        files[BORDER+stem+'-edge.png']=dim
    files[MAP+'AVGdread.def']=(67,96,96,{0:25})
    files[MAP+'flagport/flagfac8.def']=(71,50,50,{0:1})
    files[HALL]=None
    for no,info in PATCHES.items():files[PUZZLE+str(no)+'.png']=info[:2]
    assert len(files)==90==len(set(f.lower()for f in files))
    return files
def inventory(root):
    assert root.is_dir() and not root.is_symlink()
    # A checkout and the Creator edition keep their sources beside the runtime.
    ignored={'.git','.gitattributes','README.md','lostfactory-blender'} if (root/'lostfactory-blender').is_dir() else set()
    paths=[]
    for entry in root.iterdir():
        if entry.name in ignored:
            continue
        assert not entry.is_symlink(),entry
        paths.append(entry)
        if entry.is_dir():
            paths.extend(entry.rglob('*'))
    assert not [p for p in paths if p.is_symlink() or not (p.is_file() or p.is_dir())]
    want=set(expected())|ADDITIONAL
    have={p.relative_to(root).as_posix() for p in paths if p.is_file()}
    assert have==want,dict(unexpected=sorted(have-want),missing=sorted(want-have))
    dirs={p.relative_to(root).as_posix()for p in paths if p.is_dir()}
    assert dirs=={q.as_posix()for f in want for q in Path(f).parents if q!=Path('.')},dirs
    return sorted(have,key=lambda s:(s!='mod.json',s))
def settings(root):
    mod=jsonfile(root/'mod.json')
    cfg=jsonfile(root/C/'creatures.json')
    assert mod['name']=='Lost Factory' and mod['author']=='RusMermaid' and mod['depends']==['hota.factory']
    assert mod['creatures']==['config/glider/airframes.json','config/devourer/creatures.json','config/devourer/factory.json'] and mod['factions']==['config/glider/factory.json','config/devourer/works.json']
    assert mod['scripts']==['config/glider/scripts.json','config/devourer/scripts.json'] and mod['spells']==['config/glider/ability.json','config/devourer/valve.json']
    assert list(cfg)==list(TARGETS)
    assert mod['objects']==['config/glider/manufactory.json'] and mod['heroes']==['config/glider/lostFactoryHeroes.json']
    assert len(mod['screenshots'])==16 and set(mod['screenshots'])=={p for p in ADDITIONAL if p.startswith('screenshots/')}
    assert not(set(mod)&{'artifacts','terrains','maps','battlefields','submods','download','repository'})
    for i,key in enumerate(TARGETS):
        u=cfg[key]
        assert u['growth']==1 and u['doubleWide'] and u['level']==7 and u.get('shots',0)==0
        assert u['name']['singular']==NAMES[i]
        assert u['speed']==(7,8)[i] and u['cost']==dict(gold=(2100,3500)[i],crystal=i+1)
        ab=u['abilities']
        assert ab['heatStroke'] is None and ab['casts'] is None and ab['noSpellcastByDefault'] is None
        assert ab['mechanical']['type']=='MECHANICAL' and ab['mechanical']['icon']=='devourer/Mechanical.png'
        assert ab['devouring']['val']==(20,30)[i] and ab['devouring']['subtype']=='lostfactory:devouring'
        assert ab['mineImmunity']['type']=='SPELL_IMMUNITY' and ab['mineImmunity']['subtype']=='core:landMineTrigger' and ab['mineImmunity']['addInfo']==1
        assert set(k for k,v in ab.items()if v)=={'mechanical','devouring','mineImmunity','KING_3'}
        graph=u['graphics']
        assert graph['animation']=='devourer/'+UNITART[i]+'.def' and graph['map']=='devourer/A'+UNITART[i]+'.def'
        for k,v in graph.items():
            if k in ('mapAttackFromRight','mapAttackFromLeft'):v+='.png'
            if isinstance(v,str):assert (root/'Content/Sprites'/v).is_file(),v
        assert {q for q in u['sound'].values()}=={'devourer/'+NAMES[i].lower()+'/'+j+'.wav' for j in CUES}
        assert set(k for k,e in ab.items() if e and 'icon' in e)=={'mechanical','devouring','mineImmunity','KING_3'}
        assert ab['KING_3']==dict(type='KING',val=3,icon='devourer/King3.png',description='@devourer.status.expert')
        for rec in ab.values():
            if rec and 'icon'in rec:assert (root/'Content/Sprites'/rec['icon']).is_file()
    cards=jsonfile(root/C/'factory.json')
    expected_cards={'hota.factory:'+k:{'abilities':{'canFly':{'icon':'devourer/Flying.png'},'dragonSkeleton':None,'KING_1':{'icon':'devourer/King1.png'}}}
                    for k in ('hotaCouatl','crimsonCouatl')}
    expected_cards.update({'hota.factory:'+k:{'abilities':{'mechanical':{'icon':'devourer/Mechanical.png'}}}
                           for k in ('automaton','sentinelAutomaton')})
    assert cards==expected_cards
    # Standard artwork from VCMI Extras 1.8, identified in References.md.
    for name,digest in [
        ('Mechanical', 'f1f24105473cccbbf8e3192927d3d16957f65a62e81e09c34e394f2450e964dd'),
        ('Flying', 'f8ff7f1383eb62449b5a7ade2659e26c23fcd4cb2bb8a87fcf1b35e65fb1ca46'),
        ('King1', 'e6c5fbd52adc81b7957e181e96ff30c7ddb0f8fc1fc375c78516eb3ee58bca75'),
        ('King3', '3685eecee4d3e360c702eacb57e6c207ce49f734b2f31d7aff6bc35b7a25ef2d'),
    ]:
        assert sha((root/A/(name+'.png')).read_bytes())==digest,name
    works=jsonfile(root/C/'works.json')
    town={'hota.factory:factory':{'town':{'structures':{}}}}
    town['hota.factory:factory']['town']['hallBackground']='devourer/works/AssemblyHall.png'
    town['hota.factory:factory']['town']['buildings']={
        'dwellingLvl7':{'requires':['allOf',['dwellingLvl5'],['mageGuild1'],['noneOf',['dwellingUpLvl8'],['dwellingLvl8'],['dwellingUpLvl8']]]},
        'dwellingLvl8':{'requires':['allOf',['dwellingLvl6'],['noneOf',['dwellingUpLvl7'],['dwellingLvl7'],['dwellingUpLvl7']]]}
    }
    hall={'images':[]}
    for i,k in enumerate(('dwellingLvl8','dwellingUpLvl8')):
        p='devourer/works/Gantry'+('-Up'if i else'')
        town['hota.factory:factory']['town']['structures'][k]={'animation':p,'border':p+'-edge','campaignBonus':p+'-bonus'}
        hall['images'].append(dict(group=0,frame=150+i,file=p+'-hall.png'))
    assert works==town and jsonfile(root/HALL)==hall
    assert jsonfile(root/C/'scripts.json')['core:meleeAttackAction']=={'patches':['devourer/strike']}
    for lang in ('english','russian'):
        strings=jsonfile(root/C/(lang+'.json'))
        for i,key in enumerate(TARGETS):
            for form in ('singular','plural'):
                value=strings['creatures.'+key.replace(':','.')+'.name.'+form]
                if lang=='english':assert value==cfg[key]['name'][form]
                else:
                    intended=[('Удильщик-пожиратель','Удильщики-пожиратели'),
                              ('Удильщик-медночелюст','Удильщики-медночелюсты')]
                    assert value==intended[i][form=='plural'],(key,value)
        if lang=='russian':
            for b,word in [('dwellingLvl8','удильщиков-пожирателей'),('dwellingUpLvl8','удильщиков-медночелюстов')]:
                assert word in strings['building.hota.factory.factory.'+b+'.description']
    spells=jsonfile(root/C/'valve.json')
    assert set(spells)=={'devouringBite','reliefValve'}
    for k,file in [('devouringBite','latch'),('reliefValve','release')]:
        assert spells[k]['sounds']['cast']=='devourer/'+file+'.wav'
    mist=jsonfile(root/A/'ReleaseMist.json')
    assert mist==dict(basepath='devourer/Purge/',sequences=[dict(group=0,frames=[str(i)+'.png'for i in range(14,25,2)])])
    stages=jsonfile(root/A/'Purge.json')
    assert stages['basepath']=='devourer/Purge/' and len(stages['sequences'])==1
    order=stages['sequences'][0]['frames']
    assert len(order)==29 and order[0]==order[-1]=='pause.png'
    assert set(order)=={f.split('/')[-1] for f in expected() if f.startswith(A+'Purge/')}
    return mod['version']

def media(root):
    count=0
    for path,dims in sorted(expected().items()):
        p=root/path
        if path.endswith('.def'):
            code,w,h,groups=dims
            palette,items=defio.read(p,signature=(code,w,h))
            assert set(items)=={(group,i) for group,n in groups.items() for i in range(n)},path
            assert len(palette)==768 and palette[:24]==defio.RESERVED
            if code==66 or (code==67 and h==64):swatch.embedded(palette)
            distinct=set()
            for (g,i),(key,a) in items.items():
                assert a.shape==(h,w) and a.dtype==np.uint8 and np.any(a>7),path
                assert np.all(a<224) if code==67 else True
                if path==MAP+'AVGdread.def':
                    yy,xx=np.where(a==5)
                    assert len(yy)==42 and (xx.min(),yy.min(),xx.max(),yy.max())==(33,80,46,84)
                distinct.add(sha(a.tobytes()))
            if code==66:assert len(distinct)>140,(path,len(distinct))
            if len(items) in (25,30):assert len(distinct)==len(items),(path,len(distinct))
            print(path.split('/')[-1],len(items),'frames',len(distinct),'unique',flush=True)
            count+=len(items)
        elif path.endswith('.png'):
            im=Image.open(p)
            assert im.size==dims and im.format=='PNG',path
            if path.startswith(PUZZLE):
                no=int(path[len(PUZZLE):][:2])
                if no in (32,41):
                    assert im.mode=='RGBA'
                    mat=np.asarray(im)[:,:,3]
                    assert set(np.unique(mat))=={0,255}
                else:
                    assert im.mode=='P' and im.getpalette()[:3]==[0,255,255] and im.info.get('transparency')==0
                    mat=np.asarray(im)
                occupied={(int(c),int(r)) for r,c in zip(*np.nonzero(mat))}
                assert len(occupied)==PATCHES[no][2],path
                pending=[occupied.pop()]
                while pending:
                    x,y=pending.pop()
                    for cell in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                        if cell in occupied:
                            occupied.remove(cell)
                            pending.append(cell)
                assert not occupied,('disconnected puzzle pixels',no)
            elif path==BORDER+'AssemblyHall.png':
                assert im.mode=='P' and len(im.getpalette())==768
                a=np.asarray(im)
                assert a.min()>=8 and a[25:553].max()<224
                assert a[4:22,4:796].min()>=224 and a[578:596,4:744].min()>=224
                b=np.asarray(im.convert('RGB'))
                arrow=b[478:516,574:614]
                lit=(arrow[:,:,0]>180)&(arrow[:,:,1]>103)
                assert lit[:,:14].sum()>64 and lit[:,26:].sum()>64 and lit[:,14:26].sum()>29
            else:im.verify()
        elif path.endswith('.wav'):
            with wave.open(str(p),'rb') as audio:
                assert (audio.getnchannels(),audio.getsampwidth(),audio.getframerate())==(1,2,22050)
                q=np.frombuffer(audio.readframes(audio.getnframes()),'<i2')
                assert len(q)>2205 and 5000<np.abs(q.astype('i4')).max()<32767
        elif path.endswith(('.json','.lua')):
            text=p.read_text(encoding='utf8')
            for forbidden in ('BAYQA','--rate','qa-card','/workspace','/private/','://','trialArc','Jaws Locked'):
                assert forbidden not in text,(path,forbidden)
            if path.endswith('.json'):json.loads(text)
    for path in sorted(ADDITIONAL):
        f=root/path
        if path.endswith('.png'):
            with Image.open(f) as im:im.verify()
        if path.endswith('.json'):jsonfile(f)
        if path.endswith('.wav'):
            with wave.open(str(f),'rb') as wav:assert wav.getnframes()>0
    assert count==736,count
def verify(root):
    files=inventory(root)
    version=settings(root)
    media(root)
    print('PASS',len(files),'installed files, version',version,dict(Counter(Path(s).suffix for s in files)))
    return files

def verify_zip(zipfile):
    with ZipFile(zipfile,'r') as z:
        have=z.namelist()
        assert z.testzip() is None
        assert len(have)==len(set(have))==len(expected())+len(ADDITIONAL) and set(have)=={ZIPROOT+p for p in set(expected())|ADDITIONAL}
        assert not z.comment and all((i.external_attr>>16)==0o100644 and not i.flag_bits&1 for i in z.infolist())
        return {k[len(ZIPROOT):]:sha(z.read(k)) for k in have}
def check(zipfile,root):
    files=verify(root)
    receipt=verify_zip(zipfile)
    for f in files:
        assert receipt[f]==sha((root/f).read_bytes()),f
    print('PASS',len(files),'exact SHA-256 matches',sha(zipfile.read_bytes()))
def make(root,dst):
    files=verify(root)
    assert dst.name in ('LostFactory.zip','LostFactory-vcmi-Play.zip') and not dst.exists() and root.resolve() not in dst.resolve().parents
    dst.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(dst,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name in files:
            file=root/name
            key=ZipInfo(ZIPROOT+name,(2026,12,15,0,0,0))
            key.create_system=3;key.compress_type=ZIP_DEFLATED;key.external_attr=0o100644<<16
            z.writestr(key,file.read_bytes(),compresslevel=9)
    check(dst,root)
def sums(zipfile,dst):
    records=verify_zip(zipfile)
    with dst.open('x',encoding='utf8') as f:
        for k,v in sorted(records.items()):f.write(v+'  '+ZIPROOT+k+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    cmd=p.add_subparsers(dest='action',required=True)
    for name,fields in [('verify',['root']),('make',['root','dst']),('check',['zipfile','root']),('sums',['zipfile','dst'])]:
        a=cmd.add_parser(name)
        for field in fields:a.add_argument(field,type=Path)
    options=vars(p.parse_args())
    globals()[options.pop('action')](**options)
