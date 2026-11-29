function MU_Heal takes unit u, real amount returns nothing
    if FS_Alive(u) and not IsUnitIllusion(u) then
        call SetWidgetLife(u, RMinBJ(GetUnitState(u, UNIT_STATE_MAX_LIFE), GetWidgetLife(u) + amount))
    endif
endfunction

function MU_FlingSafe takes real x, real y, integer cliff, real radius returns boolean
    local integer i = 0
    local real px
    local real py
    if x-radius < GetRectMinX(bj_mapInitialPlayableArea) or x+radius > GetRectMaxX(bj_mapInitialPlayableArea) or y-radius < GetRectMinY(bj_mapInitialPlayableArea) or y+radius > GetRectMaxY(bj_mapInitialPlayableArea) then
        return false
    endif
    if GetTerrainCliffLevel(x, y) != cliff or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        return false
    endif
    loop
        exitwhen i >= 8
        set px = x + radius*Cos(I2R(i)*bj_PI/4.0)
        set py = y + radius*Sin(I2R(i)*bj_PI/4.0)
        if GetTerrainCliffLevel(px, py) != cliff or IsTerrainPathable(px, py, PATHING_TYPE_WALKABILITY) then
            return false
        endif
        set i = i + 1
    endloop
    return true
endfunction

function MU_FlingTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer h = GetHandleId(t)
    local unit target = LoadUnitHandle(MU_Hash, h, 31)
    local unit caster = LoadUnitHandle(MU_Hash, h, 32)
    local real p = RMinBJ(1.0, LoadReal(MU_Hash, h, 33) + 0.0625)
    local real x = LoadReal(MU_Hash, h, 34) + p * LoadReal(MU_Hash, h, 36)
    local real y = LoadReal(MU_Hash, h, 35) + p * LoadReal(MU_Hash, h, 37)
    local boolean alive = FS_Alive(target) and FS_Alive(caster)
    local boolean safe = alive and MU_FlingSafe(x, y, LoadInteger(MU_Hash, h, 41), LoadReal(MU_Hash, h, 42))
    if safe then
        call SetUnitX(target, x)
        call SetUnitY(target, y)
        call SetUnitFlyHeight(target, LoadReal(MU_Hash, h, 38) + 840.0*p*(1.0-p), 0.0)
    endif
    if not alive or not safe or p >= 1.0 then
        if target != null and GetUnitTypeId(target) != 0 then
            call SetUnitFlyHeight(target, LoadReal(MU_Hash, h, 38), 0.0)
            call BlzPauseUnitEx(target, false)
            call RemoveSavedBoolean(MU_Hash, GetHandleId(target), 39)
            if alive then
                call FS_Hit(caster, target, LoadReal(MU_Hash, h, 40))
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\WarStomp\\WarStompTarget.mdl", target, "origin"))
                call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodLarge0.mdl", target, "chest"))
            endif
        endif
        call FlushChildHashtable(MU_Hash, h)
        call DestroyTimer(t)
    else
        call SaveReal(MU_Hash, h, 33, p)
    endif
    set target = null
    set caster = null
    set t = null
endfunction

function MU_Fling takes unit caster, unit target, integer rank returns boolean
    local real x
    local real y
    local real angle
    local real dx
    local real dy
    local real distance
    local real step
    local real progress
    local real safeProgress = 0.0
    local real radius
    local integer cliff
    local timer t
    local integer h
    if target == null or not FS_Enemy(target, GetOwningPlayer(caster)) or IsUnitType(target, UNIT_TYPE_FLYING) or IsUnitHidden(target) or IsUnitLoaded(target) or GetUnitAbilityLevel(target,'A0IL') > 0 or LoadBoolean(MU_Hash, GetHandleId(target), 39) then
        return false
    endif
    set x = GetUnitX(target)
    set y = GetUnitY(target)
    set cliff = GetTerrainCliffLevel(x, y)
    set radius = RMaxBJ(16.0, BlzGetUnitCollisionSize(target))
    set angle = Atan2(y - GetUnitY(caster), x - GetUnitX(caster))
    set distance = 200.0 + 30.0*I2R(IMaxBJ(1, IMinBJ(6, rank))-1)
    set dx = GetUnitX(caster) - distance*Cos(angle) - x
    set dy = GetUnitY(caster) - distance*Sin(angle) - y
    set distance = SquareRoot(dx*dx+dy*dy)
    if distance < 1.0 then
        return false
    endif
    // 16-unit sampling prevents skipping a 32-unit wall/pathing cell.
    set step = 16.0/distance
    set progress = RMinBJ(1.0, step)
    loop
        exitwhen not MU_FlingSafe(x+progress*dx, y+progress*dy, cliff, radius)
        set safeProgress = progress
        exitwhen progress >= 1.0
        set progress = RMinBJ(1.0, progress+step)
    endloop
    if safeProgress*distance < 16.0 then
        return false
    endif
    set t = CreateTimer()
    set h = GetHandleId(t)
    call SaveUnitHandle(MU_Hash, h, 31, target)
    call SaveUnitHandle(MU_Hash, h, 32, caster)
    call SaveReal(MU_Hash, h, 33, 0.0)
    call SaveReal(MU_Hash, h, 34, x)
    call SaveReal(MU_Hash, h, 35, y)
    call SaveReal(MU_Hash, h, 36, dx*safeProgress)
    call SaveReal(MU_Hash, h, 37, dy*safeProgress)
    call SaveReal(MU_Hash, h, 38, GetUnitFlyHeight(target))
    call SaveReal(MU_Hash, h, 40, 50.0+30.0*(rank-1))
    call SaveInteger(MU_Hash, h, 41, cliff)
    call SaveReal(MU_Hash, h, 42, radius)
    call SaveBoolean(MU_Hash, GetHandleId(target), 39, true)
    if GetUnitAbilityLevel(target, 'Amrf') == 0 then
        call UnitAddAbility(target, 'Amrf')
        call UnitRemoveAbility(target, 'Amrf')
    endif
    call BlzPauseUnitEx(target, true)
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", target, "chest"))
    call TimerStart(t, 0.03125/1.05, true, function MU_FlingTick)
    set t = null
    return true
endfunction

function MU_Pay takes unit u, real cost, integer spell returns boolean
    if GetWidgetLife(u) <= cost + 0.405 then
        call BlzEndUnitAbilityCooldown(u, spell)
        call DisplayTextToPlayer(GetOwningPlayer(u), 0.0, 0.0, "|cffff6060Mundo needs more health!|r")
        return false
    endif
    call SetWidgetLife(u, GetWidgetLife(u) - cost)
    return true
endfunction

function MU_ClearFX takes integer h, integer key returns nothing
    if HaveSavedHandle(MU_Hash, h, key) then
        call DestroyEffect(LoadEffectHandle(MU_Hash, h, key))
        call RemoveSavedHandle(MU_Hash, h, key)
    endif
endfunction

function MC_Now takes nothing returns real
    return MU_Now + TimerGetElapsed(MU_Timer)
endfunction

function MC_Heat takes unit u returns real
    if not LoadBoolean(MU_Hash, GetHandleId(u), 1) then
        return 0.0
    endif
    return RMaxBJ(0.0, RMinBJ(1.0, (MC_Now() - LoadReal(MU_Hash, GetHandleId(u), 24)) / 10.0))
endfunction

function MC_Integral takes real age returns real
    local real ramp = RMaxBJ(0.0, RMinBJ(10.0, age))
    return RMaxBJ(0.0, age) + ramp * ramp * 0.05 + RMaxBJ(0.0, age - 10.0)
endfunction

function MC_Drain takes unit u, integer rank returns real
    local integer h = GetHandleId(u)
    local real started = LoadReal(MU_Hash, h, 24)
    local real previous = LoadReal(MU_Hash, h, 25)
    return (8.0 + 4.0 * rank) * (MC_Integral(MC_Now() - started) - MC_Integral(previous - started))
endfunction

function MC_Model takes real heat returns string
    return "Spells\\Mundo\\Cloud" + I2S(R2I(RMaxBJ(0.0, RMinBJ(1.0, heat)) * 20.0)) + ".mdx"
endfunction

function MU_GasIcon takes unit u, integer rank, real heat returns nothing
    local integer tier = 1
    local string art = "ReplaceableTextures\\CommandButtons\\BTNMundoGasGreen.blp"
    local ability gas = BlzGetUnitAbility(u,'AMu2')
    if heat >= 0.70 then
        set tier = 3
        set art = "ReplaceableTextures\\CommandButtons\\BTNMundoGasRed.blp"
    elseif heat >= 0.35 then
        set tier = 2
        set art = "ReplaceableTextures\\CommandButtons\\BTNMundoGasAmber.blp"
    endif
    if rank > 0 and LoadInteger(MU_Hash,GetHandleId(u),71) != 10*rank+tier then
        call SaveInteger(MU_Hash,GetHandleId(u),71,10*rank+tier)
        call BlzSetAbilityStringLevelField(gas,ABILITY_SLF_ICON_NORMAL,rank-1,art)
        call BlzSetAbilityStringField(gas,ABILITY_SF_ICON_ACTIVATED,art)
    endif
    // The command card caches object icons. Refresh the selected unit's UI on its viewer only.
    if IsUnitSelected(u,GetLocalPlayer()) then
        call BlzSetAbilityIcon('AMu2',art)
        call BlzSetAbilityActivatedIcon('AMu2',art)
    endif
    set gas = null
endfunction

function MU_BurnOff takes unit u returns nothing
    local integer h = GetHandleId(u)
    if LoadBoolean(MU_Hash,h,1) then
        call SaveBoolean(MU_Hash,h,1,false)
        call IssueImmediateOrder(u,"healoff")
    endif
    call MU_GasIcon(u,GetUnitAbilityLevel(u,'AMu2'),0.)
    call RemoveSavedReal(MU_Hash, h, 24)
    call RemoveSavedReal(MU_Hash, h, 25)
    call RemoveSavedReal(MU_Hash, h, 23)
    call UnitRemoveAbility(u, 'AMur')
    call MU_ClearFX(h, 6)
endfunction

function MU_EOff takes unit u returns nothing
    local integer h = GetHandleId(u)
    local integer delta = LoadInteger(MU_Hash, h, 3)
    if delta != 0 and GetUnitTypeId(u) != 0 then
        call BlzSetUnitBaseDamage(u, BlzGetUnitBaseDamage(u, 0) - delta, 0)
    endif
    call RemoveSavedInteger(MU_Hash, h, 3)
    call RemoveSavedReal(MU_Hash, h, 2)
    call MU_ClearFX(h, 7)
endfunction

function MU_EndUndying takes unit u returns nothing
    local integer h = GetHandleId(u)
    if HaveSavedReal(MU_Hash,h,80) then
        call UnitRemoveAbility(u,'AMui')
        call UnitRemoveAbility(u,'AMuh')
        call UnitRemoveAbility(u,'AMuc')
        call UnitRemoveAbility(u,'AMud')
        call UnitRemoveAbility(u,'BMuh')
        call SetUnitScale(u,1.,1.,1.)
        call SetUnitVertexColor(u,255,255,255,255)
        call DestroyEffect(LoadEffectHandle(MU_Hash,h,83))
        call RemoveSavedHandle(MU_Hash,h,83)
        call RemoveSavedReal(MU_Hash,h,80)
        call RemoveSavedReal(MU_Hash,h,81)
        call RemoveSavedBoolean(MU_Hash,h,82)
    endif
endfunction

function MU_StartUndying takes unit u, integer rank returns nothing
    local integer h = GetHandleId(u)
    call SaveReal(MU_Hash,h,80,MC_Now()+12.+3.*rank)
    call SaveReal(MU_Hash,h,81,.02+.01*rank)
    call UnitAddAbility(u, 'AMui')
    call UnitAddAbility(u, 'AMuh')
    call UnitAddAbility(u, 'AMuc')
    call UnitAddAbility(u, 'AMud')
    call SetUnitAbilityLevel(u, 'AMuh', rank)
    call SetUnitAbilityLevel(u, 'AMuc', rank)
    call BlzUnitHideAbility(u, 'AMui', true)
    call BlzUnitHideAbility(u, 'AMuh', true)
    call BlzUnitHideAbility(u, 'AMuc', true)
    call SetUnitScale(u, 1.4, 1.4, 1.4)
    call SetUnitVertexColor(u, 255, 65, 65, 255)
    call SaveEffectHandle(MU_Hash,h,83,AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl",u,"origin"))
endfunction

function MU_UndyingDamage takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer h = GetHandleId(u)
    if HaveSavedReal(MU_Hash,h,80) and MC_Now() < LoadReal(MU_Hash,h,80) and GetEventDamage() > 0. and GetEventDamage() >= GetWidgetLife(u)-1. then
        if not LoadBoolean(MU_Hash,h,82) then
            call SaveBoolean(MU_Hash,h,82,true)
            call SaveReal(MU_Hash,h,80,MC_Now()+10.)
            call DisplayTimedTextToPlayer(GetOwningPlayer(u),0,0,3.,"Refuse Death: 10 seconds")
        endif
        call BlzSetEventDamage(RMaxBJ(0.,GetWidgetLife(u)-1.))
    endif
    set u = null
endfunction

function MU_ROff takes unit u returns nothing
    local integer h = GetHandleId(u)
    call MU_EndUndying(u)
    call UnitRemoveAbility(u, 'AMuv')
    call UnitRemoveAbility(u, 'BMuv')
    call RemoveSavedReal(MU_Hash, h, 4)
    call RemoveSavedInteger(MU_Hash, h, 5)
    call MU_ClearFX(h, 8)
endfunction

function MU_Clear takes unit u returns nothing
    call RemoveSavedReal(MU_Hash, GetHandleId(u), 21)
    call RemoveSavedInteger(MU_Hash, GetHandleId(u), 20)
    call MU_BurnOff(u)
    call MU_EOff(u)
    call MU_ROff(u)
endfunction

function MU_ZeroResources takes unit u returns nothing
    local integer i = 0
    local integer id
    local integer amount
    local integer bit = 1
    if GetHeroInt(u,false) == 0 and GetHeroInt(u,true) == 0 and BlzGetUnitMaxMana(u) == 0 then
        return
    endif
    loop
        exitwhen i == 20
        if i < 10 then
            set id = 'AMi0' + i
        else
            set id = 'AMj0' + i - 10
        endif
        call UnitRemoveAbility(u, id)
        set i = i + 1
    endloop
    call SetHeroInt(u, 0, true)
    set amount = GetHeroInt(u, true)
    set i = 0
    loop
        exitwhen i == 20
        if ModuloInteger(amount / bit, 2) == 1 then
            if i < 10 then
                set id = 'AMi0' + i
            else
                set id = 'AMj0' + i - 10
            endif
            call UnitAddAbility(u, id)
            call BlzUnitHideAbility(u, id, true)
        endif
        set bit = bit * 2
        set i = i + 1
    endloop
    if BlzGetUnitMaxMana(u) != 0 then
        call BlzSetUnitMaxMana(u, 0)
    endif
    call SetUnitState(u, UNIT_STATE_MANA, 0.0)
endfunction

function MU_Register takes unit u returns nothing
    if GetUnitTypeId(u) == 'HMu1' and not IsUnitIllusion(u) and not HaveSavedInteger(MU_Hash, GetHandleId(u), 9) and MU_Count < 8190 then
        call MU_ZeroResources(u)
        call BlzUnitHideAbility(u, 'AMup', true)
        set MU_Count = MU_Count + 1
        set MU_Hero[MU_Count] = u
        call SaveInteger(MU_Hash, GetHandleId(u), 9, GetPlayerId(GetOwningPlayer(u)))
    endif
endfunction

function MU_OnEnter takes nothing returns nothing
    call MU_Register(GetTriggerUnit())
endfunction

function MU_OnDeath takes nothing returns nothing
    if GetUnitTypeId(GetTriggerUnit()) == 'HMu1' then
        call MU_Clear(GetTriggerUnit())
    endif
endfunction

function MU_CleaverFilter takes nothing returns boolean
    return FS_Enemy(udg_MissileHitUnit, udg_MissileOwner) and not IsUnitType(udg_MissileHitUnit, UNIT_TYPE_FLYING) and not IsUnitType(udg_MissileHitUnit, UNIT_TYPE_MECHANICAL) and IsUnitVisible(udg_MissileHitUnit, udg_MissileOwner)
endfunction

function MW_Clear takes timer t returns nothing
    local integer h = GetHandleId(t)
    local unit u = LoadUnitHandle(MW_Hash, h, 0)
    local unit dummy = LoadUnitHandle(MW_Hash, h, 4)
    if LoadTimerHandle(MW_Hash, GetHandleId(u), 0) == t then
        call RemoveSavedHandle(MW_Hash, GetHandleId(u), 0)
        call UnitRemoveAbility(u, 'BMwR')
        call UnitRemoveAbility(u, 'BMwS')
    endif
    if dummy != null then
        call RemoveUnit(dummy)
    endif
    set dummy = LoadUnitHandle(MW_Hash, h, 5)
    if dummy != null then
        call RemoveUnit(dummy)
    endif
    call FlushChildHashtable(MW_Hash, h)
    call PauseTimer(t)
    call DestroyTimer(t)
    set dummy = null
    set u = null
endfunction

function MW_Tick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer h = GetHandleId(t)
    local unit u = LoadUnitHandle(MW_Hash, h, 0)
    local integer ticks = LoadInteger(MW_Hash, h, 2) + 1
    local unit dummy
    if not FS_Alive(u) or GetOwningPlayer(u) != LoadPlayerHandle(MW_Hash, h, 1) or IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) or BlzIsUnitInvulnerable(u) or LoadTimerHandle(MW_Hash, GetHandleId(u), 0) != t then
        call MW_Clear(t)
    elseif ticks >= 88 then
        call MW_Clear(t)
    elseif ticks >= 4 and GetUnitAbilityLevel(u, 'BMwS') == 0 then
        // A genuine dispel cleanses the wound; haste itself is not a dispel.
        // Allow four ticks for the initial native instant cast to complete.
        call MW_Clear(t)
    else
        call SaveInteger(MW_Hash, h, 2, ticks)
        // Restrict this to the speed-scroll buff; preserve Bloodlust and others.
        call UnitRemoveAbility(u, 'Bspe')
        if ticks == 8 then
            set dummy = LoadUnitHandle(MW_Hash, h, 4)
            if dummy != null then
                call RemoveUnit(dummy)
                call RemoveSavedHandle(MW_Hash, h, 4)
            endif
            call UnitRemoveAbility(u, 'BMwR')
        endif
    endif
    set dummy = null
    set u = null
    set t = null
endfunction

function MW_Control takes unit source, unit target, integer abilityId, string order returns unit
    local unit dummy = CreateUnit(GetOwningPlayer(source), 'dmmy', GetUnitX(target), GetUnitY(target), 0.0)
    local unit result
    call BlzSetUnitRealField(dummy, UNIT_RF_CAST_POINT, 0.0)
    call BlzSetUnitRealField(dummy, UNIT_RF_CAST_BACK_SWING, 0.0)
    call UnitAddAbility(dummy, abilityId)
    if IssueTargetOrder(dummy, order, target) then
        call UnitApplyTimedLife(dummy, 'BTLF', 3.0)
        set result = dummy
    else
        call RemoveUnit(dummy)
        set result = null
    endif
    set dummy = null
    return result
endfunction

function MW_Start takes unit source, unit target returns nothing
    local timer t = LoadTimerHandle(MW_Hash, GetHandleId(target), 0)
    local integer h
    local unit slow
    local unit root
    if t != null then
        call MW_Clear(t)
    endif
    // A fresh hit refreshes one wound instead of stacking slows or timers.
    call UnitRemoveAbility(target, 'Bspe')
    set slow = MW_Control(source, target, 'AMwS', "slow")
    if slow != null then
        set root = MW_Control(source, target, 'AMwR', "ensnare")
        set t = CreateTimer()
        set h = GetHandleId(t)
        call SaveTimerHandle(MW_Hash, GetHandleId(target), 0, t)
        call SaveUnitHandle(MW_Hash, h, 0, target)
        call SavePlayerHandle(MW_Hash, h, 1, GetOwningPlayer(target))
        call SaveInteger(MW_Hash, h, 2, 0)
        call SaveUnitHandle(MW_Hash, h, 4, root)
        call SaveUnitHandle(MW_Hash, h, 5, slow)
        call TimerStart(t, 0.025, true, function MW_Tick)
    endif
    set root = null
    set slow = null
    set t = null
endfunction

function MW_Impact takes unit target returns nothing
    local sound hit = CreateSoundFromLabel("MetalMediumChopFlesh", false, true, true, 0, 0)
    local effect blood = AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodLarge0.mdl", target, "chest")
    call BlzSetSpecialEffectScale(blood, 0.65)
    call DestroyEffect(blood)
    call SetSoundChannel(hit, 5)
    call SetSoundVolume(hit, 115)
    call SetSoundDistances(hit, 300.0, 1800.0)
    call SetSoundDistanceCutoff(hit, 2200.0)
    call SetSoundPosition(hit, GetUnitX(target), GetUnitY(target), BlzGetUnitZ(target) + 70.0)
    call StartSound(hit)
    call KillSoundWhenDone(hit)
    set blood = null
    set hit = null
endfunction

function MU_OnCleaverHit takes nothing returns nothing
    local unit source = udg_MissileSource
    local unit first = udg_MissileHitUnit
    local player owner = GetOwningPlayer(source)
    local integer rank = ModuloInteger(udg_MissileData,8)
    local real fraction = RMinBJ(1.0,udg_MissileTravelled/1100.0)
    local real missing = I2R(udg_MissileData/8)/10000.
    local real damage = (40.0+40.0*rank)*(1.0+fraction)*(1.0+missing)
    local group victims = CreateGroup()
    local unit v
    set udg_MissileDestroy = true
    call GroupEnumUnitsInRange(victims,GetUnitX(first),GetUnitY(first),180.0,null)
    call GroupAddUnit(victims,first)
    call MW_Impact(first)
    loop
        set v = FirstOfGroup(victims)
        exitwhen v == null
        call GroupRemoveUnit(victims,v)
        if FS_Enemy(v,owner) and not IsUnitType(v,UNIT_TYPE_MECHANICAL) then
            call FS_Hit(source,v,damage)
        endif
    endloop
    if FS_Alive(first) then
        call MW_Start(source,first)
    endif
    call MU_Heal(source,(40.0+10.0*rank)*(0.5+fraction))
    call DestroyGroup(victims)
    set victims = null
    set source = null
    set first = null
    set owner = null
endfunction

function MU_Launch takes unit u, integer rank, real tx, real ty returns nothing
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    local real angle = Atan2(ty-y, tx-x)
    if Pow(tx-x, 2.0)+Pow(ty-y, 2.0) < 1.0 then
        set angle = GetUnitFacing(u)*bj_DEGTORAD
    endif
    // Identical flight properties to Troll's Thunder Axe.
    set udg_MissileSource = u
    set udg_MissileOwner = GetOwningPlayer(u)
    set udg_MissileStart = Location(x, y)
    set udg_MissileFinish = Location(x+1100.0*Cos(angle), y+1100.0*Sin(angle))
    set udg_MissileModel = "war3mapImported\\Axe Missile-Small.mdx"
    set udg_MissileScale = 2.0
    set udg_MissileCollision = 75.0
    set udg_MissileStartZ = 90.0
    set udg_MissileFinishZ = 90.0
    set udg_MissileSpeed = 1100.0
    set udg_MissileVision = 300.0
    set udg_MissileData = rank + 8*R2I(10000.*LoadReal(MU_Hash,GetHandleId(u),22)+0.5)
    set udg_Missile_onHit = MU_CleaverHit
    call TriggerExecute(gg_trg_MissileCreate)
endfunction

function MU_RefreshE takes unit u returns nothing
    local integer h = GetHandleId(u)
    local integer rank = GetUnitAbilityLevel(u, 'AMu3')
    local real missing = 1.0 - GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
    local integer delta = R2I((30.0 + 10.0 * rank) * (1.0 + missing))
    call BlzSetUnitBaseDamage(u, BlzGetUnitBaseDamage(u, 0) - LoadInteger(MU_Hash, h, 3) + delta, 0)
    call SaveInteger(MU_Hash, h, 3, delta)
endfunction

function MU_PoisonTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer h = GetHandleId(t)
    local unit source = LoadUnitHandle(MU_Hash, h, 40)
    local unit victim = LoadUnitHandle(MU_Hash, h, 41)
    local integer left = LoadInteger(MU_Hash, h, 42)
    local integer rank = LoadInteger(MU_Hash, h, 43)
    if left > 0 and GetUnitTypeId(source) != 0 and FS_Alive(victim) and IsUnitEnemy(victim, GetOwningPlayer(source)) then
        call UnitDamageTarget(source, victim, LoadReal(MU_Hash, h, 50) * 0.5, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        call SaveInteger(MU_Hash, h, 42, left - 1)
        call SaveReal(MU_Hash, h, 50, LoadReal(MU_Hash, h, 51))
        call SaveReal(MU_Hash, h, 51, LoadReal(MU_Hash, h, 52))
        call SaveReal(MU_Hash, h, 52, LoadReal(MU_Hash, h, 53))
        call SaveReal(MU_Hash, h, 53, 0.0)
    else
        if LoadTimerHandle(MU_Hash, GetHandleId(source), -GetHandleId(victim)) == t then
            call RemoveSavedHandle(MU_Hash, GetHandleId(source), -GetHandleId(victim))
        endif
        call FlushChildHashtable(MU_Hash, h)
        call DestroyTimer(t)
    endif
    set source = null
    set victim = null
    set t = null
endfunction

function MU_GasExpire takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer h = GetHandleId(t)
    local unit source = LoadUnitHandle(MU_Hash, h, 40)
    local unit victim
    local timer poison
    local integer rank = LoadInteger(MU_Hash, h, 43)
    local real damage = LoadReal(MU_Hash, h, 46)
    local integer slot
    local integer left = LoadInteger(MU_Hash, h, 42)
    local group g = CreateGroup()
    if left > 0 and GetUnitTypeId(source) != 0 then
        call GroupEnumUnitsInRange(g, LoadReal(MU_Hash, h, 44), LoadReal(MU_Hash, h, 45), 250.0, null)
        loop
            set victim = FirstOfGroup(g)
            exitwhen victim == null
            call GroupRemoveUnit(g, victim)
            if FS_Alive(victim) and IsUnitEnemy(victim, GetOwningPlayer(source)) and not IsUnitType(victim, UNIT_TYPE_FLYING) and not IsUnitType(victim, UNIT_TYPE_MECHANICAL) and not IsUnitType(victim, UNIT_TYPE_STRUCTURE) and not IsUnitType(victim, UNIT_TYPE_MAGIC_IMMUNE) then
                set poison = LoadTimerHandle(MU_Hash, GetHandleId(source), -GetHandleId(victim))
                if poison == null then
                    set poison = CreateTimer()
                    call SaveTimerHandle(MU_Hash, GetHandleId(source), -GetHandleId(victim), poison)
                    call SaveUnitHandle(MU_Hash, GetHandleId(poison), 40, source)
                    call SaveUnitHandle(MU_Hash, GetHandleId(poison), 41, victim)
                    call UnitDamageTarget(source, victim, damage * 0.5, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                    call TimerStart(poison, 0.5, true, function MU_PoisonTick)
                endif
                call SaveInteger(MU_Hash, GetHandleId(poison), 42, 4)
                call SaveInteger(MU_Hash, GetHandleId(poison), 43, rank)
                // Four pending half-second doses: strongest exposure wins each slot.
                // Weaker old clouds cannot overwrite a stronger dose or extend it forever.
                set slot = 50
                loop
                    exitwhen slot > 53
                    call SaveReal(MU_Hash, GetHandleId(poison), slot, RMaxBJ(damage, LoadReal(MU_Hash, GetHandleId(poison), slot)))
                    set slot = slot + 1
                endloop
            endif
        endloop
        call SaveInteger(MU_Hash, h, 42, left - 1)
    else
        call DestroyEffect(LoadEffectHandle(MU_Hash, h, 30))
        call DestroyEffect(LoadEffectHandle(MU_Hash, h, 31))
        call DestroyEffect(LoadEffectHandle(MU_Hash, h, 32))
        call FlushChildHashtable(MU_Hash, h)
        call DestroyTimer(t)
    endif
    call DestroyGroup(g)
    set g = null
    set source = null
    set victim = null
    set poison = null
    set t = null
endfunction

function MU_GasSpawn takes unit u, integer rank returns nothing
    local real heat = MC_Heat(u)
    local string model = MC_Model(heat)
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    local timer t = CreateTimer()
    local integer h = GetHandleId(t)
    local effect fx = AddSpecialEffect(model, x, y)
    call BlzSetSpecialEffectScale(fx, 1.5)
    call SaveEffectHandle(MU_Hash, h, 30, fx)
    set fx = AddSpecialEffect(model, x + 70.0, y)
    call BlzSetSpecialEffectScale(fx, 1.3)
    call SaveEffectHandle(MU_Hash, h, 31, fx)
    set fx = AddSpecialEffect(model, x - 70.0, y)
    call BlzSetSpecialEffectScale(fx, 1.3)
    call SaveEffectHandle(MU_Hash, h, 32, fx)
    call SaveUnitHandle(MU_Hash, h, 40, u)
    call SaveInteger(MU_Hash, h, 42, 6)
    call SaveInteger(MU_Hash, h, 43, rank)
    call SaveReal(MU_Hash, h, 46, (35.0 + 15.0 * (rank - 1)) * (1.0 + heat))
    call SaveReal(MU_Hash, h, 44, x)
    call SaveReal(MU_Hash, h, 45, y)
    call TimerStart(t, 0.5, true, function MU_GasExpire)
    set fx = null
    set t = null
endfunction

function MU_OnCast takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer spell = GetSpellAbilityId()
    local integer h = GetHandleId(u)
    local integer rank = GetUnitAbilityLevel(u, spell)
    if GetUnitTypeId(u) != 'HMu1' or IsUnitIllusion(u) or not FS_Alive(u) then
        set u = null
        return
    endif
    call MU_Register(u)
    if spell == 'AMu1' then
        call SaveReal(MU_Hash, h, 22, RMaxBJ(0.0, RMinBJ(1.0, 1.0-GetWidgetLife(u)/GetUnitState(u, UNIT_STATE_MAX_LIFE))))
        if MU_Pay(u, 50.0 + 10.0 * (rank - 1), spell) then
            call MU_Launch(u, rank, GetSpellTargetX(), GetSpellTargetY())
        endif
    elseif spell == 'AMu3' then
        if not MU_Fling(u,GetSpellTargetUnit(),rank) then
            call BlzEndUnitAbilityCooldown(u,spell)
        endif
    elseif spell == 'AMu4' then
        if not HaveSavedReal(MU_Hash,h,80) and MU_Pay(u, GetWidgetLife(u)*0.20, spell) then
            call MU_StartUndying(u, rank)
        endif
    endif
    set u = null
endfunction

function MU_TickHero takes unit u returns nothing
    local integer h = GetHandleId(u)
    local integer rank
    local real cost
    local real heal
    local real remaining
    local group targets
    local unit target
    if GetUnitTypeId(u) != 0 and not IsUnitIllusion(u) then
        call MU_ZeroResources(u)
    endif
    if GetUnitTypeId(u) == 0 or IsUnitIllusion(u) then
        call MU_Clear(u)
        call FlushChildHashtable(MU_Hash, h)
    elseif not FS_Alive(u) or LoadInteger(MU_Hash, h, 9) != GetPlayerId(GetOwningPlayer(u)) then
        call MU_Clear(u)
        call SaveInteger(MU_Hash, h, 9, GetPlayerId(GetOwningPlayer(u)))
    elseif GetPlayerId(GetOwningPlayer(u)) < 12 then
        set heal = GetUnitState(u, UNIT_STATE_MAX_LIFE) * 0.003 * 0.25
        // Integrate the final fractional tick, then remove the speed and visual.
        set remaining = LoadReal(MU_Hash, h, 4) - (MU_Now - 0.25)
        if remaining > 0.0 then
            set rank = LoadInteger(MU_Hash, h, 5)
            set heal = heal + GetUnitState(u, UNIT_STATE_MAX_LIFE) * (0.30 + 0.10 * rank) / 12.0 * RMinBJ(0.25, remaining)
        endif
        if HaveSavedReal(MU_Hash,h,80) then
            if MC_Now() >= LoadReal(MU_Hash,h,80) then
                if LoadBoolean(MU_Hash,h,82) then
                    call MU_EndUndying(u)
                    call KillUnit(u)
                    return
                endif
                call MU_EndUndying(u)
            else
                set heal = heal+GetUnitState(u,UNIT_STATE_MAX_LIFE)*LoadReal(MU_Hash,h,81)*.25
            endif
        endif
        call MU_Heal(u, heal)
        if LoadReal(MU_Hash, h, 4) <= MU_Now and HaveSavedReal(MU_Hash, h, 4) then
            call MU_ROff(u)
        endif
        if not LoadBoolean(MU_Hash,h,1) then
            call MU_GasIcon(u,GetUnitAbilityLevel(u,'AMu2'),0.)
        endif
        if LoadBoolean(MU_Hash, h, 1) then
            set rank = GetUnitAbilityLevel(u, 'AMu2')
            call MU_GasIcon(u,rank,MC_Heat(u))
            set cost = MC_Drain(u, rank)
            if rank == 0 or GetWidgetLife(u) <= cost + 0.405 then
                call MU_BurnOff(u)
            else
                call SetWidgetLife(u, GetWidgetLife(u) - cost)
                call SaveReal(MU_Hash, h, 25, MC_Now())
                call SetUnitAbilityLevel(u, 'AMur', rank)
                if LoadReal(MU_Hash, h, 23) <= MC_Now() then
                    call MU_GasSpawn(u, rank)
                    call SaveReal(MU_Hash, h, 23, MC_Now() + 0.5)
                endif
            endif
        endif
        if FS_Alive(u) and LoadReal(MU_Hash, h, 2) > MU_Now and GetUnitAbilityLevel(u, 'AMu3') > 0 then
            call MU_RefreshE(u)
        elseif HaveSavedReal(MU_Hash, h, 2) then
            call MU_EOff(u)
        endif
    endif
    set target = null
    set targets = null
endfunction

function MU_Tick takes nothing returns nothing
    local integer i = 1
    local unit u
    set MU_Now = MU_Now + 0.25
    loop
        exitwhen i > MU_Count
        set u = MU_Hero[i]
        call MU_TickHero(u)
        if GetUnitTypeId(u) == 0 or IsUnitIllusion(u) then
            set MU_Hero[i] = MU_Hero[MU_Count]
            set MU_Hero[MU_Count] = null
            set MU_Count = MU_Count - 1
        else
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

function MU_GasOrder takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer rank = GetUnitAbilityLevel(u,'AMu2')
    local integer h = GetHandleId(u)
    local integer order = GetIssuedOrderId()
    if GetUnitTypeId(u) == 'HMu1' and rank > 0 and not IsUnitIllusion(u) then
        if order == OrderId("healon") and not LoadBoolean(MU_Hash,h,1) and FS_Alive(u) then
            call MU_Register(u)
            call SaveBoolean(MU_Hash,h,1,true)
            call SaveReal(MU_Hash,h,24,MC_Now())
            call SaveReal(MU_Hash,h,25,MC_Now())
            call SaveReal(MU_Hash,h,23,MC_Now()+0.5)
            if GetWidgetLife(u) > (8.+4.*rank)*.25+.405 then
                call UnitAddAbility(u,'AMur')
                call SetUnitAbilityLevel(u,'AMur',rank)
                call BlzUnitHideAbility(u,'AMur',true)
                call MU_GasSpawn(u,rank)
            endif
        elseif order == OrderId("healoff") and LoadBoolean(MU_Hash,h,1) then
            call SaveBoolean(MU_Hash,h,1,false)
            call MU_BurnOff(u)
        endif
    endif
    set u = null
endfunction

function MU_Init takes nothing returns nothing
    local trigger cast = CreateTrigger()
    local trigger lethal = CreateTrigger()
    local trigger orders = CreateTrigger()
    local trigger death = CreateTrigger()
    local trigger enter = CreateTrigger()
    local region world = CreateRegion()
    local rect bounds = GetWorldBounds()
    local group existing = CreateGroup()
    local unit u
    call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 1", 0)
    call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 200 units behind Mundo, dealing 50 magic damage. Walls and cliffs shorten the throw. Range 250.", 0)
    call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 2", 1)
    call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 230 units behind Mundo, dealing 80 magic damage. Walls and cliffs shorten the throw. Range 250.", 1)
    call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 3", 2)
    call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 260 units behind Mundo, dealing 110 magic damage. Walls and cliffs shorten the throw. Range 250.", 2)
    call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 4", 3)
    call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 290 units behind Mundo, dealing 140 magic damage. Walls and cliffs shorten the throw. Range 250.", 3)
    call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 5", 4)
    call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 320 units behind Mundo, dealing 170 magic damage. Walls and cliffs shorten the throw. Range 250.", 4)
    call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 6", 5)
    call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 350 units behind Mundo, dealing 200 magic damage. Walls and cliffs shorten the throw. Range 250.", 5)
    set MW_Hash = InitHashtable()
    set MU_Hash = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(orders,EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddAction(orders,function MU_GasOrder)
    set orders = null
    call TriggerRegisterAnyUnitEventBJ(lethal,EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(lethal,function MU_UndyingDamage)
    set lethal = null
    set MU_Timer = CreateTimer()
    set MU_CleaverHit = CreateTrigger()
    call TriggerAddCondition(MU_CleaverHit, Condition(function MU_CleaverFilter))
    call TriggerAddAction(MU_CleaverHit, function MU_OnCleaverHit)
    call TriggerRegisterAnyUnitEventBJ(cast, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(cast, function MU_OnCast)
    call TriggerRegisterAnyUnitEventBJ(death, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(death, function MU_OnDeath)
    call RegionAddRect(world, bounds)
    call TriggerRegisterEnterRegion(enter, world, null)
    call TriggerAddAction(enter, function MU_OnEnter)
    call GroupEnumUnitsInRect(existing, bounds, null)
    loop
        set u = FirstOfGroup(existing)
        exitwhen u == null
        call GroupRemoveUnit(existing, u)
        call MU_Register(u)
    endloop
    call DestroyGroup(existing)
    call RemoveRect(bounds)
    call TimerStart(MU_Timer, 0.25, true, function MU_Tick)
    call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 1", 0)
    call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 80 base magic damage, increasing with distance and missing health. A hit restores health once.", 0)
    call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 2", 1)
    call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 120 base magic damage, increasing with distance and missing health. A hit restores health once.", 1)
    call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 3", 2)
    call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 160 base magic damage, increasing with distance and missing health. A hit restores health once.", 2)
    call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 4", 3)
    call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 200 base magic damage, increasing with distance and missing health. A hit restores health once.", 3)
    call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 5", 4)
    call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 240 base magic damage, increasing with distance and missing health. A hit restores health once.", 4)
    call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 6", 5)
    call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 280 base magic damage, increasing with distance and missing health. A hit restores health once.", 5)
    call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 1", 0)
    call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 35 to 70 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 0)
    call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 2", 1)
    call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 50 to 100 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 1)
    call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 3", 2)
    call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 65 to 130 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 2)
    call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 4", 3)
    call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 80 to 160 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 3)
    call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 5", 4)
    call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 95 to 190 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 4)
    call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 6", 5)
    call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 110 to 220 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 5)
    call BlzSetAbilityResearchTooltip('AMu4', "Learn Undying - Level 1", 0)
    call BlzSetAbilityResearchExtendedTooltip('AMu4', "Spend 20% of current health. Transform for 15s, gaining spell immunity, regeneration, cleave, and faster attacks and movement. Lethal damage grants 10 final seconds of life.", 0)
    call BlzSetAbilityResearchTooltip('AMu4', "Learn Undying - Level 2", 1)
    call BlzSetAbilityResearchExtendedTooltip('AMu4', "Spend 20% of current health. Transform for 18s, gaining spell immunity, regeneration, cleave, and faster attacks and movement. Lethal damage grants 10 final seconds of life.", 1)
    call BlzSetAbilityResearchTooltip('AMu4', "Learn Undying - Level 3", 2)
    call BlzSetAbilityResearchExtendedTooltip('AMu4', "Spend 20% of current health. Transform for 21s, gaining spell immunity, regeneration, cleave, and faster attacks and movement. Lethal damage grants 10 final seconds of life.", 2)
    set cast = null
    set death = null
    set enter = null
    set world = null
    set bounds = null
    set existing = null
    set u = null
endfunction

function FF_LearnTip_AMu3 takes unit hero returns nothing
    local integer rank = GetUnitAbilityLevel(hero, 'AMu3')
    if rank == 0 then
        call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 1", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 200 units behind Mundo, dealing 50 magic damage. Walls and cliffs shorten the throw. Range 250.", 0)
    elseif rank == 1 then
        call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 2", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 230 units behind Mundo, dealing 80 magic damage. Walls and cliffs shorten the throw. Range 250.", 0)
    elseif rank == 2 then
        call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 3", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 260 units behind Mundo, dealing 110 magic damage. Walls and cliffs shorten the throw. Range 250.", 0)
    elseif rank == 3 then
        call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 4", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 290 units behind Mundo, dealing 140 magic damage. Walls and cliffs shorten the throw. Range 250.", 0)
    elseif rank == 4 then
        call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 5", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 320 units behind Mundo, dealing 170 magic damage. Walls and cliffs shorten the throw. Range 250.", 0)
    elseif rank >= 5 then
        call BlzSetAbilityResearchTooltip('AMu3', "Learn Maul [|cffffcc00E|r] - Level 6", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu3', "Flip an enemy ground unit up to 350 units behind Mundo, dealing 200 magic damage. Walls and cliffs shorten the throw. Range 250.", 0)
    endif
endfunction

function FF_LearnTip_AMu1 takes unit hero returns nothing
    local integer rank = GetUnitAbilityLevel(hero, 'AMu1')
    if rank == 0 then
        call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 1", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 80 base magic damage, increasing with distance and missing health. A hit restores health once.", 0)
    elseif rank == 1 then
        call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 2", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 120 base magic damage, increasing with distance and missing health. A hit restores health once.", 0)
    elseif rank == 2 then
        call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 3", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 160 base magic damage, increasing with distance and missing health. A hit restores health once.", 0)
    elseif rank == 3 then
        call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 4", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 200 base magic damage, increasing with distance and missing health. A hit restores health once.", 0)
    elseif rank == 4 then
        call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 5", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 240 base magic damage, increasing with distance and missing health. A hit restores health once.", 0)
    elseif rank >= 5 then
        call BlzSetAbilityResearchTooltip('AMu1', "Learn Infected Cleaver [|cffffcc00Q|r] - Level 6", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu1', "Throw a cleaver 1100 units in a straight line. The first enemy hit takes a wound and triggers a 180-radius impact. Deals 280 base magic damage, increasing with distance and missing health. A hit restores health once.", 0)
    endif
endfunction

function FF_LearnTip_AMu2 takes unit hero returns nothing
    local integer rank = GetUnitAbilityLevel(hero, 'AMu2')
    if rank == 0 then
        call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 1", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 35 to 70 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 0)
    elseif rank == 1 then
        call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 2", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 50 to 100 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 0)
    elseif rank == 2 then
        call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 3", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 65 to 130 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 0)
    elseif rank == 3 then
        call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 4", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 80 to 160 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 0)
    elseif rank == 4 then
        call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 5", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 95 to 190 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 0)
    elseif rank >= 5 then
        call BlzSetAbilityResearchTooltip('AMu2', "Learn Poison Gas - Level 6", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu2', "Right-click to turn Poison Gas on or off. Newly released clouds deal 110 to 220 damage per second as gas warms over 10 seconds. The icon turns green, amber, then red. Gas drains health and grants spell resistance.", 0)
    endif
endfunction

function FF_LearnTip_AMu4 takes unit hero returns nothing
    local integer rank = GetUnitAbilityLevel(hero, 'AMu4')
    if rank == 0 then
        call BlzSetAbilityResearchTooltip('AMu4', "Learn Undying - Level 1", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu4', "Spend 20% of current health. Transform for 15s, gaining spell immunity, regeneration, cleave, and faster attacks and movement. Lethal damage grants 10 final seconds of life.", 0)
    elseif rank == 1 then
        call BlzSetAbilityResearchTooltip('AMu4', "Learn Undying - Level 2", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu4', "Spend 20% of current health. Transform for 18s, gaining spell immunity, regeneration, cleave, and faster attacks and movement. Lethal damage grants 10 final seconds of life.", 0)
    elseif rank >= 2 then
        call BlzSetAbilityResearchTooltip('AMu4', "Learn Undying - Level 3", 0)
        call BlzSetAbilityResearchExtendedTooltip('AMu4', "Spend 20% of current health. Transform for 21s, gaining spell immunity, regeneration, cleave, and faster attacks and movement. Lethal damage grants 10 final seconds of life.", 0)
    endif
endfunction
