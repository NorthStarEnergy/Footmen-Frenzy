// Stance, attack splash, and line-shot logic adapted from Theo, Footmen Frenzy Forever 7.09.
globals
    constant integer RJEHAM_HERO= 'HsgT'
    constant integer RJEHAM_SIEGE= 'AsgQ'
    constant integer RJEHAM_BLAST= 'AsgW'
    real array RJEHAM_RANGE
    real array RJEHAM_DAMAGE
    constant real RJEHAM_TANK_RANGE= 400.0
    constant real RJEHAM_TRANSITION= 1.50
    constant real RJEHAM_SWITCH_CD= 3.00
    constant string RJEHAM_ANIM_SIEGE= "morph"
    constant string RJEHAM_ANIM_UNSIEGE= "morph"
    constant string RJEHAM_ANIM_TAG= "alternate"
    constant real RJEHAM_TICK= 0.10
    constant real RJEHAM_SPLASH_NEAR= 250.0
    constant real RJEHAM_SPLASH_NEAR_SHARE= 0.80
    constant real RJEHAM_SPLASH_FAR= 350.0
    constant real RJEHAM_SPLASH_FAR_SHARE= 0.50
    constant string RJEHAM_FX_SPLASH= "Objects\\Spawnmodels\\Other\\NeutralBuildingExplosion\\NeutralBuildingExplosion.mdl"
    constant real RJEHAM_FX_SPLASH_SCALE= 1.00
    constant string RJEHAM_FX_SHELL= "Abilities\\Weapons\\Mortar\\MortarMissile.mdl"
    constant real RJEHAM_FX_SHELL_SCALE= 0.75
    constant string RJEHAM_SND_FIRE_TANK= "war3mapImported\\HammerFireTank1.wav"
    constant integer RJEHAM_SND_FIRE_TANK_MS= 1107
    constant string RJEHAM_SND_FIRE_SIEGE= "war3mapImported\\HammerFireSiege1.wav"
    constant integer RJEHAM_SND_FIRE_SIEGE_MS= 1307
    constant string RJEHAM_SND_SIEGE_ON= "war3mapImported\\HammerSiegeOn1.wav"
    constant integer RJEHAM_SND_SIEGE_ON_MS= 1541
    constant string RJEHAM_SND_SIEGE_OFF= "war3mapImported\\HammerSiegeOff1.wav"
    constant integer RJEHAM_SND_SIEGE_OFF_MS= 1562
    constant real RJEHAM_SND_MIN= 600.0
    constant real RJEHAM_SND_MAX= 4000.0
    constant real RJEHAM_SND_CUTOFF= 3000.0
    constant integer RJEHAM_SND_VOLUME= 110
    constant string RJEHAM_FX_MORPH="Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl"
    real array RJEHAM_PUSH
    constant real RJEHAM_PUSH_TIME= 0.30
    constant real RJEHAM_WAVE_SPEED= 1050.0
    hashtable RJEHammer_H= InitHashtable()
    group RJEHammer_Tracked= CreateGroup()
    group RJEHammer_G= CreateGroup()
    group RJEHammer_Tmp= CreateGroup()
    timer RJEHammer_Clock= CreateTimer()
    constant integer RJEHammer_K_STATE= 0
    constant integer RJEHammer_K_LOCK_END= 1
    constant integer RJEHammer_K_DD= 3
    constant integer RJEHammer_K_LVL= 6
    constant integer RJEHammer_K_WANT= 16
    constant integer RJEHammer_K_ON_DMG= 18
    constant integer RJEHammer_K_HELD= 22
    constant integer RJEHammer_K_CD_END= 23
    constant integer RJEHammer_K_CD_SYNC= 24
    constant integer RJEHammer_K_RESYNC= 25
    constant integer RJEHammer_ORDER_DEFEND= 852055
    constant integer RJEHammer_ORDER_UNDEFEND= 852056
    constant real RJEHammer_TICK= 0.03
    timer RJEHammer_WaveClock= CreateTimer()
    boolean RJEHammer_Running= false
    integer RJEHammer_WaveN= 0
    unit array RJEHammer_WCaster
    real array RJEHammer_WX
    real array RJEHammer_WY
    real array RJEHammer_WCos
    real array RJEHammer_WSin
    real array RJEHammer_WDone
    real array RJEHammer_WDist
    real array RJEHammer_WWidth
    real array RJEHammer_WPush
    group array RJEHammer_WHit
    integer RJEHammer_PushN= 0
    unit array RJEHammer_PUnit
    real array RJEHammer_PDx
    real array RJEHammer_PDy
    integer array RJEHammer_PTicks
endglobals

function RJEHammerIsAlive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405
endfunction

function RJEHammerLoadRanks takes nothing returns nothing
        set RJEHAM_RANGE[1]=950.0
        set RJEHAM_RANGE[2]=1000.0
        set RJEHAM_RANGE[3]=1050.0
        set RJEHAM_RANGE[4]=1150.0
        set RJEHAM_RANGE[5]=1250.0
        set RJEHAM_RANGE[6]=1400.0
        set RJEHAM_DAMAGE[1]=20.0
        set RJEHAM_DAMAGE[2]=30.0
        set RJEHAM_DAMAGE[3]=40.0
        set RJEHAM_DAMAGE[4]=55.0
        set RJEHAM_DAMAGE[5]=75.0
        set RJEHAM_DAMAGE[6]=100.0
        set RJEHAM_PUSH[1]=300.0
        set RJEHAM_PUSH[2]=385.0
        set RJEHAM_PUSH[3]=455.0
        set RJEHAM_PUSH[4]=510.0
        set RJEHAM_PUSH[5]=550.0
        set RJEHAM_PUSH[6]=600.0
endfunction

function RJEHammerSetRange takes unit u,real want returns nothing
        local real cur= BlzGetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 0)
        local real w2= BlzGetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 1)
        local real after
        if RAbsBJ(cur - want) < 0.50 then
            return
        endif
        call BlzSetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 1, want)
        set after=BlzGetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 0)
        if RAbsBJ(after - want) < 0.50 then
            return
        endif
        if RAbsBJ(after - cur) >= 0.50 then
            call BlzSetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 1, want - after)
            return
        endif
        set after=BlzGetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 1)
        if RAbsBJ(after - w2) >= 0.50 then
            call BlzSetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 1, w2)
            set after=BlzGetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 1)
            if RAbsBJ(after - w2) >= 0.50 then
                call BlzSetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 1, w2 - after)
            endif
        endif
        call BlzSetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 0, want)
        set after=BlzGetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 0)
        if RAbsBJ(after - want) >= 0.50 and RAbsBJ(after - cur) >= 0.50 then
            call BlzSetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 0, want - after)
        endif
endfunction

function RJEHammer_IsHammer takes unit u returns boolean
        return u != null and GetUnitTypeId(u) == RJEHAM_HERO and not IsUnitIllusion(u)
endfunction

function RJEHammer_Sfx takes string path,integer ms,real x,real y returns nothing
        local sound s
        if path == "" or ms <= 0 then
            return
        endif
        set s=CreateSound(path, false, true, true, 10, 10, "DefaultEAXON")
        call SetSoundDuration(s, ms)
        call SetSoundDistances(s, RJEHAM_SND_MIN, RJEHAM_SND_MAX)
        call SetSoundDistanceCutoff(s, RJEHAM_SND_CUTOFF)
        call SetSoundPosition(s, x, y, 50.00)
        call SetSoundVolume(s, RJEHAM_SND_VOLUME)
        call StartSound(s)
        call KillSoundWhenDone(s)
        set s=null
endfunction

function RJEHammer_SiegeRange takes unit u,integer lvl returns real
        return RJEHAM_RANGE[lvl]
endfunction

function RJEHammer_Apply takes unit u returns nothing
        local integer id= GetHandleId(u)
        local integer lvl= IMaxBJ(1, GetUnitAbilityLevel(u, RJEHAM_SIEGE))
        local real want= RJEHammer_SiegeRange(u , lvl)
        local real dr= want - RJEHAM_TANK_RANGE
        call RJEHammerSetRange(u , want)
        call SetUnitAcquireRange(u, GetUnitDefaultAcquireRange(u) + dr)
        call BlzSetUnitBaseDamage(u, BlzGetUnitBaseDamage(u, 0) + R2I(RJEHAM_DAMAGE[lvl]), 0)
        call SetUnitPropWindow(u, 0.00)
        call SaveInteger(RJEHammer_H, id, RJEHammer_K_DD, R2I(RJEHAM_DAMAGE[lvl]))
        call SaveInteger(RJEHammer_H, id, RJEHammer_K_ON_DMG, BlzGetUnitBaseDamage(u, 0))
        call SaveInteger(RJEHammer_H, id, RJEHammer_K_LVL, lvl)
endfunction

function RJEHammer_Revert takes unit u returns nothing
        local integer id= GetHandleId(u)
        if LoadInteger(RJEHammer_H, id, RJEHammer_K_LVL) == 0 then
            return
        endif
        if RAbsBJ(BlzGetUnitWeaponRealField(u, UNIT_WEAPON_RF_ATTACK_RANGE, 0) - RJEHAM_TANK_RANGE) < 0.50 and BlzGetUnitBaseDamage(u, 0) < LoadInteger(RJEHammer_H, id, RJEHammer_K_ON_DMG) then
            call SaveInteger(RJEHammer_H, id, RJEHammer_K_DD, 0)
        endif
        call RJEHammerSetRange(u , RJEHAM_TANK_RANGE)
        call SetUnitAcquireRange(u, GetUnitDefaultAcquireRange(u))
        call BlzSetUnitBaseDamage(u, BlzGetUnitBaseDamage(u, 0) - LoadInteger(RJEHammer_H, id, RJEHammer_K_DD), 0)
        call SetUnitPropWindow(u, GetUnitDefaultPropWindow(u) * bj_DEGTORAD)
        call SaveInteger(RJEHammer_H, id, RJEHammer_K_DD, 0)
        call SaveInteger(RJEHammer_H, id, RJEHammer_K_LVL, 0)
endfunction

function RJEHammer_StartTransition takes unit u,integer state,string anim returns nothing
        call SaveInteger(RJEHammer_H, GetHandleId(u), RJEHammer_K_STATE, state)
        call SaveReal(RJEHammer_H, GetHandleId(u), RJEHammer_K_CD_END, (TimerGetElapsed(RJEHammer_Clock)) + RJEHAM_SWITCH_CD)
        call SaveBoolean(RJEHammer_H, GetHandleId(u), RJEHammer_K_CD_SYNC, true)
        call BlzStartUnitAbilityCooldown(u, RJEHAM_SIEGE, RJEHAM_SWITCH_CD)
        call SaveReal(RJEHammer_H, GetHandleId(u), RJEHammer_K_LOCK_END, (TimerGetElapsed(RJEHammer_Clock)) + RJEHAM_TRANSITION)
        call SaveBoolean(RJEHammer_H, GetHandleId(u), RJEHammer_K_HELD, true)
        call BlzPauseUnitEx(u, true)
        call SetUnitAnimation(u, anim)
        if state == 1 then
            call RJEHammer_Sfx(RJEHAM_SND_SIEGE_ON , RJEHAM_SND_SIEGE_ON_MS , GetUnitX(u) , GetUnitY(u))
        else
            call RJEHammer_Sfx(RJEHAM_SND_SIEGE_OFF , RJEHAM_SND_SIEGE_OFF_MS , GetUnitX(u) , GetUnitY(u))
        endif
        call DestroyEffect(AddSpecialEffectTarget(RJEHAM_FX_MORPH, u, "origin"))
endfunction

function RJEHammer_Release takes unit u returns nothing
        if LoadBoolean(RJEHammer_H, GetHandleId(u), RJEHammer_K_HELD) then
            call SaveBoolean(RJEHammer_H, GetHandleId(u), RJEHammer_K_HELD, false)
            call BlzPauseUnitEx(u, false)
        endif
endfunction

function RJEHammer_Reset takes unit u returns nothing
        local integer id= GetHandleId(u)
        local integer st= LoadInteger(RJEHammer_H, id, RJEHammer_K_STATE)
        if st == 0 then
            return
        endif
        if st == 1 or st == 3 then
            call RJEHammer_Release(u)
        endif
        call RJEHammer_Revert(u)
        call AddUnitAnimationProperties(u, RJEHAM_ANIM_TAG, false)
        call SaveInteger(RJEHammer_H, id, RJEHammer_K_STATE, 0)
        call IssueImmediateOrderById(u, RJEHammer_ORDER_UNDEFEND)
endfunction

function RJEHammer_Sync takes unit u returns nothing
        if LoadBoolean(RJEHammer_H, GetHandleId(u), RJEHammer_K_WANT) then
            call IssueImmediateOrderById(u, RJEHammer_ORDER_DEFEND)
        else
            call IssueImmediateOrderById(u, RJEHammer_ORDER_UNDEFEND)
        endif
endfunction

function RJEHammer_Step takes unit u returns nothing
        local integer id= GetHandleId(u)
        local integer st= LoadInteger(RJEHammer_H, id, RJEHammer_K_STATE)
        local boolean sieged
        if GetUnitAbilityLevel(u, RJEHAM_SIEGE) <= 0 then
            call SaveBoolean(RJEHammer_H, id, RJEHammer_K_WANT, false)
        endif
        set sieged=LoadBoolean(RJEHammer_H, id, RJEHammer_K_WANT)
        if not RJEHammerIsAlive(u) then
            call SaveBoolean(RJEHammer_H, id, RJEHammer_K_WANT, false)
            call SaveReal(RJEHammer_H, id, RJEHammer_K_CD_END, 0.00)
            call RJEHammer_Reset(u)
            return
        endif
        if st == 0 or st == 2 then
            if LoadBoolean(RJEHammer_H, id, RJEHammer_K_RESYNC) or ( LoadBoolean(RJEHammer_H, id, RJEHammer_K_CD_SYNC) and (TimerGetElapsed(RJEHammer_Clock)) >= LoadReal(RJEHammer_H, id, RJEHammer_K_CD_END) ) then
                call SaveBoolean(RJEHammer_H, id, RJEHammer_K_RESYNC, false)
                if (TimerGetElapsed(RJEHammer_Clock)) >= LoadReal(RJEHammer_H, id, RJEHammer_K_CD_END) then
                    call SaveBoolean(RJEHammer_H, id, RJEHammer_K_CD_SYNC, false)
                endif
                call RJEHammer_Sync(u)
            endif
        endif
        if st == 0 then
            if sieged then
                call RJEHammer_StartTransition(u , 1 , RJEHAM_ANIM_SIEGE)
            endif
        elseif st == 1 then
            if (TimerGetElapsed(RJEHammer_Clock)) >= LoadReal(RJEHammer_H, id, RJEHammer_K_LOCK_END) then
                call RJEHammer_Release(u)
                if sieged then
                    call AddUnitAnimationProperties(u, RJEHAM_ANIM_TAG, true)
                    call RJEHammer_Apply(u)
                    call SaveInteger(RJEHammer_H, id, RJEHammer_K_STATE, 2)
                else
                    call SaveInteger(RJEHammer_H, id, RJEHammer_K_STATE, 0)
                endif
                call SetUnitAnimation(u, "stand")
                call RJEHammer_Sync(u)
            endif
        elseif st == 2 then
            if not sieged then
                call RJEHammer_StartTransition(u , 3 , RJEHAM_ANIM_UNSIEGE)
            else
                if LoadInteger(RJEHammer_H, id, RJEHammer_K_LVL) != GetUnitAbilityLevel(u, RJEHAM_SIEGE) then
                    call RJEHammer_Revert(u)
                    call RJEHammer_Apply(u)
                endif
                call SetUnitPropWindow(u, 0.00)
            endif
        elseif (TimerGetElapsed(RJEHammer_Clock)) >= LoadReal(RJEHammer_H, id, RJEHammer_K_LOCK_END) then
            call RJEHammer_Release(u)
            call RJEHammer_Revert(u)
            call AddUnitAnimationProperties(u, RJEHAM_ANIM_TAG, false)
            call SaveInteger(RJEHammer_H, id, RJEHammer_K_STATE, 0)
            call SetUnitAnimation(u, "stand")
            call RJEHammer_Sync(u)
        endif
endfunction

function RJEHammer_Tick takes nothing returns nothing
        local unit u
        call GroupClear(RJEHammer_Tmp)
        call BlzGroupAddGroupFast(RJEHammer_Tracked, RJEHammer_Tmp)
        loop
            set u=FirstOfGroup(RJEHammer_Tmp)
            exitwhen u == null
            call GroupRemoveUnit(RJEHammer_Tmp, u)
            if GetUnitTypeId(u) == 0 then
                call FlushChildHashtable(RJEHammer_H, GetHandleId(u))
                call GroupRemoveUnit(RJEHammer_Tracked, u)
            else
                call RJEHammer_Step(u)
            endif
        endloop
endfunction

function RJEHammer_Register takes unit u returns nothing
        if RJEHammer_IsHammer(u) then
            call GroupAddUnit(RJEHammer_Tracked,u)
        endif
endfunction

function RJEHammer_IsPushable takes unit u,player owner returns boolean
        return RJEHammerIsAlive(u) and IsUnitEnemy(u, owner) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE)
endfunction

function RJEHammer_AddPush takes unit u,real c,real s,real dist returns nothing
        local integer ticks= IMaxBJ(1, R2I(RJEHAM_PUSH_TIME / RJEHammer_TICK))
        set RJEHammer_PUnit[RJEHammer_PushN]=u
        set RJEHammer_PDx[RJEHammer_PushN]=c * dist / ticks
        set RJEHammer_PDy[RJEHammer_PushN]=s * dist / ticks
        set RJEHammer_PTicks[RJEHammer_PushN]=ticks
        set RJEHammer_PushN=RJEHammer_PushN + 1
endfunction

function RJEHammer_WaveTick takes nothing returns nothing
        local integer i= 0
        local unit u
        local real x
        local real y
        loop
            exitwhen i >= RJEHammer_WaveN
            set RJEHammer_WDone[i]=RMinBJ(RJEHammer_WDone[i] + RJEHAM_WAVE_SPEED * RJEHammer_TICK, RJEHammer_WDist[i])
            call GroupEnumUnitsInRange(RJEHammer_G, RJEHammer_WX[i] + RJEHammer_WCos[i] * RJEHammer_WDone[i], RJEHammer_WY[i] + RJEHammer_WSin[i] * RJEHammer_WDone[i], RJEHammer_WWidth[i], null)
            loop
                set u=FirstOfGroup(RJEHammer_G)
                exitwhen u == null
                call GroupRemoveUnit(RJEHammer_G, u)
                if not IsUnitInGroup(u, RJEHammer_WHit[i]) and RJEHammer_IsPushable(u , GetOwningPlayer(RJEHammer_WCaster[i])) then
                    call GroupAddUnit(RJEHammer_WHit[i], u)
                    call RJEHammer_AddPush(u , RJEHammer_WCos[i] , RJEHammer_WSin[i] , RJEHammer_WPush[i])
                endif
            endloop
            if RJEHammer_WDone[i] >= RJEHammer_WDist[i] then
                call DestroyGroup(RJEHammer_WHit[i])
                set RJEHammer_WaveN=RJEHammer_WaveN - 1
                set RJEHammer_WCaster[i]=RJEHammer_WCaster[RJEHammer_WaveN]
                set RJEHammer_WX[i]=RJEHammer_WX[RJEHammer_WaveN]
                set RJEHammer_WY[i]=RJEHammer_WY[RJEHammer_WaveN]
                set RJEHammer_WCos[i]=RJEHammer_WCos[RJEHammer_WaveN]
                set RJEHammer_WSin[i]=RJEHammer_WSin[RJEHammer_WaveN]
                set RJEHammer_WDone[i]=RJEHammer_WDone[RJEHammer_WaveN]
                set RJEHammer_WDist[i]=RJEHammer_WDist[RJEHammer_WaveN]
                set RJEHammer_WWidth[i]=RJEHammer_WWidth[RJEHammer_WaveN]
                set RJEHammer_WPush[i]=RJEHammer_WPush[RJEHammer_WaveN]
                set RJEHammer_WHit[i]=RJEHammer_WHit[RJEHammer_WaveN]
                set RJEHammer_WCaster[RJEHammer_WaveN]=null
                set RJEHammer_WHit[RJEHammer_WaveN]=null
            else
                set i=i + 1
            endif
        endloop
        set i=0
        loop
            exitwhen i >= RJEHammer_PushN
            set u=RJEHammer_PUnit[i]
            set x=GetUnitX(u) + RJEHammer_PDx[i]
            set y=GetUnitY(u) + RJEHammer_PDy[i]
            set RJEHammer_PTicks[i]=RJEHammer_PTicks[i] - 1
            if RJEHammerIsAlive(u) and not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
                call SetUnitX(u, x)
                call SetUnitY(u, y)
            else
                set RJEHammer_PTicks[i]=0
            endif
            if RJEHammer_PTicks[i] <= 0 then
                set RJEHammer_PushN=RJEHammer_PushN - 1
                set RJEHammer_PUnit[i]=RJEHammer_PUnit[RJEHammer_PushN]
                set RJEHammer_PDx[i]=RJEHammer_PDx[RJEHammer_PushN]
                set RJEHammer_PDy[i]=RJEHammer_PDy[RJEHammer_PushN]
                set RJEHammer_PTicks[i]=RJEHammer_PTicks[RJEHammer_PushN]
                set RJEHammer_PUnit[RJEHammer_PushN]=null
            else
                set i=i + 1
            endif
        endloop
        if RJEHammer_WaveN == 0 and RJEHammer_PushN == 0 then
            call PauseTimer(RJEHammer_WaveClock)
            set RJEHammer_Running=false
        endif
        set u=null
endfunction

function RJEHammer_Blast takes unit c returns nothing
        local unit target= GetSpellTargetUnit()
        local integer lvl= IMaxBJ(1, GetUnitAbilityLevel(c, RJEHAM_BLAST))
        local ability a= BlzGetUnitAbility(c, RJEHAM_BLAST)
        local real cx= GetUnitX(c)
        local real cy= GetUnitY(c)
        local real tx= GetSpellTargetX()
        local real ty= GetSpellTargetY()
        local real angle
        local real push= RJEHAM_PUSH[lvl]
        if target != null then
            set tx=GetUnitX(target)
            set ty=GetUnitY(target)
        endif
        set angle=Atan2(ty - cy, tx - cx)
        set RJEHammer_WCaster[RJEHammer_WaveN]=c
        set RJEHammer_WX[RJEHammer_WaveN]=cx
        set RJEHammer_WY[RJEHammer_WaveN]=cy
        set RJEHammer_WCos[RJEHammer_WaveN]=Cos(angle)
        set RJEHammer_WSin[RJEHammer_WaveN]=Sin(angle)
        set RJEHammer_WDone[RJEHammer_WaveN]=0.00
        set RJEHammer_WDist[RJEHammer_WaveN]=BlzGetAbilityRealLevelField(a, ABILITY_RLF_DISTANCE_OSH3, lvl - 1)
        set RJEHammer_WWidth[RJEHammer_WaveN]=BlzGetAbilityRealLevelField(a, ABILITY_RLF_FINAL_AREA_OSH4, lvl - 1)
        set RJEHammer_WPush[RJEHammer_WaveN]=push
        set RJEHammer_WHit[RJEHammer_WaveN]=CreateGroup()
        set RJEHammer_WaveN=RJEHammer_WaveN + 1
        if not RJEHammer_Running then
            set RJEHammer_Running=true
            call TimerStart(RJEHammer_WaveClock, RJEHammer_TICK, true, function RJEHammer_WaveTick)
        endif
        set target=null
        set a=null
endfunction

function RJEHammer_OnOrder takes nothing returns boolean
        local integer o= GetIssuedOrderId()
        local unit u
        if o != RJEHammer_ORDER_DEFEND and o != RJEHammer_ORDER_UNDEFEND then
            return false
        endif
        set u=GetOrderedUnit()
        if RJEHammer_IsHammer(u) and GetUnitAbilityLevel(u, RJEHAM_SIEGE) > 0 then
            call GroupAddUnit(RJEHammer_Tracked,u)
            if (TimerGetElapsed(RJEHammer_Clock)) < LoadReal(RJEHammer_H, GetHandleId(u), RJEHammer_K_CD_END) and ( o == RJEHammer_ORDER_DEFEND ) != LoadBoolean(RJEHammer_H, GetHandleId(u), RJEHammer_K_WANT) then
                call SaveBoolean(RJEHammer_H, GetHandleId(u), RJEHammer_K_RESYNC, true)
            else
                call SaveBoolean(RJEHammer_H, GetHandleId(u), RJEHammer_K_WANT, o == RJEHammer_ORDER_DEFEND)
            endif
        endif
        set u=null
        return false
endfunction

function RJEHammer_OnSkill takes nothing returns boolean
        if RJEHammer_IsHammer(GetTriggerUnit()) then
            call RJEHammer_Register(GetTriggerUnit())
        endif
        return false
endfunction

function RJEHammer_OnDamage takes nothing returns boolean
        local unit src= GetEventDamageSource()
        local unit tgt
        local real dmg
        local real x
        local real y
        local real dx
        local real dy
        local real d2
        local unit v
        local player p
        local effect e
        if not BlzGetEventIsAttack() or not RJEHammer_IsHammer(src) then
            set src=null
            return false
        endif
        set tgt=BlzGetEventDamageTarget()
        if not IsUnitEnemy(tgt, GetOwningPlayer(src)) then
            set src=null
            set tgt=null
            return false
        endif
        set x=GetUnitX(tgt)
        set y=GetUnitY(tgt)
        if (LoadInteger(RJEHammer_H, GetHandleId((src)), RJEHammer_K_STATE)) != 2 then
            set e=AddSpecialEffect(RJEHAM_FX_SHELL, x, y)
            call BlzSetSpecialEffectScale(e, RJEHAM_FX_SHELL_SCALE)
            call DestroyEffect(e)
            set e=null
            set src=null
            set tgt=null
            return false
        endif
        set dmg=GetEventDamage()
        set p=GetOwningPlayer(src)
        set e=AddSpecialEffect(RJEHAM_FX_SPLASH, x, y)
        call BlzSetSpecialEffectScale(e, RJEHAM_FX_SPLASH_SCALE)
        call DestroyEffect(e)
        set e=null
        if dmg > 0.00 then
            call GroupEnumUnitsInRange(RJEHammer_G, x, y, RJEHAM_SPLASH_FAR, null)
            loop
                set v=FirstOfGroup(RJEHammer_G)
                exitwhen v == null
                call GroupRemoveUnit(RJEHammer_G, v)
                if v != tgt and RJEHammerIsAlive(v) and IsUnitEnemy(v, p) and not IsUnitType(v, UNIT_TYPE_FLYING) then
                    set dx=GetUnitX(v) - x
                    set dy=GetUnitY(v) - y
                    set d2=dx * dx + dy * dy
                    if d2 <= RJEHAM_SPLASH_NEAR * RJEHAM_SPLASH_NEAR then
                        call UnitDamageTarget(src, v, dmg * RJEHAM_SPLASH_NEAR_SHARE, false, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
                    else
                        call UnitDamageTarget(src, v, dmg * RJEHAM_SPLASH_FAR_SHARE, false, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
                    endif
                endif
            endloop
        endif
        set src=null
        set tgt=null
        set v=null
        set p=null
        return false
endfunction

function RJEHammer_OnAttacked takes nothing returns boolean
        local unit a= GetAttacker()
        if RJEHammer_IsHammer(a) then
            if (LoadInteger(RJEHammer_H, GetHandleId((a)), RJEHammer_K_STATE)) == 2 then
                call RJEHammer_Sfx(RJEHAM_SND_FIRE_SIEGE , RJEHAM_SND_FIRE_SIEGE_MS , GetUnitX(a) , GetUnitY(a))
            else
                call RJEHammer_Sfx(RJEHAM_SND_FIRE_TANK , RJEHAM_SND_FIRE_TANK_MS , GetUnitX(a) , GetUnitY(a))
            endif
        endif
        set a=null
        return false
endfunction
function RJEHammerBlastEffect takes nothing returns nothing
    if GetSpellAbilityId() == RJEHAM_BLAST and RJEHammer_IsHammer(GetTriggerUnit()) then
        call RJEHammer_Blast(GetTriggerUnit())
    endif
endfunction

function RJEHammerInit takes nothing returns nothing
    local trigger t
    if RJEArtillery != null then
        return
    endif
    call RJEArtilleryInit()
    call RJEHammerLoadRanks()
    call TimerStart(RJEHammer_Clock,1000000.,false,null)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t,EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddCondition(t,Condition(function RJEHammer_OnOrder))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t,EVENT_PLAYER_HERO_SKILL)
    call TriggerAddCondition(t,Condition(function RJEHammer_OnSkill))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t,EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddCondition(t,Condition(function RJEHammer_OnDamage))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t,EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddCondition(t,Condition(function RJEHammer_OnAttacked))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t,EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t,function RJEHammerBlastEffect)
    call TimerStart(CreateTimer(),RJEHAM_TICK,true,function RJEHammer_Tick)
    set t = null
endfunction
