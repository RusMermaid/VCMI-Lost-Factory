-- SPDX-License-Identifier: GPL-2.0-or-later
local Base = require("battleEvent/battleEvent")
local mechanism=require('devourer/hold')
local Script = setmetatable({}, {__index = Base})
Script.__index = Script
function Script:onUnitSpellcast(server,battle,holder,target,payload)
    if payload.spell or not target or target:isGhost() or not target:isAlive() or mechanism.held(holder) then return end
    if not server:rollAbility(battle,holder,self.val or 0) then return end
    mechanism.select(server,battle,holder,target)
end
function Script:onRoundStart(server,battle,unit)
    mechanism.advance(server,battle,unit)
end
function Script:onDeath(server,battle,unit)
    mechanism.open(server,battle,unit,false)
end
return Script
