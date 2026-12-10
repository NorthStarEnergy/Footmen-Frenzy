"""Exercise the packed poker selector, policy and chip accounting with native mocks."""
import ast
from collections import defaultdict
import json
import random
import re
import sys
from pathlib import Path
from prepare import Archive, BASES, ROOT, STAGE


def check(project, path=None):
    path = path or STAGE/'build'/project/(BASES[project][1]+'.w3x')
    dll = json.loads((ROOT/'tools.local.json').read_text())['stormlib']
    with Archive(dll,path) as archive:
        script = archive.read('war3map.j').decode().replace('\r\n','\n')
    funcs = {m[1]:m[0] for m in re.finditer(r'(?ms)^function (\w+)\b.*?^endfunction',script)}
    harness = ast.parse((ROOT/'development/footmen/casino-v1/test_casino.py').read_text('utf8'))
    harness.body = [node for node in harness.body if getattr(node,'name','') in ('expr','translate','jdiv','Division')]
    tx = dict(ast=ast,re=re,FUNCTIONS=funcs)
    exec(compile(harness,'JASS translator','exec'),tx)
    pk = 'HousePK_' if project == '799x' else 'PK_'
    solo = project == 'solo'
    p = 2
    e = dict(jdiv=tx['jdiv'],IMaxBJ=max,IMinBJ=min,IAbsBJ=abs,ModuloInteger=lambda a,b:a%b,
             I2S=str,S2I=lambda s:int(s or '0'),SubString=lambda s,a,b:s[a:b],StringLength=len,
             Player=int,GetPlayerId=int,GetPlayerName=lambda i:f'P{i}',GetLocalPlayer=lambda:p,
             GetTriggerPlayer=lambda:p,PK_Eligible=lambda v:True,CAS_ended=False,PK_Queue=0,
             CAS_ResultSound=lambda *args:None,CAS_Reserve=lambda *args:True,CAS_Settle=lambda *args:None,
             BlzFrameGetText=lambda f:'150',BlzFrameSetFocus=lambda *args:None,PK_Refresh=lambda v:None)
    for typ,name in re.findall(r'(?m)^\s*(\w+) array (\w+)',script):
        e[name] = defaultdict(str if typ=='string' else int)
        if typ == 'framehandle':
            e[name][p] = name
    def load(name):
        prog = tx['Division']().visit(ast.parse(tx['translate'](name)))
        exec(compile(ast.fix_missing_locations(prog),name,'exec'),e)
    for name in funcs:
        if name.startswith('NS_'):
            load(name)
    for short in ('Score','Random','BoardCount','Pay','End','Showdown','Advance','Deal','Action','Bot','Click'):
        load(pk+short)
    for name in ['PK_Score5','PK_Category']+(['PK_PlayerAt','PK_TableChanged','PK_SeatName','PK_Join','PK_Submit','PK_Sync','PK_Top'] if solo else [pk+'Limit']):
        load(name)
    e[pk+'Render'] = lambda v:None
    e[pk+'Seed'] = 407
    e['BlzGetTriggerFrame'] = lambda:e['NS_Selector'][p]
    e['BlzSendSyncData'] = lambda _,s:e.update(packet=s)
    e['BlzGetTriggerSyncData'] = lambda:e['packet']
    e['CAS_amount'][p+1] = 150
    if 'HouseStake' in e:
        e['HouseStake'][p] = 150
    e[pk+'Turn'][p] = -1
    e[pk+'Started'][p] = True
    assert [e['NS_Name'](i) for i in range(5)] == ['Maya Chen II','Elise Park','Alex Morgan','Miles Bennett','Ethan Cole']
    def select():
        e[pk+'Click']()
        if solo:
            e['PK_Sync']()
    for expected in (1,2,3,4,0):
        select()
        assert e['NS_Selected'][p] == expected and e['NS_Selected'][p+1] == 0
    moves = set()
    for id in range(5):
        e['NS_Dealt'][p] = id
        e[pk+'Street'][p] = 0
        e[pk+'Dealer'][p] = 1
        e[pk+'Cards'][p*9+2],e[pk+'Cards'][p*9+3] = 11,18
        moves.add(tuple(e['NS_Move'](p,1,3,2,roll) for roll in range(100)))
    # Four of the five have different preflop frequencies in this one spot;
    # Elise's main deviation is facing a river bet.
    assert len(moves) >= 4
    rng = random.Random(43)
    for id in range(5):
        for hand in range(40):
            e['NS_Selected'][p] = id
            if solo:
                e['PK_Table'][p] = 0
                e['PK_Join'](p,150,True)
            else:
                e[pk+'Deal'](p)
            assert e['NS_Dealt'][p] == id and e[pk+'Turn'][p] >= 0
            select()
            assert e['NS_Selected'][p] == id
            for step in range(50):
                turn = e[pk+'Turn'][p]
                if turn < 0:
                    break
                if turn == 1:
                    e[pk+'Bot'](p)
                    assert e[pk+'Turn'][p] != turn or e[pk+'Actions'][p] == 0
                elif solo:
                    cap = e[pk+'Stack'][p*2]+e[pk+'Paid'][p*2]
                    e['PK_Action'](p,0,2 if rng.randrange(5)==0 else 1,cap)
                else:
                    e[pk+'Action'](p,0,3 if rng.randrange(5)==0 else 1)
            assert e[pk+'Turn'][p] == -1
            assert sum(e[pk+'Stack'][p*2+i] for i in (0,1)) == 300
    # The only cards a decision may access are seat one's cards and the visible board.
    class Visible(dict):
        def __getitem__(self,idx):
            assert idx in allowed, idx
            return super().__getitem__(idx)
    cards = e[pk+'Cards'] = Visible(e[pk+'Cards'])
    for street,n in enumerate((0,3,4,5)):
        e[pk+'Street'][p] = street
        allowed = {p*9+2,p*9+3} | set(range(p*9+4,p*9+4+n))
        for id in range(5):
            e['NS_Dealt'][p] = id
            assert e['NS_Move'](p,0,20,2,20) in (1,2)
    print(f'{project}: selector routing and lock, visible-card bounds, distinct policies, 200 completed hands and chip conservation')


if __name__ == '__main__':
    for family in sys.argv[1:] or BASES:
        check(family)
