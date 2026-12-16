"""Read back VCMI 1.8.0 English Hotseat siege cards and movement commands.
The two isolated scenarios use the same army against two Citadels.
Supply a log per battle or skip preceding lines in a shared log. This check
looks only at the colour and shape of the digits and the recorded orders.
It cannot measure timing or tell whether an inactive stack was clickable.
"""
import argparse,hashlib,json,re
from pathlib import Path
from readout import Cards
from trace import excerpt

def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def cards(reader,images,tag,actor):
    readings=[]
    for kind in ['before','after']:
        f=images/(tag+'-'+actor+'-'+kind+'.png')
        r=reader.read(f)
        r.update(source=f.name,sha256=sha(f))
        readings.append(r)
    return readings

def hp(row):
    return (row['count']-1)*row['maxHP']+row['frontHP']

def observed(reader,imgs,f,skip,tower):
    records=excerpt(f,skip)
    tag='ice'if tower else'rust'
    obstacles={'Barbs':70,'Land Mine':150}
    data=[]
    # The client receives some end-of-round packets after the server has
    # started the next round. Associate console damage and displacement
    # with the move, ignoring auto-resolved turret and catapult commands.
    rx=re.compile(r"^ORDER side '0', stackNumber '(\d+)', actionType '5', actionSubtype '-1', target \{(\d+),\}")
    effect=re.compile(r'^CONSOLE The (Barbs|Land Mine) does (\d+) damage to the (Copperjaws|Devourers|Behemoths)\.$')
    record=None
    for no,time,s in records:
        if s=='RECEIVE BattleResult':break
        m=rx.match(s)
        if m:
            record=dict(order=no,stack=int(m[1]),target=int(m[2]),moves=[],changes=[],hits=[])
            data.append(record)
        elif record:
            if s=='RECEIVE BattleStackMoved':record['moves'].append(no)
            if s=='RECEIVE BattleObstaclesChanged':record['changes'].append(no)
            m=effect.match(s)
            if m:
                assert m[1]==('Land Mine'if tower else 'Barbs')
                assert int(m[2])==obstacles[m[1]]
                group=('','Copperjaws','Devourers','Behemoths')[record['stack']]
                assert m[3]==group
                record['hits'].append(dict(message=no,kind=m[1],damage=int(m[2]),unit=group))
    assert all(m['moves']and len(m['hits'])==len(m['changes'])for m in data)
    starts={1:59,2:91,3:144}
    assert len(data)>=6
    assert {m['stack']:m['target'] for m in data[:3]}==starts
    assert not any(m['hits']for m in data[:3])
    planned=[(1,61,'copper',260),(2,77,'base',205),(3,146,'control',160)]
    if tower:planned.extend([(3,77,'follow1',160),(3,61,'follow2',160)])
    readings={}
    for num,dest,subject,maximum in planned:
        pair=[x for x in data if x['stack']==num and x['target']==dest]
        assert len(pair)==1,(num,dest,pair)
        action=pair[0]
        before,after=cards(reader,imgs,tag,subject)
        assert before['maxHP']==after['maxHP']==maximum
        assert before['attack']==after['attack']
        assert before['defense'][0]==after['defense'][0]
        loss=hp(before)-hp(after)
        actual=sum(d['damage']for d in action['hits'])
        expected=150 if tower and num==3 else 0 if tower else 70
        assert actual==loss==expected and len(action['hits'])==int(expected>0)
        assert before['defense'][1]-after['defense'][1]==(0 if tower else 3)
        assert before['speed']==after['speed']
        if subject in ('base','copper'):
            speed=5 if subject=='base'else 7
            assert before['speed']==[speed,speed+int(not tower)]
        if subject.startswith('follow'):
            first=readings['base' if dest==77 else 'copper']['order']
            assert first['order']<action['order']
            assert first['target']==dest
            assert any(m['stack']==first['stack'] and first['order']<m['order']<action['order'] and m['target']!=dest for m in data)
        readings[subject]=dict(order=action,before=before,after=after,loss=loss)
    return dict(log=sha(f),skip=skip,checks=readings)

def machine_test(reader,a):
    tower=observed(reader,a.images,a.tower,a.tower_skip,True)
    factory=observed(reader,a.images,a.factory,a.factory_skip,False)
    for actor in ['base','copper','control']:
        left=tower['checks'][actor]
        right=factory['checks'][actor]
        assert left['order']['target']==right['order']['target']
        assert left['before']['count']==right['before']['count']==33
    return dict(tower=tower,factory=factory)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for item in ('h3bitmap','images','tower','factory','output'):p.add_argument(item,type=Path)
    for item in ('tower','factory'):p.add_argument('--'+item+'-skip',type=int,default=0)
    a=p.parse_args()
    data=machine_test(Cards(a.h3bitmap),a)
    with a.output.open('x')as s:json.dump(data,s,indent=2);s.write('\n')
    for town,tests in data.items():
        for key,values in tests['checks'].items():
            print('PASS',town,key,values['order']['target'],values['loss'],'damage',
                  values['before']['defense'],'to',values['after']['defense'])
