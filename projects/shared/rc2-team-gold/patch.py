"""Create the NorthStar League test from the verified 7.10.0-rc2 public archive."""
from pathlib import Path
import re,sys,subprocess,hashlib,shutil,json,struct,importlib.util
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from map_archive import Archive,parse_object_data
from restore_rc6_item_text import dump
from wiki.map_values import string_table
cfg=json.loads((ROOT/'tools.local.json').read_bytes())
src=ROOT/'build/upstream/CptBeefheart42/7.10.0-rc2/Reforged_Footmen_Frenzy_v7.10.0-rc2.w3x'
sha='b657f0c2b80ce871819170999671be4ff0db4340596415b46d5203f72e996116'
title='799X RC2 Team Gold v1'
stage=ROOT/'build/rc2-team-gold'
dest=ROOT/'build/799x'/(title+'.w3x')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,x,y):
    assert s.count(x)==1,(x[:80],s.count(x))
    return s.replace(x,y)
def func(s,n):
    return re.search(r'(?ms)^function '+re.escape(n)+r' takes\b.*?^endfunction',s)[0]
def replace(s,n,body):
    old=func(s,n)
    return once(s,old,old.splitlines()[0]+'\n'+body.strip('\n')+'\nendfunction')
def edit(s):
    # RC2's argument shadows a built-in JASS type on the repository's pjass.
    btn=func(s,'FF_LG_Button')
    s=once(s,btn,re.sub(r'\bbutton\b','goldButton',btn))
    s=once(s,'globals\n    integer array HeroPick_Pool','globals\n    unit array TG_Pending\n    integer TG_Size = 0\n    timer TG_Timer = null\n    integer array HeroPick_Pool')
    anchor='function Trig_KOTH_Setup_Func012C takes'
    s=once(s,anchor,(HERE/'team-gold.j').read_text('utf8')+'\n'+anchor)
    # Disable the original whole bounty for the killing unit on every recreation.
    s=once(s,'    call BlzSetUnitIntegerFieldBJ(udg_KOTH_Hill, UNIT_IF_GOLD_BOUNTY_AWARDED_BASE, udg_KOTH_Gold_Bounty)\n','')
    anchor='    set udg_KOTH_Hill=GetLastCreatedUnit()'
    assert s.count(anchor)==2
    s=s.replace(anchor,anchor+'''
    call BlzSetUnitIntegerField(udg_KOTH_Hill, UNIT_IF_GOLD_BOUNTY_AWARDED_BASE, 0)
    call BlzSetUnitIntegerField(udg_KOTH_Hill, UNIT_IF_GOLD_BOUNTY_AWARDED_NUMBER_OF_DICE, 0)
    call BlzSetUnitIntegerField(udg_KOTH_Hill, UNIT_IF_GOLD_BOUNTY_AWARDED_SIDES_PER_DIE, 0)''')
    # Remove the old count, remainder and unconditional payout callbacks.
    s=s[:s.index('function Trig_KOTH_Income_Func006Func001C takes')]+s[s.index('function Trig_KOTH_Income_Func024Func002C takes'):]
    n='Trig_KOTH_Income_Actions'
    old=func(s,n)
    body='''
    local integer paid = TG_Hill(udg_KOTH_Team_Number, udg_KOTH_Gold_Rewarded)
    if udg_KOTH_Team_Size == 0 then
        call TriggerExecute(gg_trg_KOTH_Set_Neutral_Hill)
        call TriggerExecute(gg_trg_KOTH_Reset_Hill)
        return
    endif
    set udg_KOTH_Gold_Remaining = udg_KOTH_Gold_Remaining - paid
    set udg_KOTH_Team_Gold_Earned_Reset[udg_KOTH_Team_Number] = udg_KOTH_Team_Gold_Earned_Reset[udg_KOTH_Team_Number] + paid
'''
    s=replace(s,n,body+old[old.index('    call TriggerExecute(gg_trg_KOTH_Update_Board_Gold)'):old.rindex('endfunction')])
    s=once(s,'        set udg_KOTH_Team_Gold_Earned_Total[udg_KOTH_Team_Number]=( udg_KOTH_Team_Gold_Earned_Total[udg_KOTH_Team_Number] + udg_KOTH_Gold_Bounty )','''        call TG_Hill(udg_KOTH_Team_Number, udg_KOTH_Gold_Bounty)''')
    s=once(s,'        call StartTimerBJ(udg_KOTH_Income_Timer, true, 3.00)','''        if udg_KOTH_Team_Size > 0 then
            call StartTimerBJ(udg_KOTH_Income_Timer, true, 3.00)
        else
            call TriggerExecute(gg_trg_KOTH_Set_Neutral_Hill)
        endif''')
    n='Trig_KOTH_Update_Text_Actions'
    old=func(s,n)
    s=replace(s,n,'''
    local integer count = TG_Count(udg_KOTH_Team_Number, 0)
    set udg_KOTH_Text = "Income: " + I2S(udg_KOTH_Gold_Rewarded) + "g"
    if udg_KOTH_Player != Player(PLAYER_NEUTRAL_PASSIVE) and count > 0 then
        set udg_KOTH_Text = "Income: " + I2S((udg_KOTH_Gold_Rewarded + count - 1) / count) + "g each"
    endif
'''+old[old.index('    if ( Trig_KOTH_Update_Text_Func006C()'):old.rindex('endfunction')])
    for n in ['Trig_player_leaves_Func009Func003Func001C','Trig_player_destroyed_Func013Func003Func001C']:
        s=replace(s,n,'    return GetConvertedPlayerId(GetEnumPlayer()) != udg_temp_playernumber and TG_Eligible(GetConvertedPlayerId(GetEnumPlayer()))')
    # Old collect and destroy actions split by udg_player_active, including computers.
    for verb in ['collect_gold','destroy']:
        n='Trig_BASE_'+verb
        s=s[:s.index('function '+n+'_Func')]+s[s.index('function '+n+'_Actions'):]
    guard='''
    local integer pn = udg_Destroyer_Player_Number[GetUnitUserData(GetTriggerUnit())]
    local integer caster = GetConvertedPlayerId(GetTriggerPlayer())
    if pn < 1 or pn > 12 or not TG_Eligible(caster) or udg_teamnumber[pn] != udg_teamnumber[caster] or not udg_leave_or_votekick[pn] or not FF_UnitAlive(udg_base[pn]) then
        return
    endif
'''
    s=replace(s,'Trig_BASE_collect_gold_Actions',guard+'    call TG_Inherit(pn, false, true)')
    s=replace(s,'Trig_BASE_destroy_Actions',guard+'''    // The town hall death handler owns payment and retirement, exactly once.
    call KillUnit(udg_base[pn])
    call RemoveUnit(GetTriggerUnit())''')
    s=replace(s,'FF_LG_IsReceiver','    return TG_Eligible(pn)')
    s=replace(s,'FF_LG_Pay','    return TG_Inherit(leaver, false, false)')
    # Preserve the original victory and team-elimination paths. Pay first and use
    # local slot numbers across synchronous death callbacks and nested triggers.
    n='Trig_player_destroyed_Actions'
    old=func(s,n)
    lead=old[old.index('    // Uncle: Remove Pub Defender:'):old.index('    if ( Trig_player_destroyed_Func015C() ) then')]
    lead=lead.replace('    call ForForce(GetPlayersAllies(GetOwningPlayer(GetTriggerUnit())), function Trig_player_destroyed_Func003A)','    call ForForce(allies, function Trig_player_destroyed_Func003A)\n    call DestroyForce(allies)\n    set allies = null')
    s=replace(s,n,'''
    local integer pn = GetConvertedPlayerId(GetOwningPlayer(GetDyingUnit()))
    local integer a = GetConvertedPlayerId(udg_ally1[pn])
    local integer b = GetConvertedPlayerId(udg_ally2[pn])
    local boolean stagger = udg_AI_player[pn] or udg_leave_or_votekick[pn] or GetPlayerSlotState(Player(pn-1)) != PLAYER_SLOT_STATE_PLAYING
    local force allies
    if pn < 1 or pn > 12 or not udg_player_active[pn] or GetDyingUnit() != udg_base[pn] then
        return
    endif
    set udg_player_active[pn] = false
    call TG_Inherit(pn, true, true)
    set allies = GetPlayersAllies(Player(pn-1))
'''+lead+'''
    call ForceRemovePlayerSimple(Player(pn-1), udg_Active_PlayGroup)
    if (not udg_player_active[a] or udg_leave_or_votekick[a]) and (not udg_player_active[b] or udg_leave_or_votekick[b]) then
        set udg_player_active[a] = false
        set udg_player_active[b] = false
    endif
    set SafeRemoval_GraceTicks=0
    call EnableTrigger(gg_trg_Kill_units_of_inactive_player)
    call EnableTrigger(gg_trg_Visibility)
    call ConditionalTriggerExecute(gg_trg_Visibility)
    call ConditionalTriggerExecute(gg_trg_END)
    call TG_Cleanup(pn, stagger)''')
    # Delete now-unreferenced payout predicates, along with the inline army wipe.
    s=s[:s.index('function Trig_player_destroyed_Func015Func010002002 takes')]+s[s.index('function Trig_player_destroyed_Actions takes'):]
    return s

def prepare():
    assert digest(src)==sha
    stage.mkdir(exist_ok=True,parents=True)
    with Archive(cfg['stormlib'],src) as a:
        j=a.read('war3map.j').decode('utf-8').replace('\r\n','\n')
        j=edit(j)
        w=once(a.read('war3map.wts'),b'|cffffcc00Reforged|r Footmen 7.10.0-rc2',title.encode())
        assert string_table(w)[1]==title
        items=parse_object_data(a.read('war3map.w3t'))
        mod,=[m for tab in items[1] for h,ms in tab if h[4:8]==b'I002' for m in ms if m[0]==b'igol']
        assert mod[1]==0 and struct.unpack('<i',mod[2])[0]==30000
        mod[2]=struct.pack('<i',50000)
        files={'war3map.j':j.replace('\n','\r\n').encode(),'war3map.wts':w,'war3map.w3t':dump(items)}
    for n,blob in files.items():(stage/n).write_bytes(blob)
    subprocess.run([cfg['pjass'],cfg['common_j'],cfg['blizzard_j'],str(stage/'war3map.j')],check=True)
    return files

def build(files):
    spec=importlib.util.spec_from_file_location('check',HERE.parent/'799x-rc6-mass/restore.py')
    check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.exists():
        with src.open('rb') as before,dest.open('xb') as after:shutil.copyfileobj(before,after)
        with Archive(cfg['stormlib'],dest,writable=True) as a:
            for n in files:a.add(n,stage/n)
    with Archive(cfg['stormlib'],src) as a,Archive(cfg['stormlib'],dest) as b:
        for arc in [a,b]:
            for n in [*files,'(attributes)']:arc.read(n)
        x,y=[set(check.enumerate_entries(arc)) for arc in (a,b)]
        assert x==y and len(x)==1445,(x-y,y-x,len(x))
        changed={n for n in x if a.read(n)!=b.read(n)}
        assert set(files)<=changed<=set(files)|{'(attributes)'},changed
        for n,v in files.items():assert b.read(n)==v
        assert digest(src)==sha
    result={'project':'799x','source':src.name,'source_sha256':sha,'output':dest.name,'sha256':digest(dest),'changed_entries':sorted(changed),'checked_payloads':len(x),'verified':True}
    dest.with_suffix('.verification.json').write_text(json.dumps(result,indent=2))
    print(result)
if __name__=='__main__':
    files=prepare()
    if '--check' not in sys.argv:build(files)

