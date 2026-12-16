"""Check the server commands and client messages of the private Marl test.

Inputs are a Hotseat client log and the first line offset for the battle.
The script checks four separate paths and follows the orders onto the same
tiles after the first two machines vacate them. Hexes in the accompanying
captures come from the two human player views. No part of this runs in VCMI.
"""
from pathlib import Path
import re,sys,hashlib
from trace import excerpt
def main(source,first,output):
    rows=excerpt(source,int(first.read_text()))
    assert rows
    starts=[i for i,(_,_,x) in enumerate(rows) if x.startswith('ORDER')]
    groups=[rows[a:b] for a,b in zip(starts,starts[1:]+[len(rows)])]
    def count(x,name):
        return sum(t=='RECEIVE '+name for no,clock,t in x)
    assert count(groups[0],'BattleObstaclesChanged')==8
    assert any('casts \'Land Mine\'' in t for n,c,t in groups[0])
    heading=[
        'Marl  •  VCMI 4255aa3  •  Linux Hotseat',
        'Red had three creatures in each 7B stack. Blue had Expert Fire Magic.',
        'The spell book placed eight obstacles. The ground is Dirt. No native types.',
        'The game log from which this was extracted has SHA-256 '+hashlib.sha256(source.read_bytes()).hexdigest()+'.',
        'The first column in the transcript is the line number in the captured client log.',
        'For each move the check below includes packets through the next order.',
        'No combat parameters or rates were changed for the test.',
        '']
    moves=[]
    report=[]
    for group in groups:
        number,time,line=group[0]
        command=re.search(r"stackNumber '(\d+)', actionType '5'.*?target \{(\d+),",line)
        if not command:continue
        stack,hexagon=map(int,command.groups())
        actor={0:'Copperjaw',1:'Devourer',2:'Pikemen',3:'Copperjaw',4:'Devourer'}[stack]
        assert count(group,'BattleStackMoved')>0
        assert not count(group,'BattleAttack')
        if stack==2 and hexagon in [56,74]:
            assert count(group,'BattleObstaclesChanged')==count(group,'BattleSpellCast')==1
            assert any(t.endswith('The Land Mine does 140 damage to the Pikemen.') for n,c,t in group)
            assert any(t.endswith('14 Pikemen perish.') for n,c,t in group)
            assert count(group,'StacksInjured')>0
            report.append(f'PASS   {actor} on hex {hexagon} triggered the mine, lost 140 HP and 14 creatures.')
        else:
            assert count(group,'BattleObstaclesChanged')==count(group,'BattleSpellCast')==0
            assert not any('damage to the' in t or 'perish' in t for n,c,t in group)
            if hexagon in [56,74,26,177]:
                report.append(f'PASS   {actor} on hex {hexagon} triggered no mine. No removal or damage message.')
        moves.append((stack,hexagon))
    assert moves==[(0,26),(3,74),(1,56),(4,177),(2,36),(1,23),(2,56),(3,109),(2,74)],moves
    body=[f'{n:>7}    {clock}    {message}' for n,clock,message in rows]
    output.write_text('\n'.join(heading+report+['']+body)+'\n')
    print(*report,sep='\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
