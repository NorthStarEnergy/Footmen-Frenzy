function BJWatchActive takes integer host returns boolean
    return host > 0 and PK_Eligible(host-1) and not CAS_ended and BJ_phase[host] >= 1 and (BJ_phase[host] <= 3 or (BJ_phase[host] == 4 and BJ_clock[host] > 0))
endfunction

function BJWatchRecord takes integer host, string action returns nothing
    set BJWatchOlder[host] = BJWatchPrevious[host]
    set BJWatchPrevious[host] = BJWatchLast[host]
    set BJWatchLast[host] = action
endfunction

function BJWatchAction takes integer s, integer hand, integer action returns nothing
    local string detail
    if action == 1 then
        set detail = "Hit"
    elseif action == 2 then
        set detail = "Stand"
    elseif action == 3 then
        set detail = "Double"
    else
        set detail = "Split"
    endif
    if BJ_split[hand] and action != 4 then
        set detail = detail+" (hand "+I2S(ModuloInteger(hand,2)+1)+")"
    endif
    call BJWatchRecord(s,detail)
endfunction
