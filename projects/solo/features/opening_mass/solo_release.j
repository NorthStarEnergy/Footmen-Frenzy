function SoloFootsMassReleaseTeam takes nothing returns nothing
    local integer pn=sf_mass_preload_team
    local integer i=0
    local unit u
    loop
        exitwhen i >= sf_mass_count[pn]
        set u=sf_mass_pool[pn * 100 + i]
        if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
            if udg_player_active[pn] and GetOwningPlayer(u) == ConvertedPlayer(pn) then
                call SetUnitPathing(u, true)
                call SetUnitUseFood(u, true)
                call SetUnitInvulnerable(u, false)
                call ShowUnit(u, true)
                call PauseUnit(u, false)
                // PROFILE_ARMY
            else
                call RemoveUnit(u)
            endif
        endif
        set sf_mass_pool[pn * 100 + i]=null
        set i=i + 1
    endloop
    set sf_mass_count[pn]=0
    set u=sf_mass_roar_pool[pn]
    if GetUnitTypeId(u) != 0 then
        if udg_player_active[pn] then
            call ShowUnit(u, true)
            call PauseUnit(u, false)
            call IssueImmediateOrder(u, "roar")
            call UnitApplyTimedLife(u, 'BTLF', 0.10)
        else
            call RemoveUnit(u)
        endif
    endif
    set sf_mass_roar_pool[pn]=null
    set u=null
endfunction

function SoloFootsMassRelease takes nothing returns nothing
    if sf_mass_pool_released or not sf_mass_pool_ready then
        return
    endif
    set sf_mass_pool_released=true
    call PauseTimer(sf_mass_delay_timer)
    call DestroyTimer(sf_mass_delay_timer)
    set sf_mass_delay_timer=null
    call SoloFootsMassPositionHeroes()
    set sf_mass_preload_team=1
    loop
        exitwhen sf_mass_preload_team > 12
        if sf_mass_count[sf_mass_preload_team] > 0 then
            call ExecuteFunc("SoloFootsMassReleaseTeam")
        endif
        set sf_mass_preload_team=sf_mass_preload_team + 1
    endloop
endfunction
