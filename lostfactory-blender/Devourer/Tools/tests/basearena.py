"""Verify the Devourer fight in Hotseat Battle Mode using the Russian setting.
Read the command sequence, packet boundaries, native queue and game cards.
Verification is for a particular normal 20% fight, never a forced seed.
Local SDL2_ttf and the matching VCMI font directory are required.
"""
from pathlib import Path
from PIL import Image
import argparse,re,json
from paired import trace
from noto_check import Label,Register,load,sha

def fight(raw):
    data=trace.excerpt(raw)
    turns=[];parts=[];lines=[]
    for n,_,s in data:
        assert not s.startswith(('ROLL ','HIDDEN ','BEFORE '))
        if s.startswith('ORDER '):
            m=re.fullmatch(r"ORDER side '(\d+)', stackNumber '(\d+)', actionType '(\d+)', actionSubtype '(-?\d+)', target \{(.*?)\}",s)
            assert m,s
            turns.append([*map(int,m.groups()[:4]),[int(x)for x in m[5].split(',')if x]])
            parts.append([])
            lines.append(n)
        if parts:parts[-1].append(s)
    attack=[0,0,8,-1,[99,100]]
    monk=[1,1,7,-1,[]]
    wait=[0,0,6,-1,[]]
    defend=[0,0,7,-1,[]]
    assert turns==[[0,4294967295,4,15,[100]],[0,0,5,-1,[58]],
                   [1,4294967295,4,41,[100]],[1,1,9,-1,[58]],
                   [0,0,5,-1,[64]],monk,attack,monk,attack,monk,attack,wait,defend,
                   attack,monk,attack,wait,defend,attack,monk,attack],turns
    assert 'CONSOLE The Magic Arrow does 45 damage to the Monks.'in parts[0]
    assert "CONSOLE Adela casts 'Bless' on the Monks." in parts[2]
    assert 'CONSOLE The Monks do 89 damage to the Devourer.' in parts[3]
    for start,loss in [(10,50),(15,75)]:
        e=sum(parts[start:start+3],[])
        assert e.count('RECEIVE BattleUnitsChanged')==2
        assert e.count('ROUND START')==2
        assert e.index('CONSOLE Отряд Monks в захвате у Devourer.')<e.index('CONSOLE Челюсти разжались. Освобождён отряд Monks.')
        assert f'CONSOLE Поглощение снижает базовые атаку и защиту отряда Monks на {loss}% до конца боя.' in parts[start+2]
        assert not any(' damage 'in s or s=='RECEIVE BattleAttack'for s in e)
    damage=[]
    for i in (6,8,13,18,20):
        hp=[int(m[1])for s in parts[i]if(m:=re.search(r'The Devourer does (\d+) damage to the Monks?\.',s))]
        assert len(hp)==1 and 'RECEIVE BattleAttack' in parts[i]
        assert not any('захвате у' in s for s in parts[i])
        damage+=hp
    assert damage==[62,54,66,62,11]
    assert 300-45-sum(damage)==0
    assert [i for i,p in enumerate(parts)if 'RECEIVE BattleResult' in p]==[20]
    assert parts[-1].index('CONSOLE One Monk perishes.')<parts[-1].index('RECEIVE BattleResult')
    return dict(logSHA256=sha(raw),orders=turns,lines=lines,openingDamage=45,meleeDamage=damage,
                captures=[11,16],release=[13,18],hex=100,lossPercent=[50,75])

def check(ttf,root):
    f=Label(ttf/'NotoSerif-Medium.ttf',11)
    n=Label(ttf/'NotoSerif-Bold.ttf',13)
    t=Label(ttf/'NotoSans-Medium.ttf',9)
    fonts={a.ttf.name:sha(a.ttf)for a in (f,n,t)}
    numbers=Register(f,list(range(281)),36)
    counts=Register(n,list(range(1,40)),19)
    skills=Register(f,[str(i)for i in range(36)]+[f'{j} ({i})' for i in range(36)
               for j in [1,3,5,7,12,19,22] if i!=j],60)
    scores=[]
    def field(reg,im,y,r=487,minimum=.93):
        v,score,margin=reg.read(im,r,y,minimum,.022)
        scores.append([score,margin])
        return v
    path=lambda k:root/(k+'.png')
    def crop(k,area):
        with Image.open(path(k))as picture:
            assert picture.size==(800,600)
            return picture.convert('RGB').crop(area).tobytes()
    def head(k,i):return crop(k,(203+41*i,15,232+41*i,41))
    d,m=head('base-wounded',0),head('base-wounded',1)
    assert d!=m
    scene=lambda k:crop(k,(687,264,708,311))
    absent=scene('base3-strike')
    data={}
    queue={'base-wounded':'DM','base-ready':'DM','base2-free':'MD','base5-free':'MD','base7-free':'MD'}
    for j in (3,5):
        for k in ('before','strike','wait','loaded','returned','card'):
            queue[f'base{j}-'+k]='DD' if k in ('strike','wait','loaded')else 'DM'
    for key,layout in queue.items():
        order=''.join({d:'D',m:'M'}[head(key,i)]for i in range(10))
        assert order==layout*5,(key,order)
        assert (scene(key)==absent)==(layout=='DD'),key
        data[key]=dict(sha256=sha(path(key)),queue=order)
    for key,atk,dfs,qty,hp,bless in [
        ('base-wounded','12 (13)','7 (8)',9,15,3),('base2-free','12 (13)','7',7,13,3),
        ('base3-before','12 (13)','7 (8)',5,19,1),('base3-card','12 (7)','7 (4)',5,19,0),
        ('base5-free','12 (7)','7 (4)',3,13,0),
        ('base5-before','12 (7)','7 (5)',3,13,0),('base5-card','12 (4)','7 (3)',3,13,0),
        ('base7-free','12 (4)','7 (2)',1,11,0)]:
        im=load(path(key))
        assert f.score(im,'Health',362,264)>.97
        triplet=[field(skills,im,264+dy)for dy in (-76,-57,-38)]
        assert triplet==[atk,dfs,'12 (11)'],(key,triplet)
        assert field(numbers,im,264)==30 and field(numbers,im,283)==hp
        assert field(counts,im,308,285,.83)==qty
        duration=[t.score(im,str(i),233,368)for i in range(1,10)]
        if bless:assert duration.index(max(duration))+1==bless and max(duration)>.89,(key,duration)
        else:assert max(duration)<.59,(key,duration)
        data[key].update(count=qty,frontHP=hp,total=30*(qty-1)+hp,shots=11,bless=bless,attack=atk,defense=dfs)
    for j,hp in [(3,58),(5,47)]:
        key=f'base{j}'
        before=key+'-before';after=key+'-card'
        for region in [(410,225,488,241),(459,282,488,298),(255,307,286,326)]:
            assert crop(before,region)==crop(after,region)
        im=load(path(key+'-loaded'))
        assert [field(numbers,im,h) for h in [235,254]]==[205,hp]
        spent=1 if j==3 else 3
        assert [field(skills,im,h) for h in [273,292]]==['5 (0)',f'{spent} (0)']
        data[key+'-loaded'].update(frontHP=hp,speed=0,casts=0,spent=spent)
    for key,stat,hp,spd in [('ru2-devourer',19,205,5),('ru2-copper',22,260,7)]:
        im=load(path(key))
        assert [field(numbers,im,h,minimum=.90)for h in [180,199,256,294]]==[stat,stat,hp,spd]
        data[key]=dict(sha256=sha(path(key)),attack=stat,defense=stat,health=hp,speed=spd)
    for a in (f,n,t):a.close()
    print('Checked',len(data),'frames,',len(queue),'queue strips and',len(scores),'numeric fields')
    return dict(fontSHA256=fonts,readings=len(scores),minCorrelation=min(i[0]for i in scores),
                minMargin=min(i[1]for i in scores),frames=data)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('ttf','images','raw','output'):p.add_argument(name,type=Path)
    a=p.parse_args()
    result=dict(entry='Hotseat / Battle Mode / Devourer, Russian game setting, 20%, no observer',
                fight=fight(a.raw),**check(a.ttf,a.images))
    assert not a.output.exists()
    a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('PASS two complete returns, identical ammunition, count and front HP boxes, 50 and 75 percent, final ordinary damage')
