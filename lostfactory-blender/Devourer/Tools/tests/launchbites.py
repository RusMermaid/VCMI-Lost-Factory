"""Check two specific Hotseat Battle Mode games after ordinary ZIP import.
Pass the owner's original English H3bitmap.lod, then each private log and
screenshot folder in base / upgraded order. Outputs contain numbers and
file hashes only. The test never changes a game or supplies a random seed.
"""
from pathlib import Path
import re,hashlib,json,argparse
from paired import trace
from readout import Cards,Screen,font

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def commands(log,unit,damage):
    base=unit=='Devourer'
    lines=trace.excerpt(log)
    orders=[];groups=[];where=[]
    for n,t,s in lines:
        assert not s.startswith(('ROLL ','HIDDEN ','BEFORE '))
        if s.startswith('ORDER '):
            m=re.fullmatch(r"ORDER side '(\d+)', stackNumber '(\d+)', actionType '(\d+)', actionSubtype '(-?\d+)', target \{(.*?)\}",s)
            assert m,s
            orders.append([*map(int,m.groups()[:4]),[int(j)for j in m[5].split(',')if j]])
            where.append(n)
            groups.append([])
        if groups:groups[-1].append(s)
    move=58 if base else 60
    expected=[[0,4294967295,4,15,[100]],[0,0,5,-1,[move]],[1,4294967295,4,41,[100]],[1,1,9,-1,[move]]]
    if base:expected += [[0,0,5,-1,[64]],[1,1,7,-1,[]]]
    off=len(expected)
    assert 'CONSOLE The Magic Arrow does 45 damage to the Monks.' in groups[0]
    assert "CONSOLE Adela casts 'Bless' on the Monks." in groups[2]
    assert f'CONSOLE The Monks do {89 if base else 81} damage to the {unit}.' in groups[3]
    history=[];hp=255;captured=0
    for j,amount in enumerate(damage):
        i=off+2*j
        expected.append([0,0,8,-1,[99,100]])
        if j<5:
            k=1 if amount else 0
            expected.append([k,k,7,-1,[]])
        seq=sum(groups[i:i+2],[])
        action=dict(command=i+1,logLine=where[i],beforeHP=hp,damage=amount)
        if not amount:
            captured+=1
            penalty=50 if captured==1 else 75
            assert seq.count('RECEIVE BattleUnitsChanged')==seq.count('ROUND START')==2
            assert f'CONSOLE Devour holds Monks inside {unit} for two turns.' in groups[i]
            assert 'CONSOLE The jaws open and release Monks.' in groups[i+1]
            assert f'CONSOLE Devour reduces the base Attack and Defense of Monks by {penalty}% for this battle.' in groups[i+1]
            assert not any(' damage 'in s or s=='RECEIVE BattleAttack'for s in seq)
            action.update(releaseCommand=i+2,penaltyPercent=penalty)
        else:
            actual=[int(m[1])for s in seq if(m:=re.search(r'The '+unit+r' does (\d+) damage to the Monks?\.',s))]
            assert actual==[amount] and 'RECEIVE BattleAttack' in groups[i],(actual,i)
            assert not any('Devour holds' in s for s in seq)
        hp-=amount
        action['afterHP']=hp
        history.append(action)
    assert hp==0 and orders==expected,(hp,orders)
    assert [i for i,p in enumerate(groups)if 'RECEIVE BattleResult'in p]==[len(orders)-1]
    assert groups[-1].index('CONSOLE One Monk perishes.')<groups[-1].index('RECEIVE BattleResult')
    return dict(logSHA256=sha(log),orders=orders,lines=where,openingDamage=45,bites=history)
def check(unit,log,root,lod,ground):
    base=unit=='Devourer'
    damage=[52,60,55,0,69,19]if base else[77,70,0,0,86,22]
    result=commands(log,unit,damage)
    read=Cards(lod);tiny=font(lod,b'tiny.fnt',11)
    def cell(key):return Screen(root/(key+'.png'),read.text)
    def portrait(s,i):return s.img.crop((203+41*i,15,232+41*i,41)).tobytes()
    ref=cell('shot2-card')
    names={portrait(ref,0):unit[0],portrait(ref,1):'M'}
    assert len(names)==2
    result.update(entry='Launcher / Multiplayer / Hotseat / Battle Mode',chance=20 if base else 30,frames={})
    pics=result['frames']
    def screen(key,count,who=None):
        c=cell(key)
        q=''.join(names[portrait(c,i)]for i in range(10))
        totals=[read.text.numbers(9)[c.marks(44,11,221+41*i)]for i in range(10)]
        u=unit[0]
        pair=(u+'M' if who!='M' else 'M'+u)if count else u+u
        assert q==pair*5,(key,q,pair)
        assert totals==[1 if k==u else count for k in q],(key,totals)
        assert (c.img.crop((684,264,707,314)).tobytes()==ground)==(count==0),key
        pics[key]=dict(sha256=sha(c.source),queue=q,counts=totals)
    def panel(key,hp,a,d,bless,who=None):
        count=(hp+29)//30
        screen(key,count,who)
        path=root/(key+'.png')
        card=read.read(path)
        assert card==dict(count=count,maxHP=30,frontHP=hp-30*(count-1),attack=[12,a],defense=[7,d],shots=[12,11],speed=[5,5]),(key,card)
        marks=Screen(path,tiny).marks(369,8,233,11)
        assert marks==(tiny.mask(str(bless))if bless else frozenset()),(key,bless)
        card.update(bless=bless,total=hp)
        pics[key]['card']=card
        return card
    screen('mode-blue',9,'M')
    panel('mode-wounded',255,13,7,4)
    if base:panel('mode-start',255,13,8,3)
    states=[(13,8,2),(13,8,1),(13,8,0),(7,4,0),(7,5,0)] if base else [(13,7,4),(13,8,2),(7,4,0),(4,2,0),(4,3,0)]
    for n,(a,d,boon)in enumerate(states,1):
        event=result['bites'][n-1]
        k='shot'+str(n)
        card=panel(k+'-card',event['afterHP'],a,d,boon,'M'if n==1 and not base else None)
        if not event['damage']:
            prior=pics['shot'+str(n-1)+'-card']['card']
            for f in ['total','frontHP','count','shots','speed','maxHP']:assert card[f]==prior[f]
            screen(k+'-hold',0)
            screen(k+'-bite',0)
            screen(k+'-again',card['count'])
    result['victoryImage']=sha(root/'shot6-check.png')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['lod','dlog','dshots','clog','cshots','out']:p.add_argument(k,type=Path)
    a=p.parse_args()
    ground=Screen(a.cshots/'shot3-hold.png',font(a.lod)).img.crop((684,264,707,314)).tobytes()
    data={}
    for unit,raw,pictures in [('Devourer',a.dlog,a.dshots),('Copperjaw',a.clog,a.cshots)]:
        f=check(unit,raw,pictures,a.lod,ground)
        data[unit]=f
        print(unit,len(f['orders']),'orders',len(f['frames']),'queues',sum('card'in s for s in f['frames'].values()),'panels')
    with a.out.open('x')as stream:json.dump(data,stream,indent=2);stream.write('\n')
    print('PASS 12 primary orders, 3 captures, 2 victories')
if __name__=='__main__':main()
