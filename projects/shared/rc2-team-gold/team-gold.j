// A computer or departed player can own a standing base without being a payee.
function TG_Eligible takes integer pn returns boolean
    if pn < 1 or pn > 12 or not udg_player_active[pn] or udg_AI_player[pn] or udg_leave_or_votekick[pn] or FF_LG_testLeaver[pn] then
        return false
    endif
    return GetPlayerController(Player(pn-1)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(pn-1)) == PLAYER_SLOT_STATE_PLAYING and FF_UnitAlive(udg_base[pn]) and GetWidgetLife(udg_base[pn]) > 0.405
endfunction

function TG_Count takes integer team, integer exclude returns integer
    local integer pn = 1
    local integer count = 0
    loop
        exitwhen pn > 12
        if pn != exclude and udg_teamnumber[pn] == team and TG_Eligible(pn) then
            set count = count + 1
        endif
        set pn = pn + 1
    endloop
    return count
endfunction

function TG_Credit takes integer pn, integer amount returns integer
    local integer old = GetPlayerState(Player(pn-1), PLAYER_STATE_RESOURCE_GOLD)
    call AdjustPlayerStateBJ(amount, Player(pn-1), PLAYER_STATE_RESOURCE_GOLD)
    return GetPlayerState(Player(pn-1), PLAYER_STATE_RESOURCE_GOLD) - old
endfunction

// Both capture and periodic gold use the same ceiling division and eligibility.
function TG_Hill takes integer team, integer reward returns integer
    local integer pn = 1
    local integer paid = 0
    local integer amount
    local integer share
    local integer count = TG_Count(team, 0)
    set udg_KOTH_Team_Size = count
    set udg_KOTH_Gold_To_Add = 0
    if count == 0 or reward <= 0 then
        return 0
    endif
    set share = (reward + count - 1) / count
    set udg_KOTH_Gold_To_Add = share
    loop
        exitwhen pn > 12
        if udg_teamnumber[pn] == team and TG_Eligible(pn) then
            set amount = TG_Credit(pn, share)
            set FF_st_kothGold[pn] = FF_st_kothGold[pn] + amount
            set paid = paid + amount
        endif
        set pn = pn + 1
    endloop
    set udg_KOTH_Team_Gold_Earned_Total[team] = udg_KOTH_Team_Gold_Earned_Total[team] + paid
    return paid
endfunction

// Inheritance transfers existing gold. Preserve odd gold while the base stands.
// On elimination the last eligible slot gets the remaining coin.
function TG_Inherit takes integer sourceSlot, boolean finalPay, boolean announce returns integer
    local integer team = udg_teamnumber[sourceSlot]
    local integer count = TG_Count(team, sourceSlot)
    local integer gold = GetPlayerState(Player(sourceSlot-1), PLAYER_STATE_RESOURCE_GOLD)
    local integer share
    local integer amount
    local integer paid = 0
    local integer pn = 1
    if gold <= 0 or count == 0 then
        return 0
    endif
    set share = gold / count
    loop
        exitwhen pn > 12
        if pn != sourceSlot and udg_teamnumber[pn] == team and TG_Eligible(pn) then
            if finalPay and count == 1 then
                set share = gold - paid
            endif
            set amount = TG_Credit(pn, share)
            set paid = paid + amount
            set FF_st_inhIn[pn] = FF_st_inhIn[pn] + amount
            if announce then
                call DisplayTimedTextToPlayer(Player(pn-1), 0, 0, 12.0, GetPlayerName(Player(sourceSlot-1)) + " |cffffcc00+" + I2S(amount) + " gold|r. Balance: " + I2S(GetPlayerState(Player(pn-1), PLAYER_STATE_RESOURCE_GOLD)))
            endif
            set count = count - 1
        endif
        set pn = pn + 1
    endloop
    call SetPlayerState(Player(sourceSlot-1), PLAYER_STATE_RESOURCE_GOLD, gold-paid)
    set FF_st_inhOut[sourceSlot] = FF_st_inhOut[sourceSlot] + paid
    return paid
endfunction

// Disable abandoned units immediately. Spread their death callbacks over frames.
function TG_Drain takes nothing returns nothing
    local integer budget = 6
    local unit u
    loop
        exitwhen budget == 0 or TG_Size == 0
        set TG_Size = TG_Size - 1
        set u = TG_Pending[TG_Size]
        set TG_Pending[TG_Size] = null
        if FF_UnitAlive(u) then
            call KillUnit(u)
        endif
        set budget = budget - 1
    endloop
    if TG_Size == 0 then
        call PauseTimer(TG_Timer)
    endif
    set u = null
endfunction

function TG_Retire takes unit u returns nothing
    if not FF_UnitAlive(u) or GetUnitTypeId(u) == 'h04R' then
        return
    endif
    call PauseUnit(u, true)
    call ShowUnit(u, false)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        if TG_Size >= 8190 then
            call KillUnit(u)
            return
        endif
        set TG_Pending[TG_Size] = u
        set TG_Size = TG_Size + 1
        if TG_Timer == null then
            set TG_Timer = CreateTimer()
        endif
        if TG_Size == 1 then
            call TimerStart(TG_Timer, 0.03125, true, function TG_Drain)
        endif
    endif
endfunction

function TG_Cleanup takes integer pn, boolean stagger returns nothing
    local group owned = GetUnitsOfPlayerAll(Player(pn-1))
    local unit u
    loop
        set u = FirstOfGroup(owned)
        exitwhen u == null
        call GroupRemoveUnit(owned, u)
        if GetUnitTypeId(u) != 'h04R' and FF_UnitAlive(u) then
            if stagger or IsUnitType(u, UNIT_TYPE_HERO) then
                call TG_Retire(u)
            else
                call KillUnit(u)
            endif
        endif
    endloop
    call DestroyGroup(owned)
    set owned = null
    set u = null
endfunction
