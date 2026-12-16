"""Recheck the recorded English, unforced two-capture Hotseat Battle Mode fight.

This is a receipt for one specific run, never a way to predict or force rolls.
Uses an extracted private fixture, PNG screenshots and the unmodified client
log. It stores numerical data and hashes only. No screenshot or glyph is saved.
"""
from pathlib import Path
from hashlib import sha256
import argparse,json,re
from paired import trace
from readout import Cards,Screen,font

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def fight(raw):
    lines=trace.excerpt(raw)
    assert not any(t.startswith(('ROLL ','HIDDEN ','BEFORE ')) for i,s,t in lines)
    all_orders=list()
    sub=[]
    for n,_,item in lines:
        if item.startswith('ORDER '):
            m=re.fullmatch(r"ORDER side '(\d+)', stackNumber '(\d+)', actionType '(\d+)', actionSubtype '(-?\d+)', target \{(.*?)\}",item)
            assert m, item
            row=[*map(int,m.groups()[:4]),[int(c)for c in m[5].split(',')if c]]
            all_orders.append(row)
            sub.append([])
        if sub:sub[-1].append((n,item))
    moves=[r[2]for r in all_orders]
    assert moves==[4,5,4,9,8,6,7,8,7,8,7,8,7,8,7,8],moves
    assert all_orders[:4]==[[0,4294967295,4,15,[100]],[0,0,5,-1,[60]],
                          [1,4294967295,4,41,[100]],[1,1,9,-1,[60]]]
    for i in (4,7,9,11,13,15):assert all_orders[i]==[0,0,8,-1,[99,100]]
    assert all_orders[5]==[0,0,6,-1,[]]
    for i in (6,8,10,12,14):
        who=0 if i in (6,10) else 1
        assert all_orders[i]==[who,who,7,-1,[]]
    events=lambda k:[s for _,s in sub[k]]
    assert 'CONSOLE The Magic Arrow does 45 damage to the Monks.' in events(0)
    assert "CONSOLE Adela casts 'Bless' on the Monks." in events(2)
    assert 'CONSOLE The Monks do 81 damage to the Copperjaw.' in events(3)
    for i,end,loss in [(4,6,50),(9,10,75)]:
        e=[s for j in range(i,end+1)for s in events(j)]
        assert e.count('RECEIVE BattleUnitsChanged')==2
        assert e.count('ROUND START')==2
        assert e.index('CONSOLE Devour holds Monks inside Copperjaw for two turns.')<e.index('CONSOLE The jaws open and release Monks.')
        assert 'CONSOLE Devour reduces the base Attack and Defense of Monks by '+str(loss)+'% for this battle.' in events(end)
        assert not any(' damage ' in s or s=='RECEIVE BattleAttack'for s in e)
    damage=[]
    for i in (7,11,13,15):
        hp=[int(m[1])for s in events(i) if(m:=re.search(r'The Copperjaw does (\d+) damage to the Monks?\.',s))]
        assert len(hp)==1 and 'RECEIVE BattleAttack'in events(i)
        assert not any('Devour' in s for s in events(i))
        damage+=hp
    assert damage==[71,84,77,23]
    assert 10*30-45-sum(damage)==0
    assert [i for i in range(len(sub)) if 'RECEIVE BattleResult' in events(i)]==[15]
    assert events(15).index('CONSOLE One Monk perishes.')<events(15).index('RECEIVE BattleResult')
    return dict(logSHA256=digest(raw),orders=all_orders,lines=[col[0][0]for col in sub],
                openingDamage=45,meleeDamage=damage,returnedAt=[100,100],lossPercent=[50,75])

def screens(root,lod):
    read=Cards(lod)
    tiny=font(lod,b'tiny.fnt',11)
    path=lambda k:root/(k+'.png')
    reference=Screen(path('mode-ready'),read.text)
    def queue(cell,i):return cell.img.crop((203+41*i,15,232+41*i,41)).tobytes()
    c,m=queue(reference,0),queue(reference,1)
    assert c!=m
    def local(cell):return cell.img.crop((684,264,707,314)).tobytes()
    under=local(Screen(path('mode-after'),read.text))
    data={}
    for key,layout,count in [('mode-ready','CM',9),('mode-wounded','CM',9),('mode-after','CC',0),
            ('mode-loaded','CC',0),('mode-wait','CC',0),('mode-returned','CM',9),('mode-card','CM',9),
            ('mode2-counter','MC',7),('mode3-after','CC',0),('mode3-card','CM',7),
            ('mode4-free','MC',4),('mode5-free','MC',1)]:
        cell=Screen(path(key),read.text)
        row=''
        totals=[]
        for i in range(10):
            square=queue(cell,i)
            assert square in (c,m),(key,i)
            name='C' if square==c else 'M'
            row+=name
            value=read.text.numbers(9)[cell.marks(44,11,221+41*i)]
            assert value==(1 if name=='C' else count)
            totals.append(value)
        assert row==layout*5
        assert (local(cell)==under)==(count==0)
        data[key]=dict(sha256=digest(path(key)),queue=row,counts=totals)
    for key,n,front,att,defense,bless in [
            ('mode-wounded',9,15,13,7,4),('mode-card',9,15,7,4,2),
            ('mode2-counter',7,4,7,4,2),('mode3-card',7,4,4,3,0),
            ('mode4-free',4,10,4,2,0),('mode5-free',1,23,4,2,0)]:
        card=read.read(path(key))
        assert card==dict(count=n,maxHP=30,frontHP=front,attack=[12,att],defense=[7,defense],
                          shots=[12,11],speed=[5,5]),(key,card)
        cell=Screen(path(key),tiny)
        marks=cell.marks(369,8,233,11)
        assert marks==(tiny.mask(str(bless))if bless else frozenset()),(key,bless)
        card.update(bless=bless,total=(n-1)*30+front)
        data[key]['card']=card
    return data

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('lod','images','raw','output'):p.add_argument(name,type=Path)
    a=p.parse_args()
    f=fight(a.raw)
    pics=screens(a.images,a.lod)
    assert [p['card']['total']for p in pics.values()if 'card'in p]==[255,255,184,184,100,23]
    result=dict(entry='Launcher / Hotseat / Battle Mode',profile='Preflight0, development artwork, 30%, ordinary client',fight=f,frames=pics)
    with a.output.open('x')as file:json.dump(result,file,indent=2);file.write('\n')
    print('PASS',len(f['orders']),'player orders, 12 turn queues, 6 unit panels, 2 returns, 1 result')
if __name__=='__main__':main()
