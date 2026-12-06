"""Retire mode-specific item and gold restrictions without changing the transfer ledger."""
import re
import struct


def gold(data):
    crlf=b'\r\n' in data
    s=data.decode().replace('\r\n','\n')
    before = set(re.findall(r'(?m)^function (\w+) takes', s))
    retired = {'AXPoolInit', 'AXPoolCommand', 'FFR4_LockPooling', 'FFPool_PubClosed', 'FFVote_ShowPubPool'}
    def cut(name):
        nonlocal s
        s=re.sub(r'(?ms)^function '+name+r' takes\b.*?^endfunction\s*?\n','',s)
    for name in retired:
        cut(name)
    s=re.sub(r'(?ms)^        if clicked == AXNoPoolButton then\n.*?^        elseif clicked == udg_dlg_btn_mode_01', '        if clicked == udg_dlg_btn_mode_01',s)
    s=re.sub(r'(?ms)^        if FFR4NoPool then\n.*?^        endif\n','',s)
    s=re.sub(r'(?m)^    if FF(?:Pool_PubClosed\(\)|R4NoPool)[^\n]* then\n        call FFR4_LockPooling\(\)\n    endif\n','',s)
    s=re.sub(r'(?ms)^function Trig_turn_trading_ON_Actions takes nothing returns nothing\n.*?^endfunction', 'function Trig_turn_trading_ON_Actions takes nothing returns nothing\n    // Trading is already available at game start.\nendfunction',s)
    s=re.sub(r'(?m)^    return .*FFR4NoPool.*udg_autopoool_allowed$', '    return udg_autopoool_allowed',s)
    s=re.sub(r'(?ms)^        // TRADE TIMER\n.*?(?=^        call DestroyTrigger\(GetTriggeringTrigger\(\)\))','',s)
    s=re.sub(r'(?ms)^    if \( Trig_MODE_new_Func017C\(\) \) then\n(?:(?!^    endif).)*?without Pooling.*?^    endif\n','',s)
    s=re.sub(r'(?m)^.*(?:boolean FFR4NoPool=|set FFR4NoPool=|AXNoPoolButton|AXAuthorizedHost|ExecuteFunc\("AXPoolInit"\)|call FFR4_LockPooling\(\)|// Pooling never opens|set udg_wmd\[10\]=.*No Pool:|call StartTimerBJ\(udg_timer_trading|        set udg_autopoool_allowed=|        call SetMapFlag\(MAP_LOCK_RESOURCE_TRADING|        set udg_t_trading=5\.00).*\n','',s)
    s=s.replace('    // START TIMERS\n','    // Ally transfers are available as soon as the match starts.\n    set udg_autopoool_allowed=true\n    call SetMapFlag(MAP_RESOURCE_TRADING_ALLIES_ONLY, true)\n    call SetMapFlag(MAP_LOCK_RESOURCE_TRADING, true)\n    // START TIMERS\n')
    s=s.replace('Pooling is disabled in this mode.', 'Pooling opens when the match starts.')
    s=re.sub(r'(?m)^    local integer doneStep=2\n    if FFVoteKind == 1 then\n        set doneStep=3\n    endif\n','',s).replace('FFVoteStep[i] < doneStep','FFVoteStep[i] < 2')
    s=re.sub(r'(?ms)^            if FFVotePoolChoice\[i\] == 1 then\n.*?^            endif\n','',s)
    s=re.sub(r'(?ms)(    if FFVoteKind == 1 then\n)        if FFVoteStep\[pn\] == 1 then\n.*?        elseif FFVoteStep\[pn\] == 2 then',r'\1        if FFVoteStep[pn] == 1 then',s)
    s=re.sub(r'(?m)^.*(?:integer array FFVotePoolChoice|set FFVotePoolChoice\[i\]=|local integer (?:noPoolVotes|poolVotes)=).*\n','',s)
    s=s.replace('set FFVoteStep[pn]=3','set FFVoteStep[pn]=2').replace('call FFVote_ShowPubPool(i)','call FFVote_ShowPubHero(i)')
    if set(re.findall(r'(?m)^function (\w+) takes', s)) != before - retired:
        raise ValueError('Conversion changed an unrelated function')
    assert not re.search(r'FFR4NoPool|FFPool_PubClosed|FFR4_LockPooling|AXNoPool|FFVotePoolChoice|noPoolVotes',s)
    if 'function Trig_Start_game_Actions ' in s:
        assert s.count('set udg_autopoool_allowed=true')==1 and 'not IsPlayerAlly(target, sender)' in s
    return s.replace('\n','\r\n' if crlf else '\n').encode()


def gold_editor(w):
    if w[:8] != struct.pack('<II', 0x80000004, 1):
        raise ValueError('Unexpected custom trigger version')
    i=w.index(b'\0',8)+1
    out=w[:i]
    while i<len(w):
        n,=struct.unpack_from('<I',w,i)
        if i + 4 + n > len(w):
            raise ValueError('Truncated custom trigger record')
        row=gold(w[i+4:i+4+n])
        out+=struct.pack('<I',len(row))+row
        i+=4+n
    return out
