-- SPDX-License-Identifier: GPL-2.0-or-later
local Base=require('spells/spellEffect')
local mechanism=require('devourer/hold')
local Script=setmetatable({},{__index=Base})
Script.__index=Script
function Script:apply(mechanics,server,_)
    local holder=mechanics:getUnitCaster()
    if not holder then return end
    local battle=mechanics:getBattle()
    local target=mechanism.consume(server,battle,holder)
    if not target or not target:isAlive() or target:isGhost() or not target:isValidTarget(false) then return end
    if mechanism.close(server,battle,holder,target) then
        server:appendLog(battle,{append={'devourer.action.capture'},replaceStrings={
            target:getCreature():getNameTextID(target:getCount()),
            holder:getCreature():getNameTextID(holder:getCount())}})
        server:refreshBattleUnits(battle)
    end
end
return Script
