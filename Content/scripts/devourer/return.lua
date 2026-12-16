-- SPDX-License-Identifier: GPL-2.0-or-later
local Base=require("spells/spellEffect")
local mechanism=require("devourer/hold")
local Script=setmetatable({},{__index=Base})
Script.__index=Script
function Script:apply(mechanics,server,target)
    local holder=mechanics:getUnitCaster()
    if holder then mechanism.open(server,mechanics:getBattle(),holder,true) end
end
return Script
