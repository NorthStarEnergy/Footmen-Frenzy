"""Exercise admin and regular-player entry, wallet changes and table buttons in the packed JASS."""
import ast
from collections import defaultdict
import json
from pathlib import Path
import re
import runpy
import sys
import zlib

from prepare import Archive, PARENTS, ROOT

WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/admin-casino"
translator = ast.parse((ROOT / "development/footmen/casino-v1/test_casino.py").read_text())
translator.body = [n for n in translator.body if getattr(n,"name","") in ("expr","translate","Division","jdiv")]


def exercise(project, path):
    with Archive(json.loads((ROOT/"tools.local.json").read_text())["stormlib"],path) as archive:
        script = archive.read("war3map.j").decode().replace("\r\n","\n")
    functions = {m[1]:m[0] for m in re.finditer(r"(?ms)^function (\w+) takes .*?^endfunction",script)}
    tx = dict(ast=ast,re=re,FUNCTIONS=functions)
    exec(compile(translator,"JASS translator","exec"),tx)
    noop = lambda *args: None
    env = dict(jdiv=tx["jdiv"],Player=int,GetLocalPlayer=lambda:0,GetTriggerPlayer=lambda:0,GetPlayerId=int,
               GetPlayerSlotState=lambda p:1,PLAYER_SLOT_STATE_PLAYING=1,GetPlayerController=lambda p:1,
               MAP_CONTROL_USER=1,IsPlayerObserver=lambda p:False,GetPlayerName=lambda p:"Tester",
               FF_IsBotName=lambda name:False,I2S=str,S2I=lambda s:int(s) if s.isdigit() else 0,
               IMaxBJ=max,IMinBJ=min,ModuloInteger=lambda a,b:a%b,GetEventPlayerChatString=lambda:"-casino",
               StringHash=lambda s:zlib.crc32(s.encode()) & 0x7fffffff,
               BlzGetTriggerSyncPrefix=lambda:"FFWalletNew",LoanCollect=noop,
               BlzGetTriggerFrame=lambda:env["clicked"],CAS_Render=noop,PK_Render=noop,HousePK_Render=noop,
               CAS_ResultSound=noop,PF_Log=noop,BlzFrameSetVisible=noop,DPS_Panel="stats",NS_Move=lambda *args:1,
               PK_Refresh=noop,OP_Refresh=noop,DisplayTimedTextToPlayer=noop,SubString=lambda s,a,b:s[a:b],StringLength=len)
    for typ,key in re.findall(r"(?m)^[ \t]*(\w+) array (\w+)",script):
        env[key] = defaultdict(str if typ == "string" else int)
        if typ == "framehandle":
            for i in range(140):
                env[key][i] = (key,i)
    for key,value in re.findall(r"(?m)^[ \t]*(?:integer|boolean|timer) (\w+) = (-?\d+|true|false|null)\s*$",script):
        env[key] = eval(tx["expr"](value))
    env["CasinoWalletDelta"] = lambda s,d:env["CAS_gold"].__setitem__(s,env["CAS_gold"][s]+d)
    env["LoanAward"] = env["CasinoWalletDelta"]
    names = """CasinoAdmin CAS_User PK_Eligible CasinoFromStats CAS_Chat CAS_Click CasinoStakeMax
        CAS_Reserve CAS_Credit CAS_Flush CAS_Settle CreditOpen BJ_Wager BJ_Payout BJ_Finish PK_Click NS_Name
        WalletReceive FFPS_Field FGA_Number LoanRecord LoanLegacyRecord""".split()
    if project != "ffa":
        names.extend(["PK_Submit","OP_Join" if project == "799x" else "PK_Join"])
    if project != "solo":
        pk = "HousePK_" if project == "799x" else "PK_"
        names.extend(pk+x for x in ("Click","Deal","Pay","Random","End","Action","Limit"))
    for name in set(names):
        tree = tx["Division"]().visit(ast.parse(tx["translate"](name)))
        exec(compile(ast.fix_missing_locations(tree),name,"exec"),env)
    def click(fn,handle):
        env["clicked"] = handle
        env[fn]()
    env["CasinoLauncherSlot"] = 1
    env["PK_Started"][0] = True
    env["CAS_amount"][1] = 50
    for slot,version in [(1,"LoanRecord"),(2,"LoanLegacyRecord")]:
        env["LoanIdentity"][slot] = 500+slot
        env["GetTriggerPlayer"] = lambda:slot-1
        env["BlzGetTriggerSyncData"] = lambda:"1000|"+env[version](slot)
        env["WalletReceive"]()
        assert env["CAS_ready"][slot] and env["CAS_gold"][slot] == 1000
    env["GetTriggerPlayer"] = lambda:0
    if project != "799x":
        env["BJ_table"][1] = 1
        env["BJ_seat"][1] = 6
        env["BJ_owner"][6] = 1
    for level in (0,20,89):
        env["udg_admin_level"][1] = level
        env["CasinoFromStats"]()
        env["CAS_Chat"]()
        click("CAS_Click",env["CAS_button"][64+11])
        assert not env["PK_Eligible"](0) and not env["CreditOpen"](1)
        assert env["CAS_view"][1] == 0 and env["CAS_gold"][1] == 1000
    env["udg_admin_level"][1] = 90
    assert env["PK_Eligible"](0) and not env["PK_Eligible"](1)
    env["CasinoFromStats"]()
    assert env["CAS_view"][1] == 1
    for button,value in [(7,60),(8,100),(9,100),(10,50),(6,40)]:
        click("CAS_Click",env["CAS_button"][64+button])
        assert env["CAS_amount"][1] == value
    for _ in range(2):
        click("CAS_Click",env["CAS_button"][64+11])
    table,hand = (0,0) if project == "799x" else (1,12)
    assert env["BJ_bet"][hand] == 40 and env["CAS_gold"][1] == 960
    env["BJ_Finish"](table,True)
    env["BJ_Finish"](table,True)
    assert env["CAS_gold"][1] == 1000 and env["CAS_escrow"][1] == 0
    if project != "ffa":
        click("CAS_Click",env["CAS_button"][64+5])
        env["PK_Default"][0] = 100
        click("PK_Click",env["PK_Higher"][0])
        assert env["PK_Default"][0] == 200
        for _ in range(2):
            click("PK_Click",env["PK_Next"][0])
        assert env["PokerBuyIn"][0] == 200 and env["CAS_gold"][1] == 800
    if project != "solo":
        env["HouseStake"][0] = 100
        env[pk+"Turn"][0] = -1
        click(pk+"Click",env["HouseHigher"][0])
        assert env["HouseStake"][0] == 110 and env["CAS_amount"][1] == 40
        starting = env["CAS_gold"][1]
        buyin = "HousePokerBuyIn" if project == "799x" else "PokerBuyIn"
        env["CAS_gold"][1] = 109
        click(pk+"Click",env[pk+"Next"][0])
        assert env[buyin][0] == 0 and env["CAS_gold"][1] == 109
        env["CAS_gold"][1] = starting
        click(pk+"Click",env[pk+"Next"][0])
        click(pk+"Click",env[pk+"Next"][0])
        assert env[buyin][0] == 110 and env["CAS_gold"][1] == starting-110
        env[pk+"Action"](0,env[pk+"Turn"][0],0)
        assert env[buyin][0] == 0 and abs(env["CAS_gold"][1]-starting) <= 2
    print(f"{project}: packed admin menu and chat, non-admin denial, wager buttons and single settlement passed")


if __name__ == "__main__":
    # The policy suite imports the poker feature's own prepare module.
    policy_dir = ROOT / "projects/shared/northstar-poker"
    sys.modules.pop("prepare",None)
    sys.path.insert(0,str(policy_dir))
    policy = runpy.run_path(str(policy_dir/"verify.py"))
    for project, (_,title) in PARENTS.items():
        path = WORK/"build"/project/(title+".w3x")
        exercise(project,path)
        policy["check"](project,path)

