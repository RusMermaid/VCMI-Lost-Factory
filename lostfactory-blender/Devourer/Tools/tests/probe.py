"""Generate a *separate*, instrumented 1.8 integration test mod.
Use the same slug in an isolated profile. Never overlay the production folder.
Rates are changed only in the copy. The added print statements send state to
the VCMI script logger and do not select, seed or advance any game action.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('mod',type=Path)
p.add_argument('folder',type=Path)
p.add_argument('--rate',type=int,choices=[0,20,30,100],help="force the same test chance on both tiers. Omit for the normal 20 and 30")
p.add_argument('--stats-example',action='store_true',help='Private 20/15 Monk control for the hero separation test only')
a=p.parse_args();src=a.mod.resolve();dest=a.folder.resolve()/'devourer'
assert (src/'mod.json').exists() and not dest.exists() and not src in dest.parents
shutil.copytree(src,dest)
def write(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
if a.rate is not None:
    f=dest/'Content/config/devourer/creatures.json'
    c=json.loads(f.read_text())
    for u in c.values():
        u['abilities']['devouring']['val']=a.rate
    write(f,c)
if a.stats_example:
    assert a.rate==100
    template=dest/'Content/config/devourer/creatures.json'
    c=json.loads(template.read_text())
    c['core:monk']=dict(attack=20,defense=15)
    write(template,c)
def change(path,edits):
    buf=path.read_text()
    for src,replacement in edits:
        assert buf.count(src)==1,(path,src)
        buf=buf.replace(src,replacement)
    path.write_text(buf)
scripts=dest/'Content/scripts/devourer'
watch="""
local function observer(event,holder,u)
    local h=u:getPosition()
    local hex=h:isValid() and h:getY()*17+h:getX() or -1
    local bless=u:getBonuses({type='ALWAYS_MAXIMUM_DAMAGE'})
    local duration=bless:size()>0 and bless:getBonus(1):getTurnsRemain() or -1
    print('BAYQA '..event..' captor='..holder:unitID()..' reach='..holder:getMovementRange()..
        ' id='..u:unitID()..' creature='..u:getCreature():getJsonKey()..' side='..u:getSide()..
        ' slot='..u:getSlot()..' hex='..hex..' count='..u:getCount()..' hp='..u:getAvailableHealth()..
        ' top='..u:getFirstHPleft()..' shots='..u:getShotsLeft()..' bless='..duration..
        ' attack='..u:getAttack(false)..' defense='..u:getDefense(false)..
        ' ghost='..tostring(u:isGhost())..' valid='..tostring(u:isValidTarget(false))..
        ' alive='..tostring(u:isAlive())..' canCast='..tostring(u:canCast()))
end
"""
change(scripts/'hold.lua',[
    ('local cells=187','local cells=187\n'+watch),
    ('local cell=target:getPosition()',"""observer('BEFORE',holder,target)
    local cell=target:getPosition()"""),
    ("    give(server,battle,holder,P,{type='SPELL_IMMUNITY'", """    observer('HIDDEN',holder,battle:getUnitByID(target:unitID()))
    give(server,battle,holder,P,{type='SPELL_IMMUNITY'"""),
    ("    return choices[server:rngInt(1,#choices)]","""    local picked=server:rngInt(1,#choices)
    local options={}
    for i,h in ipairs(choices) do options[i]=tostring(h:getY()*wide+h:getX()) end
    print('BAYQA PLACE id='..unit:unitID()..' radius='..best..' cells='..table.concat(options,',')..' pick='..picked..' hex='..options[picked])
    return choices[picked]"""),
    ('    if code%radix>1 then',"""    observer('ROUND',holder,battle:getUnitByID(math.floor(math.floor(code/radix)/cells)))
    if code%radix>1 then"""),
    ('    discard(server,battle,holder,\'SPELL_IMMUNITY\',P)',"""    discard(server,battle,holder,'SPELL_IMMUNITY',P)
    if captive then observer(paid and 'RETURN' or 'DEATH',holder,battle:getUnitByID(id)) end""")
])
change(scripts/'pressure.lua',[
    ('    if not server:rollAbility(battle,holder,self.val or 0) then return end',"""    local outcome=server:rollAbility(battle,holder,self.val or 0)
    print('BAYQA ROLL captor='..holder:unitID()..' id='..target:unitID()..' rate='..(self.val or 0)..' outcome='..tostring(outcome))
    if not outcome then return end""")
])
change(scripts/'strike.lua',[
    ('    if not candidate(actor,enemy,battle) then return Base.apply',"""    if enemy then
        print('BAYQA MELEE actor='..actor:unitID()..' subject='..actor:getCreature():getJsonKey()..
              ' id='..enemy:unitID()..' creature='..enemy:getCreature():getJsonKey()..
              ' wide='..tostring(enemy:getBackHex():isValid())..' initiallyEligible='..tostring(candidate(actor,enemy,battle))..
              ' loaded='..tostring(mechanism.held(actor)~=nil))
    end
    if not candidate(actor,enemy,battle) then return Base.apply""")])
meta=dest/'mod.json'
manifest=json.loads(meta.read_text())
manifest['description']='Instrumented private Hotseat test build. Only for a disposable profile.'
write(meta,manifest)
with (dest.parent/'test-sha256.txt').open('w') as log:
    for f in sorted(dest.rglob('*')):
        if f.is_file():print(hashlib.sha256(f.read_bytes()).hexdigest(),str(f.relative_to(dest.parent)),file=log)
print(dest)
