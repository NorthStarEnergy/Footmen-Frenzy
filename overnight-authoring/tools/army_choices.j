function AXCount takes integer pn returns integer
    local group g=AXArmy[pn]
    local integer i=BlzGroupGetSize(g)-1
    local unit u
    loop
        exitwhen i<0
        set u=BlzGroupUnitAt(g,i)
        if GetUnitTypeId(u)==0 or GetWidgetLife(u)<=0.405 or GetOwningPlayer(u)!=Player(pn-1) then
            call GroupRemoveUnit(g,u)
        endif
        set i=i-1
    endloop
    set i=BlzGroupGetSize(g)
    set u=null
    set g=null
    return i
endfunction
function AXSlot takes integer idx, integer pn returns integer
    local unit b=udg_base[pn]
    local boolean alt=LoadBoolean(AXState,GetHandleId(b),GetUnitTypeId(b))
    set b=null
    if alt then
        if idx==17 or idx==44 then
            return 51
        elseif idx==22 or idx==28 then
            return 52
        elseif idx==1 or idx==34 then
            return 53
        elseif idx==16 or idx==50 then
            return 54
        elseif idx==10 or idx==40 then
            return 55
        endif
    endif
    return idx
endfunction
function AXSwitch takes nothing returns nothing
    local integer id=GetSpellAbilityId()
    local unit b=GetTriggerUnit()
    local integer key=GetHandleId(b)
    local integer typ=GetUnitTypeId(b)
    local string msg
    local boolean alt=not LoadBoolean(AXState,key,typ)
    if id=='AXT0' then
        set msg="Ghoul"
        if alt then
            set msg="Burning Archer"
        endif
    elseif id=='AXT1' then
        set msg="Huntress"
        if alt then
            set msg="Druid of the Claw (Bear Form)"
        endif
    elseif id=='AXT2' then
        set msg="Knight"
        if alt then
            set msg="Marine"
        endif
    elseif id=='AXT3' then
        set msg="Berserker"
        if alt then
            set msg="Grunt"
        endif
    elseif id=='AXT4' then
        set msg="Warlock"
        if alt then
            set msg="Kodo Beast"
        endif
    else
        set b=null
        return
    endif
    call SaveBoolean(AXState,key,typ,alt)
    call DisplayTimedTextToPlayer(GetOwningPlayer(b),0,0,5,"Now producing: "+msg)
    set b=null
endfunction
function AXFood takes nothing returns nothing
    local integer i=1
    local integer n
    local player p
    loop
        exitwhen i>12
        if udg_player_active[i] then
            set p=Player(i-1)
            set n=AXCount(i)
            call SetPlayerState(p,PLAYER_STATE_FOOD_CAP_CEILING,60)
            call SetPlayerState(p,PLAYER_STATE_RESOURCE_FOOD_CAP,60)
            call SetPlayerState(p,PLAYER_STATE_RESOURCE_FOOD_USED,n)
        endif
        set i=i+1
    endloop
    set p=null
endfunction
function AXOwner takes nothing returns nothing
    local unit u=GetTriggerUnit()
    local integer from=GetPlayerId(GetChangingUnitPrevOwner())+1
    local integer dest=GetPlayerId(GetOwningPlayer(u))+1
    if from>=1 and from<=12 and IsUnitInGroup(u,AXArmy[from]) then
        call GroupRemoveUnit(AXArmy[from],u)
        if dest>=1 and dest<=12 then
            call GroupAddUnit(AXArmy[dest],u)
        endif
    endif
    set u=null
endfunction
function AXStimReady takes nothing returns nothing
    local timer t=GetExpiredTimer()
    local integer key=GetHandleId(t)
    local unit u=LoadUnitHandle(AXState,key,0)
    call RemoveSavedBoolean(AXState,GetHandleId(u),-1)
    call FlushChildHashtable(AXState,key)
    call DestroyTimer(t)
    set t=null
    set u=null
endfunction
function AXStimEnd takes nothing returns nothing
    local timer t=GetExpiredTimer()
    local integer key=GetHandleId(t)
    local unit u=LoadUnitHandle(AXState,key,0)
    if GetUnitTypeId(u)!=0 then
        call UnitRemoveAbility(u,'AXSp')
        call SetUnitMoveSpeed(u,LoadReal(AXState,key,1))
    endif
    call TimerStart(t,20.,false,function AXStimReady)
    set u=null
    set t=null
endfunction
function AXStim takes nothing returns nothing
    local unit u=GetAttacker()
    local timer t
    local integer key
    if GetUnitTypeId(u)=='hXMr' and IsUnitEnemy(GetTriggerUnit(),GetOwningPlayer(u)) and GetWidgetLife(u)>200.405 and not LoadBoolean(AXState,GetHandleId(u),-1) then
        set t=CreateTimer()
        set key=GetHandleId(t)
        call SaveBoolean(AXState,GetHandleId(u),-1,true)
        call SaveUnitHandle(AXState,key,0,u)
        call SaveReal(AXState,key,1,GetUnitMoveSpeed(u))
        call SetWidgetLife(u,GetWidgetLife(u)-200.)
        call SetUnitMoveSpeed(u,435.)
        call UnitAddAbility(u,'AXSp')
        call BlzStartUnitAbilityCooldown(u,'AXSt',30.)
        call TimerStart(t,10.,false,function AXStimEnd)
        set t=null
    endif
    set u=null
endfunction
function AXInit takes nothing returns nothing
    local integer i=1
    local trigger t=CreateTrigger()
    local trigger o=CreateTrigger()
    local trigger s=CreateTrigger()
    set AXState=InitHashtable()
    loop
        exitwhen i>12
        set AXArmy[i]=CreateGroup()
        set i=i+1
    endloop
    call TriggerRegisterAnyUnitEventBJ(t,EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t,function AXSwitch)
    call TriggerRegisterAnyUnitEventBJ(o,EVENT_PLAYER_UNIT_CHANGE_OWNER)
    call TriggerAddAction(o,function AXOwner)
    call TriggerRegisterAnyUnitEventBJ(s,EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(s,function AXStim)
    call TimerStart(CreateTimer(),0.50,true,function AXFood)
    set t=null
    set o=null
    set s=null
endfunction
