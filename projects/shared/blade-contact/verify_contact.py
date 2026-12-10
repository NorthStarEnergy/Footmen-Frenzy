"""Run the packed blade routines with mocked Warcraft unit, timer and group natives."""
import ast
from collections import Counter
from itertools import count
import math
import re
import struct

from stage_contact import Archive, config, parse, ROOT, stage

def verify(path):
    with Archive(config['stormlib'],path) as archive:
        source=archive.read('war3map.j').decode()
        table=parse(archive.read('war3map.w3a'),True)
        for rank in range(1,7):
            uid=f'BSr{rank}'.encode()
            obj,=[mods for h,mods in table[1][1] if h[:8]==b'AId1'+uid]
            value,=[m[2] for m in obj if m[0]==b'Idef']
            assert struct.unpack('<iii',value)==(1,1,-rank)
    names=['BladeArmorExpire','BladeArmorHit','BladeHitArea','BladeTick','Trig_HERO_Throw_Glaive_Actions']
    functions={n:re.search(r'(?ms)^function '+n+r' takes .*?^endfunction',source)[0] for n in names}
    for n in names:
        functions[n]=re.sub(r"'(....)'",lambda m:str(int.from_bytes(m[1].encode(),'big')),functions[n])
    converter=(ROOT/'development/footmen/casino-v1/test_casino.py').read_text(encoding='utf8')
    trans=dict(ast=ast,re=re,FUNCTIONS=functions)
    exec(converter[converter.index('def expr('):converter.index('NOW =')],trans)
    for rank,radius in enumerate((175,200,210,210,210,210),1):
        pos={1:[0.,0.],2:[980+radius-0.01,0.],3:[980.,radius-0.01],
             4:[980+radius+0.01,0.],5:[400.,0.],6:[980.,0.]}
        hits=Counter()
        state={}
        timers={}
        abilities=set()
        handles=count(100)
        now=0.
        expired=None
        def enum(group,x,y,r,_):
            group.update(u for u in range(2,7) if math.dist(pos[u],(x,y))<=r)
        def start(t,d,repeat,fn):
            timers[t]=(now+d,repeat,fn)
        def flush(_,key):
            for pair in [pair for pair in state if pair[0]==key]:del state[pair]
        def create(*args):
            u=next(handles)
            pos[u]=list(args[2:4])
            return u
        def damage(c,u,*args):
            assert (u,int.from_bytes(f'BSr{rank}'.encode(),'big')) in abilities
            hits[u]+=1
        env=dict(BladeState=0,GetExpiredTimer=lambda:expired,GetHandleId=lambda u:u,CreateTimer=lambda:next(handles),
                 CreateGroup=set,GetTriggerUnit=lambda:1,GetSpellTargetX=lambda:900.,GetSpellTargetY=lambda:0.,
                 GetOwningPlayer=lambda _:1,GetUnitAbilityLevel=lambda u,a:rank if u==1 else int((u,a) in abilities),
                 GetUnitX=lambda u:pos[u][0],GetUnitY=lambda u:pos[u][1],SetUnitX=lambda u,x:pos[u].__setitem__(0,x),
                 SetUnitY=lambda u,y:pos[u].__setitem__(1,y),Atan2=math.atan2,Cos=math.cos,Sin=math.sin,
                 bj_RADTODEG=180/math.pi,CreateUnit=create,TimerStart=start,PauseTimer=lambda _:None,
                 DestroyTimer=lambda t:timers.pop(t),GetUnitTypeId=lambda _:1,RemoveUnit=lambda u:pos.pop(u),
                 GroupEnumUnitsInRange=enum,FirstOfGroup=lambda g:next(iter(g),None),GroupRemoveUnit=set.remove,
                 IsUnitEnemy=lambda u,_:u!=6,GetWidgetLife=lambda _:10000,IsUnitInGroup=lambda u,g:u in g,
                 IsUnitType=lambda *_:False,BlzIsUnitInvulnerable=lambda _:False,GroupAddUnit=set.add,DestroyGroup=set.clear,
                 UnitAddAbility=lambda u,a:abilities.add((u,a)),UnitRemoveAbility=lambda u,a:abilities.discard((u,a)),
                 BlzUnitHideAbility=lambda *_:None,UnitDamageTarget=damage,FlushChildHashtable=flush,
                 RemoveSavedHandle=lambda _,key,i:state.pop((key,i)))
        for name in ('UNIT_TYPE_FLYING','UNIT_TYPE_MECHANICAL','UNIT_TYPE_STRUCTURE','UNIT_TYPE_MAGIC_IMMUNE',
                     'ATTACK_TYPE_NORMAL','DAMAGE_TYPE_MAGIC','WEAPON_TYPE_WHOKNOWS'):env[name]=name
        for kind in ('Integer','Real','UnitHandle','GroupHandle','TimerHandle'):
            env['Save'+kind]=lambda _,k,i,v:state.__setitem__((k,i),v)
            env['Load'+kind]=lambda _,k,i,default=None if 'Handle' in kind else 0:state.get((k,i),default)
        for n in names:exec(trans['translate'](n),env)
        env[names[-1]]()
        flight,=timers
        for tick in range(1,201):
            now=tick*0.02
            expired=flight
            env['BladeTick']()
            if tick==49:assert hits[2]==hits[3]==2
            if flight not in timers:break
        assert hits=={2:2,3:2,5:2},hits
        assert len(timers)==3 and len(abilities)==3
        assert timers[state[5,10]][0]>3.0+0.98
        for expired,(deadline,_,callback) in list(timers.items()):
            now=deadline
            callback()
        assert not abilities and not state and not timers
    print(path.name,'passed all six ranks including tip, side edge, miss, ally, return refresh and expiry')

if __name__=='__main__':
    for family in ('799x','solo','ffa'):
        output,=(stage/'build'/family).glob('*.w3x')
        verify(output)
