-- SPDX-License-Identifier: GPL-2.0-or-later
local Base = require('battleEvent/battleEvent')
local M = require('technomage/field')
local H = require('technomage/hex')
local T = require('technomage/tuning')
local Script = setmetatable({}, {__index=Base})
Script.__index = Script

-- 1.8 BattleServer:castSpell makes a passive AbilityCaster starting at
-- zero mastery and reads MAGIC_SCHOOL_SKILL(any). Restrict only this
-- call to Basic, including on Magic Plains. Only confirmed pulls
-- reach here. One server draw selects the upgrade's ward. Do not roll
-- twice, reroll a blocked spell or use the ability-luck modifiers.
local function ward(server, battle, mage, target, upgraded)
    local draw = upgraded and server:rngInt(0, 1) or -1
    local fire = not upgraded or draw == 1
    local spellKey = fire and 'core:protectFire' or 'core:protectAir'
    -- Native spell level is distinct from mastery. The two base-game
    -- wards are Fire I / Air II. Preserve caster-side restrictions.
    if not M.allowed(mage, fire and 1 or 2) then return end
    local spell = LIBRARY:getSpellByName(spellKey)
    local floor = 'lostfactory.field.basicFloor'
    local cap = 'lostfactory.field.basicCap'
    local duration = 'lostfactory.field.duration'
    local skill = 'MAGIC_SCHOOL_SKILL'
    M.put(server, battle, mage, floor, {type=skill, subtype='any', valueType='INDEPENDENT_MAX', val=1})
    M.put(server, battle, mage, cap, {type=skill, subtype='any', valueType='INDEPENDENT_MIN', val=1})
    M.put(server, battle, mage, duration, {type='CREATURE_ENCHANT_POWER', val=T.protectionRounds})
    local before = target:getAvailableHealth()
    local mastery = mage:getBonusesValue({type=skill, subtype='any'})
    server:castSpell(battle, mage, spell, {target}, 0)
    M.clear(server, battle, mage, skill, floor)
    M.clear(server, battle, mage, skill, cap)
    M.clear(server, battle, mage, 'CREATURE_ENCHANT_POWER', duration)
    if T.trace then
        M.trace('spell='..spellKey..' draw='..draw..' level='..mastery..' hp='..before..'->'..target:getAvailableHealth()
            ..' air='..target:getBonusesValue({type='SPELL_DAMAGE_REDUCTION', subtype='air'})
            ..' fire='..target:getBonusesValue({type='SPELL_DAMAGE_REDUCTION', subtype='fire'}))
    end
end

function Script:onBeforeMove(server, battle, unit)
    if not M.movable(battle, unit) then return end
    M.clear(server, battle, unit, 'NONE', M.origin)
    M.put(server, battle, unit, M.origin, {type='NONE', val=-1-H.index(unit:getPosition())}, M.base)
end

function Script:onAfterMove(server, battle, unit)
    local hint = M.get(unit, M.approach)
    if hint then M.clear(server, battle, unit, 'NONE', M.approach) end
    local stored = M.get(unit, M.origin)
    if not stored then return end
    local origin = -1-stored
    M.clear(server, battle, unit, 'NONE', M.origin)
    if not M.movable(battle, unit) then return end
    local id, here = unit:unitID(), unit:getPosition()
    local previous = M.predecessor(origin, hint, here)
    local plan = M.choose(battle, unit, previous, here, M.sources(battle, unit), false, origin)
    if T.trace then M.trace('move id='..id..' from='..origin..' at='..H.index(here)
        ..' previous='..previous..' field='..T.relocation.school..'/'..T.relocation.level
        ..' immuneThrough='..unit:getBonusesValue({type='LEVEL_SPELL_IMMUNITY'})
        ..' schoolImmune='..tostring(unit:hasBonuses({type='SPELL_SCHOOL_IMMUNITY',subtype=T.relocation.school}))) end
    if not plan then return end
    local caster = plan.caster
    -- This is a single replicated BattleStackMoved. It does not execute
    -- another battle action, spend movement or re-enter the walker.
    local before = T.trace and unit:getAvailableHealth()
    server:moveUnit(battle, unit, plan.destination, true)
    local arrived = battle:getUnitByID(id)
    if not arrived or not arrived:isAlive() or H.index(arrived:getPosition()) ~= H.index(plan.destination) then return end
    local key = M.key(caster)
    M.clear(server, battle, arrived, 'NONE', key)
    M.put(server, battle, arrived, key, {type='NONE', val=M.token(id, caster:getSide())},
        caster:getCreature():getJsonKey())
    local kind = plan.hostile and 'repel' or 'pull'
    if T.trace then M.trace(kind..' id='..id..' source='..caster:unitID()..' to='..H.index(plan.destination)
        ..' emitter='..H.index(caster:getPosition())..' onset='..H.index(here)
        ..' range='..T.ranges[caster:getCreature():getJsonKey()]
        ..' hp='..before..'->'..arrived:getAvailableHealth()) end
    if T.feedback then
        -- The stock client queues teleport fade-out in HIT and arrival
        -- in AFTER_HIT. Defer this effect to the same HIT on the contact
        -- tile. An explicit hex prevents following the already moved ID.
        server:showBattleAnimation(battle, {{hex=here}}, 'technomage/'..kind, 'technomage/'..kind..'.wav', 0.90, true)
    end
    local upgraded = caster:getCreature():getJsonKey() == M.upgrade
    server:appendLog(battle, {steps={
        {textID='lf.field.'..kind..(upgraded and 'Up' or '')},
        {token='%UNIT', textID=arrived:getCreature():getNameTextID(arrived:getCount())}
    }})
    if not plan.hostile then
        ward(server, battle, caster, arrived, upgraded)
    end
end

return Script
