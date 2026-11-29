// RJE artillery. Merge these globals and functions before calling RJEHammerInit.
globals
    hashtable RJEArtillery = null
    constant integer RJE_LOB = 'AsgE'
    constant integer RJE_REPAIR = 'AsgD'
    constant integer RJE_SALVO = 'AsgR'
    constant integer RJE_ARMOR = 'AsgP'
    constant real RJE_FRAME = 0.03125
endglobals

function RJEImpact takes unit caster, real x, real y, real radius, real damage returns nothing
    local group hits = CreateGroup()
    local unit u
    call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Other\\NeutralBuildingExplosion\\NeutralBuildingExplosion.mdl",x,y))
    call GroupEnumUnitsInRange(hits,x,y,radius,null)
    loop
        set u = FirstOfGroup(hits)
        exitwhen u == null
        call GroupRemoveUnit(hits,u)
        if IsUnitEnemy(u,GetOwningPlayer(caster)) and GetWidgetLife(u) > .405 and not IsUnitType(u,UNIT_TYPE_FLYING) then
            call UnitDamageTarget(caster,u,damage,false,false,ATTACK_TYPE_NORMAL,DAMAGE_TYPE_MAGIC,null)
        endif
    endloop
    call DestroyGroup(hits)
    set hits = null
endfunction

function RJEShellFlight takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer id = GetHandleId(t)
    local real elapsed = LoadReal(RJEArtillery,id,0)+RJE_FRAME
    local real f = RMinBJ(1.,elapsed/LoadReal(RJEArtillery,id,1))
    local real sx = LoadReal(RJEArtillery,id,2)
    local real sy = LoadReal(RJEArtillery,id,3)
    local real tx = LoadReal(RJEArtillery,id,4)
    local real ty = LoadReal(RJEArtillery,id,5)
    local real sz = LoadReal(RJEArtillery,id,8)
    local real tz = LoadReal(RJEArtillery,id,9)
    local effect shell = LoadEffectHandle(RJEArtillery,id,11)
    call BlzSetSpecialEffectPosition(shell,sx+(tx-sx)*f,sy+(ty-sy)*f,sz+(tz-sz)*f+4.*LoadReal(RJEArtillery,id,13)*f*(1.-f))
    if f >= 1. then
        call DestroyEffect(LoadEffectHandle(RJEArtillery,id,12))
        call DestroyEffect(shell)
        call RJEImpact(LoadUnitHandle(RJEArtillery,id,10),tx,ty,LoadReal(RJEArtillery,id,6),LoadReal(RJEArtillery,id,7))
        call FlushChildHashtable(RJEArtillery,id)
        call DestroyTimer(t)
    else
        call SaveReal(RJEArtillery,id,0,elapsed)
    endif
    set shell = null
    set t = null
endfunction

function RJELaunch takes unit u, real sx, real sy, real tx, real ty, real radius, real damage, real flight returns nothing
    local timer t = CreateTimer()
    local integer id = GetHandleId(t)
    local location terrain = Location(sx,sy)
    local effect shell = AddSpecialEffect("Abilities\\Weapons\\Mortar\\MortarMissile.mdl",sx,sy)
    local effect marker = AddSpecialEffect("Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeTarget.mdl",tx,ty)
    call BlzSetSpecialEffectScale(marker,radius/128.)
    call BlzSetSpecialEffectYaw(shell,Atan2(ty-sy,tx-sx))
    call BlzSetSpecialEffectZ(shell,GetLocationZ(terrain)+85.)
    call SaveReal(RJEArtillery,id,8,GetLocationZ(terrain)+85.)
    call MoveLocation(terrain,tx,ty)
    call SaveReal(RJEArtillery,id,9,GetLocationZ(terrain)+15.)
    call RemoveLocation(terrain)
    call SaveReal(RJEArtillery,id,1,flight)
    call SaveReal(RJEArtillery,id,2,sx)
    call SaveReal(RJEArtillery,id,3,sy)
    call SaveReal(RJEArtillery,id,4,tx)
    call SaveReal(RJEArtillery,id,5,ty)
    call SaveReal(RJEArtillery,id,6,radius)
    call SaveReal(RJEArtillery,id,7,damage)
    call SaveReal(RJEArtillery,id,13,220.*flight)
    call SaveUnitHandle(RJEArtillery,id,10,u)
    call SaveEffectHandle(RJEArtillery,id,11,shell)
    call SaveEffectHandle(RJEArtillery,id,12,marker)
    call TimerStart(t,RJE_FRAME,true,function RJEShellFlight)
    set terrain = null
    set marker = null
    set shell = null
    set t = null
endfunction

function RJEEndRepair takes unit u returns nothing
    local integer uid = GetHandleId(u)
    local timer t = LoadTimerHandle(RJEArtillery,uid,20)
    if t != null then
        call UnitRemoveAbility(u,RJE_ARMOR)
        call DestroyEffect(LoadEffectHandle(RJEArtillery,GetHandleId(t),3))
        call FlushChildHashtable(RJEArtillery,GetHandleId(t))
        call RemoveSavedHandle(RJEArtillery,uid,20)
        call DestroyTimer(t)
    endif
    set t = null
endfunction

function RJERepairTick takes nothing returns nothing
    local integer id = GetHandleId(GetExpiredTimer())
    local unit u = LoadUnitHandle(RJEArtillery,id,0)
    local integer ticks = LoadInteger(RJEArtillery,id,1)-1
    if GetWidgetLife(u) > .405 and GetUnitTypeId(u) != 0 then
        call SetWidgetLife(u,RMinBJ(BlzGetUnitMaxHP(u),GetWidgetLife(u)+LoadReal(RJEArtillery,id,2)*.25))
    endif
    if ticks <= 0 or GetWidgetLife(u) <= .405 or GetUnitTypeId(u) == 0 then
        call RJEEndRepair(u)
    else
        call SaveInteger(RJEArtillery,id,1,ticks)
    endif
    set u = null
endfunction

function RJERepair takes unit u, integer rank returns nothing
    local timer t = CreateTimer()
    local integer id = GetHandleId(t)
    call RJEEndRepair(u)
    call UnitAddAbility(u,RJE_ARMOR)
    call SetUnitAbilityLevel(u,RJE_ARMOR,rank)
    call BlzUnitHideAbility(u,RJE_ARMOR,true)
    call SaveTimerHandle(RJEArtillery,GetHandleId(u),20,t)
    call SaveUnitHandle(RJEArtillery,id,0,u)
    call SaveInteger(RJEArtillery,id,1,24)
    call SaveReal(RJEArtillery,id,2,6.+4.*rank)
    call SaveEffectHandle(RJEArtillery,id,3,AddSpecialEffectTarget("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl",u,"origin"))
    call TimerStart(t,.25,true,function RJERepairTick)
    set t = null
endfunction

function RJESalvoReady takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer id = GetHandleId(t)
    call RemoveSavedHandle(RJEArtillery,LoadInteger(RJEArtillery,id,0),25)
    call FlushChildHashtable(RJEArtillery,id)
    call DestroyTimer(t)
    set t = null
endfunction

function RJEEndSalvo takes unit u returns nothing
    local integer uid = GetHandleId(u)
    local timer t = LoadTimerHandle(RJEArtillery,uid,21)
    local timer recovery
    local real cooldown
    if t != null then
        set cooldown = 70.-10.*GetUnitAbilityLevel(u,RJE_SALVO)
        set recovery = CreateTimer()
        call SaveTimerHandle(RJEArtillery,uid,25,recovery)
        call SaveInteger(RJEArtillery,GetHandleId(recovery),0,uid)
        call TimerStart(recovery,cooldown,false,function RJESalvoReady)
        call BlzStartUnitAbilityCooldown(u,RJE_SALVO,cooldown)
        call RemoveSavedHandle(RJEArtillery,uid,21)
        call RemoveSavedInteger(RJEArtillery,uid,22)
        call RemoveSavedReal(RJEArtillery,uid,23)
        call RemoveSavedReal(RJEArtillery,uid,24)
        call FlushChildHashtable(RJEArtillery,GetHandleId(t))
        call DestroyTimer(t)
    endif
    set recovery = null
    set t = null
endfunction

function RJESalvoExpires takes nothing returns nothing
    call RJEEndSalvo(LoadUnitHandle(RJEArtillery,GetHandleId(GetExpiredTimer()),0))
endfunction

function RJESalvo takes unit u, integer rank, real x, real y returns nothing
    local integer uid = GetHandleId(u)
    local timer t = LoadTimerHandle(RJEArtillery,uid,21)
    local integer shots = LoadInteger(RJEArtillery,uid,22)
    local real sx
    local real sy
    local real reach = 2300.+300.*rank
    if HaveSavedHandle(RJEArtillery,uid,25) then
        call BlzStartUnitAbilityCooldown(u,RJE_SALVO,TimerGetRemaining(LoadTimerHandle(RJEArtillery,uid,25)))
        set t = null
        return
    endif
    if t == null then
        set t = CreateTimer()
        call SaveTimerHandle(RJEArtillery,uid,21,t)
        call SaveUnitHandle(RJEArtillery,GetHandleId(t),0,u)
        call SaveReal(RJEArtillery,uid,23,GetUnitX(u))
        call SaveReal(RJEArtillery,uid,24,GetUnitY(u))
        call TimerStart(t,6.,false,function RJESalvoExpires)
    endif
    set sx = LoadReal(RJEArtillery,uid,23)
    set sy = LoadReal(RJEArtillery,uid,24)
    if (x-sx)*(x-sx)+(y-sy)*(y-sy) <= reach*reach then
        call RJELaunch(u,sx,sy,x,y,300.,140.+80.*rank,1.75)
        set shots = shots+1
        call SaveInteger(RJEArtillery,uid,22,shots)
        if shots >= 3 then
            call RJEEndSalvo(u)
        endif
    endif
    set t = null
endfunction

function RJEArtilleryCast takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer spell = GetSpellAbilityId()
    local integer rank
    if GetUnitTypeId(u) == 'HsgT' and not IsUnitIllusion(u) then
        set rank = GetUnitAbilityLevel(u,spell)
        if spell == RJE_LOB then
            call RJELaunch(u,GetUnitX(u),GetUnitY(u),GetSpellTargetX(),GetSpellTargetY(),175.,50.+45.*rank,1.40)
        elseif spell == RJE_REPAIR then
            call RJERepair(u,rank)
        elseif spell == RJE_SALVO then
            call RJESalvo(u,rank,GetSpellTargetX(),GetSpellTargetY())
        endif
    endif
    set u = null
endfunction

function RJEArtilleryDeath takes nothing returns nothing
    if GetUnitTypeId(GetTriggerUnit()) == 'HsgT' then
        call RJEEndRepair(GetTriggerUnit())
        call RJEEndSalvo(GetTriggerUnit())
    endif
endfunction

function RJEArtilleryInit takes nothing returns nothing
    local trigger casts = CreateTrigger()
    local trigger deaths = CreateTrigger()
    set RJEArtillery = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(casts,EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(casts,function RJEArtilleryCast)
    call TriggerRegisterAnyUnitEventBJ(deaths,EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(deaths,function RJEArtilleryDeath)
    set casts = null
    set deaths = null
endfunction
