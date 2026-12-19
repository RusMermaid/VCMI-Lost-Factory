-- SPDX-License-Identifier: GPL-2.0-or-later
-- The even rows of a VCMI board are offset. Use axial vectors for a
-- consistent direction on either side of every row boundary.
local T = require('technomage/tuning')
local H = {}

function H.index(h)
    return h:getY() * 17 + h:getX()
end

local function axial(index)
    local r = math.floor(index / 17)
    return index % 17 - math.floor((r + 1) / 2), r
end

local function delta(a, b)
    local x, y = axial(a)
    local q, r = axial(b)
    return q - x, r - y
end

function H.distance(a, b)
    local q, r = delta(a, b)
    return math.max(math.abs(q), math.abs(r), math.abs(q + r))
end

-- Carry the native back-hex offset through the translation.
function H.footprint(unit, head)
    local back = unit:getBackHex()
    if back:isValid() then
        return {head, head + H.index(back) - H.index(unit:getPosition())}
    end
    return {head}
end

function H.gap(a, b)
    local best = 187
    for _, m in ipairs(a) do
        for _, p in ipairs(b) do best = math.min(best, H.distance(m, p)) end
    end
    return best
end

local function validCell(battle, unit, h, preview)
    if not h:isAvailable() then return false end
    local other = battle:getUnitByPos(h, true)
    if other and other:unitID() ~= unit:unitID() then return false end
    -- A teleport packet bypasses obstacle triggers. Refuse existing traps
    -- (including hidden ones), walls, moats and all three gate cells.
    -- The Lua callback requests ALL_KNOWING obstacle visibility. A
    -- hover may check the standard accessibility grid and visible units
    -- but must never inspect nonblocking spell tiles such as Land Mine.
    if not preview and #battle:getObstaclesOnPos(h, false) > 0 then return false end
    if battle:hasFortifications() then
        local tile = H.index(h)
        -- GATE_BRIDGE, GATE_OUTER, GATE_INNER in 1.8 BattleHex.h
        if (tile >= 94 and tile <= 96) or battle:hexToWallPart(h) ~= ENUM.WallPart.invalid then
            return false
        end
    end
    return true
end

local function safe(battle, unit, start, dest, preview)
    if not dest:isAvailable() or not battle:isAccessibleForUnit(unit, dest) then return false end
    local a, b = unit:getHexes(start), unit:getHexes(dest)
    if a:size() ~= b:size() or a:size() ~= unit:getHexes():size() then return false end
    for i = 1, b:size() do
        local from, to = a:at(i), b:at(i)
        if not validCell(battle, unit, from, preview) or not validCell(battle, unit, to, preview) then return false end
        if battle:hasFortifications() and battle:hasPenaltyOnLine(from, to, true, true) then return false end
    end
    return true
end

local function neighbours(h)
    return {h:copyToNorthWest(), h:copyToNorthEast(), h:copyToEast(),
            h:copyToSouthEast(), h:copyToSouthWest(), h:copyToWest()}
end

-- Angle order starts east and increases anticlockwise. A hex side
-- has six subdivisions so radii 1, 2 and 3 share the same integer
-- reference. No trigonometry or view orientation enters the ranking.
local ticks = {6, 3, 2}
local function sector(q, r, d)
    local t = ticks[d]
    if q == d then return -r * t end
    if r < 0 then return 12 - q * t end
    if q == -d then return 18 + r * t end
    return 30 + q * t
end

local function rank(start, finish, flank)
    local positive = (finish - start) % 36
    if positive == 0 then return 0 end
    if positive == 18 then return 35 end
    if flank > 0 then return positive < 18 and positive or 53 - positive end
    if flank < 0 then return positive > 18 and 36 - positive or 17 + positive end
    -- Pull or a centred approach. Each nearer pair precedes the next.
    -- Within that pair the anticlockwise choice leads.
    if positive < 18 then return 2 * positive - 1 end
    return 2 * (36 - positive)
end

-- Enumerate occupied contact cells, not the unit's sprite or selected
-- direction of view. An oblique approach biases the side of the repel.
-- Keep the original start for that choice even if the final step turns.
local function bearings(center, body, radius, hostile, origin)
    local result = {}
    for i, p in ipairs(body) do
        if H.distance(center, p) == radius then
            local q, r = delta(center, p)
            local side = 0
            if hostile then
                local x, y = delta(center, origin + p - body[1])
                side = r * x - q * y
            end
            result[#result + 1] = {sector=sector(q, r, radius), flank=side, part=i}
        end
    end
    return result
end

-- Native BattleHex instances can be obtained by stepping from another
-- instance. Gather the whole destination ring, keeping the first copy
-- when a corner is reachable by two paths. Occupants are not barriers
-- to enumerating a teleport destination.
local function ring(mage, radius)
    local center, cells = H.index(mage), {mage}
    for gap = 1, radius do
        local layer, seen = {}, {}
        for _, h in ipairs(cells) do
            for _, a in ipairs(neighbours(h)) do
                if a:isAvailable() then
                    local id = H.index(a)
                    if not seen[id] and H.distance(center, id) == gap then
                        seen[id] = true
                        layer[#layer + 1] = a
                    end
                end
            end
        end
        cells = layer
    end
    return cells
end

-- A mage is single-wide. Either end of a two-cell target can occupy a
-- preferred ring cell. Enumerate both possible translations of its real
-- footprint, keeping its native back-hex offset. Rank equal bearings by
-- shortest translation, least squared travel and part continuity, then
-- anticlockwise sector and head ID. Test the entire landing before use.
function H.plan(battle, unit, previous, arrival, source, hostile, preview, origin)
    local at = H.index(arrival)
    if at == previous or not arrival:isAvailable() then return nil end
    local mage = source:getPosition()
    local center = H.index(mage)
    local field = {center}
    local body = H.footprint(unit, at)
    local reach = T.ranges[source:getCreature():getJsonKey()]
    local radius = H.gap(field, body)
    local first = hostile and 1 or 2
    if not reach or radius < first or radius >= first + reach then return nil end
    if hostile and H.gap(field, H.footprint(unit, previous)) <= radius then return nil end
    local goal = hostile and radius + 1 or radius - 1

    local rays = bearings(center, body, radius, hostile, origin or previous)
    local choices = {}
    local tail = body[2] and body[2] - at or 0
    if math.abs(tail) > 1 then return nil end
    local function consider(h, part, bearing)
        if not h:isAvailable() then return end
        local idx = H.index(h)
        local placement = H.footprint(unit, idx)
        if H.gap(field, placement) ~= goal then return end
        local x, y = delta(at, idx)
        for _, ray in ipairs(rays) do
            choices[#choices + 1] = {
                hex=h, head=idx, order=rank(ray.sector, bearing, ray.flank),
                steps=H.distance(at, idx), d2=x*x + x*y + y*y,
                change=part == ray.part and 0 or 1,
                drift=(bearing - ray.sector) % 36
            }
        end
    end
    for _, slot in ipairs(ring(mage, goal)) do
        local q, r = delta(center, H.index(slot))
        local b = sector(q, r, goal)
        consider(slot, 1, b)
        if tail < 0 then consider(slot:copyToEast(), 2, b) end
        if tail > 0 then consider(slot:copyToWest(), 2, b) end
    end
    table.sort(choices, function(a, b)
        if a.order ~= b.order then return a.order < b.order end
        if a.steps ~= b.steps then return a.steps < b.steps end
        if a.d2 ~= b.d2 then return a.d2 < b.d2 end
        if a.change ~= b.change then return a.change < b.change end
        if a.drift ~= b.drift then return a.drift < b.drift end
        return a.head < b.head
    end)
    local tried = {}
    for _, choice in ipairs(choices) do
        if not tried[choice.head] then
            tried[choice.head] = true
            if safe(battle, unit, arrival, choice.hex, preview) then
                return {caster=source, hostile=hostile, arrival=arrival, destination=choice.hex}
            end
        end
    end
end

return H
