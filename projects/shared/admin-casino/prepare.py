"""Stage admin casino tests on the complete, verified Draft Portraits maps."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from map_archive import Archive

PARENTS = {
    "799x": ("1c6c3e0c9f76d601089ab7dd055f0e5ff4a5f7bac2a073a7e428c309588e4d7d", "Reforged Footmen Frenzy v7.9.9X-rc48 Admin Casino"),
    "solo": ("a690758f9db9b751a4e208198a9cbda346cb935797b27f6d3361cd5879bedee4", "Solo Foots 1.8-RC19 Admin Casino"),
    "ffa": ("789ddccd01708f41224af46e754489562bebcfda771553789faca0eb03ffa7f6", "FFA Foots v88 Admin Casino"),
}


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected one {old[:100]!r}, got {text.count(old)}")
    return text.replace(old, new)


def declarations(text, project):
    new = "    integer CasinoWalletRetries = 0\n"
    if project != "ffa":
        new += "    framehandle array PK_Lower\n    framehandle array PK_Higher\n"
    if project != "solo":
        new += "    integer array HouseStake\n    framehandle array HouseLower\n    framehandle array HouseHigher\n"
    if project != "799x":
        new += "    framehandle CasinoMenuButton = null\n"
    if project == "ffa":
        new += "    framehandle array BJ_wagerLabel\n"
    return once(text, "endglobals", new + "endglobals") if text.count("endglobals") == 1 else text.replace("\nendglobals", "\n"+new+"endglobals", 1)


def access(text, project):
    # This function precedes the menu, wallet and casino components in all builds.
    anchor = "function DPS_Create takes"
    helper = """function CasinoAdmin takes integer s returns boolean
    return s >= 1 and s <= 24 and udg_admin_level[s] >= 90
endfunction

"""
    if project == "799x":
        anchor = "function CAS_User takes"
    text = once(text, anchor, helper+anchor)
    if project == "ffa":
        text = once(text, "function PK_Eligible takes integer p returns boolean\n    return ",
                    "function PK_Eligible takes integer p returns boolean\n    return CasinoAdmin(p+1) and ")
        text = once(text, "function CAS_User takes integer s returns boolean\n    return ",
                    "function CAS_User takes integer s returns boolean\n    return CasinoAdmin(s) and ")
        text = once(text, "if CAS_User(CAS_buildSlot) then",
                    "if GetPlayerSlotState(Player(CAS_buildSlot-1)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(CAS_buildSlot-1)) == MAP_CONTROL_USER then")
        text = once(text, "    local integer s = CasinoLauncherSlot\n",
                    "    local integer s = CasinoLauncherSlot\n    if not PK_Eligible(s-1) then\n        return\n    endif\n")
        text = once(text, '    local integer id = 1\n    if line == "-accept"', '    local integer id = 1\n    if not CasinoAdmin(s) then\n        return\n    endif\n    if line == "-accept"')
        text = once(text, "function PK_Init takes nothing returns nothing\n", "function PK_Init takes nothing returns nothing\n    set PK_Seed = GetRandomInt(1,2147483646)\n")
        anchor = "function PK_Random takes"
        announce = """function CAS_Announce takes string msg returns nothing
    local integer p = 0
    loop
        exitwhen p >= 24
        if PK_Eligible(p) then
            call DisplayTimedTextToPlayer(Player(p),0,0,10,msg)
        endif
        set p = p+1
    endloop
endfunction

"""
        text = once(text, anchor, announce+anchor)
        for lead in ['10,"|cffe7cb88BETTING LAST', '10,"|cffe7cb88MATCH BETTING']:
            text = once(text, "DisplayTimedTextToForce(GetPlayersAll(),"+lead, "CAS_Announce("+lead.split(",",1)[1])
    else:
        text = once(text, "    return CAS_User(p+1)", "    return CasinoAdmin(p+1) and CAS_User(p+1)")
        text = once(text, "    if not CAS_User(s) then", "    if not PK_Eligible(s-1) then")
    text = once(text,'DisplayTimedTextToForce(GetPlayersAll(),8,"|cffe7cb88"+MK_Title','CAS_Announce("|cffe7cb88"+MK_Title')
    text = once(text, "return slot >= 1 and slot <= 24 and CAS_ready[slot]", "return CasinoAdmin(slot) and CAS_ready[slot]")
    if project == "799x":
        text, count = re.subn(r"BlzFrameSetVisible\(CatalogCasino, *(true|CatalogKind == 0)\)",
                              lambda m: "BlzFrameSetVisible(CatalogCasino,CasinoAdmin(GetPlayerId(GetLocalPlayer())+1)"
                              + (" and CatalogKind == 0" if m[1] != "true" else "") + ")", text)
        assert count == 4
    else:
        text = once(text, '    call BlzFrameSetText(f,"Casino")', '''    set CasinoMenuButton = f
    call BlzFrameSetVisible(f,CasinoAdmin(GetPlayerId(GetLocalPlayer())+1))
    call BlzFrameSetText(f,"Casino")''')
    anchor = "function CAS_Tick takes nothing returns nothing\n    local integer s = 1\n    local integer id = 1\n"
    refresh = """    local integer clientSlot = GetPlayerId(GetLocalPlayer())+1
    if CasinoAdmin(clientSlot) and not CAS_ready[clientSlot] and WalletBalance >= 0 and CasinoWalletRetries < 5 and ModuloInteger(CAS_seconds,5) == 0 then
        set CasinoWalletRetries = CasinoWalletRetries+1
        call WalletBroadcast()
    endif
"""
    if project != "799x":
        refresh += """    if CasinoMenuButton != null then
        call BlzFrameSetVisible(CasinoMenuButton,CasinoAdmin(clientSlot))
    endif
"""
    return once(text, anchor, anchor+refresh)


def table_poker(text, project):
    # The primary join button submits the synchronized selection, independently of
    # edit-box focus. Enter still applies an exact buy-in or an in-hand raise.
    solo = project == "solo"
    size = "PK_Default[v]"
    anchor = "    elseif f == PK_Next[v] then"
    text = once(text, anchor, """    elseif f == PK_Lower[v] or f == PK_Higher[v] then
        if f == PK_Lower[v] then
            call PK_Submit(v,"b",I2S(IMaxBJ(100,PK_Default[v]-100)))
        else
            call PK_Submit(v,"b",I2S(IMinBJ(1500,PK_Default[v]+100)))
        endif
        return
""" + anchor)
    anchor = '    if action != "" and GetLocalPlayer() == Player(v) then'
    text = once(text, anchor, '    if action == "j" or action == "p" then\n        call PK_Submit(v,action,I2S(PK_Default[v]))\n        return\n    endif\n'+anchor)
    anchor = "            set PK_Fold[p] = PK_Button"
    text = once(text, anchor, """            set PK_Lower[p] = PK_Button(p,click,0.454,-0.149,0.105,"-100g")
            set PK_Higher[p] = PK_Button(p,click,0.565,-0.149,0.110,"+100g")
"""+anchor)
    anchor = "    call BlzFrameSetText(PK_Text[v],note)"
    choosing = "not seated and not CAS_ended"+(" and not waiting" if solo else "")
    text = once(text, anchor, f"""    call BlzFrameSetVisible(PK_Lower[v],{choosing})
    call BlzFrameSetVisible(PK_Higher[v],{choosing})
    call CUI_Paint(PK_Lower[v],0,{size} > 100)
    call CUI_Paint(PK_Higher[v],0,{size} < 1500)
    if {choosing} then
        if not CAS_ready[v+1] then
            set note = "Waiting for your wallet to load."
        elseif CAS_gold[v+1] < {size} then
            set note = "Buy-in "+I2S({size})+"g / wallet "+I2S(CAS_gold[v+1])+"g. Choose a funded amount."
        endif
    endif
"""+anchor)
    text = text.replace('"Buy-in  /  100 to 1,500g"', '"Exact buy-in (press Enter)"')
    if solo:
        text = once(text,'call CUI_Text(PK_Next[v],"Find player")','call CUI_Text(PK_Next[v],"Find player "+I2S(PK_Default[v])+"g")')
        text = once(text,'call CUI_Text(PK_Alternate[v],"Practice")','call CUI_Text(PK_Alternate[v],"Practice "+I2S(PK_Default[v])+"g")')
        text = once(text,'call CUI_Paint(PK_Alternate[v],0,not CAS_ended and CAS_ready[v+1])',
                    'call CUI_Paint(PK_Alternate[v],0,not CAS_ended and (seated or waiting or (CAS_ready[v+1] and CAS_gold[v+1] >= PK_Default[v])))')
        return once(text,'call CUI_Paint(PK_Next[v],4,not CAS_ended and CAS_ready[v+1])',
                    'call CUI_Paint(PK_Next[v],4,not CAS_ended and CAS_ready[v+1] and CAS_gold[v+1] >= PK_Default[v])')
    text = once(text,'set status = "Waiting for another player"','set status = "Waiting for second admin"\n        set note = "Solo test: cash out, then open Blackjack > House poker."')
    return once(text,'call CUI_Paint(PK_Next[v],4,CAS_ready[v+1])',
                'call CUI_Text(PK_Next[v],"Buy in "+I2S(PK_Default[v])+"g")\n    call CUI_Paint(PK_Next[v],4,CAS_ready[v+1] and CAS_gold[v+1] >= PK_Default[v])')


def house_poker(text, project):
    prefix = "HousePK_" if project == "799x" else "PK_"
    def transform(name, change):
        nonlocal text
        match = re.search(r"(?ms)^function "+prefix+name+r" takes .*?^endfunction", text)
        text = text[:match.start()] + change(match[0]) + text[match.end():]
    transform("Deal",lambda fn: fn.replace("CAS_amount[p+1]","HouseStake[p]"))
    anchor = "set "+prefix+"Hide[p] = "+prefix+"Button"
    indent = "        " if project == "799x" else "            "
    text = once(text, indent+anchor, indent+"set HouseStake[p] = 100\n"+indent+'set HouseLower[p] = '+prefix+'Button(p,click,0.454,-0.107,0.104,"-10g")\n'+indent+'set HouseHigher[p] = '+prefix+'Button(p,click,0.563,-0.107,0.112,"+10g")\n'+indent+anchor)
    transform("Click",lambda fn: once(fn,"    elseif clicked == NS_Selector",f"""    elseif clicked == HouseLower[p] and {prefix}Turn[p] == -1 then
        set HouseStake[p] = IMaxBJ(10,HouseStake[p]-10)
    elseif clicked == HouseHigher[p] and {prefix}Turn[p] == -1 then
        set HouseStake[p] = IMinBJ(300,HouseStake[p]+10)
    elseif clicked == NS_Selector"""))
    anchor = '    call CUI_Text('+prefix+'Next[p],"Deal "+I2S(CAS_amount[p+1])+"g")'
    text = once(text,anchor,f'''    call BlzFrameSetVisible(HouseLower[p],{prefix}Turn[p] == -1 and not CAS_ended)
    call BlzFrameSetVisible(HouseHigher[p],{prefix}Turn[p] == -1 and not CAS_ended)
    call CUI_Paint(HouseLower[p],0,HouseStake[p] > 10)
    call CUI_Paint(HouseHigher[p],0,HouseStake[p] < 300)
    call CUI_Text({prefix}Next[p],"Buy in "+I2S(HouseStake[p])+"g")
    if {prefix}Turn[p] == -1 and not CAS_ended then
        call BlzFrameSetText({prefix}HumanStack[p],CUI_Value(I2S(CAS_gold[p+1])+"g"))
        call BlzFrameSetText({prefix}HumanLabel[p],"WALLET")
        if not CAS_ready[p+1] then
            call BlzFrameSetText({prefix}Text[p],"Waiting for your wallet to load.")
        elseif CAS_gold[p+1] < HouseStake[p] then
            call BlzFrameSetText({prefix}Text[p],"Your wallet needs "+I2S(HouseStake[p]-CAS_gold[p+1])+"g more for this buy-in.")
        endif
    endif''')
    text = once(text,f'{prefix}Turn[p] == -1 and not CAS_ended and CAS_ready[p+1])',
                f'{prefix}Turn[p] == -1 and not CAS_ended and CAS_ready[p+1] and CAS_gold[p+1] >= HouseStake[p])')
    text = text.replace("Blinds 1/2. Set buy-in with -stake (max 300g), then Deal.", "Choose 10-300g, then click Buy in to deal. Blinds 1/2.")
    anchor = "        set amount = SubString(line,7,StringLength(line))"
    text = once(text, anchor, anchor+f'''
        if {prefix}Started[s-1] and not {prefix}Hidden[s-1] then
            set value = S2I(amount)
            if I2S(value) == amount and value >= 10 and value <= 300 and ModuloInteger(value,2) == 0 then
                set HouseStake[s-1] = value
                set {prefix}Note[s-1] = "Next buy-in set to "+I2S(value)+"g."
            else
                set {prefix}Note[s-1] = "Choose an even buy-in from 10 to 300g."
            endif
            call {prefix}Render(s-1)
            return
        endif''')
    # Refresh an idle table after wallet synchronization, even before its first hand.
    anchor = "                call "+prefix+"Render(p)\n            endif\n        endif\n        set p = p+1"
    text = once(text,anchor,"                call "+prefix+"Render(p)\n            elseif not "+prefix+"Hidden[p] then\n                call "+prefix+"Render(p)\n            endif\n        endif\n        set p = p+1")
    if project == "ffa":
        text = once(text, "                    set PK_Turn[p] = -1", """                    call CAS_Settle(p+1,PokerBuyIn[p],PokerBuyIn[p],PokerBuyIn[p])
                    set PokerBuyIn[p] = 0
                    set PK_Turn[p] = -1""")
        text = text.replace("        set CAS_amount[p+1] = IMinBJ(300,CAS_amount[p+1])\n", "")
    return text


def blackjack(text, project):
    # Put all stake controls in one row. The other row is reserved for turn actions.
    layout = """        set i = 6
        loop
            exitwhen i > 10
            if CAS_view[s] == 1 then
                call BlzFrameSetSize(CAS_button[s*64+i],0.080,0.037)
                call BlzFrameSetPoint(CAS_button[s*64+i],FRAMEPOINT_TOPLEFT,CAS_root[s],FRAMEPOINT_TOPLEFT,0.025+I2R(i-6)*0.085,-0.408)
            else
                call BlzFrameSetSize(CAS_button[s*64+i],0.075,0.027)
                call BlzFrameSetPoint(CAS_button[s*64+i],FRAMEPOINT_TOPLEFT,CAS_root[s],FRAMEPOINT_TOPLEFT,0.025+I2R(i-6)*0.080,-0.394)
            endif
            set i = i+1
        endloop
"""
    anchor = "    if CasinoLastView[s] != CAS_view[s] then\n"
    i = text.index(anchor) + len(anchor)
    text = text[:i]+layout+text[text.index("    set i = 11",i):]
    text, count = re.subn(r'    call CAS_Button\(s,11,click,[^\n]+',
                          '''    call CAS_Button(s,11,click,0.455,0.408,0.220,"Place bet")
    call BlzFrameSetSize(CAS_button[s*64+11],0.220,0.037)''',text)
    assert count == 1
    readout = "    set BJ_wagerLabel[s] = CAS_Label(s,0.025,0.364,0.185,0.040,1.60)"
    if project == "ffa":
        anchor = "    set CAS_status[s] = CAS_Label"
        text = once(text,anchor,readout+"\n"+anchor)
        anchor = "    call BlzFrameSetVisible(CAS_felt[s],CAS_view[s] == 1)"
        text = once(text,anchor,anchor+"\n    call BlzFrameSetVisible(BJ_wagerLabel[s],CAS_view[s] == 1)\n    call BlzFrameSetVisible(CAS_status[s],CAS_view[s] != 1)")
        for id_, x, w, label in [(12,"0.216","0.076","Hit"),(13,"0.297","0.076","Stand"),(14,"0.378","0.076","Double"),(15,"0.459","0.071","Split"),(16,"0.535","0.140","Community")]:
            text,n = re.subn(rf'call CAS_Button\(s,{id_},click,[^\n]*',
                             f'call CAS_Button(s,{id_},click,{x},0.365,{w},"{label}")',text)
            assert n == 1
        text = text.replace("CAS_amount[s]/20*10","CAS_amount[s]/4*2")
    else:
        text, count = re.subn(r'    set BJ_wagerLabel\[s\] = CAS_Label[^\n]*',readout,text)
        assert count == 1
        # The wager remains visible next to each hand, including after settlement.
        text = re.sub(r'(call BlzFrameSetText\(CAS_content\[b\+[35]\],(?:first|second)\+"  "\+((?:House)?BJ_)Summary\((h(?:\+1)?)\))\)',
                      r'\1+"  /  "+I2S(\2bet[\3])+"g")',text)
        text, count = re.subn(r'    set phase = "NEXT BET  ".*?    call BlzFrameSetText\(BJ_wagerLabel\[s\],phase\)\n',
                              "",text,flags=re.S)
        assert count == (2 if project == "799x" else 1)
    anchor = '        set label = "|cffe7cb88BLACKJACK|r"\n'
    text = once(text,anchor,anchor+'''        call BlzFrameSetText(BJ_wagerLabel[s],"NEXT BET   "+CUI_Value(I2S(CAS_amount[s])+"g"))
        call CUI_Text(CAS_button[s*64+11],"Place bet  "+I2S(CAS_amount[s])+"g")
        call CUI_Paint(CAS_button[s*64+6],0,CAS_amount[s] > 10)
        call CUI_Paint(CAS_button[s*64+7],0,CAS_amount[s] < 100)
        call CUI_Paint(CAS_button[s*64+8],0,CAS_amount[s] < 100)
        call CUI_Paint(CAS_button[s*64+9],0,CAS_amount[s] < 100)
        call CUI_Paint(CAS_button[s*64+10],0,CAS_amount[s] > 10)
''')
    # Other tabs reuse the same adjustment frames.
    anchor = "        call BlzFrameSetVisible(CAS_button[s*64+i],CAS_view[s] != 5"
    text = once(text,anchor,"        if CAS_view[s] != 1 then\n            call CUI_Paint(CAS_button[s*64+i],0,true)\n        endif\n"+anchor)
    text = text.replace('set CAS_note[s] = "Exact bet: -stake 250"', 'set CAS_note[s] = "Blackjack accepts even bets from 10 to 100g."')
    text, count = re.subn(r'call CAS_ShowButton\(s,11,(.+)\)$',
                          r'call CAS_ShowButton(s,11,not CAS_ended and CAS_ready[s] and CAS_gold[s] >= CAS_amount[s] and (\1))',
                          text, flags=re.M)
    assert count == (2 if project == "799x" else 1)
    for prefix in (["BJ_","HouseBJ_"] if project == "799x" else ["BJ_"]):
        for button in (14,15):
            anchor = f"CAS_ShowButton(s,{button},turn and {'' if button == 14 else 'not '}{prefix}"
            funding = f"CAS_gold[s] >= {prefix}bet[{prefix}turn[t]-1]"
            text = once(text, anchor, anchor.replace("turn and ",f"turn and {funding} and "))
    return text


def runtime(text, project):
    text = access(text, project)
    if project != "ffa":
        text = table_poker(text,project)
    if project != "solo":
        text = house_poker(text,project)
    return blackjack(text,project)


def transform(raw, function):
    value = function(raw.decode().replace("\r\n","\n"))
    return (value.replace("\n","\r\n") if b"\r\n" in raw else value).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def record(raw):
    return struct.pack("<I",len(raw)+1)+raw+b"\0"


def stage(project, parent, work, *, parents=PARENTS, patch_runtime=runtime, patch_globals=declarations, assets=None):
    expected, title = parents[project]
    if digest(parent.read_bytes()) != expected:
        raise ValueError(f"Unexpected {project} parent: {parent}")
    folder = work / "projects" / project
    release = folder / "release" / parent.name
    release.parent.mkdir(parents=True,exist_ok=True)
    if not release.exists():
        shutil.copyfile(parent,release)
    for name in ("Build-Map.ps1","tools.local.json","tools/build_map.py","tools/map_archive.py","tools/Install-Wc3Map.ps1"):
        dest = work / name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT / name,dest)
    meta = json.loads((ROOT / "projects" / project / "project.json").read_text())
    meta.update(release=parent.name,sha256=expected)
    dll = json.loads((ROOT / "tools.local.json").read_text())["stormlib"]
    with Archive(dll,parent) as archive:
        read = archive.read
        info = read("war3map.w3i")
        old = info[28:info.index(0,28)]
        script = transform(read("war3map.j"),lambda s:patch_runtime(patch_globals(s,project),project))
        script = once(script,b'call SetMapName("'+old+b'")',b'call SetMapName("'+title.encode()+b'")')
        files = {"war3map.j":script,"war3map.wts":once(read("war3map.wts"),old,title.encode()),
                 "war3map.w3i":info[:28]+title.encode()+info[28+len(old):]}
        if project == "799x":
            wct = read("war3map.wct")
            manifest = json.loads(read("FF_SOURCE_MANIFEST.json"))
            for filename, key, patch in [(r"source_roundtrip\FF_Runtime.j","runtime",patch_runtime),
                                         (r"source_roundtrip\globals.j","globals",patch_globals)]:
                previous = read(filename)
                output = transform(previous,lambda s:patch(s,project))
                files[filename] = output
                wct = once(wct,record(previous),record(output))
                manifest[key+"_sha256"] = digest(output)
                if key == "runtime":
                    manifest["runtime_functions"] = len(re.findall(rb"(?m)^function ",output))
            manifest.update(compiled_source_sha256=digest(script),source_map_sha256=expected,revision=title,engine_playtest=False)
            files["war3map.wct"] = wct
            files["FF_SOURCE_MANIFEST.json"] = (json.dumps(manifest,indent=2)+"\n").encode()
        elif project == "ffa":
            wct = read("war3map.wct")
            offset = wct.index(0,4)+1
            size, = struct.unpack_from("<I",wct,offset)
            original = wct[offset+4:offset+3+size]
            output = transform(original,lambda s:patch_runtime(patch_globals(s,project),project))
            files["war3map.wct"] = once(wct,record(original),record(output))
        if assets:
            imports = read("war3map.imp")
            version, count = struct.unpack_from("<II", imports)
            if version != 1 or count != imports[8:].count(b"\0"):
                raise ValueError("Unexpected import table")
            for entry, asset in assets.items():
                if entry.encode().lower() in imports.lower():
                    raise ValueError(f"Import already exists: {entry}")
                files[entry] = asset.read_bytes()
                imports += b"\x0d" + entry.encode() + b"\0"
            files["war3map.imp"] = struct.pack("<II",version,count+len(assets))+imports[8:]
    meta["source_payloads"] = len(files)
    (folder / "project.json").write_text(json.dumps(meta,indent=2))
    for name,payload in files.items():
        target = folder / "src" / name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",choices=PARENTS)
    parser.add_argument("parent",type=Path)
    parser.add_argument("--work",type=Path,default=ROOT/"build/admin-casino")
    args = parser.parse_args()
    stage(args.project,args.parent,args.work)

