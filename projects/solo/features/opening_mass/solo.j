// The anchors and their order come from Solo 1.7. Place the whole formation
// with normal collision before hiding anything, while the map is still loading.
function SoloFootsMassPlaceBatch takes integer pn, integer count, real dx, real dy returns nothing
    local real x=sf_mass_center_x + dx
    local real y=sf_mass_center_y + dy
    local integer i=0
    local unit u
    if not udg_player_active[pn] then
        return
    endif
    loop
        exitwhen i >= count
        set u=CreateUnit(ConvertedPlayer(pn), 'hfoo', x, y, bj_UNIT_FACING)
        call SetUnitPosition(u, x, y)
        call PauseUnit(u, true)
        set sf_mass_pool[pn * 100 + sf_mass_count[pn]]=u
        set sf_mass_count[pn]=sf_mass_count[pn] + 1
        set i=i + 1
    endloop
    set u=null
endfunction

function SoloFootsMassPlaceStep takes nothing returns nothing
    if ( sf_mass_batch_step == 1 ) then
        call SoloFootsMassPlaceBatch(1, 13, -60.00, 1000.00)
        call SoloFootsMassPlaceBatch(5, 13, 60.00, 1000.00)
        call SoloFootsMassPlaceBatch(8, 9, 1000.00, 60.00)
        call SoloFootsMassPlaceBatch(12, 9, -1000.00, -60.00)
    elseif ( sf_mass_batch_step == 2 ) then
        call SoloFootsMassPlaceBatch(1, 6, -60.00, 800.00)
        call SoloFootsMassPlaceBatch(5, 6, 60.00, 800.00)
        call SoloFootsMassPlaceBatch(8, 6, 800.00, 60.00)
        call SoloFootsMassPlaceBatch(12, 6, -800.00, -60.00)
    elseif ( sf_mass_batch_step == 3 ) then
        call SoloFootsMassPlaceBatch(1, 6, -60.00, 600.00)
        call SoloFootsMassPlaceBatch(5, 6, 60.00, 600.00)
        call SoloFootsMassPlaceBatch(8, 6, 600.00, 60.00)
        call SoloFootsMassPlaceBatch(12, 6, -600.00, -60.00)
    elseif ( sf_mass_batch_step == 4 ) then
        call SoloFootsMassPlaceBatch(1, 5, -60.00, 400.00)
        call SoloFootsMassPlaceBatch(5, 5, 60.00, 400.00)
        call SoloFootsMassPlaceBatch(8, 5, 400.00, 60.00)
        call SoloFootsMassPlaceBatch(12, 5, -400.00, -60.00)
    elseif ( sf_mass_batch_step == 5 ) then
        call SoloFootsMassPlaceBatch(1, 5, -60.00, 200.00)
        call SoloFootsMassPlaceBatch(5, 5, 60.00, 200.00)
        call SoloFootsMassPlaceBatch(8, 5, 200.00, 60.00)
        call SoloFootsMassPlaceBatch(12, 5, -200.00, -60.00)
    elseif ( sf_mass_batch_step == 6 ) then
        call SoloFootsMassPlaceBatch(1, 12, -221.00, 100.00)
        call SoloFootsMassPlaceBatch(5, 12, 221.00, 100.00)
        call SoloFootsMassPlaceBatch(8, 12, 200.00, -221.00)
        call SoloFootsMassPlaceBatch(12, 12, -200.00, -221.00)
    elseif ( sf_mass_batch_step == 7 ) then
        call SoloFootsMassPlaceBatch(1, 13, -475.00, 100.00)
        call SoloFootsMassPlaceBatch(5, 13, 475.00, 100.00)
        call SoloFootsMassPlaceBatch(8, 13, 200.00, -475.00)
        call SoloFootsMassPlaceBatch(12, 13, -200.00, -475.00)
    elseif ( sf_mass_batch_step == 8 ) then
        call SoloFootsMassPlaceBatch(1, 13, -850.00, 100.00)
        call SoloFootsMassPlaceBatch(5, 13, 850.00, 100.00)
        call SoloFootsMassPlaceBatch(8, 13, 200.00, -850.00)
        call SoloFootsMassPlaceBatch(12, 13, -200.00, -850.00)
    elseif ( sf_mass_batch_step == 9 ) then
        call SoloFootsMassPlaceBatch(1, 12, -1100.00, 100.00)
        call SoloFootsMassPlaceBatch(5, 12, 1100.00, 100.00)
        call SoloFootsMassPlaceBatch(8, 12, 200.00, -1100.00)
        call SoloFootsMassPlaceBatch(12, 12, -200.00, -1100.00)
    endif
endfunction

function SoloFootsMassStatsKey takes integer pn returns string
    local player p=ConvertedPlayer(pn)
    local string key=I2S(GetPlayerTechCount(p, 'Rhme', true)) + "/" + I2S(GetPlayerTechCount(p, 'Rhar', true)) + "/" + R2S(udg_hp_buff)
    if udg_mode_overdrive then
        set key=key + "/od/" + I2S(GetPlayerTechCount(p, 'Rft1', true)) + "/" + I2S(GetPlayerTechCount(p, 'Rft2', true))
    endif
    if udg_xmas[pn] then
        set key=key + "/xmas"
    endif
    set p=null
    return key
endfunction

function SoloFootsMassRefreshTeamStats takes nothing returns nothing
    local integer pn=sf_mass_preload_team
    local integer i=0
    local string key=SoloFootsMassStatsKey(pn)
    local unit u
    if sf_mass_stats_key[pn] == key then
        return
    endif
    set sf_mass_stats_key[pn]=key
    call SoloFootsSpawnPrepareStats(pn, 0)
    loop
        exitwhen i >= sf_mass_count[pn]
        set u=sf_mass_pool[pn * 100 + i]
        if GetUnitTypeId(u) != 0 then
            call SoloFootsSpawnApplyStats(u, pn, 0)
        endif
        set i=i + 1
    endloop
    set u=null
endfunction

function SoloFootsMassParkTeam takes nothing returns nothing
    local integer pn=sf_mass_preload_team
    local integer i=0
    local real dx=-480.
    local real dy=340.
    local unit u
    loop
        exitwhen i >= sf_mass_count[pn]
        set u=sf_mass_pool[pn * 100 + i]
        call SetUnitInvulnerable(u, true)
        call SetUnitPathing(u, false)
        call SetUnitUseFood(u, false)
        call ShowUnit(u, false)
        set i=i + 1
    endloop
    if pn == 5 or pn == 8 then
        set dx=460.
    endif
    if pn == 8 or pn == 12 then
        set dy=-340.
    endif
    set u=CreateUnit(ConvertedPlayer(pn), 'h01K', sf_mass_center_x + dx, sf_mass_center_y + dy, bj_UNIT_FACING)
    call UnitAddAbility(u, 'A0H5')
    call SetUnitInvulnerable(u, true)
    call SetUnitPathing(u, false)
    call SetUnitUseFood(u, false)
    call PauseUnit(u, true)
    call ShowUnit(u, false)
    set sf_mass_roar_pool[pn]=u
    set u=null
endfunction

function SoloFootsMassRefreshStats takes nothing returns nothing
    set sf_mass_preload_team=1
    loop
        exitwhen sf_mass_preload_team > 12
        if sf_mass_count[sf_mass_preload_team] > 0 and udg_player_active[sf_mass_preload_team] then
            call ExecuteFunc("SoloFootsMassRefreshTeamStats")
        endif
        set sf_mass_preload_team=sf_mass_preload_team + 1
    endloop
endfunction

function SoloFootsMassPreload takes nothing returns nothing
    if sf_mass_pool_ready then
        return
    endif
    set sf_mass_center_x=GetRectCenterX(GetPlayableMapRect())
    set sf_mass_center_y=GetRectCenterY(GetPlayableMapRect())
    set sf_mass_batch_step=1
    loop
        exitwhen sf_mass_batch_step > 9
        call ExecuteFunc("SoloFootsMassPlaceStep")
        set sf_mass_batch_step=sf_mass_batch_step + 1
    endloop
    set sf_mass_preload_team=1
    loop
        exitwhen sf_mass_preload_team > 12
        if sf_mass_count[sf_mass_preload_team] > 0 then
            call ExecuteFunc("SoloFootsMassParkTeam")
        endif
        set sf_mass_preload_team=sf_mass_preload_team + 1
    endloop
    call SoloFootsMassRefreshStats()
    set sf_mass_pool_ready=true
endfunction
