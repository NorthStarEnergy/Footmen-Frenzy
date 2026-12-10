"""Run the shipped blackjack and observer JASS with mocked Warcraft frame and wallet natives."""
import ast
from collections import defaultdict
import json
import re

from stage import FEATURE, PARENTS, ROOT
from prepare import Archive

translator = ast.parse((ROOT/"development/footmen/casino-v1/test_casino.py").read_text())
translator.body = [node for node in translator.body if getattr(node,"name","") in ("expr","translate","Division","jdiv")]


def exercise(project):
    title = PARENTS[project][1]
    pack = ROOT/"build/blackjack-watch/build"/project/(title+".w3x")
    dll = json.loads((ROOT/"tools.local.json").read_text())["stormlib"]
    with Archive(dll,pack) as archive:
        assert archive.read(r"CasinoUI\WatchEye.tga") == (FEATURE/"WatchEye.tga").read_bytes()
        assert archive.read("war3map.imp").count(b"\x0dCasinoUI\\WatchEye.tga\0") == 1
        script = archive.read("war3map.j").decode().replace("\r\n","\n")
    functions = {m[1]:m[0] for m in re.finditer(r"(?ms)^function (\w+) takes .*?^endfunction",script)}
    assert "BJ_Move" not in functions and "BJ_Roster" not in functions
    assert "set BJ_table[s] = s" in functions["CAS_BuildPlayer"]
    assert "BJ_Shuffle(0)" not in functions["CAS_Init"]
    tx = dict(ast=ast,re=re,FUNCTIONS=functions)
    exec(compile(translator,"JASS translator","exec"),tx)
    seen = {}
    playing = set(range(1,25))
    e = dict(jdiv=tx["jdiv"],GetTriggerPlayer=lambda:e["client"]-1,GetLocalPlayer=lambda:e["client"]-1,
             GetPlayerName=lambda p:f"Player {p+1}",GetPlayerId=int,Player=int,
             GetPlayerSlotState=lambda p:int(p+1 in playing),PLAYER_SLOT_STATE_PLAYING=1,
             GetPlayerController=lambda p:1,MAP_CONTROL_USER=1,IsPlayerObserver=lambda p:False,FF_IsBotName=lambda name:False,
             IMinBJ=min,IMaxBJ=max,I2R=float,I2S=str,ModuloInteger=lambda a,b:a%b,StringLength=len,
             SubString=lambda s,a,b:s[a:b],BlzGetTriggerFrame=lambda:e["clicked"],CUI_Value=str,
             FRAMEPOINT_TOPLEFT=1,FRAMEPOINT_TOPRIGHT=2,client=1,CAS_ended=False,CAS_closed=False,
             CAS_seconds=0,AR_state=0,BlzFrameIsVisible=lambda f:seen.get((f,"visible"),False),
             CAS_ResultSound=lambda *args:None,PF_Log=lambda *args:None,CAS_bank=1000000,CAS_liability=0)
    for kind,name in re.findall(r"(?m)^[ \t]*(\w+) array (\w+)",script):
        e[name] = defaultdict(str if kind == "string" else int)
        if kind == "framehandle":
            e[name].update((i,(name,i)) for i in range(800))
    for fn,prop in [("CUI_Text","text"),("BlzFrameSetText","text"),("BlzFrameSetTexture","texture"),
                    ("BlzFrameSetVisible","visible"),("CUI_Paint","paint"),("BlzFrameSetPoint","point"),
                    ("BlzFrameSetSize","size"),("PK_ChipArt","chip")]:
        e[fn] = lambda f,val,*rest,prop=prop:seen.__setitem__((f,prop),(val,*rest) if rest else val)
    e["CasinoWalletDelta"] = lambda s,delta:e["CAS_gold"].__setitem__(s,e["CAS_gold"][s]+delta)
    e["LoanAward"] = e["CasinoWalletDelta"]
    names = [n for n in functions if n.startswith(("BJWatch","BJ_"))]
    names += "CasinoAdmin CAS_User PK_Eligible CAS_Name CAS_Click CAS_Render CAS_BlackjackView CAS_ShowButton CAS_Tone CAS_CardFace CAS_SafeX CAS_SafeW CAS_Reserve CAS_Flush CAS_Settle CAS_Credit CasinoStakeMax".split()
    if "PK_Card" in functions:
        names.append("PK_Card")
    for n in names:
        tree = tx["Division"]().visit(ast.parse(tx["translate"](n)))
        exec(compile(ast.fix_missing_locations(tree),n,"exec"),e)

    def render(s):
        e["client"] = s
        e["CAS_Render"](s)

    def click(s,frame):
        e.update(client=s,clicked=frame)
        e["CAS_Click"]()

    def button(s,id_):
        return e["CAS_button"][s*64+id_]

    for s in playing:
        e["udg_admin_level"][s] = 90
        e["BJ_table"][s] = s
        e["BJ_seat"][s] = s*6
        e["BJ_owner"][s*6] = s
        e["BJ_owner"][s*6+1] = e["BJ_owner"][s*6+2] = -1
        e["CAS_gold"][s] = 1000
        e["CAS_ready"][s] = True
        e["CAS_view"][s] = 1
        e["CAS_amount"][s] = 50
        e["BJWatchEye"][s*25+s] = None
        # Player starts with two eights. Dealer starts with 17.
        for i,card in enumerate((6,8,8,8,19,7,7,5,1,2,3,4)):
            e["BJ_shoe"][s*104+i] = card
    host, viewer = 2,1
    hand = 12*host
    render(viewer)
    assert seen[e["CAS_row"][6],"text"] == "No other games"
    for s in range(2,8):
        click(s,button(s,11))
        assert e["CAS_gold"][s] == 950 and e["BJ_phase"][s] == 1
    assert e["BJ_phase"][0] == 0
    render(viewer)
    eye = e["BJWatchEye"][viewer*25+host]
    assert seen[eye,"visible"] and seen[button(viewer,16),"visible"]
    e["udg_admin_level"][viewer] = 89
    click(viewer,eye)
    assert e["BJWatchHost"][viewer] == 0
    e["udg_admin_level"][viewer] = 90
    click(viewer,button(viewer,16))
    assert not seen[eye,"visible"] and seen[e["BJWatchEye"][viewer*25+7],"visible"]
    click(viewer,button(viewer,16))
    click(viewer,eye)
    assert e["BJWatchHost"][viewer] == host and seen[e["CAS_title"][viewer],"text"].endswith("Player 2")
    assert seen[button(viewer,61),"visible"] and not any(seen[button(viewer,i),"visible"] for i in range(6,16))
    for _ in range(3):
        e["BJ_Tick"]()
    assert e["BJ_turn"][host] == hand+1
    render(host)
    render(viewer)
    for i in range(8):
        assert seen[e["CAS_card"][host*18+i],"texture"] == seen[e["CAS_card"][viewer*18+i],"texture"]
    assert seen[e["CAS_card"][viewer*18+1],"texture"][0].endswith(r"\back.blp")
    for id_ in range(6,16):
        click(viewer,button(viewer,id_))
    assert e["CAS_gold"][viewer] == 1000 and e["CAS_amount"][viewer] == 50
    assert e["BJ_count"][hand] == 2 and e["BJ_turn"][host] == hand+1

    click(host,button(host,15))
    click(host,button(host,14))
    click(host,button(host,12))
    click(host,button(host,13))
    render(viewer)
    assert e["BJ_split"][hand] and e["BJ_bet"][hand] == 100 and e["BJ_bet"][hand+1] == 50
    assert "Double" in seen[e["BJWatchHistory"][viewer],"text"] and "Hit" in seen[e["BJWatchHistory"][viewer],"text"]
    assert "Stand" in seen[e["BJWatchHistory"][viewer],"text"]
    assert seen[e["BJ_wagerLabel"][viewer],"text"] == "WAGER   150g"
    assert seen[e["CAS_card"][viewer*18+12],"visible"]
    for _ in range(30):
        if e["BJ_phase"][host] == 4:
            break
        e["BJ_Tick"]()
    assert e["BJ_phase"][host] == 4 and e["CAS_escrow"][host] == 0 and e["CAS_gold"][viewer] == 1000
    render(viewer)
    assert not seen[e["CAS_card"][viewer*18+1],"texture"][0].endswith(r"\back.blp")
    assert seen[e["CAS_footer"][viewer],"text"] and e["BJWatchHost"][viewer] == host
    click(viewer,button(viewer,61))
    assert e["BJWatchHost"][viewer] == 0 and seen[button(viewer,11),"visible"]
    click(viewer,eye)
    e["BJ_clock"][host] = 0
    render(viewer)
    assert e["BJWatchHost"][viewer] == 0 and not seen[eye,"visible"]
    click(viewer,e["BJWatchEye"][viewer*25+3])
    playing.remove(3)
    render(viewer)
    assert e["BJWatchHost"][viewer] == 0
    click(viewer,button(viewer,3))
    assert e["CAS_view"][viewer] == 4 and not seen[e["BJWatchEye"][viewer*25+4],"visible"]
    print(f"{project}: private shoes, six active tables, eye paging, read-only wager and split cards, four player decisions, settlement, hole-card privacy, return and departure passed")


if __name__ == "__main__":
    for family in PARENTS:
        exercise(family)

