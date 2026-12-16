"""Review an unmodified VCMI client log, optionally with a separate probe.
Export just the battle commands, packets, console and state assertions.
Full paths, user profiles and machine logs stay in the private test directory.
"""
from pathlib import Path
import argparse,re,hashlib
def excerpt(path,skip=0):
    lines=[]
    for i,line in enumerate(path.read_text(errors='replace').splitlines(),1):
        if i<=skip:continue
        timestamp=re.search(r'^\[\d+-\d+-\d+ (\d+:\d+:\d+\.\d+)\]',line)
        if not timestamp:continue
        if ' - BAYQA ' in line:
            body=line.split(' - BAYQA ',1)[1]
            if body.startswith('MELEE '):body='ATTEMPT '+body[6:]
        elif ' global - Making action: {BattleAction: ' in line:
            body='ORDER '+line.split('{BattleAction: ',1)[1].rstrip('}')+'}'
        elif ' global - Next round starts' in line:body='ROUND START'
        elif ' - CBattleConsole message: ' in line:
            body='CONSOLE '+line.split(' - CBattleConsole message: ',1)[1]
        elif 'Received CPack of type' in line:
            packet=re.sub(r'^[0-9]+','',line.split('type ')[-1])
            if packet not in ('BattleObstaclesChanged','BattleUnitsChanged','BattleStackMoved','BattleStackAttacked','BattleAttack','BattleTriggerEffect','BattleSpellCast','BattleAnimationPlayed','BattleResult','BattleResultsApplied','BattleNextRound','BattleLogMessage','BattleUnitsRefreshed','BattleSetActiveStack','BattleEffectsSet','SetStackEffect','StacksInjured'):continue
            body='RECEIVE '+packet
        else:continue
        lines.append((i,timestamp[1],body))
    return lines
def review(lines):
    assert lines and any(t.startswith('ORDER') for n,s,t in lines)
    # This validator expects a single Hotseat fight. An ending can legitimately
    # leave a pending hold when the surrender/flee action resolves the armies.
    seen={};pending={};proof=[];attempts=0;hits=0
    matches=('id','creature','side','slot','count','hp','top','shots','captor')
    for i,t,line in lines:
        tag=line.split()[0]
        if line=='ROUND START' or tag not in ('BEFORE','HIDDEN','ROUND','RETURN','DEATH','ROLL','ATTEMPT'):continue
        m=dict(re.findall(r'(\w+)=([^ ]+)',line))
        if tag=='ROLL':
            attempts+=1
            if m['rate']=='0':assert m['outcome']=='false'
            if m['rate']=='100':assert m['outcome']=='true'
            hits+=int(m['outcome']=='true')
        if tag in ('ROLL','ATTEMPT'):continue
        k=m['id'];assert m['alive']=='true',(line,i)
        if tag=='BEFORE':
            assert k not in pending and m['valid']=='true' and m['ghost']=='false'
            pending[k]=m;seen[k]=[tag]
            assert all(k==s or m['captor']!=o['captor'] for s,o in pending.items())
            continue
        before=pending[k]
        for key in matches:assert m[key]==before[key],(i,key,before,m)
        seen[k].append(tag)
        if tag in ('ROUND','HIDDEN'):
            assert m['ghost']=='true' and m['hex']=='-1' and m['valid']=='false' and m['reach']=='0'
        else:
            assert 'HIDDEN' in seen[k] and m['valid']=='true' and m['ghost']=='false' and int(m['hex'])>=0
            proof.append('PASS   ID '+k+(' freed on death' if tag=='DEATH' else ' released on activation')+' from '+before['hex']+' to '+m['hex']+
                    ' with '+m['count']+' units, '+m['hp']+' HP, '+m['top']+' front HP and '+m['shots']+' shots. Bless '+before['bless']+' to '+m['bless']+'.')
            del pending[k]
    if not attempts and not seen:
        return ['The log has no observer samples for rolls or stack identity. Check the commands, packets and console below.']
    proof.insert(0,str(attempts)+' roll(s), '+str(hits)+' success(es), '+str(len(pending))+' hold(s) at end of log.')
    return proof
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--skip',type=int,default=0)
    a=p.parse_args()
    lines=excerpt(a.source,a.skip)
    proof=review(lines)
    with a.output.open('w') as f:
        print('VCMI 1.8.0 • 4255aa3 • Linux Hotseat / private',file=f)
        print('SHA-256 of original client log',hashlib.sha256(a.source.read_bytes()).hexdigest(),file=f)
        print('Time and physical line numbers from the client log. Diagnostic copies can also record observer samples.',file=f)
        print('ORDER and RECEIVE are trace entries. CONSOLE records game text.\n',file=f)
        print('\n'.join(proof),file=f)
        for n,t,text in lines:print('%6d  %s  %s'%(n,t,text),file=f)
    print(*proof,sep='\n')
