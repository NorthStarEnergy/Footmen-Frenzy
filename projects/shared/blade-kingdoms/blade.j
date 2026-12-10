function BladeTick takes nothing returns nothing
    local timer t=GetExpiredTimer()
    local integer k=GetHandleId(t)
    local unit caster=LoadUnitHandle(BladeState,k,0)
    local unit blade=LoadUnitHandle(BladeState,k,1)
    local integer step=LoadInteger(BladeState,k,2)+1
    local real angle=LoadReal(BladeState,k,3)
    local group hit
    local group scan=CreateGroup()
    local unit target
    local real x=GetUnitX(blade)
    local real y=GetUnitY(blade)
    local real dx=GetUnitX(caster)-x
    local real dy=GetUnitY(caster)-y
    local boolean finish=false
    if step>=50 then
        set angle=Atan2(dy,dx)
        set finish=dx*dx+dy*dy<=400.
        set hit=LoadGroupHandle(BladeState,k,6)
    else
        set hit=LoadGroupHandle(BladeState,k,5)
    endif
    if finish then
        set x=GetUnitX(caster)
        set y=GetUnitY(caster)
    else
        set x=x+20.*Cos(angle)
        set y=y+20.*Sin(angle)
    endif
    call SetUnitX(blade,x)
    call SetUnitY(blade,y)
    call GroupEnumUnitsInRange(scan,x,y,LoadReal(BladeState,k,7),null)
    loop
        set target=FirstOfGroup(scan)
        exitwhen target==null
        call GroupRemoveUnit(scan,target)
        if IsUnitEnemy(target,GetOwningPlayer(caster)) and GetWidgetLife(target)>0.405 and not IsUnitInGroup(target,hit) and not IsUnitType(target,UNIT_TYPE_FLYING) and not IsUnitType(target,UNIT_TYPE_MECHANICAL) and not IsUnitType(target,UNIT_TYPE_STRUCTURE) and not IsUnitType(target,UNIT_TYPE_MAGIC_IMMUNE) and not BlzIsUnitInvulnerable(target) then
            call GroupAddUnit(hit,target)
            call UnitDamageTarget(caster,target,LoadReal(BladeState,k,4),false,false,ATTACK_TYPE_NORMAL,DAMAGE_TYPE_MAGIC,WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(scan)
    if finish or step>=200 or GetUnitTypeId(caster)==0 then
        call PauseTimer(t)
        call DestroyGroup(LoadGroupHandle(BladeState,k,5))
        call DestroyGroup(LoadGroupHandle(BladeState,k,6))
        call RemoveUnit(blade)
        call FlushChildHashtable(BladeState,k)
        call DestroyTimer(t)
    else
        call SaveInteger(BladeState,k,2,step)
    endif
    set t=null
    set hit=null
    set scan=null
    set caster=null
    set blade=null
endfunction

function Trig_HERO_Throw_Glaive_Actions takes nothing returns nothing
    local unit caster=GetTriggerUnit()
    local real x=GetUnitX(caster)
    local real y=GetUnitY(caster)
    local real angle=Atan2(GetSpellTargetY()-y,GetSpellTargetX()-x)
    local unit blade=CreateUnit(GetOwningPlayer(caster),'h053',x,y,angle*bj_RADTODEG)
    local integer level=GetUnitAbilityLevel(caster,'A0M9')
    local timer t=CreateTimer()
    local integer k=GetHandleId(t)
    local real damage=36.
    local real radius=210.
    local integer armor='A0MT'
    if level==1 then
        set radius=175.
    elseif level==2 then
        set radius=200.
        set damage=54.
        set armor='A0MS'
    elseif level==3 then
        set damage=96.
        set armor='A0MW'
    elseif level==4 then
        set damage=117.
        set armor='A0MU'
    elseif level==5 then
        set damage=147.
        set armor='A0MV'
    else
        set damage=177.
        set armor='A0MX'
    endif
    call UnitAddAbility(blade,armor)
    call SaveUnitHandle(BladeState,k,0,caster)
    call SaveUnitHandle(BladeState,k,1,blade)
    call SaveReal(BladeState,k,3,angle)
    call SaveReal(BladeState,k,4,damage)
    call SaveGroupHandle(BladeState,k,5,CreateGroup())
    call SaveGroupHandle(BladeState,k,6,CreateGroup())
    call SaveReal(BladeState,k,7,radius)
    call TimerStart(t,0.02,true,function BladeTick)
    set t=null
    set caster=null
    set blade=null
endfunction
