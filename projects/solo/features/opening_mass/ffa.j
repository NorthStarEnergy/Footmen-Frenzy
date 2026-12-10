function SF_PreloadOpeningSeat takes nothing returns nothing
    local integer p=SF_OpeningSeat
    local real a=SF_Angle[p]
    local integer i=0
    local integer side
    local real r
    local real lateral
    local unit u
    loop
        exitwhen i >= 86
        // FFA_PLACEMENT
        call PauseUnit(u, true)
        set SF_OpeningFoot[p * 86 + i]=u
        set i=i + 1
    endloop
    set i=0
    loop
        exitwhen i >= 86
        set u=SF_OpeningFoot[p * 86 + i]
        call SetUnitUseFood(u, false)
        call SetUnitInvulnerable(u, true)
        call SetUnitPathing(u, false)
        call ShowUnit(u, false)
        set i=i + 1
    endloop
    set u=null
endfunction

function SF_PreloadOpening takes nothing returns nothing
    set SF_OpeningSeat=1
    loop
        exitwhen SF_OpeningSeat > 12
        if udg_player_active[SF_OpeningSeat] then
            call ExecuteFunc("SF_PreloadOpeningSeat")
        endif
        set SF_OpeningSeat=SF_OpeningSeat + 1
    endloop
endfunction

function SF_ReleaseOpeningSeat takes nothing returns nothing
    local integer p=SF_OpeningSeat
    local integer i=0
    local unit u
    loop
        exitwhen i >= 86
        set u=SF_OpeningFoot[p * 86 + i]
        if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
            if udg_player_active[p] and GetOwningPlayer(u) == Player(p - 1) then
                call SetUnitPathing(u, true)
                call SetUnitUseFood(u, true)
                call SetUnitInvulnerable(u, false)
                call ShowUnit(u, true)
                call PauseUnit(u, false)
            else
                call RemoveUnit(u)
            endif
        endif
        set SF_OpeningFoot[p * 86 + i]=null
        set i=i + 1
    endloop
    set u=null
endfunction

function Trig_Foot_Spawn_Actions takes nothing returns nothing
    set SF_OpeningSeat=1
    loop
        exitwhen SF_OpeningSeat > 12
        if SF_OpeningFoot[SF_OpeningSeat * 86] != null then
            call ExecuteFunc("SF_ReleaseOpeningSeat")
        endif
        set SF_OpeningSeat=SF_OpeningSeat + 1
    endloop
    call DisableTrigger(GetTriggeringTrigger())
endfunction
