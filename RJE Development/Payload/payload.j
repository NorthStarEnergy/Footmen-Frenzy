// Payload escort, adapted from Theo's Footmen Frenzy Forever 7.09.
globals
    constant real PayloadRadius = 800.0
    constant real PayloadStep = 0.50
    constant real PayloadSpeed = 50.0
    unit PayloadCart = null
    minimapicon PayloadIcon = null
    group PayloadNearby = null
    timer PayloadControlTimer = null
    timer PayloadWalkTimer = null
    boolean PayloadWalking = false
    real PayloadWalkX = 0.
    real PayloadWalkY = 0.
    timer PayloadClock = null
    timerdialog PayloadCountdown = null
    integer PayloadWait = 0
    integer PayloadLevel = 0
    integer PayloadDriver = 0
    integer PayloadClaim = 0
    integer PayloadClaimTicks = 0
    integer PayloadLastSide = 0
    integer PayloadLastDriver = 0
    integer PayloadStreak = 0
    integer PayloadThreshold = 4
    real PayloadStartX = 0.
    real PayloadStartY = 0.
    real PayloadGoalX = 0.
    real PayloadGoalY = 0.
    integer array PayloadSide
    integer array PayloadRoster
    real array PayloadHeroes
    integer array PayloadTroops
    integer array PayloadDriverHeroes
    integer array PayloadDriverUnits
    integer array PayloadDeliveries
    timer array PayloadGuns
    integer array PayloadShots
    integer array PayloadEnemyBases
endglobals

function PayloadPlayer takes integer pn returns boolean
    return pn >= 1 and pn <= 12 and udg_player_active[pn] and GetPlayerSlotState(Player(pn-1)) == PLAYER_SLOT_STATE_PLAYING
endfunction

function PayloadVisible takes unit u returns boolean
    local integer pn = 1
    local player observer
    if IsUnitHidden(u) then
        return false
    endif
    loop
        exitwhen pn > 12
        set observer = Player(pn-1)
        if PayloadPlayer(pn) and IsUnitEnemy(u,observer) and IsUnitVisible(u,observer) and not IsUnitInvisible(u,observer) then
            set observer = null
            return true
        endif
        set pn = pn+1
    endloop
    set observer = null
    return false
endfunction

function PayloadAnnounce takes string message returns nothing
    call DisplayTimedTextToForce(bj_FORCE_ALL_PLAYERS,8.,"|cffffcc00Payload|r  "+message)
endfunction

function PayloadShell takes nothing returns nothing
    local integer side = 1
    local integer pn = 1
    local integer enemies = 0
    local real health = -1.
    local real fraction
    local real damage
    local unit origin = null
    local unit target = null
    local unit base
    loop
        exitwhen side > 12 or PayloadGuns[side] == GetExpiredTimer()
        set side = side+1
    endloop
    loop
        exitwhen pn > 12
        set base = udg_base[pn]
        if PayloadPlayer(pn) and base != null and GetWidgetLife(base) > 0.405 then
            if PayloadSide[pn] == side then
                set origin = base
            elseif not BlzIsUnitInvulnerable(base) then
                set enemies = enemies+1
                set fraction = GetWidgetLife(base)/I2R(BlzGetUnitMaxHP(base))
                if fraction > health then
                    set health = fraction
                    set target = base
                endif
            endif
        endif
        set pn = pn+1
    endloop
    if origin != null then
        if target != null then
            set damage = .01*(1+PayloadShots[side]/5)*(1.+.15*(PayloadDeliveries[side]-PayloadThreshold))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl",target,"origin"))
            call UnitDamageTarget(origin,target,I2R(BlzGetUnitMaxHP(target))*RMinBJ(1.,damage),false,false,ATTACK_TYPE_CHAOS,DAMAGE_TYPE_UNIVERSAL,null)
            set PayloadShots[side] = PayloadShots[side]+1
        endif
        call TimerStart(PayloadGuns[side],5.*IMaxBJ(1,PayloadEnemyBases[side])/IMaxBJ(1,enemies),false,function PayloadShell)
    endif
    set base = null
    set origin = null
    set target = null
endfunction

function PayloadDeliver takes integer pn returns nothing
    local integer side = PayloadSide[pn]
    local integer i = 1
    local integer gold
    if side == PayloadLastSide then
        set PayloadStreak = IMinBJ(3,PayloadStreak+1)
    else
        set PayloadStreak = 1
    endif
    set gold = 250+150*(PayloadStreak-1)
    set PayloadLastSide = side
    set PayloadLastDriver = pn
    loop
        exitwhen i > 12
        if PayloadSide[i] == side and PayloadPlayer(i) then
            call AdjustPlayerStateBJ(gold,Player(i-1),PLAYER_STATE_RESOURCE_GOLD)
            if udg_herO[i] != null then
                call AddHeroXP(udg_herO[i],250,true)
            endif
        endif
        set i = i+1
    endloop
    call PayloadAnnounce(GetPlayerName(Player(pn-1))+"'s side delivered the cart. +"+I2S(gold)+" gold per player and +250 hero XP.")
    set PayloadDeliveries[side] = PayloadDeliveries[side]+1
    if PayloadDeliveries[side] == PayloadThreshold then
        set PayloadGuns[side] = CreateTimer()
        call TimerStart(PayloadGuns[side],0.,false,function PayloadShell)
        call PayloadAnnounce(GetPlayerName(Player(pn-1))+"'s side has started bombarding enemy bases!")
    endif
    call DestroyMinimapIcon(PayloadIcon)
    set PayloadIcon = null
    call RemoveUnit(PayloadCart)
    set PayloadCart = null
endfunction

// Pick the exit on the edge of the actual middle rect facing the driver's start.
// The eight-player arena also has bases due north, south, east and west.
function PayloadExit takes integer pn returns nothing
    local integer loc = GetPlayerStartLocation(Player(pn-1))
    local real x = GetRectCenterX(gg_rct_CENTER)
    local real y = GetRectCenterY(gg_rct_CENTER)
    local real dx = GetStartLocationX(loc)-x
    local real dy = GetStartLocationY(loc)-y
    local real scale = RMaxBJ(RAbsBJ(dx)/(GetRectMaxX(gg_rct_CENTER)-x),RAbsBJ(dy)/(GetRectMaxY(gg_rct_CENTER)-y))
    if scale > 0. then
        set PayloadGoalX = x+dx/scale
        set PayloadGoalY = y+dy/scale
    endif
endfunction

function PayloadWalk takes nothing returns nothing
    local real dx = PayloadWalkX-GetUnitX(PayloadCart)
    local real dy = PayloadWalkY-GetUnitY(PayloadCart)
    local real distance = SquareRoot(dx*dx+dy*dy)
    local real step = PayloadSpeed*.05
    if distance <= step then
        call SetUnitX(PayloadCart,PayloadWalkX)
        call SetUnitY(PayloadCart,PayloadWalkY)
        call PauseTimer(PayloadWalkTimer)
        set PayloadWalking = false
        return
    endif
    call BlzSetUnitFacingEx(PayloadCart,Atan2(dy,dx)*bj_RADTODEG)
    call SetUnitX(PayloadCart,GetUnitX(PayloadCart)+step*dx/distance)
    call SetUnitY(PayloadCart,GetUnitY(PayloadCart)+step*dy/distance)
endfunction

function PayloadStop takes nothing returns nothing
    call PauseTimer(PayloadWalkTimer)
    set PayloadWalking = false
endfunction

function PayloadMove takes real x, real y returns boolean
    set PayloadWalkX = x
    set PayloadWalkY = y
    if IsUnitInRangeXY(PayloadCart,x,y,32.) then
        call PayloadStop()
        return true
    endif
    if not PayloadWalking then
        set PayloadWalking = true
        call TimerStart(PayloadWalkTimer,.05,true,function PayloadWalk)
    endif
    return false
endfunction

function PayloadControl takes nothing returns nothing
    local integer pn = 1
    local integer side
    local integer winner = 0
    local integer driver = 0
    local integer largest = 1
    local real weight
    local real totalHeroes = 0.
    local real lead
    local integer totalTroops = 0
    local unit u
    loop
        exitwhen pn > 12
        set PayloadRoster[pn] = 0
        set PayloadHeroes[pn] = 0.
        set PayloadTroops[pn] = 0
        set PayloadDriverHeroes[pn] = 0
        set PayloadDriverUnits[pn] = 0
        set pn = pn+1
    endloop
    set pn = 1
    loop
        exitwhen pn > 12
        if PayloadPlayer(pn) and udg_herO[pn] != null then
            set side = PayloadSide[pn]
            set PayloadRoster[side] = PayloadRoster[side]+1
            set largest = IMaxBJ(largest,PayloadRoster[side])
        endif
        set pn = pn+1
    endloop
    call GroupEnumUnitsInRange(PayloadNearby,GetUnitX(PayloadCart),GetUnitY(PayloadCart),PayloadRadius,null)
    loop
        set u = FirstOfGroup(PayloadNearby)
        exitwhen u == null
        call GroupRemoveUnit(PayloadNearby,u)
        set pn = GetPlayerId(GetOwningPlayer(u))+1
        if PayloadPlayer(pn) and GetWidgetLife(u) > .405 and not IsUnitHidden(u) and GetUnitAbilityLevel(u,'Aloc') == 0 then
            set side = PayloadSide[pn]
            if IsUnitType(u,UNIT_TYPE_HERO) and not IsUnitIllusion(u) then
                if PayloadVisible(u) then
                    set weight = 1.
                    if PayloadRoster[side] > 0 and largest > PayloadRoster[side] then
                        set weight = I2R(largest)/PayloadRoster[side]-.01
                    endif
                    set PayloadHeroes[side] = PayloadHeroes[side]+weight
                    set totalHeroes = totalHeroes+weight
                    set PayloadDriverHeroes[pn] = PayloadDriverHeroes[pn]+1
                endif
            elseif not IsUnitType(u,UNIT_TYPE_HERO) or PayloadVisible(u) then
                set PayloadTroops[side] = PayloadTroops[side]+1
                set totalTroops = totalTroops+1
                set PayloadDriverUnits[pn] = PayloadDriverUnits[pn]+1
            endif
        endif
    endloop
    set side = 1
    loop
        exitwhen side > 12
        set lead = 2.*PayloadHeroes[side]-totalHeroes
        if PayloadHeroes[side] > 0. and (lead > .001 or (RAbsBJ(lead) <= .001 and 2*PayloadTroops[side] > totalTroops)) then
            set winner = side
        endif
        set side = side+1
    endloop
    if winner == 0 then
        set PayloadClaim = 0
        set PayloadClaimTicks = 0
        if totalHeroes == 0. then
            call PayloadMove(PayloadStartX,PayloadStartY)
        else
            call PayloadStop()
        endif
        if PayloadDriver == 0 then
            call SetUnitColor(PayloadCart,PLAYER_COLOR_COAL)
        else
            call SetUnitColor(PayloadCart,GetPlayerColor(Player(PayloadDriver-1)))
        endif
        return
    endif
    set pn = 1
    loop
        exitwhen pn > 12
        if PayloadSide[pn] == winner and PayloadDriverHeroes[pn] > 0 then
            if driver == 0 or PayloadDriverHeroes[pn] > PayloadDriverHeroes[driver] or (PayloadDriverHeroes[pn] == PayloadDriverHeroes[driver] and PayloadDriverUnits[pn] > PayloadDriverUnits[driver]) then
                set driver = pn
            endif
        endif
        set pn = pn+1
    endloop
    call SetUnitColor(PayloadCart,GetPlayerColor(Player(driver-1)))
    if PayloadDriver != winner then
        call PayloadStop()
        if PayloadClaim != winner then
            set PayloadClaim = winner
            set PayloadClaimTicks = 0
        endif
        set PayloadClaimTicks = PayloadClaimTicks+1
        if PayloadClaimTicks < 4 then
            return
        endif
        set PayloadDriver = winner
        if PayloadDeliveries[winner] == PayloadThreshold-1 then
            call PayloadAnnounce(GetPlayerName(Player(driver-1))+"'s side is one delivery away from a base barrage!")
        endif
    endif
    set PayloadClaim = 0
    set PayloadClaimTicks = 0
    call PayloadExit(driver)
    if PayloadMove(PayloadGoalX,PayloadGoalY) then
        call PayloadDeliver(driver)
    endif
endfunction

function PayloadTick takes nothing returns nothing
    if PayloadWait > 0 then
        set PayloadWait = PayloadWait-1
    else
        call PayloadControl()
        if PayloadCart == null then
            call TimerStart(PayloadClock,180.,false,null)
            call TimerDialogDisplay(PayloadCountdown,true)
            call PauseTimer(GetExpiredTimer())
        endif
    endif
endfunction

function PayloadSpawn takes nothing returns nothing
    local integer dir = GetRandomInt(0,3)
    local integer loc
    set PayloadStartX = GetRectCenterX(gg_rct_MAP_CENTER)
    set PayloadStartY = GetRectCenterY(gg_rct_MAP_CENTER)
    if PayloadLastDriver > 0 then
        set loc = GetPlayerStartLocation(Player(PayloadLastDriver-1))
        if GetRandomInt(0,1) == 0 then
            if GetStartLocationX(loc) < PayloadStartX then
                set dir = 0
            else
                set dir = 1
            endif
        elseif GetStartLocationY(loc) < PayloadStartY then
            set dir = 2
        else
            set dir = 3
        endif
    endif
    if dir == 0 then
        set PayloadStartX = PayloadStartX+300.
    elseif dir == 1 then
        set PayloadStartX = PayloadStartX-300.
    elseif dir == 2 then
        set PayloadStartY = PayloadStartY+300.
    else
        set PayloadStartY = PayloadStartY-300.
    endif
    set PayloadLevel = PayloadLevel+1
    set PayloadDriver = 0
    set PayloadClaim = 0
    set PayloadClaimTicks = 0
    set PayloadCart = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE),'eilw',PayloadStartX,PayloadStartY,270.)
    call SetUnitInvulnerable(PayloadCart,true)
    call SetUnitPathing(PayloadCart,false)
    call BlzPauseUnitEx(PayloadCart,true)
    call SetUnitX(PayloadCart,PayloadStartX)
    call SetUnitY(PayloadCart,PayloadStartY)
    call SetUnitScale(PayloadCart,1.75,1.75,1.75)
    call BlzSetUnitName(PayloadCart,"Payload")
    call SetUnitColor(PayloadCart,PLAYER_COLOR_COAL)
    set PayloadIcon = CreateMinimapIconOnUnit(PayloadCart,255,255,255,"UI\\Minimap\\MinimapIconGold.blp",FOG_OF_WAR_MASKED)
    call PingMinimap(PayloadStartX,PayloadStartY,4.)
    call PayloadAnnounce("Escort the cart to your middle exit. Heroes visible to an opponent within 800 count first, troops break ties.")
    set PayloadWait = 20
    call TimerDialogDisplay(PayloadCountdown,false)
    call TimerStart(PayloadControlTimer,PayloadStep,true,function PayloadTick)
endfunction

function PayloadSetupSides takes nothing returns nothing
    local integer pn = 1
    local integer ally
    local integer sides = 0
    loop
        exitwhen pn > 12
        if PayloadPlayer(pn) then
            set ally = 1
            loop
                exitwhen ally == pn or (PayloadSide[ally] != 0 and IsPlayerAlly(Player(pn-1),Player(ally-1)) and IsPlayerAlly(Player(ally-1),Player(pn-1)))
                set ally = ally+1
            endloop
            if ally == pn then
                set PayloadSide[pn] = pn
                set sides = sides+1
            else
                set PayloadSide[pn] = PayloadSide[ally]
            endif
        endif
        set pn = pn+1
    endloop
    set pn = 1
    loop
        exitwhen pn > 12
        set ally = 1
        loop
            exitwhen ally > 12
            if PayloadPlayer(ally) and PayloadSide[ally] != PayloadSide[pn] then
                set PayloadEnemyBases[pn] = PayloadEnemyBases[pn]+1
            endif
            set ally = ally+1
        endloop
        set pn = pn+1
    endloop
    if PAYLOAD_FFA then
        set PayloadThreshold = 3
    elseif sides == 2 then
        set PayloadThreshold = 6
    endif
endfunction

function PayloadNextCart takes nothing returns nothing
    if PayloadLevel == 0 then
        call PayloadSetupSides()
    endif
    call PayloadSpawn()
endfunction

function PayloadInit takes nothing returns nothing
    local trigger spawned
    if PayloadClock != null then
        return
    endif
    set PayloadNearby = CreateGroup()
    set PayloadClock = CreateTimer()
    set PayloadControlTimer = CreateTimer()
    set PayloadWalkTimer = CreateTimer()
    set PayloadCountdown = CreateTimerDialog(PayloadClock)
    call TimerDialogSetTitle(PayloadCountdown,"Next Payload")
    set spawned = CreateTrigger()
    call TriggerRegisterTimerExpireEvent(spawned,PayloadClock)
    call TriggerAddAction(spawned,function PayloadNextCart)
    call TimerStart(PayloadClock,300.,false,null)
    call TimerDialogDisplay(PayloadCountdown,true)
    set spawned = null
endfunction
