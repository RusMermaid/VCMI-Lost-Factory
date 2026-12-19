-- SPDX-License-Identifier: GPL-2.0-or-later
-- Battle moves dispatch to the mover. Install a single hidden listener
-- on the battle at setup, including later summons via the bonus tree.
local Base = require('battleEvent/battleEvent')
local M = require('technomage/field')
local Script = setmetatable({}, {__index=Base})
Script.__index = Script

function Script:onBattleSetup(server, battle, mage)
    if not mage:hasBonuses(M.listener) then
        server:addBattleBonus(battle, {
            type=M.listener.type, subtype=M.listener.subtype, val=1,
            stacking='lostfactory.field.observer', hidden=true,
            duration=ENUM.BonusDuration.oneBattle, sourceType=ENUM.BonusSource.other
        })
    end
end
return Script
