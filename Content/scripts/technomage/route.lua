-- SPDX-License-Identifier: GPL-2.0-or-later
-- A 1.8 Lua action patch, using only the supported Base and environment.
-- Preserve the native movement command and the other Lost Factory patches.
local M = require('technomage/field')
local H = require('technomage/hex')
local Script = setmetatable({}, {__index=Base})
Script.__index = Script

function Script:apply(env, battle, action)
    local actor = action.actor
    if not actor:hasBonuses(M.listener) or battle:getTacticDistance() ~= 0
        or actor:hasBonuses({type='FLYING'}) then
        return Base.apply(self, env, battle, action)
    end

    -- Wrap just moveUnit. Other calls, including the Devourer script's,
    -- pass through to the original engine userdata with its own self.
    local route = setmetatable({}, {__index=function(_, name)
        return function(_, ...) return env[name](env, ...) end
    end})
    function route:moveUnit(unit, to)
        local plan, hint = M.path(battle, unit, to, false)
        if hint then
            env:updateUnitBonuses(unit, {{
                type='NONE', val=hint, hidden=true, duration='ONE_BATTLE',
                stacking=M.approach, sourceType='CREATURE_ABILITY', sourceID=M.base
            }})
        end
        if plan and H.index(plan.arrival) ~= H.index(to) then
            M.trace('crossing id='..unit:unitID()..' requested='..H.index(to)..' contact='..H.index(plan.arrival))
            return env:moveUnit(unit, plan.arrival)
        end
        return env:moveUnit(unit, to)
    end
    -- Both stock and Devourer melee verify the actual post-move reach.
    return Base.apply(self, route, battle, action)
end

function Script:preview(battle, option, context)
    local ordinary = Base.preview(self, battle, option, context)
    local unit = context.actor
    if not context.legal or not unit:hasBonuses(M.listener) then return ordinary end
    local destination = context.approach and context.approach.from or battle:toWhichHexMove(unit, context.hoveredHex)
    -- Only standard accessibility, geometry and visible occupants in a hint.
    local plan = M.path(battle, unit, destination, true)
    if plan then
        local advanced = plan.caster:getCreature():getJsonKey() == M.upgrade
        ordinary.text = {steps={{textID=advanced and 'lf.field.hintUp' or 'lf.field.hint'}}}
    end
    return ordinary
end

return Script
