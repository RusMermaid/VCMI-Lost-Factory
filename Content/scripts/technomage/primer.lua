-- SPDX-License-Identifier: GPL-2.0-or-later
-- Keep the client's ordinary shot, portraits and combat arithmetic.
-- This cue has no attack, ammo use, retaliation or damage of its own.
local Base = require('battleEvent/battleEvent')
local M = require('technomage/field')
local Script = setmetatable({}, {__index=Base})
Script.__index = Script

local late = 'lostfactory.grenadier.alreadyHit'
local bearer = 'hota.factory:halflingGrenadier'
local first = {type='FIRST_STRIKE', subtype='damageTypeRanged'}

-- isCounter covers late retaliation as well as first strike. A blinded
-- stack can wake up when hit and return fire *after* taking the hit.
-- Remember that opening attack on its primary target until this action
-- ends. Nothing here changes how or whether the stack can respond.
function Script:onBeforeAttacked(server, battle, unit, other, hit)
    if not hit.ranged or hit.isCounter or hit.attackIndex ~= 0 then return end
    local target = hit.targets and hit.targets[1]
    if not target or not target.unit or target.unit:unitID() ~= unit:unitID() then return end
    if unit:hasBonuses({type='NOT_ACTIVE'}) or not unit:hasBonuses(first) then
        if not M.get(unit, late) then
            M.put(server, battle, unit, late, {type='NONE', val=1}, bearer)
        end
    end
end

function Script:onAfterAttack(server, battle, unit, other, hit)
    if not hit.ranged or not hit.isCounter or hit.attackIndex ~= 0 then return end
    if not unit:isAlive() or not other then return end
    if not unit:hasBonuses(first) or M.get(unit, late) then return end
    -- Match shouldRotate on the existing 17-column staggered field.
    -- The victim here is the one who originally shot at our Grenadier.
    local function column(h) return h:getX()*2+1-h:getY()%2 end
    local delta = column(other:getPosition()) - column(unit:getPosition())
    local right = delta > 0 or (delta == 0 and unit:getSide() == ENUM.BattleSide.attacker)
    local dy = other:getPosition():getY() - unit:getPosition():getY()
    -- Relative half-columns on VCMI's staggered grid. Each small DEF
    -- has a local hand and a ray on just two frames. There is no
    -- target packet, substitute projectile or extra combat event.
    if math.abs(delta) > 29 or math.abs(dy) > 10 or (delta == 0 and dy == 0) then return end
    local function digits(n)
        local v = math.abs(n)
        return (v < 10 and '0' or '') .. v
    end
    local plate = 'technomage/prism/p' .. (right and 'R' or 'L') .. digits(delta)
        .. (dy < 0 and 'n' or 's') .. digits(dy)
    -- Client lock follows the completed native shot and precedes the
    -- opponent's return. This is where the free hand first returns to
    -- the guard position independently of the mouse-over animation.
    server:showBattleAnimation(battle, {{unit=unit}}, plate, 'technomage/primer.wav', 1.0, false)
end

local function finish(self, server, battle, unit)
    if M.get(unit, late) then M.clear(server, battle, unit, 'NONE', late) end
end
Script.onActionFinished = finish
Script.onRoundStart = finish
return Script
