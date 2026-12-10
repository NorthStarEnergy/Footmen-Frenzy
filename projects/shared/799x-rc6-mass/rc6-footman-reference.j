function InitTrig_MASS_PRE_START_BONUS takes nothing returns nothing
    set gg_trg_MASS_PRE_START_BONUS=CreateTrigger()
    call TriggerRegisterTimerExpireEventBJ(gg_trg_MASS_PRE_START_BONUS, udg_timer_premass_bonus)
    call TriggerAddAction(gg_trg_MASS_PRE_START_BONUS, function Trig_MASS_PRE_START_BONUS_Actions)
endfunction

function InitTrig_Mass_END takes nothing returns nothing
    set gg_trg_Mass_END=CreateTrigger()
    call TriggerRegisterTimerExpireEventBJ(gg_trg_Mass_END, udg_timer_mass)
    call TriggerAddAction(gg_trg_Mass_END, function Trig_Mass_END_Actions)
endfunction

function InitTrig_Mass_START takes nothing returns nothing
    set gg_trg_Mass_START=CreateTrigger()
    call TriggerRegisterTimerExpireEventBJ(gg_trg_Mass_START, udg_timer_premass)
    call TriggerAddAction(gg_trg_Mass_START, function Trig_Mass_START_Actions)
endfunction

function InitTrig_eight_mass_bonus takes nothing returns nothing
    set gg_trg_eight_mass_bonus=CreateTrigger()
    call TriggerRegisterTimerExpireEventBJ(gg_trg_eight_mass_bonus, udg_spawnMassTimer)
    call TriggerAddCondition(gg_trg_eight_mass_bonus, Condition(function Trig_eight_mass_bonus_Conditions))
    call TriggerAddAction(gg_trg_eight_mass_bonus, function Trig_eight_mass_bonus_Actions)
endfunction

function InitTrig_eight_start_timer takes nothing returns nothing
    set gg_trg_eight_start_timer=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_eight_start_timer, 0.00)
    call TriggerAddAction(gg_trg_eight_start_timer, function Trig_eight_start_timer_Actions)
endfunction

function Trig_MASS_PRE_START_BONUS_Actions takes nothing returns nothing
    // Define the number of footmen that spawn every 20 seconds (first spawn happens NOW):
    set udg_Mass_Bonus_Spawns[1]=3
    set udg_Mass_Bonus_Spawns[2]=4
    set udg_Mass_Bonus_Spawns[3]=5
    set udg_Mass_Bonus_Spawns[4]=4
    set udg_Mass_Bonus_Spawns[5]=4
    set udg_Mass_Bonus_Spawns[6]=0
    set udg_Mass_Bonus_Spawns[7]=0
    set udg_Mass_Bonus_Spawns[8]=0
    //                     
    // Create bonus footies and begin the bonus timer for extra footies throughout mass:
    call StartTimerBJ(udg_spawnMassTimer, true, 20.00)
    call ConditionalTriggerExecute(gg_trg_eight_mass_bonus)
endfunction

function Trig_MASS_timer_Actions takes nothing returns nothing
    // MASS TIMER: 1 min 30
    set udg_t_premass=90.00
    if ( Trig_MASS_timer_Func004C() ) then
        set udg_t_premass=90.00
    else
        call DoNothing()
    endif
    //                     
    // Bonus footies 5 seconds before Mass:
    call StartTimerBJ(udg_timer_premass_bonus, false, ( udg_t_premass - 5.00 ))
    //                     
    call StartTimerBJ(udg_timer_premass, false, udg_t_premass)
    call CreateTimerDialogBJ(udg_timer_premass, "TRIGSTR_1138")
    set udg_timer_window_premass=GetLastCreatedTimerDialogBJ()
    call TimerDialogDisplayBJ(true, udg_timer_window_premass)
    //                     
endfunction

function Trig_MASS_timer_Func004C takes nothing returns boolean
    if ( not ( udg_mode_inhouse == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mass_END_Actions takes nothing returns nothing
    call TimerDialogDisplayBJ(false, udg_timer_window_mass)
    call EnableTrigger(gg_trg_move_unit_hero_showroom)
    set udg_mass_active=false
    set udg_X=1
    loop
        exitwhen udg_X > 12
        set udg_autosend[udg_X]=false
        call UnitRemoveAbilityBJ('A06Y', udg_base[udg_X])
        call UnitRemoveAbilityBJ('A06X', udg_base[udg_X])
        set udg_X=udg_X + 1
    endloop
endfunction

function Trig_Mass_START_Actions takes nothing returns nothing
    call TimerDialogDisplayBJ(false, udg_timer_window_premass)
    if ( Trig_Mass_START_Func002C() ) then
        call DestroyTextTagBJ(udg_game_mode_floating_text)
        call DestroyTextTagBJ(udg_wonky_mode_floating_text)
        set udg_t_mass=1.00
        call TimerDialogDisplayBJ(false, udg_timer_window_premass)
        call StartTimerBJ(udg_timer_mass, false, udg_t_mass)
        set udg_timer_window_mass=GetLastCreatedTimerDialogBJ()
        set udg_spawnprotection=false
        set udg_mass_active=true
        call DisableTrigger(gg_trg_keep_footy_in_base)
        set udg_X=1
        loop
            exitwhen udg_X > 12
            call SetPlayerHandicapReviveTimeBJ(ConvertedPlayer(udg_X), 100.00)
            set udg_number_of_spawned_units[udg_X]=1
            call ForGroupBJ(GetUnitsOfPlayerAndTypeId(ConvertedPlayer(udg_X), 'hfoo'), function Trig_Mass_START_Func002Func030Func003A)
            set udg_X=udg_X + 1
        endloop
        call DestroyGroup(udg_temp_unitgroup)
        call ConditionalTriggerExecute(gg_trg_Destroy_Triggers_2)
        call DestroyTrigger(GetTriggeringTrigger())
    else
        call PlaySoundBJ(gg_snd_TheHornOfCenarius)
        call DestroyTextTagBJ(udg_game_mode_floating_text)
        call DestroyTextTagBJ(udg_wonky_mode_floating_text)
        set udg_t_mass=( ( 9.00 * 8.25 ) * 2.00 )
        call StartTimerBJ(udg_timer_mass, false, udg_t_mass)
        call CreateTimerDialogBJ(udg_timer_mass, "TRIGSTR_10294")
        set udg_timer_window_mass=GetLastCreatedTimerDialogBJ()
        call TimerDialogDisplayBJ(true, udg_timer_window_mass)
        if ( Trig_Mass_START_Func002Func009C() ) then
            call TimerDialogDisplayBJ(false, udg_timer_window_mass)
        else
            call DoNothing()
        endif
        set udg_spawnprotection=false
        set udg_mass_active=true
        call DisableTrigger(gg_trg_keep_footy_in_base)
        // AUTOSEND
        set udg_X=1
        loop
            exitwhen udg_X > 12
            if ( Trig_Mass_START_Func002Func014Func001C() ) then
                call IssuePointOrderLocBJ(udg_herO[udg_X], "attack", udg_centermap)
            else
                call DoNothing()
            endif
            call SetPlayerHandicapReviveTimeBJ(ConvertedPlayer(udg_X), 100.00)
            set udg_number_of_spawned_units[udg_X]=1
            call ForGroupBJ(GetUnitsOfPlayerAndTypeId(ConvertedPlayer(udg_X), 'hfoo'), function Trig_Mass_START_Func002Func014Func004A)
            set udg_X=udg_X + 1
        endloop
        // AUTO BEASTSCROLL
        set udg_X_playernumber=1
        loop
            exitwhen udg_X_playernumber > 12
            if ( Trig_Mass_START_Func002Func016Func001C() ) then
                set udg_temp_point=udg_player_start[udg_X_playernumber]
                call CreateNUnitsAtLoc(1, 'h01K', ConvertedPlayer(udg_X_playernumber), udg_temp_point, bj_UNIT_FACING)
                set udg_dummy=GetLastCreatedUnit()
                call UnitAddAbilityBJ('A0H5', udg_dummy)
                call IssueImmediateOrderBJ(udg_dummy, "roar")
                call UnitApplyTimedLifeBJ(0.10, 'BTLF', udg_dummy)
            else
                call DoNothing()
            endif
            set udg_X_playernumber=udg_X_playernumber + 1
        endloop
        call DestroyGroup(udg_temp_unitgroup)
        call ConditionalTriggerExecute(gg_trg_Destroy_Triggers_2)
        call DestroyTrigger(GetTriggeringTrigger())
    endif
endfunction

function Trig_Mass_START_Func002C takes nothing returns boolean
    if ( not ( udg_mode_no_mass == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mass_START_Func002Func009C takes nothing returns boolean
    if ( not ( udg_mode_inhouse == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mass_START_Func002Func014Func001C takes nothing returns boolean
    if ( not ( udg_AI_player[udg_X] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mass_START_Func002Func014Func004A takes nothing returns nothing
    call UnitRemoveAbilityBJ('Avul', GetEnumUnit())
    if ( Trig_Mass_START_Func002Func014Func004Func002C() ) then
        call IssuePointOrderLocBJ(GetEnumUnit(), "attack", GetRectCenter(GetPlayableMapRect()))
    else
        call DoNothing()
    endif
endfunction

function Trig_Mass_START_Func002Func014Func004Func002C takes nothing returns boolean
    if ( not Trig_Mass_START_Func002Func014Func004Func002Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_Mass_START_Func002Func014Func004Func002Func003C takes nothing returns boolean
    if ( not ( udg_autosend[udg_X] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mass_START_Func002Func016Func001C takes nothing returns boolean
    if ( not ( udg_mode_pub == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mass_START_Func002Func030Func003A takes nothing returns nothing
    call UnitRemoveAbilityBJ('Avul', GetEnumUnit())
    if ( Trig_Mass_START_Func002Func030Func003Func002C() ) then
        call IssuePointOrderLocBJ(GetEnumUnit(), "attack", GetRectCenter(GetPlayableMapRect()))
    else
        call DoNothing()
    endif
endfunction

function Trig_Mass_START_Func002Func030Func003Func002C takes nothing returns boolean
    if ( not Trig_Mass_START_Func002Func030Func003Func002Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_Mass_START_Func002Func030Func003Func002Func003C takes nothing returns boolean
    if ( not ( udg_autosend[udg_X] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Actions takes nothing returns nothing
    set udg_X_playernumber=1
    loop
        exitwhen udg_X_playernumber > 12
        set udg_X_base=0
        loop
            exitwhen udg_X_base > 13
            if ( Trig_eight_Func001Func001Func001C() ) then
                set udg_temp_point=GetUnitLoc(udg_base[udg_X_playernumber])
                set udg_spawnCount=udg_number_of_spawned_units[udg_X_playernumber]
                set udg_X=1
                loop
                    exitwhen udg_X > udg_spawnCount
                    call CreateNUnitsAtLoc(1, udg_spawn_unit[udg_X_base], ConvertedPlayer(udg_X_playernumber), udg_temp_point, bj_UNIT_FACING)
                    set udg_spawned_unit[udg_X]=GetLastCreatedUnit()
                    set udg_X=udg_X + 1
                endloop
                call RemoveLocation(udg_temp_point)
                // setting upgraded values
                set udg_temp_player=ConvertedPlayer(udg_X_playernumber)
                set udg_temp_level=0
                set udg_temp_level=GetPlayerTechCountSimple('Rhme', ConvertedPlayer(udg_X_playernumber))
                set udg_unit_att_num_dice_actual[udg_X_base]=( udg_unit_att_num_dice[udg_X_base] + udg_temp_level )
                set udg_temp_level=GetPlayerTechCountSimple('Rhar', ConvertedPlayer(udg_X_playernumber))
                set udg_unit_armor_actual[udg_X_base]=( udg_unit_armor[udg_X_base] + ( I2R(udg_temp_level) * 2.00 ) )
                // setting unit stats
                set udg_unit_att_actual[udg_X_base]=udg_unit_att_base[udg_X_base]
                if ( Trig_eight_Func001Func001Func001Func019C() ) then
                    set udg_temp_level=GetPlayerTechCountSimple('Robs', ConvertedPlayer(udg_X_playernumber))
                    if ( Trig_eight_Func001Func001Func001Func019Func005C() ) then
                        set udg_unit_HP_actual[udg_X_base]=( udg_unit_HP[udg_X_base] + 100 )
                        set udg_unit_att_actual[udg_X_base]=( udg_unit_att_actual[udg_X_base] + 3 )
                    else
                        set udg_unit_HP_actual[udg_X_base]=( ( udg_unit_HP[udg_X_base] + 100 ) + ( 45 * ( udg_temp_level - 1 ) ) )
                        set udg_unit_att_actual[udg_X_base]=( ( udg_unit_att_actual[udg_X_base] + 3 ) + ( 2 * ( udg_temp_level - 1 ) ) )
                    endif
                else
                    if ( Trig_eight_Func001Func001Func001Func019Func001C() ) then
                        set udg_temp_level=GetPlayerTechCountSimple('Rhan', ConvertedPlayer(udg_X_playernumber))
                        if ( Trig_eight_Func001Func001Func001Func019Func001Func005C() ) then
                            set udg_unit_HP_actual[udg_X_base]=( udg_unit_HP[udg_X_base] + 100 )
                        else
                            set udg_unit_HP_actual[udg_X_base]=( ( udg_unit_HP[udg_X_base] + 100 ) + ( 45 * ( udg_temp_level - 1 ) ) )
                        endif
                    else
                        set udg_unit_HP_actual[udg_X_base]=udg_unit_HP[udg_X_base]
                    endif
                endif
                if ( Trig_eight_Func001Func001Func001Func020C() ) then
                    set udg_temp_level=GetPlayerTechCountSimple('R004', ConvertedPlayer(udg_X_playernumber))
                    if ( Trig_eight_Func001Func001Func001Func020Func005C() ) then
                        set udg_unit_range_actual[udg_X_base]=( udg_unit_range[udg_X_base] + 100.00 )
                    else
                        set udg_unit_range_actual[udg_X_base]=( ( udg_unit_range[udg_X_base] + 100.00 ) + ( 55.00 * ( I2R(udg_temp_level) - 1 ) ) )
                    endif
                else
                    set udg_unit_range_actual[udg_X_base]=udg_unit_range[udg_X_base]
                endif
                set udg_temp_int=1
                loop
                    exitwhen udg_temp_int > udg_spawnCount
                    // xmas
                    if ( Trig_eight_Func001Func001Func001Func021Func002C() ) then
                        call UnitAddAbilityBJ('A0DD', udg_spawned_unit[udg_temp_int])
                    else
                        call DoNothing()
                    endif
                    // stats
                    set udg_Is_A_Spawn[GetUnitUserData(udg_spawned_unit[udg_temp_int])]=true
                    call BlzSetUnitArmor(udg_spawned_unit[udg_temp_int], udg_unit_armor_actual[udg_X_base])
                    call BlzSetUnitMaxHP(udg_spawned_unit[udg_temp_int], R2I(( I2R(udg_unit_HP_actual[udg_X_base]) * udg_hp_buff )))
                    call BlzSetUnitRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_RF_HP, GetUnitStateSwap(UNIT_STATE_MAX_LIFE, udg_spawned_unit[udg_temp_int]))
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_DEFENSE_TYPE, udg_unit_armor_type[udg_X_base])
                    call BlzSetUnitBaseDamage(udg_spawned_unit[udg_temp_int], udg_unit_att_actual[udg_X_base], 0)
                    call BlzSetUnitDiceNumber(udg_spawned_unit[udg_temp_int], udg_unit_att_num_dice_actual[udg_X_base], 0)
                    call BlzSetUnitDiceSides(udg_spawned_unit[udg_temp_int], udg_unit_att_dice_sides[udg_X_base], 0)
                    call BlzSetUnitWeaponRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_WEAPON_RF_ATTACK_BASE_COOLDOWN, 0, udg_unit_att_CD[udg_X_base])
                    call BlzSetUnitWeaponRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_WEAPON_RF_ATTACK_RANGE, 1, udg_unit_range_actual[udg_X_base])
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, udg_unit_level[udg_X_base])
                    // bounty
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_BASE, udg_unit_bounty_base[udg_X_base])
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_NUMBER_OF_DICE, udg_unit_bounty_num_dice[udg_X_base])
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_SIDES_PER_DIE, udg_unit_bounty_dice_sides[udg_X_base])
                    // footmen - invul premass
                    if ( Trig_eight_Func001Func001Func001Func021Func021C() ) then
                        call UnitAddAbilityBJ('Avul', udg_spawned_unit[udg_temp_int])
                    else
                        call DoNothing()
                    endif
                    // footmen autosend
                    if ( Trig_eight_Func001Func001Func001Func021Func023C() ) then
                        set udg_temp_point=GetRectCenter(GetPlayableMapRect())
                        call IssuePointOrderLocBJ(udg_spawned_unit[udg_temp_int], "attack", udg_temp_point)
                        call RemoveLocation(udg_temp_point)
                    else
                        call IssueImmediateOrderBJ(udg_spawned_unit[udg_temp_int], "stop")
                    endif
                    // footmen level before 8 minutes
                    if ( Trig_eight_Func001Func001Func001Func021Func025C() ) then
                        call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 1)
                    else
                        call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 2)
                    endif
                    if ( Trig_eight_Func001Func001Func001Func021Func026C() ) then
                        call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 1)
                    else
                        call DoNothing()
                    endif
                    set udg_temp_int=udg_temp_int + 1
                endloop
            else
            endif
            set udg_X_base=udg_X_base + 1
        endloop
        set udg_X_base=31
        loop
            exitwhen udg_X_base > 43
            if ( Trig_eight_Func001Func002Func001C() ) then
                set udg_temp_point=GetUnitLoc(udg_base[udg_X_playernumber])
                set udg_spawnCount=udg_number_of_spawned_units[udg_X_playernumber]
                set udg_X=1
                loop
                    exitwhen udg_X > udg_spawnCount
                    call CreateNUnitsAtLoc(1, udg_spawn_unit[udg_X_base], ConvertedPlayer(udg_X_playernumber), udg_temp_point, bj_UNIT_FACING)
                    set udg_spawned_unit[udg_X]=GetLastCreatedUnit()
                    set udg_X=udg_X + 1
                endloop
                call RemoveLocation(udg_temp_point)
                // setting upgraded values
                set udg_temp_player=ConvertedPlayer(udg_X_playernumber)
                set udg_temp_level=0
                set udg_temp_level=GetPlayerTechCountSimple('Rhme', ConvertedPlayer(udg_X_playernumber))
                set udg_unit_att_num_dice_actual[udg_X_base]=( udg_unit_att_num_dice[udg_X_base] + udg_temp_level )
                set udg_temp_level=GetPlayerTechCountSimple('Rhar', ConvertedPlayer(udg_X_playernumber))
                set udg_unit_armor_actual[udg_X_base]=( udg_unit_armor[udg_X_base] + ( I2R(udg_temp_level) * 2.00 ) )
                // setting unit stats
                set udg_unit_att_actual[udg_X_base]=udg_unit_att_base[udg_X_base]
                if ( Trig_eight_Func001Func002Func001Func018C() ) then
                    set udg_temp_level=GetPlayerTechCountSimple('Robs', ConvertedPlayer(udg_X_playernumber))
                    if ( Trig_eight_Func001Func002Func001Func018Func005C() ) then
                        set udg_unit_HP_actual[udg_X_base]=( udg_unit_HP[udg_X_base] + 100 )
                        set udg_unit_att_actual[udg_X_base]=( udg_unit_att_actual[udg_X_base] + 3 )
                    else
                        set udg_unit_HP_actual[udg_X_base]=( ( udg_unit_HP[udg_X_base] + 100 ) + ( 45 * ( udg_temp_level - 1 ) ) )
                        set udg_unit_att_actual[udg_X_base]=( ( udg_unit_att_actual[udg_X_base] + 3 ) + ( 2 * ( udg_temp_level - 1 ) ) )
                    endif
                else
                    if ( Trig_eight_Func001Func002Func001Func018Func001C() ) then
                        set udg_temp_level=GetPlayerTechCountSimple('Rhan', ConvertedPlayer(udg_X_playernumber))
                        if ( Trig_eight_Func001Func002Func001Func018Func001Func005C() ) then
                            set udg_unit_HP_actual[udg_X_base]=( udg_unit_HP[udg_X_base] + 100 )
                        else
                            set udg_unit_HP_actual[udg_X_base]=( ( udg_unit_HP[udg_X_base] + 100 ) + ( 45 * ( udg_temp_level - 1 ) ) )
                        endif
                    else
                        set udg_unit_HP_actual[udg_X_base]=udg_unit_HP[udg_X_base]
                    endif
                endif
                if ( Trig_eight_Func001Func002Func001Func019C() ) then
                    set udg_temp_level=GetPlayerTechCountSimple('R004', ConvertedPlayer(udg_X_playernumber))
                    if ( Trig_eight_Func001Func002Func001Func019Func005C() ) then
                        set udg_unit_range_actual[udg_X_base]=( udg_unit_range[udg_X_base] + 100.00 )
                    else
                        set udg_unit_range_actual[udg_X_base]=( ( udg_unit_range[udg_X_base] + 100.00 ) + ( 55.00 * ( I2R(udg_temp_level) - 1 ) ) )
                    endif
                else
                    set udg_unit_range_actual[udg_X_base]=udg_unit_range[udg_X_base]
                endif
                set udg_temp_int=1
                loop
                    exitwhen udg_temp_int > udg_spawnCount
                    // xmas
                    if ( Trig_eight_Func001Func002Func001Func020Func002C() ) then
                        call UnitAddAbilityBJ('A0DD', udg_spawned_unit[udg_temp_int])
                    else
                        call DoNothing()
                    endif
                    // stats
                    set udg_Is_A_Spawn[GetUnitUserData(udg_spawned_unit[udg_temp_int])]=true
                    call BlzSetUnitArmor(udg_spawned_unit[udg_temp_int], udg_unit_armor_actual[udg_X_base])
                    call BlzSetUnitMaxHP(udg_spawned_unit[udg_temp_int], R2I(( I2R(udg_unit_HP_actual[udg_X_base]) * udg_hp_buff )))
                    call BlzSetUnitRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_RF_HP, GetUnitStateSwap(UNIT_STATE_MAX_LIFE, udg_spawned_unit[udg_temp_int]))
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_DEFENSE_TYPE, udg_unit_armor_type[udg_X_base])
                    call BlzSetUnitBaseDamage(udg_spawned_unit[udg_temp_int], udg_unit_att_actual[udg_X_base], 0)
                    call BlzSetUnitDiceNumber(udg_spawned_unit[udg_temp_int], udg_unit_att_num_dice_actual[udg_X_base], 0)
                    call BlzSetUnitDiceSides(udg_spawned_unit[udg_temp_int], udg_unit_att_dice_sides[udg_X_base], 0)
                    call BlzSetUnitWeaponRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_WEAPON_RF_ATTACK_BASE_COOLDOWN, 0, udg_unit_att_CD[udg_X_base])
                    call BlzSetUnitWeaponRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_WEAPON_RF_ATTACK_RANGE, 1, udg_unit_range_actual[udg_X_base])
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, udg_unit_level[udg_X_base])
                    // bounty
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_BASE, udg_unit_bounty_base[udg_X_base])
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_NUMBER_OF_DICE, udg_unit_bounty_num_dice[udg_X_base])
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_SIDES_PER_DIE, udg_unit_bounty_dice_sides[udg_X_base])
                    // footmen - invul premass
                    if ( Trig_eight_Func001Func002Func001Func020Func021C() ) then
                        call UnitAddAbilityBJ('Avul', udg_spawned_unit[udg_temp_int])
                    else
                        call DoNothing()
                    endif
                    // footmen autosend
                    if ( Trig_eight_Func001Func002Func001Func020Func023C() ) then
                        set udg_temp_point=GetRectCenter(GetPlayableMapRect())
                        call IssuePointOrderLocBJ(udg_spawned_unit[udg_temp_int], "attack", udg_temp_point)
                        call RemoveLocation(udg_temp_point)
                    else
                        call IssueImmediateOrderBJ(udg_spawned_unit[udg_temp_int], "stop")
                    endif
                    // footmen level before 8 minutes
                    if ( Trig_eight_Func001Func002Func001Func020Func025C() ) then
                        call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 1)
                    else
                        call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 2)
                    endif
                    if ( Trig_eight_Func001Func002Func001Func020Func026C() ) then
                        call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 1)
                    else
                        call DoNothing()
                    endif
                    set udg_temp_int=udg_temp_int + 1
                endloop
            else
            endif
            set udg_X_base=udg_X_base + 1
        endloop
        set udg_X_playernumber=udg_X_playernumber + 1
    endloop
    call StartTimerBJ(udg_spawnTimer, true, 8.00)
endfunction

function Trig_eight_Conditions takes nothing returns boolean
    if ( not ( udg_balanced == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001C takes nothing returns boolean
    if ( not ( udg_unit_production[udg_X_playernumber] == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_base[udg_X_playernumber]) == true ) ) then
        return false
    endif
    if ( not ( GetUnitTypeId(udg_base[udg_X_playernumber]) == udg_base_type[udg_X_base] ) ) then
        return false
    endif
    if ( not ( CountLivingPlayerUnitsOfTypeId(udg_spawn_unit[udg_X_base], ConvertedPlayer(udg_X_playernumber)) <= udg_maxunitnumber ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func019C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('Robs', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_Func001Func001Func001Func019Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func019Func001C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('Rhan', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_Func001Func001Func001Func019Func001Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func019Func001Func003C takes nothing returns boolean
    if ( ( udg_X_base == 1 ) ) then
        return true
    endif
    if ( ( udg_X_base == 2 ) ) then
        return true
    endif
    if ( ( udg_X_base == 14 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_Func001Func001Func001Func019Func001Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func019Func003C takes nothing returns boolean
    if ( ( udg_X_base == 6 ) ) then
        return true
    endif
    if ( ( udg_X_base == 10 ) ) then
        return true
    endif
    if ( ( udg_X_base == 11 ) ) then
        return true
    endif
    if ( ( udg_X_base == 12 ) ) then
        return true
    endif
    if ( ( udg_X_base == 24 ) ) then
        return true
    endif
    if ( ( udg_X_base == 25 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_Func001Func001Func001Func019Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func020C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('R004', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_Func001Func001Func001Func020Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func020Func003C takes nothing returns boolean
    if ( ( udg_X_base == 3 ) ) then
        return true
    endif
    if ( ( udg_X_base == 4 ) ) then
        return true
    endif
    if ( ( udg_X_base == 5 ) ) then
        return true
    endif
    if ( ( udg_X_base == 15 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_Func001Func001Func001Func020Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func021Func002C takes nothing returns boolean
    if ( not ( udg_xmas[udg_X_playernumber] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func021Func021C takes nothing returns boolean
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    if ( not ( udg_spawnprotection == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func021Func023C takes nothing returns boolean
    if ( not ( udg_mass_active == true ) ) then
        return false
    endif
    if ( not ( udg_autosend[udg_X_playernumber] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func021Func025C takes nothing returns boolean
    if ( not ( udg_Footmen_Is_Level_2 == false ) ) then
        return false
    endif
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func001Func001Func021Func026C takes nothing returns boolean
    if ( not ( udg_Footmen_Is_Level_2 == false ) ) then
        return false
    endif
    if ( not ( udg_mode_overdrive == true ) ) then
        return false
    endif
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001C takes nothing returns boolean
    if ( not ( udg_unit_production[udg_X_playernumber] == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_base[udg_X_playernumber]) == true ) ) then
        return false
    endif
    if ( not ( GetUnitTypeId(udg_base[udg_X_playernumber]) == udg_base_type[udg_X_base] ) ) then
        return false
    endif
    if ( not ( CountLivingPlayerUnitsOfTypeId(udg_spawn_unit[udg_X_base], ConvertedPlayer(udg_X_playernumber)) <= udg_maxunitnumber ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func018C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('Robs', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_Func001Func002Func001Func018Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func018Func001C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('Rhan', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_Func001Func002Func001Func018Func001Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func018Func001Func003C takes nothing returns boolean
    if ( ( udg_X_base == 1 ) ) then
        return true
    endif
    if ( ( udg_X_base == 2 ) ) then
        return true
    endif
    if ( ( udg_X_base == 14 ) ) then
        return true
    endif
    if ( ( udg_X_base == 34 ) ) then
        return true
    endif
    if ( ( udg_X_base == 35 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_Func001Func002Func001Func018Func001Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func018Func003C takes nothing returns boolean
    if ( ( udg_X_base == 6 ) ) then
        return true
    endif
    if ( ( udg_X_base == 10 ) ) then
        return true
    endif
    if ( ( udg_X_base == 11 ) ) then
        return true
    endif
    if ( ( udg_X_base == 12 ) ) then
        return true
    endif
    if ( ( udg_X_base == 24 ) ) then
        return true
    endif
    if ( ( udg_X_base == 25 ) ) then
        return true
    endif
    if ( ( udg_X_base == 40 ) ) then
        return true
    endif
    if ( ( udg_X_base == 41 ) ) then
        return true
    endif
    if ( ( udg_X_base == 42 ) ) then
        return true
    endif
    if ( ( udg_X_base == 43 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_Func001Func002Func001Func018Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func019C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('R004', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_Func001Func002Func001Func019Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func019Func003C takes nothing returns boolean
    if ( ( udg_X_base == 3 ) ) then
        return true
    endif
    if ( ( udg_X_base == 4 ) ) then
        return true
    endif
    if ( ( udg_X_base == 5 ) ) then
        return true
    endif
    if ( ( udg_X_base == 15 ) ) then
        return true
    endif
    if ( ( udg_X_base == 32 ) ) then
        return true
    endif
    if ( ( udg_X_base == 33 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_Func001Func002Func001Func019Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func020Func002C takes nothing returns boolean
    if ( not ( udg_xmas[udg_X_playernumber] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func020Func021C takes nothing returns boolean
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    if ( not ( udg_spawnprotection == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func020Func023C takes nothing returns boolean
    if ( not ( udg_mass_active == true ) ) then
        return false
    endif
    if ( not ( udg_autosend[udg_X_playernumber] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func020Func025C takes nothing returns boolean
    if ( not ( udg_Footmen_Is_Level_2 == false ) ) then
        return false
    endif
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_Func001Func002Func001Func020Func026C takes nothing returns boolean
    if ( not ( udg_Footmen_Is_Level_2 == false ) ) then
        return false
    endif
    if ( not ( udg_mode_overdrive == true ) ) then
        return false
    endif
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Actions takes nothing returns nothing
    // The cycle determines how many Mass_Bonus_Spawns there are:
    set udg_Mass_Cycle=( udg_Mass_Cycle + 1 )
    //                     
    // Pause the mass bonus footies timer:
    if ( Trig_eight_mass_bonus_Func005C() ) then
        call PauseTimerBJ(true, udg_spawnMassTimer)
    else
    endif
    //                     
    set udg_X_playernumber=1
    loop
        exitwhen udg_X_playernumber > 12
        // 0 = Footmen:
        set udg_X_base=0
        if ( Trig_eight_mass_bonus_Func007Func003C() ) then
            set udg_spawnCount=udg_Mass_Bonus_Spawns[udg_Mass_Cycle]
            set udg_temp_point=GetUnitLoc(udg_base[udg_X_playernumber])
            set udg_X=1
            loop
                exitwhen udg_X > udg_spawnCount
                call CreateNUnitsAtLoc(1, udg_spawn_unit[udg_X_base], ConvertedPlayer(udg_X_playernumber), udg_temp_point, bj_UNIT_FACING)
                set udg_spawned_unit[udg_X]=GetLastCreatedUnit()
                set udg_X=udg_X + 1
            endloop
            call RemoveLocation(udg_temp_point)
            // setting upgraded values
            if ( Trig_eight_mass_bonus_Func007Func003Func010C() ) then
                set udg_temp_level=GetPlayerTechCountSimple('Robs', ConvertedPlayer(udg_X_playernumber))
                if ( Trig_eight_mass_bonus_Func007Func003Func010Func005C() ) then
                    set udg_unit_HP_actual[udg_X_base]=( udg_unit_HP[udg_X_base] + 100 )
                    set udg_unit_att_actual[udg_X_base]=( udg_unit_att_actual[udg_X_base] + 3 )
                else
                    set udg_unit_HP_actual[udg_X_base]=( ( udg_unit_HP[udg_X_base] + 100 ) + ( 45 * ( udg_temp_level - 1 ) ) )
                    set udg_unit_att_actual[udg_X_base]=( ( udg_unit_att_actual[udg_X_base] + 3 ) + ( 2 * ( udg_temp_level - 1 ) ) )
                endif
            else
                if ( Trig_eight_mass_bonus_Func007Func003Func010Func001C() ) then
                    set udg_temp_level=GetPlayerTechCountSimple('Rhan', ConvertedPlayer(udg_X_playernumber))
                    if ( Trig_eight_mass_bonus_Func007Func003Func010Func001Func005C() ) then
                        set udg_unit_HP_actual[udg_X_base]=( udg_unit_HP[udg_X_base] + 100 )
                    else
                        set udg_unit_HP_actual[udg_X_base]=( ( udg_unit_HP[udg_X_base] + 100 ) + ( 55 * ( udg_temp_level - 1 ) ) )
                    endif
                else
                    set udg_unit_HP_actual[udg_X_base]=udg_unit_HP[udg_X_base]
                endif
            endif
            set udg_temp_player=ConvertedPlayer(udg_X_playernumber)
            set udg_temp_level=0
            set udg_temp_level=GetPlayerTechCountSimple('Rhme', ConvertedPlayer(udg_X_playernumber))
            set udg_unit_att_num_dice_actual[udg_X_base]=( udg_unit_att_num_dice[udg_X_base] + udg_temp_level )
            set udg_temp_level=GetPlayerTechCountSimple('Rhar', ConvertedPlayer(udg_X_playernumber))
            set udg_unit_armor_actual[udg_X_base]=( udg_unit_armor[udg_X_base] + ( I2R(udg_temp_level) * 2.00 ) )
            // setting unit stats
            set udg_unit_att_actual[udg_X_base]=udg_unit_att_base[udg_X_base]
            if ( Trig_eight_mass_bonus_Func007Func003Func019C() ) then
                set udg_temp_level=GetPlayerTechCountSimple('R004', ConvertedPlayer(udg_X_playernumber))
                if ( Trig_eight_mass_bonus_Func007Func003Func019Func005C() ) then
                    set udg_unit_range_actual[udg_X_base]=( udg_unit_range[udg_X_base] + 100.00 )
                else
                    set udg_unit_range_actual[udg_X_base]=( ( udg_unit_range[udg_X_base] + 100.00 ) + ( 55.00 * ( I2R(udg_temp_level) - 1 ) ) )
                endif
            else
                set udg_unit_range_actual[udg_X_base]=udg_unit_range[udg_X_base]
            endif
            set udg_temp_int=1
            loop
                exitwhen udg_temp_int > udg_spawnCount
                // xmas
                if ( Trig_eight_mass_bonus_Func007Func003Func020Func002C() ) then
                    call UnitAddAbilityBJ('A0DD', udg_spawned_unit[udg_temp_int])
                else
                    call DoNothing()
                endif
                // stats
                set udg_Is_A_Spawn[GetUnitUserData(udg_spawned_unit[udg_temp_int])]=true
                call BlzSetUnitMaxHP(udg_spawned_unit[udg_temp_int], R2I(( I2R(udg_unit_HP_actual[udg_X_base]) * udg_hp_buff )))
                call BlzSetUnitRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_RF_HP, GetUnitStateSwap(UNIT_STATE_MAX_LIFE, udg_spawned_unit[udg_temp_int]))
                call BlzSetUnitArmor(udg_spawned_unit[udg_temp_int], udg_unit_armor_actual[udg_X_base])
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_DEFENSE_TYPE, udg_unit_armor_type[udg_X_base])
                call BlzSetUnitBaseDamage(udg_spawned_unit[udg_temp_int], udg_unit_att_actual[udg_X_base], 0)
                call BlzSetUnitDiceNumber(udg_spawned_unit[udg_temp_int], udg_unit_att_num_dice_actual[udg_X_base], 0)
                call BlzSetUnitDiceSides(udg_spawned_unit[udg_temp_int], udg_unit_att_dice_sides[udg_X_base], 0)
                call BlzSetUnitWeaponRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_WEAPON_RF_ATTACK_BASE_COOLDOWN, 0, udg_unit_att_CD[udg_X_base])
                call BlzSetUnitWeaponRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_WEAPON_RF_ATTACK_RANGE, 1, udg_unit_range_actual[udg_X_base])
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, udg_unit_level[udg_X_base])
                // bounty
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_BASE, udg_unit_bounty_base[udg_X_base])
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_NUMBER_OF_DICE, udg_unit_bounty_num_dice[udg_X_base])
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_SIDES_PER_DIE, udg_unit_bounty_dice_sides[udg_X_base])
                // footmen - invul premass
                if ( Trig_eight_mass_bonus_Func007Func003Func020Func021C() ) then
                    call UnitAddAbilityBJ('Avul', udg_spawned_unit[udg_temp_int])
                else
                    call DoNothing()
                endif
                // footmen autosend
                if ( Trig_eight_mass_bonus_Func007Func003Func020Func023C() ) then
                    set udg_temp_point=GetRectCenter(GetPlayableMapRect())
                    call IssuePointOrderLocBJ(udg_spawned_unit[udg_temp_int], "attack", udg_temp_point)
                    call RemoveLocation(udg_temp_point)
                else
                    call IssueImmediateOrderBJ(udg_spawned_unit[udg_temp_int], "stop")
                endif
                // footmen level before 8 minutes
                if ( Trig_eight_mass_bonus_Func007Func003Func020Func025C() ) then
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 1)
                else
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 2)
                endif
                if ( Trig_eight_mass_bonus_Func007Func003Func020Func026C() ) then
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 1)
                else
                    call DoNothing()
                endif
                set udg_temp_int=udg_temp_int + 1
            endloop
        else
        endif
        set udg_X_playernumber=udg_X_playernumber + 1
    endloop
    set udg_X_base=31
    loop
        exitwhen udg_X_base > 43
        if ( Trig_eight_mass_bonus_Func008Func001C() ) then
            set udg_temp_point=GetUnitLoc(udg_base[udg_X_playernumber])
            set udg_spawnCount=udg_number_of_spawned_units[udg_X_playernumber]
            set udg_X=1
            loop
                exitwhen udg_X > udg_spawnCount
                call CreateNUnitsAtLoc(1, udg_spawn_unit[udg_X_base], ConvertedPlayer(udg_X_playernumber), udg_temp_point, bj_UNIT_FACING)
                set udg_spawned_unit[udg_X]=GetLastCreatedUnit()
                set udg_X=udg_X + 1
            endloop
            call RemoveLocation(udg_temp_point)
            // setting upgraded values
            set udg_temp_player=ConvertedPlayer(udg_X_playernumber)
            set udg_temp_level=0
            set udg_temp_level=GetPlayerTechCountSimple('Rhme', ConvertedPlayer(udg_X_playernumber))
            set udg_unit_att_num_dice_actual[udg_X_base]=( udg_unit_att_num_dice[udg_X_base] + udg_temp_level )
            set udg_temp_level=GetPlayerTechCountSimple('Rhar', ConvertedPlayer(udg_X_playernumber))
            set udg_unit_armor_actual[udg_X_base]=( udg_unit_armor[udg_X_base] + ( I2R(udg_temp_level) * 2.00 ) )
            // setting unit stats
            set udg_unit_att_actual[udg_X_base]=udg_unit_att_base[udg_X_base]
            if ( Trig_eight_mass_bonus_Func008Func001Func018C() ) then
                set udg_temp_level=GetPlayerTechCountSimple('Robs', ConvertedPlayer(udg_X_playernumber))
                if ( Trig_eight_mass_bonus_Func008Func001Func018Func005C() ) then
                    set udg_unit_HP_actual[udg_X_base]=( udg_unit_HP[udg_X_base] + 100 )
                    set udg_unit_att_actual[udg_X_base]=( udg_unit_att_actual[udg_X_base] + 3 )
                else
                    set udg_unit_HP_actual[udg_X_base]=( ( udg_unit_HP[udg_X_base] + 100 ) + ( 45 * ( udg_temp_level - 1 ) ) )
                    set udg_unit_att_actual[udg_X_base]=( ( udg_unit_att_actual[udg_X_base] + 3 ) + ( 2 * ( udg_temp_level - 1 ) ) )
                endif
            else
                if ( Trig_eight_mass_bonus_Func008Func001Func018Func001C() ) then
                    set udg_temp_level=GetPlayerTechCountSimple('Rhan', ConvertedPlayer(udg_X_playernumber))
                    if ( Trig_eight_mass_bonus_Func008Func001Func018Func001Func005C() ) then
                        set udg_unit_HP_actual[udg_X_base]=( udg_unit_HP[udg_X_base] + 100 )
                    else
                        set udg_unit_HP_actual[udg_X_base]=( ( udg_unit_HP[udg_X_base] + 100 ) + ( 45 * ( udg_temp_level - 1 ) ) )
                    endif
                else
                    set udg_unit_HP_actual[udg_X_base]=udg_unit_HP[udg_X_base]
                endif
            endif
            if ( Trig_eight_mass_bonus_Func008Func001Func019C() ) then
                set udg_temp_level=GetPlayerTechCountSimple('R004', ConvertedPlayer(udg_X_playernumber))
                if ( Trig_eight_mass_bonus_Func008Func001Func019Func005C() ) then
                    set udg_unit_range_actual[udg_X_base]=( udg_unit_range[udg_X_base] + 100.00 )
                else
                    set udg_unit_range_actual[udg_X_base]=( ( udg_unit_range[udg_X_base] + 100.00 ) + ( 55.00 * ( I2R(udg_temp_level) - 1 ) ) )
                endif
            else
                set udg_unit_range_actual[udg_X_base]=udg_unit_range[udg_X_base]
            endif
            set udg_temp_int=1
            loop
                exitwhen udg_temp_int > udg_spawnCount
                // xmas
                if ( Trig_eight_mass_bonus_Func008Func001Func020Func002C() ) then
                    call UnitAddAbilityBJ('A0DD', udg_spawned_unit[udg_temp_int])
                else
                    call DoNothing()
                endif
                // stats
                set udg_Is_A_Spawn[GetUnitUserData(udg_spawned_unit[udg_temp_int])]=true
                call BlzSetUnitArmor(udg_spawned_unit[udg_temp_int], udg_unit_armor_actual[udg_X_base])
                call BlzSetUnitMaxHP(udg_spawned_unit[udg_temp_int], R2I(( I2R(udg_unit_HP_actual[udg_X_base]) * udg_hp_buff )))
                call BlzSetUnitRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_RF_HP, GetUnitStateSwap(UNIT_STATE_MAX_LIFE, udg_spawned_unit[udg_temp_int]))
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_DEFENSE_TYPE, udg_unit_armor_type[udg_X_base])
                call BlzSetUnitBaseDamage(udg_spawned_unit[udg_temp_int], udg_unit_att_actual[udg_X_base], 0)
                call BlzSetUnitDiceNumber(udg_spawned_unit[udg_temp_int], udg_unit_att_num_dice_actual[udg_X_base], 0)
                call BlzSetUnitDiceSides(udg_spawned_unit[udg_temp_int], udg_unit_att_dice_sides[udg_X_base], 0)
                call BlzSetUnitWeaponRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_WEAPON_RF_ATTACK_BASE_COOLDOWN, 0, udg_unit_att_CD[udg_X_base])
                call BlzSetUnitWeaponRealFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_WEAPON_RF_ATTACK_RANGE, 1, udg_unit_range_actual[udg_X_base])
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, udg_unit_level[udg_X_base])
                // bounty
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_BASE, udg_unit_bounty_base[udg_X_base])
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_NUMBER_OF_DICE, udg_unit_bounty_num_dice[udg_X_base])
                call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_GOLD_BOUNTY_AWARDED_SIDES_PER_DIE, udg_unit_bounty_dice_sides[udg_X_base])
                // footmen - invul premass
                if ( Trig_eight_mass_bonus_Func008Func001Func020Func021C() ) then
                    call UnitAddAbilityBJ('Avul', udg_spawned_unit[udg_temp_int])
                else
                    call DoNothing()
                endif
                // footmen autosend
                if ( Trig_eight_mass_bonus_Func008Func001Func020Func023C() ) then
                    set udg_temp_point=GetRectCenter(GetPlayableMapRect())
                    call IssuePointOrderLocBJ(udg_spawned_unit[udg_temp_int], "attack", udg_temp_point)
                    call RemoveLocation(udg_temp_point)
                else
                    call IssueImmediateOrderBJ(udg_spawned_unit[udg_temp_int], "stop")
                endif
                // footmen level before 8 minutes
                if ( Trig_eight_mass_bonus_Func008Func001Func020Func025C() ) then
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 1)
                else
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 2)
                endif
                if ( Trig_eight_mass_bonus_Func008Func001Func020Func026C() ) then
                    call BlzSetUnitIntegerFieldBJ(udg_spawned_unit[udg_temp_int], UNIT_IF_LEVEL, 1)
                else
                    call DoNothing()
                endif
                set udg_temp_int=udg_temp_int + 1
            endloop
        else
        endif
        set udg_X_base=udg_X_base + 1
    endloop
endfunction

function Trig_eight_mass_bonus_Conditions takes nothing returns boolean
    if ( not ( udg_balanced == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func005C takes nothing returns boolean
    if ( not ( udg_Mass_Bonus_Spawns[udg_Mass_Cycle] == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003C takes nothing returns boolean
    if ( not ( udg_unit_production[udg_X_playernumber] == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_base[udg_X_playernumber]) == true ) ) then
        return false
    endif
    if ( not ( GetUnitTypeId(udg_base[udg_X_playernumber]) == udg_base_type[udg_X_base] ) ) then
        return false
    endif
    if ( not ( CountLivingPlayerUnitsOfTypeId(udg_spawn_unit[udg_X_base], ConvertedPlayer(udg_X_playernumber)) <= udg_maxunitnumber ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func010C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('Robs', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_mass_bonus_Func007Func003Func010Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func010Func001C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('Rhan', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_mass_bonus_Func007Func003Func010Func001Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func010Func001Func003C takes nothing returns boolean
    if ( ( udg_X_base == 1 ) ) then
        return true
    endif
    if ( ( udg_X_base == 2 ) ) then
        return true
    endif
    if ( ( udg_X_base == 14 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_mass_bonus_Func007Func003Func010Func001Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func010Func003C takes nothing returns boolean
    if ( ( udg_X_base == 6 ) ) then
        return true
    endif
    if ( ( udg_X_base == 10 ) ) then
        return true
    endif
    if ( ( udg_X_base == 11 ) ) then
        return true
    endif
    if ( ( udg_X_base == 12 ) ) then
        return true
    endif
    if ( ( udg_X_base == 24 ) ) then
        return true
    endif
    if ( ( udg_X_base == 25 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_mass_bonus_Func007Func003Func010Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func019C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('R004', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_mass_bonus_Func007Func003Func019Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func019Func003C takes nothing returns boolean
    if ( ( udg_X_base == 3 ) ) then
        return true
    endif
    if ( ( udg_X_base == 4 ) ) then
        return true
    endif
    if ( ( udg_X_base == 5 ) ) then
        return true
    endif
    if ( ( udg_X_base == 15 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_mass_bonus_Func007Func003Func019Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func020Func002C takes nothing returns boolean
    if ( not ( udg_xmas[udg_X_playernumber] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func020Func021C takes nothing returns boolean
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    if ( not ( udg_spawnprotection == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func020Func023C takes nothing returns boolean
    if ( not ( udg_mass_active == true ) ) then
        return false
    endif
    if ( not ( udg_mode_no_mass == false ) ) then
        return false
    endif
    if ( not ( udg_autosend[udg_X_playernumber] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func020Func025C takes nothing returns boolean
    if ( not ( udg_Footmen_Is_Level_2 == false ) ) then
        return false
    endif
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func007Func003Func020Func026C takes nothing returns boolean
    if ( not ( udg_Footmen_Is_Level_2 == false ) ) then
        return false
    endif
    if ( not ( udg_mode_overdrive == true ) ) then
        return false
    endif
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001C takes nothing returns boolean
    if ( not ( udg_unit_production[udg_X_playernumber] == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_base[udg_X_playernumber]) == true ) ) then
        return false
    endif
    if ( not ( GetUnitTypeId(udg_base[udg_X_playernumber]) == udg_base_type[udg_X_base] ) ) then
        return false
    endif
    if ( not ( CountLivingPlayerUnitsOfTypeId(udg_spawn_unit[udg_X_base], ConvertedPlayer(udg_X_playernumber)) <= udg_maxunitnumber ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func018C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('Robs', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_mass_bonus_Func008Func001Func018Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func018Func001C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('Rhan', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_mass_bonus_Func008Func001Func018Func001Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func018Func001Func003C takes nothing returns boolean
    if ( ( udg_X_base == 1 ) ) then
        return true
    endif
    if ( ( udg_X_base == 2 ) ) then
        return true
    endif
    if ( ( udg_X_base == 14 ) ) then
        return true
    endif
    if ( ( udg_X_base == 34 ) ) then
        return true
    endif
    if ( ( udg_X_base == 35 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_mass_bonus_Func008Func001Func018Func001Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func018Func003C takes nothing returns boolean
    if ( ( udg_X_base == 6 ) ) then
        return true
    endif
    if ( ( udg_X_base == 10 ) ) then
        return true
    endif
    if ( ( udg_X_base == 11 ) ) then
        return true
    endif
    if ( ( udg_X_base == 12 ) ) then
        return true
    endif
    if ( ( udg_X_base == 24 ) ) then
        return true
    endif
    if ( ( udg_X_base == 25 ) ) then
        return true
    endif
    if ( ( udg_X_base == 40 ) ) then
        return true
    endif
    if ( ( udg_X_base == 41 ) ) then
        return true
    endif
    if ( ( udg_X_base == 42 ) ) then
        return true
    endif
    if ( ( udg_X_base == 43 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_mass_bonus_Func008Func001Func018Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func019C takes nothing returns boolean
    if ( not ( GetPlayerTechCountSimple('R004', ConvertedPlayer(udg_X_playernumber)) > 0 ) ) then
        return false
    endif
    if ( not Trig_eight_mass_bonus_Func008Func001Func019Func003C() ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func019Func003C takes nothing returns boolean
    if ( ( udg_X_base == 3 ) ) then
        return true
    endif
    if ( ( udg_X_base == 4 ) ) then
        return true
    endif
    if ( ( udg_X_base == 5 ) ) then
        return true
    endif
    if ( ( udg_X_base == 15 ) ) then
        return true
    endif
    if ( ( udg_X_base == 32 ) ) then
        return true
    endif
    if ( ( udg_X_base == 33 ) ) then
        return true
    endif
    return false
endfunction

function Trig_eight_mass_bonus_Func008Func001Func019Func005C takes nothing returns boolean
    if ( not ( udg_temp_level == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func020Func002C takes nothing returns boolean
    if ( not ( udg_xmas[udg_X_playernumber] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func020Func021C takes nothing returns boolean
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    if ( not ( udg_spawnprotection == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func020Func023C takes nothing returns boolean
    if ( not ( udg_mass_active == true ) ) then
        return false
    endif
    if ( not ( udg_autosend[udg_X_playernumber] == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func020Func025C takes nothing returns boolean
    if ( not ( udg_Footmen_Is_Level_2 == false ) ) then
        return false
    endif
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_mass_bonus_Func008Func001Func020Func026C takes nothing returns boolean
    if ( not ( udg_Footmen_Is_Level_2 == false ) ) then
        return false
    endif
    if ( not ( udg_mode_overdrive == true ) ) then
        return false
    endif
    if ( not ( udg_X_base == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_eight_start_timer_Actions takes nothing returns nothing
    // Start spawning footies every 8 seconds:
    call StartTimerBJ(udg_spawnTimer, true, 8.00)
endfunction

function Trig_set_spawn_variables_Actions takes nothing returns nothing

// Footmen
set udg_spawn_unit[0]='hfoo'
set udg_unit_HP[0]=460
set udg_unit_armor_type[0]=2
set udg_unit_armor[0]=2
set udg_unit_att_base[0]=12
set udg_unit_att_num_dice[0]=1
set udg_unit_att_dice_sides[0]=2
set udg_unit_att_CD[0]=1.1
set udg_unit_bounty_base[0]=19
set udg_unit_bounty_num_dice[0]=1
set udg_unit_bounty_dice_sides[0]=2
set udg_unit_range[0]=110
set udg_unit_level[0]=1

// Knight
set udg_spawn_unit[1]='hkni'
set udg_unit_HP[1]=1325
set udg_unit_armor_type[1]=2
set udg_unit_armor[1]=2
set udg_unit_att_base[1]=56
set udg_unit_att_num_dice[1]=1
set udg_unit_att_dice_sides[1]=3
set udg_unit_att_CD[1]=1.15
set udg_unit_bounty_base[1]=55
set udg_unit_bounty_num_dice[1]=1
set udg_unit_bounty_dice_sides[1]=4
set udg_unit_range[1]=130
set udg_unit_level[1]=4

// Dark Knight
set udg_spawn_unit[2]='h014'
set udg_unit_HP[2]=2150
set udg_unit_armor_type[2]=2
set udg_unit_armor[2]=25
set udg_unit_att_base[2]=115
set udg_unit_att_num_dice[2]=1
set udg_unit_att_dice_sides[2]=3
set udg_unit_att_CD[2]=1
set udg_unit_bounty_base[2]=95
set udg_unit_bounty_num_dice[2]=2
set udg_unit_bounty_dice_sides[2]=6
set udg_unit_range[2]=150
set udg_unit_level[2]=6

// Archer
set udg_spawn_unit[3]='earc'
set udg_unit_HP[3]=540
set udg_unit_armor_type[3]=1
set udg_unit_armor[3]=0
set udg_unit_att_base[3]=35
set udg_unit_att_num_dice[3]=1
set udg_unit_att_dice_sides[3]=4
set udg_unit_att_CD[3]=1.2
set udg_unit_bounty_base[3]=38
set udg_unit_bounty_num_dice[3]=1
set udg_unit_bounty_dice_sides[3]=3
set udg_unit_range[3]=655
set udg_unit_level[3]=2

// Dryad
set udg_spawn_unit[4]='e00I'
set udg_unit_HP[4]=930
set udg_unit_armor_type[4]=1
set udg_unit_armor[4]=0
set udg_unit_att_base[4]=43
set udg_unit_att_num_dice[4]=1
set udg_unit_att_dice_sides[4]=3
set udg_unit_att_CD[4]=1.2
set udg_unit_bounty_base[4]=57
set udg_unit_bounty_num_dice[4]=1
set udg_unit_bounty_dice_sides[4]=5
set udg_unit_range[4]=525
set udg_unit_level[4]=4

// Dark Dryad
set udg_spawn_unit[5]='e004'
set udg_unit_HP[5]=1650
set udg_unit_armor_type[5]=2
set udg_unit_armor[5]=10
set udg_unit_att_base[5]=101
set udg_unit_att_num_dice[5]=1
set udg_unit_att_dice_sides[5]=2
set udg_unit_att_CD[5]=1
set udg_unit_bounty_base[5]=108
set udg_unit_bounty_num_dice[5]=2
set udg_unit_bounty_dice_sides[5]=6
set udg_unit_range[5]=500
set udg_unit_level[5]=6

// Raider
set udg_spawn_unit[6]='orai'
set udg_unit_HP[6]=975
set udg_unit_armor_type[6]=2
set udg_unit_armor[6]=3
set udg_unit_att_base[6]=43
set udg_unit_att_num_dice[6]=1
set udg_unit_att_dice_sides[6]=2
set udg_unit_att_CD[6]=1.2
set udg_unit_bounty_base[6]=42
set udg_unit_bounty_num_dice[6]=1
set udg_unit_bounty_dice_sides[6]=3
set udg_unit_range[6]=150
set udg_unit_level[6]=3


// Abomination
set udg_spawn_unit[7]='uabo'
set udg_unit_HP[7]=1600
set udg_unit_armor_type[7]=2
set udg_unit_armor[7]=2
set udg_unit_att_base[7]=56
set udg_unit_att_num_dice[7]=1
set udg_unit_att_dice_sides[7]=3
set udg_unit_att_CD[7]=1.3
set udg_unit_bounty_base[7]=53
set udg_unit_bounty_num_dice[7]=1
set udg_unit_bounty_dice_sides[7]=5
set udg_unit_range[7]=150
set udg_unit_level[7]=4

// Dark Abomination
set udg_spawn_unit[8]='u009'
set udg_unit_HP[8]=2150
set udg_unit_armor_type[8]=2
set udg_unit_armor[8]=25
set udg_unit_att_base[8]=101
set udg_unit_att_num_dice[8]=1
set udg_unit_att_dice_sides[8]=3
set udg_unit_att_CD[8]=1.1
set udg_unit_bounty_base[8]=95
set udg_unit_bounty_num_dice[8]=2
set udg_unit_bounty_dice_sides[8]=6
set udg_unit_range[8]=150
set udg_unit_level[8]=6

// Banshee
set udg_spawn_unit[9]='uban'
set udg_unit_HP[9]=540
set udg_unit_armor_type[9]=1
set udg_unit_armor[9]=1
set udg_unit_att_base[9]=35
set udg_unit_att_num_dice[9]=1
set udg_unit_att_dice_sides[9]=4
set udg_unit_att_CD[9]=1.2
set udg_unit_bounty_base[9]=38
set udg_unit_bounty_num_dice[9]=1
set udg_unit_bounty_dice_sides[9]=3
set udg_unit_range[9]=650
set udg_unit_level[9]=2

// Warlock
set udg_spawn_unit[10]='n04X'
set udg_unit_HP[10]=625
set udg_unit_armor_type[10]=1
set udg_unit_armor[10]=0
set udg_unit_att_base[10]=34
set udg_unit_att_num_dice[10]=1
set udg_unit_att_dice_sides[10]=2
set udg_unit_att_CD[10]=1.2
set udg_unit_bounty_base[10]=42
set udg_unit_bounty_num_dice[10]=1
set udg_unit_bounty_dice_sides[10]=3
set udg_unit_range[10]=685
set udg_unit_level[10]=3

// Mortat Bombers
set udg_spawn_unit[11]='hdhw'
set udg_unit_HP[11]=630
set udg_unit_armor_type[11]=2
set udg_unit_armor[11]=0
set udg_unit_att_base[11]=42
set udg_unit_att_num_dice[11]=1
set udg_unit_att_dice_sides[11]=2
set udg_unit_att_CD[11]=1.25
set udg_unit_bounty_base[11]=55
set udg_unit_bounty_num_dice[11]=1
set udg_unit_bounty_dice_sides[11]=6
set udg_unit_range[11]=750
set udg_unit_level[11]=4

// Dark Mortar Bombers
set udg_spawn_unit[12]='h018'
set udg_unit_HP[12]=1600
set udg_unit_armor_type[12]=2
set udg_unit_armor[12]=14
set udg_unit_att_base[12]=101
set udg_unit_att_num_dice[12]=1
set udg_unit_att_dice_sides[12]=2
set udg_unit_att_CD[12]=1
set udg_unit_bounty_base[12]=95
set udg_unit_bounty_num_dice[12]=2
set udg_unit_bounty_dice_sides[12]=6
set udg_unit_range[12]=775
set udg_unit_level[12]=6

// Crypt Fiend
set udg_spawn_unit[13]='ucry'
set udg_unit_HP[13]=700
set udg_unit_armor_type[13]=1
set udg_unit_armor[13]=2
set udg_unit_att_base[13]=47
set udg_unit_att_num_dice[13]=1
set udg_unit_att_dice_sides[13]=2
set udg_unit_att_CD[13]=1.2
set udg_unit_bounty_base[13]=40
set udg_unit_bounty_num_dice[13]=1
set udg_unit_bounty_dice_sides[13]=3
set udg_unit_range[13]=700
set udg_unit_level[13]=3

// Spellbreaker
set udg_spawn_unit[14]='hspt'
set udg_unit_HP[14]=680
set udg_unit_armor_type[14]=7
set udg_unit_armor[14]=1
set udg_unit_att_base[14]=39
set udg_unit_att_num_dice[14]=1
set udg_unit_att_dice_sides[14]=3
set udg_unit_att_CD[14]=1.22
set udg_unit_bounty_base[14]=42
set udg_unit_bounty_num_dice[14]=1
set udg_unit_bounty_dice_sides[14]=3
set udg_unit_range[14]=475
set udg_unit_level[14]=3

// Druid of Talon
set udg_spawn_unit[15]='e00H'
set udg_unit_HP[15]=790
set udg_unit_armor_type[15]=1
set udg_unit_armor[15]=0
set udg_unit_att_base[15]=47
set udg_unit_att_num_dice[15]=1
set udg_unit_att_dice_sides[15]=2
set udg_unit_att_CD[15]=1
set udg_unit_bounty_base[15]=42
set udg_unit_bounty_num_dice[15]=1
set udg_unit_bounty_dice_sides[15]=3
set udg_unit_range[15]=570
set udg_unit_level[15]=3

// Berserker
set udg_spawn_unit[16]='otbk'
set udg_unit_HP[16]=690
set udg_unit_armor_type[16]=1
set udg_unit_armor[16]=0
set udg_unit_att_base[16]=41
set udg_unit_att_num_dice[16]=1
set udg_unit_att_dice_sides[16]=3
set udg_unit_att_CD[16]=1.2
set udg_unit_bounty_base[16]=39
set udg_unit_bounty_num_dice[16]=1
set udg_unit_bounty_dice_sides[16]=3
set udg_unit_range[16]=680
set udg_unit_level[16]=3

// Burning Archer
set udg_spawn_unit[17]='nskf'
set udg_unit_HP[17]=570
set udg_unit_armor_type[17]=1
set udg_unit_armor[17]=0
set udg_unit_att_base[17]=36
set udg_unit_att_num_dice[17]=1
set udg_unit_att_dice_sides[17]=3
set udg_unit_att_CD[17]=1.1
set udg_unit_bounty_base[17]=37
set udg_unit_bounty_num_dice[17]=1
set udg_unit_bounty_dice_sides[17]=3
set udg_unit_range[17]=640
set udg_unit_level[17]=2

// Milita
set udg_spawn_unit[18]='hmil'
set udg_unit_HP[18]=950
set udg_unit_armor_type[18]=1
set udg_unit_armor[18]=3
set udg_unit_att_base[18]=34
set udg_unit_att_num_dice[18]=1
set udg_unit_att_dice_sides[18]=3
set udg_unit_att_CD[18]=1.1
set udg_unit_bounty_base[18]=40
set udg_unit_bounty_num_dice[18]=1
set udg_unit_bounty_dice_sides[18]=2
set udg_unit_range[18]=130
set udg_unit_level[18]=2

// Skeletal Mage
set udg_spawn_unit[19]='uskm'
set udg_unit_HP[19]=825
set udg_unit_armor_type[19]=1
set udg_unit_armor[19]=0
set udg_unit_att_base[19]=46
set udg_unit_att_num_dice[19]=1
set udg_unit_att_dice_sides[19]=2
set udg_unit_att_CD[19]=1.1
set udg_unit_bounty_base[19]=42
set udg_unit_bounty_num_dice[19]=1
set udg_unit_bounty_dice_sides[19]=3
set udg_unit_range[19]=800
set udg_unit_level[19]=3

// Wraith
set udg_spawn_unit[20]='ngh2'
set udg_unit_HP[20]=680
set udg_unit_armor_type[20]=1
set udg_unit_armor[20]=0
set udg_unit_att_base[20]=44
set udg_unit_att_num_dice[20]=1
set udg_unit_att_dice_sides[20]=3
set udg_unit_att_CD[20]=1.2
set udg_unit_bounty_base[20]=39
set udg_unit_bounty_num_dice[20]=1
set udg_unit_bounty_dice_sides[20]=3
set udg_unit_range[20]=690
set udg_unit_level[20]=3

// Riflemen
set udg_spawn_unit[21]='hrif'
set udg_unit_HP[21]=540
set udg_unit_armor_type[21]=1
set udg_unit_armor[21]=0
set udg_unit_att_base[21]=23
set udg_unit_att_num_dice[21]=3
set udg_unit_att_dice_sides[21]=3
set udg_unit_att_CD[21]=1.2
set udg_unit_bounty_base[21]=39
set udg_unit_bounty_num_dice[21]=1
set udg_unit_bounty_dice_sides[21]=3
set udg_unit_range[21]=590
set udg_unit_level[21]=2

// Huntress
set udg_spawn_unit[22]='esen'
set udg_unit_HP[22]=680
set udg_unit_armor_type[22]=1
set udg_unit_armor[22]=0
set udg_unit_att_base[22]=31
set udg_unit_att_num_dice[22]=1
set udg_unit_att_dice_sides[22]=2
set udg_unit_att_CD[22]=1.20
set udg_unit_bounty_base[22]=40
set udg_unit_bounty_num_dice[22]=1
set udg_unit_bounty_dice_sides[22]=3
set udg_unit_range[22]=580
set udg_unit_level[22]=3

// Headhunter
set udg_spawn_unit[23]='ohun'
set udg_unit_HP[23]=540
set udg_unit_armor_type[23]=1
set udg_unit_armor[23]=1
set udg_unit_att_base[23]=24
set udg_unit_att_num_dice[23]=2
set udg_unit_att_dice_sides[23]=3
set udg_unit_att_CD[23]=1.10
set udg_unit_bounty_base[23]=38
set udg_unit_bounty_num_dice[23]=1
set udg_unit_bounty_dice_sides[23]=3
set udg_unit_range[23]=600
set udg_unit_level[23]=2

// Tauren
set udg_spawn_unit[24]='otau'
set udg_unit_HP[24]=1450
set udg_unit_armor_type[24]=2
set udg_unit_armor[24]=3
set udg_unit_att_base[24]=57
set udg_unit_att_num_dice[24]=1
set udg_unit_att_dice_sides[24]=3
set udg_unit_att_CD[24]=1.2
set udg_unit_bounty_base[24]=56
set udg_unit_bounty_num_dice[24]=1
set udg_unit_bounty_dice_sides[24]=4
set udg_unit_range[24]=150
set udg_unit_level[24]=4

// Dark Tauren
set udg_spawn_unit[25]='o009'
set udg_unit_HP[25]=2000
set udg_unit_armor_type[25]=2
set udg_unit_armor[25]=25
set udg_unit_att_base[25]=105
set udg_unit_att_num_dice[25]=1
set udg_unit_att_dice_sides[25]=3
set udg_unit_att_CD[25]=1
set udg_unit_bounty_base[25]=95
set udg_unit_bounty_num_dice[25]=2
set udg_unit_bounty_dice_sides[25]=6
set udg_unit_range[25]=150
set udg_unit_level[25]=6


// [26] Rifleman (from 21)
set udg_spawn_unit[26]='hrif'
set udg_unit_HP[26]=540
set udg_unit_armor_type[26]=1
set udg_unit_armor[26]=0
set udg_unit_att_base[26]=23
set udg_unit_att_num_dice[26]=3
set udg_unit_att_dice_sides[26]=3
set udg_unit_att_CD[26]=1.2
set udg_unit_bounty_base[26]=39
set udg_unit_bounty_num_dice[26]=1
set udg_unit_bounty_dice_sides[26]=3
set udg_unit_range[26]=590
set udg_unit_level[26]=2

// [27] Headhunter (from 23)
set udg_spawn_unit[27]='ohun'
set udg_unit_HP[27]=540
set udg_unit_armor_type[27]=1
set udg_unit_armor[27]=1
set udg_unit_att_base[27]=24
set udg_unit_att_num_dice[27]=2
set udg_unit_att_dice_sides[27]=3
set udg_unit_att_CD[27]=1.10
set udg_unit_bounty_base[27]=38
set udg_unit_bounty_num_dice[27]=1
set udg_unit_bounty_dice_sides[27]=3
set udg_unit_range[27]=600
set udg_unit_level[27]=2

// [28] Huntress (from 22)
set udg_spawn_unit[28]='esen'
set udg_unit_HP[28]=680
set udg_unit_armor_type[28]=1
set udg_unit_armor[28]=0
set udg_unit_att_base[28]=31
set udg_unit_att_num_dice[28]=1
set udg_unit_att_dice_sides[28]=2
set udg_unit_att_CD[28]=1.20
set udg_unit_bounty_base[28]=40
set udg_unit_bounty_num_dice[28]=1
set udg_unit_bounty_dice_sides[28]=3
set udg_unit_range[28]=580
set udg_unit_level[28]=3

// [29] Tauren (from 24)
set udg_spawn_unit[29]='otau'
set udg_unit_HP[29]=1450
set udg_unit_armor_type[29]=2
set udg_unit_armor[29]=3
set udg_unit_att_base[29]=57
set udg_unit_att_num_dice[29]=1
set udg_unit_att_dice_sides[29]=3
set udg_unit_att_CD[29]=1.2
set udg_unit_bounty_base[29]=56
set udg_unit_bounty_num_dice[29]=1
set udg_unit_bounty_dice_sides[29]=4
set udg_unit_range[29]=150
set udg_unit_level[29]=4

// [30] Dark Tauren (from 25)
set udg_spawn_unit[30]='o009'
set udg_unit_HP[30]=2000
set udg_unit_armor_type[30]=2
set udg_unit_armor[30]=25
set udg_unit_att_base[30]=105
set udg_unit_att_num_dice[30]=1
set udg_unit_att_dice_sides[30]=3
set udg_unit_att_CD[30]=1
set udg_unit_bounty_base[30]=95
set udg_unit_bounty_num_dice[30]=2
set udg_unit_bounty_dice_sides[30]=6
set udg_unit_range[30]=150
set udg_unit_level[30]=6

// [31] Archer (from 3)
set udg_spawn_unit[31]='earc'
set udg_unit_HP[31]=540
set udg_unit_armor_type[31]=1
set udg_unit_armor[31]=0
set udg_unit_att_base[31]=35
set udg_unit_att_num_dice[31]=1
set udg_unit_att_dice_sides[31]=4
set udg_unit_att_CD[31]=1.2
set udg_unit_bounty_base[31]=38
set udg_unit_bounty_num_dice[31]=1
set udg_unit_bounty_dice_sides[31]=3
set udg_unit_range[31]=655
set udg_unit_level[31]=2

// [32] Dryad (from 4)
set udg_spawn_unit[32]='e00I'
set udg_unit_HP[32]=930
set udg_unit_armor_type[32]=1
set udg_unit_armor[32]=0
set udg_unit_att_base[32]=43
set udg_unit_att_num_dice[32]=1
set udg_unit_att_dice_sides[32]=3
set udg_unit_att_CD[32]=1.2
set udg_unit_bounty_base[32]=57
set udg_unit_bounty_num_dice[32]=1
set udg_unit_bounty_dice_sides[32]=5
set udg_unit_range[32]=525
set udg_unit_level[32]=4

// [33] Dark Dryad (from 5)
set udg_spawn_unit[33]='e004'
set udg_unit_HP[33]=1650
set udg_unit_armor_type[33]=2
set udg_unit_armor[33]=10
set udg_unit_att_base[33]=101
set udg_unit_att_num_dice[33]=1
set udg_unit_att_dice_sides[33]=2
set udg_unit_att_CD[33]=1
set udg_unit_bounty_base[33]=105
set udg_unit_bounty_num_dice[33]=2
set udg_unit_bounty_dice_sides[33]=6
set udg_unit_range[33]=500
set udg_unit_level[33]=6

// [34] Knight (from 1)
set udg_spawn_unit[34]='hkni'
set udg_unit_HP[34]=1325
set udg_unit_armor_type[34]=2
set udg_unit_armor[34]=2
set udg_unit_att_base[34]=56
set udg_unit_att_num_dice[34]=1
set udg_unit_att_dice_sides[34]=3
set udg_unit_att_CD[34]=1.15
set udg_unit_bounty_base[34]=55
set udg_unit_bounty_num_dice[34]=1
set udg_unit_bounty_dice_sides[34]=4
set udg_unit_range[34]=130
set udg_unit_level[34]=4

// [35] Dark Knight (from 2)
set udg_spawn_unit[35]='h014'
set udg_unit_HP[35]=2150
set udg_unit_armor_type[35]=2
set udg_unit_armor[35]=25
set udg_unit_att_base[35]=115
set udg_unit_att_num_dice[35]=1
set udg_unit_att_dice_sides[35]=3
set udg_unit_att_CD[35]=1
set udg_unit_bounty_base[35]=95
set udg_unit_bounty_num_dice[35]=2
set udg_unit_bounty_dice_sides[35]=6
set udg_unit_range[35]=150
set udg_unit_level[35]=6

// [36] Crypt Fiend (from 13)
set udg_spawn_unit[36]='ucry'
set udg_unit_HP[36]=700
set udg_unit_armor_type[36]=1
set udg_unit_armor[36]=2
set udg_unit_att_base[36]=47
set udg_unit_att_num_dice[36]=1
set udg_unit_att_dice_sides[36]=2
set udg_unit_att_CD[36]=1.2
set udg_unit_bounty_base[36]=40
set udg_unit_bounty_num_dice[36]=1
set udg_unit_bounty_dice_sides[36]=3
set udg_unit_range[36]=700
set udg_unit_level[36]=3

// [37] Abomination (from 7)
set udg_spawn_unit[37]='uabo'
set udg_unit_HP[37]=1600
set udg_unit_armor_type[37]=2
set udg_unit_armor[37]=2
set udg_unit_att_base[37]=56
set udg_unit_att_num_dice[37]=1
set udg_unit_att_dice_sides[37]=3
set udg_unit_att_CD[37]=1.3
set udg_unit_bounty_base[37]=53
set udg_unit_bounty_num_dice[37]=1
set udg_unit_bounty_dice_sides[37]=5
set udg_unit_range[37]=150
set udg_unit_level[37]=4

// [38] Dark Abomination (from 8)
set udg_spawn_unit[38]='u009'
set udg_unit_HP[38]=2150
set udg_unit_armor_type[38]=2
set udg_unit_armor[38]=25
set udg_unit_att_base[38]=101
set udg_unit_att_num_dice[38]=1
set udg_unit_att_dice_sides[38]=3
set udg_unit_att_CD[38]=1.1
set udg_unit_bounty_base[38]=95
set udg_unit_bounty_num_dice[38]=2
set udg_unit_bounty_dice_sides[38]=6
set udg_unit_range[38]=150
set udg_unit_level[38]=6

// [39] Banshee (from 9)
set udg_spawn_unit[39]='uban'
set udg_unit_HP[39]=540
set udg_unit_armor_type[39]=1
set udg_unit_armor[39]=1
set udg_unit_att_base[39]=35
set udg_unit_att_num_dice[39]=1
set udg_unit_att_dice_sides[39]=4
set udg_unit_att_CD[39]=1.2
set udg_unit_bounty_base[39]=38
set udg_unit_bounty_num_dice[39]=1
set udg_unit_bounty_dice_sides[39]=3
set udg_unit_range[39]=650
set udg_unit_level[39]=2

// [40] Warlock (from 10)
set udg_spawn_unit[40]='n04X'
set udg_unit_HP[40]=625
set udg_unit_armor_type[40]=1
set udg_unit_armor[40]=0
set udg_unit_att_base[40]=34
set udg_unit_att_num_dice[40]=1
set udg_unit_att_dice_sides[40]=2
set udg_unit_att_CD[40]=1.2
set udg_unit_bounty_base[40]=42
set udg_unit_bounty_num_dice[40]=1
set udg_unit_bounty_dice_sides[40]=3
set udg_unit_range[40]=685
set udg_unit_level[40]=3

// [41] Mortar Bomber (from 11)
set udg_spawn_unit[41]='hdhw'
set udg_unit_HP[41]=630
set udg_unit_armor_type[41]=2
set udg_unit_armor[41]=0
set udg_unit_att_base[41]=42
set udg_unit_att_num_dice[41]=1
set udg_unit_att_dice_sides[41]=2
set udg_unit_att_CD[41]=1.25
set udg_unit_bounty_base[41]=55
set udg_unit_bounty_num_dice[41]=1
set udg_unit_bounty_dice_sides[41]=6
set udg_unit_range[41]=750
set udg_unit_level[41]=4

// [42] Dark Mortar Bomber (from 12)
set udg_spawn_unit[42]='h018'
set udg_unit_HP[42]=1600
set udg_unit_armor_type[42]=2
set udg_unit_armor[42]=14
set udg_unit_att_base[42]=101
set udg_unit_att_num_dice[42]=1
set udg_unit_att_dice_sides[42]=2
set udg_unit_att_CD[42]=1
set udg_unit_bounty_base[42]=95
set udg_unit_bounty_num_dice[42]=2
set udg_unit_bounty_dice_sides[42]=6
set udg_unit_range[42]=775
set udg_unit_level[42]=6

// [43] Raider (from 6)
set udg_spawn_unit[43]='orai'
set udg_unit_HP[43]=975
set udg_unit_armor_type[43]=2
set udg_unit_armor[43]=3
set udg_unit_att_base[43]=43
set udg_unit_att_num_dice[43]=1
set udg_unit_att_dice_sides[43]=2
set udg_unit_att_CD[43]=1.2
set udg_unit_bounty_base[43]=42
set udg_unit_bounty_num_dice[43]=1
set udg_unit_bounty_dice_sides[43]=3
set udg_unit_range[43]=150
set udg_unit_level[43]=3

// [44] Burning Archer (from 17)
set udg_spawn_unit[44]='nskf'
set udg_unit_HP[44]=570
set udg_unit_armor_type[44]=1
set udg_unit_armor[44]=0
set udg_unit_att_base[44]=36
set udg_unit_att_num_dice[44]=1
set udg_unit_att_dice_sides[44]=3
set udg_unit_att_CD[44]=1.10
set udg_unit_bounty_base[44]=37
set udg_unit_bounty_num_dice[44]=1
set udg_unit_bounty_dice_sides[44]=3
set udg_unit_range[44]=640
set udg_unit_level[44]=2

// [45] Skeletal Mage (from 19)
set udg_spawn_unit[45]='uskm'
set udg_unit_HP[45]=825
set udg_unit_armor_type[45]=1
set udg_unit_armor[45]=0
set udg_unit_att_base[45]=46
set udg_unit_att_num_dice[45]=1
set udg_unit_att_dice_sides[45]=2
set udg_unit_att_CD[45]=1.1
set udg_unit_bounty_base[45]=42
set udg_unit_bounty_num_dice[45]=1
set udg_unit_bounty_dice_sides[45]=3
set udg_unit_range[45]=800
set udg_unit_level[45]=3

// [46] Druid of the Talon (from 15)
set udg_spawn_unit[46]='e00H'
set udg_unit_HP[46]=790
set udg_unit_armor_type[46]=1
set udg_unit_armor[46]=0
set udg_unit_att_base[46]=47
set udg_unit_att_num_dice[46]=1
set udg_unit_att_dice_sides[46]=2
set udg_unit_att_CD[46]=1
set udg_unit_bounty_base[46]=42
set udg_unit_bounty_num_dice[46]=1
set udg_unit_bounty_dice_sides[46]=3
set udg_unit_range[46]=570
set udg_unit_level[46]=3

// [47] Wraith (from 20)
set udg_spawn_unit[47]='ngh2'
set udg_unit_HP[47]=680
set udg_unit_armor_type[47]=1
set udg_unit_armor[47]=0
set udg_unit_att_base[47]=44
set udg_unit_att_num_dice[47]=1
set udg_unit_att_dice_sides[47]=3
set udg_unit_att_CD[47]=1.2
set udg_unit_bounty_base[47]=39
set udg_unit_bounty_num_dice[47]=1
set udg_unit_bounty_dice_sides[47]=3
set udg_unit_range[47]=690
set udg_unit_level[47]=3

// [48] Militia (from 18)
set udg_spawn_unit[48]='hmil'
set udg_unit_HP[48]=950
set udg_unit_armor_type[48]=1
set udg_unit_armor[48]=3
set udg_unit_att_base[48]=34
set udg_unit_att_num_dice[48]=1
set udg_unit_att_dice_sides[48]=3
set udg_unit_att_CD[48]=1.1
set udg_unit_bounty_base[48]=40
set udg_unit_bounty_num_dice[48]=1
set udg_unit_bounty_dice_sides[48]=2
set udg_unit_range[48]=130
set udg_unit_level[48]=2

// [49] Spellbreaker (from 14)
set udg_spawn_unit[49]='hspt'
set udg_unit_HP[49]=680
set udg_unit_armor_type[49]=7
set udg_unit_armor[49]=1
set udg_unit_att_base[49]=39
set udg_unit_att_num_dice[49]=1
set udg_unit_att_dice_sides[49]=3
set udg_unit_att_CD[49]=1.22
set udg_unit_bounty_base[49]=42
set udg_unit_bounty_num_dice[49]=1
set udg_unit_bounty_dice_sides[49]=3
set udg_unit_range[49]=475
set udg_unit_level[49]=3

// [50] Berserker (from 16)
set udg_spawn_unit[50]='otbk'
set udg_unit_HP[50]=690
set udg_unit_armor_type[50]=1
set udg_unit_armor[50]=0
set udg_unit_att_base[50]=41
set udg_unit_att_num_dice[50]=1
set udg_unit_att_dice_sides[50]=3
set udg_unit_att_CD[50]=1.2
set udg_unit_bounty_base[50]=39
set udg_unit_bounty_num_dice[50]=1
set udg_unit_bounty_dice_sides[50]=3
set udg_unit_range[50]=680
set udg_unit_level[50]=3


call DestroyTrigger(GetTriggeringTrigger())

endfunction
