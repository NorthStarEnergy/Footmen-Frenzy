function AXPoolCommand takes nothing returns nothing
    local player p=GetTriggerPlayer()
    if FF_IsStandardPub() and (AXAuthorizedHost[GetPlayerId(p)] or udg_admin_level[GetPlayerId(p)+1]>=101 or (not FF_hostBotGame and p==udg_Host and GetPlayerController(p)==MAP_CONTROL_USER)) then
        set FFR4NoPool=true
        set udg_wmd[10]="|cff00ffffNo Pool:|r |cff00ff00On|r"
        call FFR4_LockPooling()
        call DisplayTextToForce(GetPlayersAll(),"Host enabled no pooling for this Pub game.")
    endif
    set p=null
endfunction
function AXPoolInit takes nothing returns nothing
    local trigger t=CreateTrigger()
    local integer i=0
    local string tag
    loop
        exitwhen i>=bj_MAX_PLAYER_SLOTS
        set tag=GetPlayerName(Player(i))
        set AXAuthorizedHost[i]=tag=="CoralShark#113567" or tag=="OhNaahs#1537" or tag=="LustyPuppy#1929"
        call TriggerRegisterPlayerChatEvent(t,Player(i),"-nopool",true)
        set i=i+1
    endloop
    call TriggerAddAction(t,function AXPoolCommand)
    set t=null
endfunction

