"""Build private blackjack and its read-only table view on the verified admin casino maps."""
import argparse
from pathlib import Path
import re
import sys

FEATURE = Path(__file__).resolve().parent
sys.path.insert(0,str(FEATURE.parent/"admin-casino"))
from prepare import ROOT, once, stage

PARENTS = {
    "799x": ("3265bf36caf4b38e9deca85942ccbc0f46bb75c28cb00a196aba2e059c18cce3","Reforged Footmen Frenzy v7.9.9X-rc49 Blackjack Tables"),
    "solo": ("dbb04f22f42b322bb2820ba549b873d36dfb65afe8d8011830b741a956aa2406","Solo Foots 1.8-RC20 Blackjack Tables"),
    "ffa": ("c6acab8d2c43e93380d73efb3c9e47d4374395cf571367c4f6b46f8058cf2cac","FFA Foots v89 Blackjack Tables"),
}


def section(text, start, end, new):
    a = text.index(start)
    b = text.index(end,a)
    return text[:a]+new+text[b:]


def function(text, name, change):
    pattern = r"(?ms)^function "+name+r" takes .*?^endfunction"
    text,n = re.subn(pattern,lambda m:change(m[0]),text)
    if n != 1:
        raise ValueError(name)
    return text


def globals_patch(text, project):
    text, tail = text.split("\nendglobals",1)
    if project == "799x":
        text = re.sub(r"(?m)^[ \t]*(?:integer|boolean|string) (?:array )?(?:BJ_\w+|HouseBlackjack)\b[^\n]*\n","",text)
        text = text.replace("HouseBJ_","BJ_")
    new = """    integer array BJWatchHost
    integer array BJWatchPage
    framehandle array BJWatchEye
    framehandle array BJWatchHistory
    string array BJWatchLast
    string array BJWatchPrevious
    string array BJWatchOlder
"""
    return once(text,"    integer CasinoWalletRetries",new+"    integer CasinoWalletRetries")+"\nendglobals"+tail


def private_tables(text, project):
    if project == "799x":
        # Retain the heads-up house shoe and the two common card-value functions.
        names = re.findall(r"(?m)^function (BJ_\w+) takes",text)
        for name in names:
            if name not in {"BJ_Payout","BJ_Value","BJ_CardStart"}:
                text = function(text,name,lambda _: "")
        text = function(text,"CAS_BlackjackView",lambda _: "")
        text = section(text,"    elseif id == 58 and CAS_view[s] == 1 then","    elseif id == 59","")
        text = section(text,'        if HouseBlackjack[s] then\n            call HouseBlackjackView(s)',
                       "    elseif CAS_view[s] == 2 then","        call CAS_BlackjackView(s)\n")
        text = section(text,"        if HouseBlackjack[s] then\n            call HouseBJ_Wager(s)",
                       "    elseif id >= 20","""        call HouseBJ_Wager(s)
    elseif id >= 12 and id <= 15 then
        call HouseBJ_Action(s,id-11)
""")
        text = once(text,"    call BJ_Tick()\n","")
        text = once(text,"    if BJ_phase[0] >= 1 and BJ_phase[0] <= 3 then\n        call BJ_Finish(0,true)\n    endif\n","")
        text = re.sub(r"(?m)^    call (?:CAS_Button\(s,58,|BlzFrameSetVisible\(CAS_button\[s\*64\+58\],)[^\n]*\n","",text)
        text = once(text,"    set CAS_amount[s] = 50","""    set HouseBJ_table[s] = s
    set HouseBJ_seat[s] = s*6
    set HouseBJ_owner[s*6] = s
    set HouseBJ_owner[s*6+1] = -1
    set HouseBJ_owner[s*6+2] = -1
    call HouseBJ_Shuffle(s)
    set CAS_amount[s] = 50""")
        text = text.replace("HouseBJ_","BJ_").replace("HouseBlackjackView","CAS_BlackjackView")
        text = text.replace("BJ_bet[(s-1)*2]+BJ_bet[(s-1)*2+1]", "BJ_bet[BJ_seat[s]*2]+BJ_bet[BJ_seat[s]*2+1]")
        text = once(text,"One shared dealer. Bet 10-100g before the deal / 2-8 decks by attendance","Private dealer. Bet 10-100g before the deal / 2 decks")
    else:
        text = function(text,"BJ_Move",lambda _: "")
        text = once(text,"    elseif id == 16 then\n        call BJ_Move(s,BJ_table[s] != 0)\n","")
        if project == "solo":
            text = once(text,"""            if BJ_table[s] == 0 and BJ_owner[BJ_seat[s]] == s then
                if BJ_bet[BJ_seat[s]*2] == 0 or BJ_state[BJ_seat[s]*2] == 5 then
                    call BJ_Move(s,false)
                endif
            endif
""","")
    text = once(text,"    call BJ_Shuffle(0)\n","")
    text = function(text,"BJ_Tick",lambda f: f.replace("local integer t = 0","local integer t = 1"))
    return text


def make_view(f):
    f = once(f,"CAS_BlackjackView takes integer s returns","CAS_BlackjackView takes integer s, integer host returns")
    f = f.replace("BJ_table[s]","BJ_table[host]").replace("BJ_seat[s]","BJ_seat[host]")
    f = f.replace("    local integer j\n    local integer own\n","")
    f = once(f,'    local string mode = "SOLO + BOTS"','''    local boolean ownTable = host == s
    local boolean betting = ownTable and not CAS_ended and (BJ_phase[t] == 0 or BJ_phase[t] == 4)
    local string history = BJWatchOlder[host]''')
    f = section(f,"    if t == 0 then","    if BJ_phase[t] == 1 then","""    if not ownTable then
        set first = SubString(CAS_Name(host),0,16)
    endif
""")
    f = once(f,'        if turn then\n            set phase = "YOUR TURN', '        if turn and ownTable then\n            set phase = "YOUR TURN')
    f = section(f,"    call BlzFrameSetText(CAS_content[b],mode","    call BlzFrameSetText(CAS_content[b+1],phase)","")
    f = section(f,"    call BlzFrameSetText(CAS_content[b+4]","    loop\n","")
    f = section(f,"        set own = BJ_owner[t*6+i]","        set i = i+1\n","")
    f = section(f,"    if BJ_count[h] > 6", "    call BlzFrameSetVisible(CAS_chip[s],true)","""    if BJ_count[h] > 6 or BJ_count[h+1] > 6 or BJ_dealerCount[t] > 6 then
        call BlzFrameSetText(CAS_content[b+4],"First 6 cards shown")
    elseif BJ_phase[t] >= 2 then
        call BlzFrameSetText(CAS_content[b+4],"Bots   "+BJ_SeatTotal(h+2)+" / "+BJ_SeatTotal(h+4))
    else
        call BlzFrameSetText(CAS_content[b+4],"Private table + 2 bots")
    endif
    call BlzFrameSetVisible(CAS_content[b+4],true)
""")
    f = once(f,"    call PK_ChipArt(CAS_chip[s],BJ_bet[h]+BJ_bet[h+1])","""    if betting then
        call PK_ChipArt(CAS_chip[s],CAS_amount[s])
    else
        call PK_ChipArt(CAS_chip[s],BJ_bet[h]+BJ_bet[h+1])
    endif""")
    start = f.index("    call CAS_ShowButton(s,11,")
    end = f.index("    call CAS_ShowButton(s,15,",start)
    end = f.index("\n",end)
    actions = f[start:end]
    f = f[:start]+"""    if betting then
        call BlzFrameSetText(BJ_wagerLabel[s],"NEXT BET   "+CUI_Value(I2S(CAS_amount[s])+"g"))
    else
        call BlzFrameSetText(BJ_wagerLabel[s],"WAGER   "+CUI_Value(I2S(BJ_bet[h]+BJ_bet[h+1])+"g"))
    endif
    set i = 6
    loop
        exitwhen i > 10
        call BlzFrameSetVisible(CAS_button[s*64+i],betting)
        set i = i+1
    endloop
"""+actions+"""
    call BlzFrameSetVisible(CAS_button[s*64+11],betting)
    set i = 12
    loop
        exitwhen i > 15
        call BlzFrameSetVisible(CAS_button[s*64+i],ownTable and turn)
        set i = i+1
    endloop
    if BJWatchPrevious[host] != "" then
        if history != "" then
            set history = history+"  >  "
        endif
        set history = history+BJWatchPrevious[host]
    endif
    if BJWatchLast[host] != "" then
        if history != "" then
            set history = history+"  >  "
        endif
        set history = history+BJWatchLast[host]
    endif
    call BlzFrameSetText(BJWatchHistory[s],history)
    call BlzFrameSetVisible(BJWatchHistory[s],not betting and (not ownTable or not turn))
endfunction"""
    return f


def ui(text, project):
    text = function(text,"CAS_BlackjackView",make_view)
    text = once(text,"function CAS_BlackjackView takes",(FEATURE/"list.j").read_text().strip()+"\n\nfunction CAS_BlackjackView takes")
    # Stake controls occupy only the width of the felt under the player's cards.
    text = once(text,"0.025+I2R(i-6)*0.085,-0.408","0.216+I2R(i-6)*0.093,-0.402")
    text = once(text,"0.080,0.037","0.087,0.037")
    text = once(text,"CAS_Label(s,0.025,0.364,0.185,0.040,1.60)","CAS_Label(s,0.258,0.359,0.228,0.040,1.60)")
    text = once(text,'0.455,0.408,0.220,"Place bet"','0.490,0.355,0.185,"Place bet"')
    text = once(text,"s*64+11],0.220,0.037","s*64+11],0.185,0.039")
    for i,label in enumerate(("Hit","Stand","Double","Split")):
        text,n = re.subn(rf'CAS_Button\(s,{i+12},click,[^\n]*"{label}"\)',f'CAS_Button(s,{i+12},click,{0.216+i*0.116:.3f},0.402,0.109,"{label}")',text)
        assert n == 1
    text = once(text,'0.032,0.321,0.060,0.025)', '0.216,0.363,0.038,0.021)')
    text = once(text,"0.032,0.179+I2R(i)*0.019,0.123,0.018,0.90","0.025,0.174+I2R(i)*0.039,0.130,0.037,0.98")
    text = once(text,"0.032,0.300,0.174,0.019,0.88","0.025,0.414,0.170,0.033,0.94")
    text = once(text, "    set CAS_footer[s] = CAS_Label", """    set BJWatchHistory[s] = CAS_Label(s,0.216,0.399,0.459,0.045,1.08)
    call BlzFrameSetVisible(BJWatchHistory[s],false)
    set CAS_footer[s] = CAS_Label""")
    text,n = re.subn(r'    call CAS_Button\(s,16,click,[^\n]*',r'''    call CAS_Button(s,16,click,0.025,0.336,0.167,"More games")
    call CAS_Button(s,61,click,0.025,0.372,0.167,"My table")
    call BlzFrameSetVisible(CAS_button[s*64+16],false)
    call BlzFrameSetVisible(CAS_button[s*64+61],false)
    set i = 1
    loop
        exitwhen i > 24
        if i != s and GetPlayerSlotState(Player(i-1)) == PLAYER_SLOT_STATE_PLAYING then
            set eye = CUI_Create(CAS_root[s],s*25+i,0.159,-0.174,0.034,0.034,"",0)
            set BJWatchEye[s*25+i] = eye
            set icon = BlzCreateFrameByType("BACKDROP","BlackjackWatchIcon",eye,"",s*25+i)
            call BlzFrameSetAllPoints(icon,eye)
            call BlzFrameSetTexture(icon,"CasinoUI\\\\WatchEye.tga",0,true)
            call BlzFrameSetEnable(icon,false)
            call BlzFrameSetLevel(icon,66)
            call BlzTriggerRegisterFrameEvent(click,eye,FRAMEEVENT_CONTROL_CLICK)
            call BlzFrameSetVisible(eye,false)
        endif
        set i = i+1
    endloop
    set eye = null
    set icon = null
    set i = 0''',text)
    assert n == 1
    text = once(text,"function CAS_BuildPlayer takes integer s returns nothing\n","function CAS_BuildPlayer takes integer s returns nothing\n    local framehandle eye\n    local framehandle icon\n")
    # Selection belongs to the viewer. The frame carries a fixed host identity
    # even when another game closes and the roster is repaged.
    click = """    if CAS_view[s] == 1 then
        set target = 1
        loop
            exitwhen target > 24
            if f == BJWatchEye[s*25+target] and f != null then
                if target != s and BJWatchActive(target) then
                    set BJWatchHost[s] = target
                endif
                call CAS_Render(s)
                return
            endif
            set target = target+1
        endloop
        if id == 16 then
            set BJWatchPage[s] = BJWatchPage[s]+1
            call CAS_Render(s)
            return
        elseif id == 61 then
            set BJWatchHost[s] = 0
            call CAS_Render(s)
            return
        elseif BJWatchHost[s] != 0 and id >= 6 and id <= 15 then
            return
        endif
    endif
    if id >= 11 and id <= 15 and CAS_view[s] != 1 then
        return
    endif
    if id <= 5 or id == 57 or id == 59 then
        set BJWatchHost[s] = 0
    endif
"""
    text = function(text,"CAS_Click",lambda f:once(f,"    if id <= 3 then",click+"    if id <= 3 then"))
    text = function(text,"CasinoFromStats",lambda f:once(f,"    set CAS_view[s] = 1","    set BJWatchHost[s] = 0\n    set CAS_view[s] = 1"))
    text = function(text,"CAS_Chat",lambda f:once(f,'    if line == "-casino"','    if SubString(line,0,7) != "-stake " then\n        set BJWatchHost[s] = 0\n    elseif CAS_view[s] == 1 and BJWatchHost[s] != 0 then\n        return\n    endif\n    if line == "-casino"'))
    def render(f):
        f = once(f,"    local integer b = s*32","    local integer b = s*32\n    local integer host = s")
        f = once(f,"    call BlzFrameSetVisible(CAS_felt[s]", """    call BlzFrameSetVisible(BJWatchHistory[s],false)
    if BJWatchHost[s] != 0 then
        if CAS_view[s] == 1 and BJWatchActive(BJWatchHost[s]) then
            set host = BJWatchHost[s]
        else
            set BJWatchHost[s] = 0
        endif
    endif
    call BJWatchList(s)
    call BlzFrameSetVisible(CAS_felt[s]""")
        f = once(f,"        call CAS_BlackjackView(s)",'''        if host != s then
            set label = "Watching  "+SubString(CAS_Name(host),0,20)
        endif
        call CAS_BlackjackView(s,host)''')
        f = once(f,"    call BlzFrameSetText(CAS_footer[s],CAS_note[s])",'''    if host == s then
        call BlzFrameSetText(CAS_footer[s],CAS_note[s])
    elseif BJ_phase[host] == 4 then
        set label = BJ_result[BJ_seat[host]*2]
        if BJ_split[BJ_seat[host]*2] then
            set label = label+"  /  "+BJ_result[BJ_seat[host]*2+1]
        endif
        call BlzFrameSetText(CAS_footer[s],label)
    else
        call BlzFrameSetText(CAS_footer[s],"Round "+I2S(BJ_round[host])+"  /  Viewing "+CAS_Name(host))
    endif''')
        return f
    return function(text,"CAS_Render",render)


def runtime(text, project):
    text = private_tables(text,project)
    text = once(text,"function BJ_Wager takes",(FEATURE/"watch.j").read_text().strip()+"\n\nfunction BJ_Wager takes")
    text = function(text,"BJ_Wager",lambda f:once(f,"    set BJ_bet[h] = stake","""    set BJWatchOlder[s] = ""
    set BJWatchPrevious[s] = ""
    set BJWatchLast[s] = "Bet "+I2S(stake)+"g"
    set BJ_bet[h] = stake"""))
    text = function(text,"BJ_Action",lambda f:once(f,"    if BJ_error[t] then","    call BJWatchAction(s,h,action)\n    if BJ_error[t] then"))
    text = function(text,"BJ_Tick",lambda f:once(f,"                set BJ_state[h] = 2\n                call BJ_Next(t)","                call BJWatchRecord(s,\"Auto-stand\")\n                set BJ_state[h] = 2\n                call BJ_Next(t)"))
    return ui(text,project)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",choices=PARENTS)
    parser.add_argument("parent",type=Path)
    args = parser.parse_args()
    stage(args.project,args.parent,ROOT/"build/blackjack-watch",parents=PARENTS,patch_globals=globals_patch,
          patch_runtime=runtime,assets={r"CasinoUI\WatchEye.tga":FEATURE/"WatchEye.tga"})

