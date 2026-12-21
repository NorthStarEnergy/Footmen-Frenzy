-- Exercise the actual index hook and its half-second callback, without native passive healing.
local starts, tick = 0, nil
local original = TimerStart
TimerStart = function(t, period, repeating, callback)
    if callback == AXFood then
        starts, tick = starts + 1, callback
        T.eq(period, 0.50, "tick period")
        T.eq(repeating, true, "repeating")
    else
        original(t, period, repeating, callback)
    end
end

T.check("FFA food loop starts exactly one regeneration timer", function()
    InitializeUnitIndexer()
    AXInit()
    T.eq(starts, 1, "single timer")
    T.ok(tick ~= nil, "registered callback")
end)
TimerStart = original

local function indexed(code, hp, passive, illusion)
    local unit = {typeId = T.id(code), life = hp, maxLife = 100, alive = true,
                  abilities = {}, abilityLevel = {}, illusion = illusion}
    if passive then UnitAddAbility(unit, T.id("A0HG")) end
    local previous = GetFilterUnit
    GetFilterUnit = function() return unit end
    IndexUnit()
    GetFilterUnit = previous
    return unit
end

T.check("only eligible Berserkers gain half a hit point per second", function()
    local hurt = indexed("otbk", 60, true)
    local almost = indexed("otbk", 99.9, true)
    local dead = indexed("otbk", 0, true)
    local missing = indexed("otbk", 50, false)
    local fake = indexed("otbk", 50, true, true)
    local other = indexed("ogru", 50, true)
    local gone = indexed("otbk", 50, true)
    T.eq(BlzGroupGetSize(FFBerserkerRegenUnits), 5, "only real Berserkers tracked")
    gone.typeId = 0
    tick()
    T.eq(hurt.life, 60.25, "one tick")
    T.eq(almost.life, 100, "maximum life cap")
    T.eq(BlzGroupGetSize(FFBerserkerRegenUnits), 4, "removed unit discarded")
    tick()
    T.eq(hurt.life, 60.50, "one second")
    T.eq(almost.life, 100, "no overhealing")
    T.eq(dead.life, 0, "no resurrection")
    T.eq(missing.life, 50, "missing A0HG")
    T.eq(fake.life, 50, "illusion")
    T.eq(other.life, 50, "different troop")
    UnitRemoveAbility(hurt, T.id("A0HG"))
    tick()
    T.eq(hurt.life, 60.50, "losing the passive stops healing")
end)
