"""Apply RC6 gold timing to the unbound-items 799X script and World Editor records."""
import struct


def transform(payload):
    crlf = b'\r\n' in payload
    s = payload.decode().replace('\r\n', '\n')
    def replace(old, new):
        nonlocal s
        if old in s:
            if s.count(old) != 1:
                raise ValueError('Ambiguous patch at ' + old[:80])
            s = s.replace(old, new)
    replace('boolean FFR4Pro=false', 'boolean FFR4Pro=false\nboolean FFPoolBotLock=false')
    replace('    // Ally transfers are available as soon as the match starts.\n    set udg_autopoool_allowed=true\n    call SetMapFlag(MAP_RESOURCE_TRADING_ALLIES_ONLY, true)\n    call SetMapFlag(MAP_LOCK_RESOURCE_TRADING, true)', '''    call SetMapFlag(MAP_RESOURCE_TRADING_ALLIES_ONLY, true)
    if udg_mode_pub and not FFR4Pro and not udg_mode_promode and not udg_mode_inhouse and not udg_mode_debugmode then
        set udg_autopoool_allowed=false
        call SetMapFlag(MAP_LOCK_RESOURCE_TRADING, true)
        set udg_t_trading=230.00
        call StartTimerBJ(udg_timer_trading, false, udg_t_trading)
        if not FFPoolBotLock then
            call CreateTimerDialogBJ(udg_timer_trading, "Ally gold unlock")
            set udg_timer_window_trading=GetLastCreatedTimerDialogBJ()
        endif
    else
        set FFPoolBotLock=false
        set udg_autopoool_allowed=true
        call SetMapFlag(MAP_LOCK_RESOURCE_TRADING, false)
    endif''')
    replace('    // Trading is already available at game start.', '''    if udg_timer_window_trading != null then
        call TimerDialogDisplayBJ(false, udg_timer_window_trading)
    endif
    if not FFPoolBotLock then
        set udg_autopoool_allowed=true
        call SetMapFlag(MAP_LOCK_RESOURCE_TRADING, false)
        call DisplayTextToForce(udg_all_players, "Allied gold sharing is now open.")
    endif''')
    replace('function InitTrig_turn_trading_ON takes nothing returns nothing\n', '''// Capture the original host account slots at initialization, before display names change.
function FFPool_BotCommand takes nothing returns nothing
    if not FFPoolBotLock and not udg_autopoool_allowed then
        set FFPoolBotLock=true
        if udg_timer_window_trading != null then
            call TimerDialogDisplayBJ(false, udg_timer_window_trading)
        endif
        call DisplayTextToForce(GetPlayersAll(), "League bot: gold sharing is off for this Public game. Items remain shareable.")
    endif
endfunction

function InitTrig_turn_trading_ON takes nothing returns nothing
    local trigger cmd=CreateTrigger()
    local integer i=0
    local player p
    local string tag
    call SetMapFlag(MAP_RESOURCE_TRADING_ALLIES_ONLY, true)
    call SetMapFlag(MAP_LOCK_RESOURCE_TRADING, true)
    loop
        exitwhen i >= bj_MAX_PLAYER_SLOTS
        set p=Player(i)
        set tag=GetPlayerName(p)
        if SubString(tag, 0, 5) == "(EFL)" then
            set tag=SubString(tag, 5, StringLength(tag))
        endif
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(p) == MAP_CONTROL_USER and (tag == "CoralShark#113567" or tag == "OhNaahs#1537" or tag == "LustyPuppy#1929") then
            call TriggerRegisterPlayerChatEvent(cmd, p, "-nopool", true)
        endif
        set i=i+1
    endloop
    call TriggerAddAction(cmd, function FFPool_BotCommand)
    set cmd=null
    set p=null
''')
    replace('function FFR4_PoolingAllowed takes nothing returns boolean','''function FFPool_ClosedMessage takes nothing returns string
    if FFPoolBotLock then
        return "The league bot disabled gold sharing for this Public game."
    endif
    return "Public gold sharing opens 3:50 after match start."
endfunction

function FFR4_PoolingAllowed takes nothing returns boolean''')
    s=s.replace('"Pooling opens when the match starts."', 'FFPool_ClosedMessage()')
    if 'function Trig_Start_game_Actions ' in s:
        assert 'set udg_t_trading=230.00' in s and 'function FFPool_BotCommand ' in s and 'PBI_' not in s
    return s.replace('\n','\r\n' if crlf else '\n').encode()


def editor(w):
    if w[:8]!=struct.pack('<II',0x80000004,1):
        raise ValueError('Unknown WCT version')
    i=w.index(b'\0',8)+1
    result=w[:i]
    while i<len(w):
        n,=struct.unpack_from('<I',w,i)
        if i+4+n>len(w):raise ValueError('Truncated WCT')
        row=transform(w[i+4:i+4+n]);result+=struct.pack('<I',len(row))+row;i+=4+n
    return result
