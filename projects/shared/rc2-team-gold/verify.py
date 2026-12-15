"""Exercise the packed integer payout helpers with simulated Warcraft player state."""
import itertools, json, re
from patch import Archive, cfg, dest, digest, func, HERE, parse_object_data, string_table, title
from collections import defaultdict

with Archive(cfg['stormlib'], dest) as archive:
    script=archive.read('war3map.j').decode().replace('\r\n','\n')
    assert string_table(archive.read('war3map.wts'))[1] == title
    item=parse_object_data(archive.read('war3map.w3t'))
    assert [int.from_bytes(v,'little') for t in item[1] for h,ms in t if h[4:8]==b'I002' for f,k,v,_ in ms if f==b'igol']==[50000]
assert (HERE/'team-gold.j').read_text('utf8').strip() in script
assert script.count('call BlzSetUnitIntegerField(udg_KOTH_Hill, UNIT_IF_GOLD_BOUNTY_AWARDED_BASE, 0)')==2
assert 'TG_Hill(udg_KOTH_Team_Number, udg_KOTH_Gold_Bounty)' in func(script,'Trig_KOTH_Hill_Dies_Actions')
assert 'TG_Hill(udg_KOTH_Team_Number, udg_KOTH_Gold_Rewarded)' in func(script,'Trig_KOTH_Income_Actions')
death=func(script,'Trig_player_destroyed_Actions')
assert death.index('call TG_Inherit') < death.index('call TG_Cleanup') and 'not udg_player_active[pn]' in death
assert 'call KillUnit(udg_base[pn])' in func(script,'Trig_BASE_destroy_Actions')
assert 'TG_Inherit(' in func(script,'Trig_BASE_collect_gold_Actions') and 'TG_Inherit(' in func(script,'FF_LG_Pay')
assert 'TG_Eligible(' in func(script,'FF_LG_IsReceiver')
assert 'Trig_KOTH_Income_Func014A' not in script
assert 'local integer budget = 6' in func(script,'TG_Drain')

# Translate the small nonnegative-integer subset in the actual packed payout
# functions. No engine calls are made. Handles are simulated by slot numbers.
def translated(name):
    s=func(script,name).splitlines()
    args=', '.join(a.split()[-1]for a in s[0].split(' takes ')[1].split(' returns ')[0].split(','))
    lines=['def '+name+'('+args+'):'];level=1
    for line in s[1:-1]:
        line=line.strip()
        if not line or line.startswith('//') or (line.startswith('local ') and '=' not in line):continue
        if line in ('endloop','endif'):
            level-=1;continue
        if line=='loop':line='while True:'
        elif line.startswith('exitwhen '):line='if '+line[9:]+': break'
        elif line.endswith(' then'):line=line[:-5]+':'
        else:line=re.sub(r'^(local \w+ |set |call )','',line)
        line=re.sub(r'\b(true|false)\b',lambda m:m[0].title(),line).replace(' / ',' // ')
        lines.append('    '*level+line)
        if line.endswith(':'):level+=1
    assert level==1
    return '\n'.join(lines)

def run():
    def adjust(delta,p,_):gold[p]=min(1000000,gold[p]+delta)
    env=dict(Player=lambda n:n+1,GetPlayerController=lambda p:role[p]!='bot',
             GetPlayerSlotState=lambda p:role[p]!='offline',MAP_CONTROL_USER=True,
             PLAYER_SLOT_STATE_PLAYING=True,PLAYER_STATE_RESOURCE_GOLD=0,
             GetPlayerState=lambda pn,_:gold[pn],SetPlayerState=lambda pn,_,amt:gold.__setitem__(pn,amt),
             AdjustPlayerStateBJ=adjust,FF_UnitAlive=lambda p:role[p]!='dead',
             GetWidgetLife=lambda p:0 if role[p]=='dying' else 100,
             GetPlayerName=str,I2S=str,DisplayTimedTextToPlayer=lambda *x:messages.append(x),
             udg_teamnumber={i:1+(i-1)//3 for i in range(1,13)},udg_base={i:i for i in range(1,13)})
    for n in ('TG_Eligible','TG_Count','TG_Credit','TG_Hill','TG_Inherit'):
        exec(translated(n),env)
    tests=0
    def reset(roles):
        nonlocal gold,role,messages
        role={i:'human' for i in range(1,13)};role.update(dict(enumerate(roles,4)))
        gold=defaultdict(int);messages=[]
        for key in ['FF_st_kothGold','FF_st_inhIn','FF_st_inhOut','udg_KOTH_Team_Gold_Earned_Total']:
            env[key]=defaultdict(int)
        env.update(udg_player_active={i:v!='out' for i,v in role.items()},
                   udg_AI_player={i:v=='ai' for i,v in role.items()},
                   udg_leave_or_votekick={i:v=='left' for i,v in role.items()},
                   FF_LG_testLeaver={i:v=='test' for i,v in role.items()})
    gold=role=messages=None
    types=['human','bot','ai','offline','left','out','dead','dying','test']
    for roles in itertools.product(types,repeat=3):
        live=[i for i,v in enumerate(roles,4)if v=='human']
        for reward in [6,9,12,18,24,30,20,28,35,45]:
            reset(roles)
            paid=env['TG_Hill'](2,reward)
            share=(reward+len(live)-1)//len(live) if live else 0
            assert paid==share*len(live)==env['udg_KOTH_Team_Gold_Earned_Total'][2]
            for i in role:assert gold[i]==env['FF_st_kothGold'][i]==(share if i in live else 0)
            tests+=1
    for roles in itertools.product(types,repeat=2):
        for final in [True,False]:
            for amount in [0,1,2,3,1919,1920,1921,50000]:
                reset((*roles,'bot'));gold[6]=amount
                live=[i for i,v in enumerate(roles,4) if v=='human']
                paid=env['TG_Inherit'](6,final,True)
                expected=(amount if final else (amount//len(live))*len(live)) if live else 0
                assert paid==expected==env['FF_st_inhOut'][6] and sum(gold.values())==amount
                for i in role:
                    if i!=6:assert gold[i]==env['FF_st_inhIn'][i] and (i in live or gold[i]==0)
                if len(live)==2:assert abs(gold[4]-gold[5])<=1
                if live and amount==1920 and len(live)==2:assert gold[4]==gold[5]==960 and len(messages)==2
                assert not env['TG_Inherit'](6,final,True)
                tests+=1
    reset(['human','human','bot'])
    gold[4]=999999;gold[6]=1920
    assert env['TG_Inherit'](6,True,True)==1920 and gold[4]==1000000 and gold[5]==1919
    reset(['human','human','bot'])
    assert env['TG_Hill'](2,9)==10 and (gold[4],gold[5],gold[6])==(5,5,0)
    role[5]='offline'
    assert env['TG_Hill'](2,9)==9 and (gold[4],gold[5],gold[6])==(14,5,0)
    print('Passed',tests,'payout cases plus balance cap and mid-game departure checks.',digest(dest))
if __name__=='__main__':run()

