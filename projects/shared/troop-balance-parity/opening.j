// Use each map's own base positions and troop stats for the RC6 opening.
function FFBalanceFootmenBatch takes integer batch returns nothing
    local integer playerNumber = 1
    local integer count
    local player owner
    local unit base
    local unit footman
    loop
        exitwhen playerNumber > 12
        set base = udg_base[playerNumber]
        if udg_player_active[playerNumber] and udg_unit_production[playerNumber] and GetUnitTypeId(base) == udg_base_type[0] and GetWidgetLife(base) > 0.405$SPAWN_TOGGLE then
            set owner = ConvertedPlayer(playerNumber)
            set count = batch
            if count == 0 then
                set count = 2
                if udg_mass_active then
                    set count = udg_number_of_spawned_units[playerNumber]
                endif
            endif
            set count = IMinBJ(count, udg_maxunitnumber - CountLivingPlayerUnitsOfTypeId('hfoo', owner))
            set count = IMinBJ(count, 60 - AXCount(playerNumber))
            if count > 0 then
                $PREPARE_STATS
                loop
                    exitwhen count <= 0
                    set footman = CreateUnit(owner, 'hfoo', GetUnitX(base), GetUnitY(base), bj_UNIT_FACING)
                    $APPLY_STATS
                    call BlzSetUnitIntegerField(footman, UNIT_IF_LEVEL, 2)
                    if not udg_Footmen_Is_Level_2 then
                        call BlzSetUnitIntegerField(footman, UNIT_IF_LEVEL, 1)
                    endif
                    if udg_spawnprotection then
                        call UnitAddAbility(footman, 'Avul')
                        call GroupAddUnit(FFBalanceProtectedFootmen, footman)
                    elseif udg_autosend[playerNumber] then
                        call IssuePointOrderLoc(footman, "attack", udg_centermap)
                    endif
                    set count = count - 1
                endloop
            endif
        endif
        set playerNumber = playerNumber + 1
    endloop
    set owner = null
    set base = null
    set footman = null
endfunction

function FFBalanceRegularFootmen takes nothing returns nothing
    call FFBalanceFootmenBatch(0)
endfunction

function FFBalanceBonusFootmen takes nothing returns nothing
    local integer count
    set udg_Mass_Cycle = udg_Mass_Cycle + 1
    set count = udg_Mass_Bonus_Spawns[udg_Mass_Cycle]
    if count > 0 then
        call FFBalanceFootmenBatch(count)
    else
        call PauseTimer(udg_spawnMassTimer)
    endif
endfunction

function FFBalanceBeginBonus takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    set udg_Mass_Bonus_Spawns[1] = 3
    set udg_Mass_Bonus_Spawns[2] = 4
    set udg_Mass_Bonus_Spawns[3] = 5
    set udg_Mass_Bonus_Spawns[4] = 4
    set udg_Mass_Bonus_Spawns[5] = 4
    call TimerStart(udg_spawnMassTimer, 20.0, true, null)
    call FFBalanceBonusFootmen()
endfunction

function FFBalanceBeginOpening takes nothing returns nothing
    set FFBalanceProtectedFootmen = CreateGroup()
    call TimerStart(CreateTimer(), 8.0, true, function FFBalanceRegularFootmen)
    if not udg_mode_no_mass then
        call TimerStart(CreateTimer(), udg_t_premass - 5.0, false, function FFBalanceBeginBonus)
    endif
endfunction

function FFBalanceEndMass takes nothing returns nothing
    call DestroyTimerDialog(udg_timer_window_mass)
    set udg_timer_window_mass = null
endfunction

function FFBalanceReleaseFootmen takes nothing returns nothing
    local unit footman
    loop
        set footman = FirstOfGroup(FFBalanceProtectedFootmen)
        exitwhen footman == null
        call GroupRemoveUnit(FFBalanceProtectedFootmen, footman)
        call UnitRemoveAbility(footman, 'Avul')
        if GetWidgetLife(footman) > 0.405 and udg_autosend[GetConvertedPlayerId(GetOwningPlayer(footman))] then
            call IssuePointOrderLoc(footman, "attack", udg_centermap)
        endif
    endloop
    call DestroyGroup(FFBalanceProtectedFootmen)
    set FFBalanceProtectedFootmen = null
    if not udg_mode_no_mass then
        set udg_t_mass = 148.5
        call TimerStart(udg_timer_mass, udg_t_mass, false, function FFBalanceEndMass)
        set udg_timer_window_mass = CreateTimerDialog(udg_timer_mass)
        call TimerDialogSetTitle(udg_timer_window_mass, "Mass ends")
        call TimerDialogDisplay(udg_timer_window_mass, true)
    endif
    set footman = null
endfunction
