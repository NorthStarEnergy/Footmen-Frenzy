-- RC6 level rules, with the one intentional correction: recompute on each real hero level.
local level = Trig_Set_Exp_Bonus_Rate_Upon_Leveling_Actions
local trigger, slot, rates, first, late
GetTriggerUnit = function() return trigger end
GetOwningPlayer = function(u) return u.owner end
GetConvertedPlayerId = function(p) return p end
GetHeroLevel = function(u) return u and u.level or 0 end
GetUnitLevel = GetHeroLevel
IsUnitIllusion = function(u) return u.illusion or false end
GetPlayersAll = function() return {1, 2, 3, 4} end
ForForce = function(players, visit)
    for _, p in ipairs(players) do slot = p visit() end
end
GetEnumPlayer = function() return slot end
SetPlayerHandicapXPBJ = function(p, pct) rates[p] = pct end
local function reset(pub)
    udg_mode_pub, udg_colossal_on, udg_mode_inhouse = pub, true, not pub
    FFR4Pro, udg_mode_promode, FFMode4K, FFModePrivateVote = false, false, false, false
    udg_mode_overdrive, udg_mode_no_mass = false, false
    rates, first, late = {}, {owner=1,level=3}, {owner=2,level=2}
    trigger = first
    udg_herO = {first, late, nil, {owner=4, level=1}}
    udg_maphack = {[4]=true}
    udg_Exp_Level_Was_Reached = {}
    udg_Exp_Rate = {}
    Trig_Set_Exp_Bonus_Rate_Variables_Actions()
end
T.check("W rates are 200 at four and 100 at five through 35", function()
    reset(true)
    T.eq(udg_Exp_Rate[4], 200, "level four rate")
    for i=5,35 do T.eq(udg_Exp_Rate[i], 100, "level "..i) end
end)
T.check("unregistered and illusory heroes do not unlock catch-up", function()
    reset(true)
    trigger = {owner=1, level=5}
    level()
    T.eq(next(rates), nil, "unregistered hero ignored")
    trigger, first.level, first.illusion = first, 4, true
    level()
    T.ok(not udg_Exp_Level_Was_Reached[4], "illusion ignored")
    T.eq(next(rates), nil, "no rate writes")
end)
for _,pub in ipairs({true,false}) do
    T.check((pub and "Public" or "Inhouse").." catch-up is per player until that player's own level four", function()
        reset(pub)
        level()
        T.eq(rates[2], 100, "before anyone reaches four")
        T.eq(rates[4], 25, "penalty before catch-up")
        first.level = 4
        level()
        T.eq(rates[1], 100, "first four")
        T.eq(rates[2], 200, "trailing hero")
        T.eq(rates[3], 200, "late pick")
        for _,n in ipairs({5,6,7,9,10,13,18}) do
            first.level = n
            level()
            T.eq(rates[1], 100, "no high-level discount at "..n)
            T.eq(rates[2], 200, "still trailing at "..n)
            T.eq(rates[4], 25, "penalty has priority at "..n)
        end
        trigger, late.level = late, 4
        level()
        T.eq(rates[2], 100, "second hero catches up")
        T.eq(rates[3], 200, "late pick retains bonus")
    end)
end
