function BladeArmorExpire takes nothing returns nothing
    local timer expiry=GetExpiredTimer()
    local integer key=GetHandleId(expiry)
    local unit target=LoadUnitHandle(BladeState,key,0)
    call UnitRemoveAbility(target,LoadInteger(BladeState,key,1))
    call RemoveSavedHandle(BladeState,GetHandleId(target),10)
    call FlushChildHashtable(BladeState,key)
    call DestroyTimer(expiry)
    set target=null
    set expiry=null
endfunction

function BladeArmorHit takes unit target, integer rank returns nothing
    local integer unitKey=GetHandleId(target)
    local timer expiry=LoadTimerHandle(BladeState,unitKey,10)
    local integer armor='BSr1'+rank-1
    local integer previous
    if expiry==null then
        set expiry=CreateTimer()
        call SaveTimerHandle(BladeState,unitKey,10,expiry)
        call SaveUnitHandle(BladeState,GetHandleId(expiry),0,target)
    endif
    set previous=LoadInteger(BladeState,GetHandleId(expiry),1)
    if armor>previous or GetUnitAbilityLevel(target,previous)==0 then
        if previous!=0 then
            call UnitRemoveAbility(target,previous)
        endif
        call UnitAddAbility(target,armor)
        call BlzUnitHideAbility(target,armor,true)
        call SaveInteger(BladeState,GetHandleId(expiry),1,armor)
    endif
    call TimerStart(expiry,3.,false,function BladeArmorExpire)
    set expiry=null
endfunction

function BladeHitArea takes integer k, unit caster, real x, real y, group hit returns nothing
    local group scan=CreateGroup()
    local unit target
    call GroupEnumUnitsInRange(scan,x,y,LoadReal(BladeState,k,7),null)
    loop
        set target=FirstOfGroup(scan)
        exitwhen target==null
        call GroupRemoveUnit(scan,target)
        if IsUnitEnemy(target,GetOwningPlayer(caster)) and GetWidgetLife(target)>0.405 and not IsUnitInGroup(target,hit) and not IsUnitType(target,UNIT_TYPE_FLYING) and not IsUnitType(target,UNIT_TYPE_MECHANICAL) and not IsUnitType(target,UNIT_TYPE_STRUCTURE) and not IsUnitType(target,UNIT_TYPE_MAGIC_IMMUNE) and not BlzIsUnitInvulnerable(target) then
            call GroupAddUnit(hit,target)
            call BladeArmorHit(target,LoadInteger(BladeState,k,8))
            call UnitDamageTarget(caster,target,LoadReal(BladeState,k,4),false,false,ATTACK_TYPE_NORMAL,DAMAGE_TYPE_MAGIC,WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(scan)
    set scan=null
endfunction
