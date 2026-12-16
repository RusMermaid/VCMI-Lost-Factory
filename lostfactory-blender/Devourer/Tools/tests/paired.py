"""Compare the native battle console and selected packet types on two clients.
Use one complete, English-language battle in each log with no unrelated replay.
The optional --rookery checks a four-capture sequence using an observer on
the hosting client. Its map and observer belong in a private test profile.
The comparison concerns the sequence of packet names, not packet payloads.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import argparse,importlib.util,json,sys,re
# Load this kit's module explicitly. CPython also distributes a trace module.
src=Path(__file__).with_name('trace.py')
spec=importlib.util.spec_from_file_location("devourer_trace",src)
trace=importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)

def digest(msg):
    return sha256(msg).hexdigest()

def subhash(rows):
    return digest(('\n'.join(rows)+'\n').encode('utf8'))

def parse(row):
    return dict(re.findall(r'(\w+)=([^ ]+)',row))

def samples(lines,kind):
    return [parse(r) for n,t,r in lines if r.startswith(kind+' ')and r!='ROUND START']

def four(lines):
    trace.review(lines)
    A=samples(lines,'BEFORE')
    G=samples(lines,'HIDDEN')
    end=samples(lines,'RETURN')
    D=samples(lines,'DEATH')
    tick=samples(lines,'ROUND')
    bets=samples(lines,'ROLL')
    positions=samples(lines,'PLACE')
    assert len(A)==len(G)==len(bets)==4 and len(end)==2 and len(D)==len(positions)==1
    assert all(r['rate']=='100' and r['outcome']=='true'for r in bets)
    assert [k['captor']for k in A]==['0','0','1','1']
    assert [s['captor'] for s in tick]==['0','0','1','1','1']
    assert [(r['id'],r['side'],r['slot'],r['creature'])for r in A]==[('2','1','0','core:monk')]*4
    assert all(s['valid']=='false' and s['ghost']=='true'and s['alive']=='true' and s['hex']=='-1' and s['reach']=='0'for s in G+tick)
    assert all(s['valid']=='true'and s['ghost']=='false' and s['alive']=='true' for s in A+D+end)
    assert A[0]['hex']=='49' and A[0]['shots']=='11' and A[0]['bless']=='3'
    assert [s['bless']for s in tick[:2]]==['2','1']and end[0]['bless']=='1'
    assert A[0]['top']=='10' and (int(A[0]['count'])-1)*30+10==int(A[0]['hp'])
    assert all(s['shots']=='11'for s in A)
    assert all(s['count']==A[1]['count'] and s['hp']==A[1]['hp']and s['top']==A[1]['top']for s in A[2:])
    assert all(0<int(s['top'])<=30 and int(s['hp'])==30*(int(s['count'])-1)+int(s['top'])for s in A)
    assert A[0]['attack']=='13'and A[0]['defense']=='8'
    assert end[0]['attack']=='7' and end[0]['defense']=='5'
    assert D[0]['attack']=='4' and D[0]['defense']=='3'
    # The target defends just before the last two captures. Until the next
    # activation VCMI still shows the extra point from the defensive stance.
    assert all(s['attack']=='4' and s['defense']=='4'for s in [*A[2:],end[1]])
    assert D[0]['hex']==A[1]['hex']==end[0]['hex']
    assert A[2]['hex']==A[3]['hex']==end[1]['hex']=='139'
    choice=positions[0]
    assert choice['cells']=='32,66' and float(choice['radius'])==1 and choice['hex']==end[0]['hex']
    assert choice['cells'].split(',')[int(choice['pick'])-1]==choice['hex']
    sequence=[]
    for n,t,r in lines:
        if r.startswith('ORDER '):
            kind=re.search(r"actionType '(\d+)'",r)[1]
            if kind=='4':
                magic=re.search(r"actionSubtype '(\d+)'",r)[1]
                if magic in ('26','63'):sequence.append('armageddon'if magic=='26'else 'teleport')
            if "stackNumber '3'"in r and kind=='5'and r.endswith('target {49,}'):sequence.append('occupy')
            if "stackNumber '2'"in r and kind=='8':sequence.append('attack')
            if kind=='6':sequence.append('wait')
            if kind=='2':sequence.append('flee')
        elif r.startswith(('HIDDEN ','RETURN ','DEATH ')):sequence.append(r.split()[0].lower())
        elif r=='RECEIVE BattleResultsApplied':sequence.append('end')
    assert sequence==['hidden','occupy','armageddon','wait','return','attack','hidden','armageddon','death','teleport','hidden','return','hidden','flee','end'],sequence
    return dict(scriptedChance=100,group='Rookery',sequence=sequence,start=A,first=end[0],tie=choice,onDeath=D[0],
                third=end[1],pendingOnFlee=1)

def compare(host,client,stress=False):
    assert host.resolve()!=client.resolve()
    a=trace.excerpt(host)
    b=trace.excerpt(client)
    def texts(lines,what):
        return [r[len(what):]for _,_,r in lines if r.startswith(what)]
    p=texts(a,'RECEIVE ')
    c=texts(a,'CONSOLE ')
    assert c and p and texts(b,'RECEIVE ')==p and texts(b,'CONSOLE ')==c
    assert p.count('BattleResult')==p.count('BattleResultsApplied')==1
    assert p.index('BattleResult')<p.index('BattleResultsApplied')
    orders=texts(a,'ORDER ')
    assert orders and not texts(b,'ORDER ')and not samples(b,'ROLL')
    result=dict(host=digest(host.read_bytes()),guest=digest(client.read_bytes()),
                serverOrders=len(orders),messages=len(c),console_sha256=subhash(c),
                packetTypes=len(p),packetSequence_sha256=subhash(p),selectedPackets=dict(sorted(Counter(p).items())))
    if stress:result['observed']=four(a)
    return result

def transcript(host,summary,dest):
    """Store a selection of the battle trace, separate from the original log."""
    lines=trace.excerpt(host)
    proof=trace.review(lines)
    assert summary['host']==digest(host.read_bytes())
    assert sum(body.startswith('ORDER ')for _,_,body in lines)==summary['serverOrders']
    pick=('ORDER ','ATTEMPT ','BEFORE ','ROLL ','ROUND ','HIDDEN ','PLACE ','RETURN ','DEATH ','CONSOLE ')
    with dest.open('x',encoding='utf8')as f:
        print('VCMI 1.8.0 • 4255aa3 • Linux loopback / two clients',file=f)
        for key in ('host','guest','console_sha256','packetSequence_sha256'):
            print(key,summary[key],file=f)
        print('MATCH  %d server orders. Both clients have %d console messages and %d selected packet names in the same order.'%
              (summary['serverOrders'],summary['messages'],summary['packetTypes']),file=f)
        print('LOG    Physical lines and times from the host. ORDER and CONSOLE come from VCMI. Stack samples require the test observer.',file=f)
        for msg in proof:print(msg,file=f)
        for n,t,body in lines:
            if body.startswith(pick):
                print('%6d  %s  %s'%(n,t,body),file=f)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host',type=Path)
    parser.add_argument('guest',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--rookery',action='store_true')
    parser.add_argument('--trace',type=Path,help='optional selected lines for a private transcript')
    args=parser.parse_args()
    d=compare(args.host,args.guest,args.rookery)
    args.destination.parent.mkdir(exist_ok=True,parents=True)
    with args.destination.open('x',encoding='utf8')as sink:
        json.dump(d,sink,ensure_ascii=False,indent=2)
        sink.write('\n')
    print('PASS',d['serverOrders'],'host commands.',d['messages'],'console lines and',d['packetTypes'],'packet names matched in order.')
    if args.trace:transcript(args.host,d,args.trace)
    if args.rookery:print('Verified the occupied release cell, two global spells, an active wait, death, the stat cap and retreat.')
