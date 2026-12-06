function AKV_EndTimer takes timer t returns nothing
    call FlushChildHashtable(AKV_Data, GetHandleId(t))
    call PauseTimer(t)
    call DestroyTimer(t)
endfunction

function AKV_FogEnd takes nothing returns nothing
    local timer t=GetExpiredTimer()
    local integer key=GetHandleId(t)
    local fogmodifier fog=LoadFogModifierHandle(AKV_Data,key,0)
    local unit eye=LoadUnitHandle(AKV_Data,key,1)
    call FogModifierStop(fog)
    call DestroyFogModifier(fog)
    call RemoveUnit(eye)
    call AKV_EndTimer(t)
    set eye=null
    set fog=null
    set t=null
endfunction

function AKV_Landed takes nothing returns nothing
    local timer t=GetExpiredTimer()
    local integer key=GetHandleId(t)
    local unit h=LoadUnitHandle(AKV_Data,key,2)
    local player p
    local real x
    local real y
    local fogmodifier fog
    local unit eye
    if GetUnitTypeId(h)!=0 then
        set p=GetOwningPlayer(h)
        set x=GetUnitX(h)
        set y=GetUnitY(h)
        set fog=CreateFogModifierRadius(p,FOG_OF_WAR_VISIBLE,x,y,562.5,true,false)
        set eye=CreateUnit(p,'hkRv',x,y,0.)
        call FogModifierStart(fog)
        call SaveFogModifierHandle(AKV_Data,key,0,fog)
        call SaveUnitHandle(AKV_Data,key,1,eye)
        call TimerStart(t,2.,false,function AKV_FogEnd)
    else
        call AKV_EndTimer(t)
    endif
    set p=null
    set fog=null
    set eye=null
    set h=null
    set t=null
endfunction

function AKV_Pulse takes integer key, unit h, unit source, integer frame returns nothing
    local real x=GetUnitX(h)
    local real y=GetUnitY(h)
    local real z=BlzGetUnitZ(h)
    local real r=LoadReal(AKV_Data,key,4)
    local integer i=0
    local real a
    local effect fx
    call SetUnitX(source,x)
    call SetUnitY(source,y)
    call IssuePointOrder(source,"silence",x,y)
    loop
        exitwhen i==4
        set a=I2R(i)*1.57079633 + I2R(frame)*0.105
        set fx=LoadEffectHandle(AKV_Data,key,10+i)
        call BlzSetSpecialEffectPosition(fx,x+r*Cos(a),y+r*Sin(a),z+35.+12.*Sin(a*2.))
        set i=i+1
    endloop
    set fx=null
endfunction

function AKV_Tick takes nothing returns nothing
    local timer t=GetExpiredTimer()
    local integer key=GetHandleId(t)
    local unit h=LoadUnitHandle(AKV_Data,key,0)
    local unit source=LoadUnitHandle(AKV_Data,key,1)
    local integer frame=LoadInteger(AKV_Data,key,2)+1
    local integer i=0
    if frame>=75 or GetUnitTypeId(h)==0 or IsUnitType(h,UNIT_TYPE_DEAD) then
        loop
            exitwhen i==4
            call DestroyEffect(LoadEffectHandle(AKV_Data,key,10+i))
            set i=i+1
        endloop
        call RemoveUnit(source)
        call AKV_EndTimer(t)
    else
        call SaveInteger(AKV_Data,key,2,frame)
        call AKV_Pulse(key,h,source,frame)
    endif
    set h=null
    set source=null
    set t=null
endfunction

function AKV_Cast takes nothing returns nothing
    local unit h=GetTriggerUnit()
    local integer id=GetSpellAbilityId()
    local timer t
    local integer key
    local integer rank
    local unit source
    local integer i=0
    local effect fx
    if GetUnitTypeId(h)=='E00Z' and not IsUnitIllusion(h) then
        if id=='ASHS' or id=='ABLI' then
            set t=CreateTimer()
            call SaveUnitHandle(AKV_Data,GetHandleId(t),2,h)
            call TimerStart(t,0.,false,function AKV_Landed)
        elseif id=='AkSv' then
            set rank=GetUnitAbilityLevel(h,id)
            set t=CreateTimer()
            set key=GetHandleId(t)
            set source=CreateUnit(GetOwningPlayer(h),'h01K',GetUnitX(h),GetUnitY(h),0.)
            call UnitAddAbility(source,'AkSi')
            call SetUnitAbilityLevel(source,'AkSi',rank)
            call SaveUnitHandle(AKV_Data,key,0,h)
            call SaveUnitHandle(AKV_Data,key,1,source)
            call SaveReal(AKV_Data,key,4,0.78*(400.+100.*rank))
            loop
                exitwhen i==4
                set fx=AddSpecialEffect("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl",GetUnitX(h),GetUnitY(h))
                call BlzSetSpecialEffectColor(fx,40,35,48)
                call BlzSetSpecialEffectAlpha(fx,25)
                call BlzSetSpecialEffectScale(fx,0.6)
                call SaveEffectHandle(AKV_Data,key,10+i,fx)
                set i=i+1
            endloop
            call AKV_Pulse(key,h,source,0)
            call TimerStart(t,0.20,true,function AKV_Tick)
        endif
    endif
    set fx=null
    set source=null
    set t=null
    set h=null
endfunction

function AKV_Init takes nothing returns nothing
    local trigger t=CreateTrigger()
    set AKV_Data=InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t,EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t,function AKV_Cast)
    set t=null
endfunction
