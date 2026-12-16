"""Match UI panels against server witnesses on both clients, plus the
separate 20/15 creature test. Requires original screenshots and H3bitmap.lod
in a private profile. Outputs numbers and file digests, never retail pixels.
"""
from pathlib import Path
import json,hashlib,argparse
from readout import Cards

def read(reader,source,tag,world=False):
    path=source/(tag+'.png')
    result=reader.read(path,world)
    result['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return result
def battle(reader,folder,witness,guest):
    # The defence stance lasts until the next actual turn of the Monks.
    # The first card during the hold's third release still includes it.
    cardmap={
        'before':witness['start'][0],
        'id':witness['first'],
        'second-id':witness['onDeath'],
        'third-id':witness['third'],
        'plain-id':dict(witness['third'],defense=witness['onDeath']['defense'])}
    if not guest:cardmap['second-base']=witness['start'][1]
    got={}
    for tag,s in cardmap.items():
        p=read(reader,folder,'lan-'+tag)
        assert p['count']==int(s['count'])
        assert p['maxHP']==30 and p['frontHP']==int(s['top'])
        assert (p['count']-1)*p['maxHP']+p['frontHP']==int(s['hp'])
        assert p['attack']==[12,int(s['attack'])]
        assert p['defense']==[7,int(s['defense'])]
        assert p['shots']==[12,int(s['shots'])]
        assert p['speed']==[5,5]
        got[tag]=p
    if guest:
        p=read(reader,folder,'lan-restore',True)
        assert p['attack']==[12,13]and p['defense']==[7,8]and p['shots']==[12,12]
        assert p['count']==int(witness['start'][3]['count'])
        got['world']=p
    return got
def example(reader,folder,prefix):
    values={}
    for i,(tag,att,defence)in enumerate([('before',40,32),('first',30,25),('second',25,21),('third',25,21)]):
        p=read(reader,folder,prefix+'-'+tag)
        assert p['attack']==[20,att]and p['defense']==[15,defence]
        assert p['shots']==[12,12]and p['frontHP']==30 and p['maxHP']==30
        if i:assert p['count']==values['before']['count']
        values[tag]=p
    return values
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for name in ('h3bitmap','host','guest','report','hero','out'):a.add_argument(name,type=Path)
    a.add_argument('--prefix',default='receipt')
    args=a.parse_args()
    reader=Cards(args.h3bitmap)
    w=json.loads(args.report.read_text())['observed']
    data=dict(hero=example(reader,args.hero,args.prefix),
              host=battle(reader,args.host,w,False),
              guest=battle(reader,args.guest,w,True))
    for key in set(data['guest'])&set(data['host']):
        a,b=[data[k][key]for k in ['host','guest']]
        assert all(a[x]==b[x]for x in a if x!='sha256')
    with args.out.open('x')as f:json.dump(data,f,indent=2);f.write('\n')
    print('PASS',sum(map(len,data.values())),'native cards using two bitmap fonts')
