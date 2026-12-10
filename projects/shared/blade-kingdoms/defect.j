function SKWarningDone takes nothing returns nothing
    local timer t=GetExpiredTimer()
    local integer pn=LoadInteger(BladeState,GetHandleId(t),0)
    set SKWarning[pn]=null
    call FlushChildHashtable(BladeState,GetHandleId(t))
    call DestroyTimer(t)
    if SKCanDefect(pn) and SKKing[pn]==SKWarningKing[pn] then
        call SKFinishDefection(pn)
    else
        call DisplayTextToForce(udg_all_players,"Defection cancelled: the kingdom changed.")
    endif
    set t=null
endfunction

function SKDefect takes integer pn returns nothing
    if not SKCanDefect(pn) then
        return
    endif
    set SKWarningKing[pn]=SKKing[pn]
    set SKWarning[pn]=CreateTimer()
    call SaveInteger(BladeState,GetHandleId(SKWarning[pn]),0,pn)
    call PlaySoundBJ(gg_snd_TheHornOfCenarius)
    call DisplayTimedTextToForce(udg_all_players,10.,"WARNING: "+GetPlayerName(Player(pn-1))+" is defecting in 10 seconds!")
    call TimerStart(SKWarning[pn],10.,false,function SKWarningDone)
endfunction
