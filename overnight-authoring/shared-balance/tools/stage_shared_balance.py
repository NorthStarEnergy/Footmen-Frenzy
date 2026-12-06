"""Rebuild the shared combat rules from the last installed testers and a verified 799W reference."""
from pathlib import Path
import sys, re, json, struct, hashlib, shutil, copy, collections, subprocess
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'projects/shared/hero-balance-parity'),str(ROOT/'projects/shared/combat-hero-sync'),str(ROOT/'tools')]
import port as hp
from map_archive import Archive
from restore_rc6_item_text import parse,dump
from objects import Tables,StringMap,merge_tables,asset_payloads,TABLES,parts
from heroes import funcs,refs,global_defs,FN,hero_scope,normalized
import sync_799x_editor as ed
cfg=json.loads((ROOT/'tools.local.json').read_bytes()); M=Path.home()/'Documents/Warcraft III/Maps'
W=next((M/'Reforged Footmen Frenzy').glob('*W-rc6.w3x'))
assert hp.sha(W.read_bytes())=='830b60abd5c7cae999b5b562925d7a54c2b5ed96238277f7431eab9660bc409a'
ar=lambda p:Archive(cfg['stormlib'],p)
families={'799x':'799X','solo':'Solo Foots','ffa':'FFA Foots'}
stage=ROOT/'build/shared-balance-review'
def predecessor(key, family):
    record=json.loads((ROOT/'projects/shared/shared-balance/predecessors.json').read_bytes())[key]
    name=record['filename']
    places=(stage/'projects'/key/'release'/name,M/'Tests'/family/name,M/family/name)
    for candidate in (*places,*(M/'Tests'/family/'Test Archives').rglob(name),*(M/'Archive'/family).rglob(name)):
        if candidate.is_file() and hp.sha(candidate.read_bytes())==record['sha256']:return candidate
    raise FileNotFoundError('Missing exact predecessor '+name+' '+record['sha256'])
parents={k:predecessor(k,v) for k,v in families.items()}
damage={}
def ranks(uid,field,values,start=1):
    for i,v in enumerate(values,start):damage[uid,field,i]=v
ranks('A0H4','Ucs1',[100,125,175]);ranks('ANbf','Ucs1',[65,125,170,200,250,550]);ranks('ANbf','Nbf5',[7,14,21]);ranks('ANbf','Ucs2',[1000,1600,2500,3400,4500,7500]);ranks('A046','Ucs1',[80,125,190,250,325,565]);ranks('A046','Nbf5',[0,0],5);ranks('A04A','Wrs1',[75,140,210,260,320,510]);ranks('A0U6','Hbz2',[45,70,85]);ranks('A05Z','Wrs1',[350,550,750]);ranks('A07Z','Ocl1',[90,150]);ranks('ANfl','Ocl1',[90,160,225,290,350]);ranks('A05X','Ucs1',[320,570],5)
def damage_rows(T):
    out={}
    for n in ('war3map.w3a','war3mapSkin.w3a'):
        for u,(_,(_,ms)) in T.entries[n].items():
            for m in ms:
                if m[1] in (0,1,2):
                    rank=struct.unpack_from('<i',m[2])[0];f=m[0].decode('ascii')
                    out[n,u,f,rank]=(m,struct.unpack_from('<i' if m[1]==0 else '<f',m[2],8)[0])
    return out
with ar(W) as a:
    ws=hp.decode(a.read('war3map.j')); wt=Tables(a);wr=damage_rows(wt)
with ar(parents['799x']) as a:
    ds=hp.decode(a.read('war3map.j'));dt=Tables(a);dr=damage_rows(dt)
def war(u):
    if u in ('A003','Awrg','A0RF','A08F','AOws'): return True
    ob=wt.entries['war3map.w3a'].get(u)
    return ob and ob[1][0][:4] in (b'Awrg',b'AOws') and u!='A05Z'
for (n,u,f,i),(_,v) in wr.items():
    if f=='Wrs1' and u in ('A003','AOws','Awrg','A08F','A0RF','A0KV'):damage[u,f,i]=v
goldfields=('base','num_dice','dice_sides')
pattern=re.compile(r'(set\s+udg_unit_bounty_(base|num_dice|dice_sides)\[(\d+)\]\s*=\s*)(\d+)')
def matrix(s):return {(f,int(i)):int(v) for _,f,i,v in pattern.findall(s)}
normal=matrix(funcs(ws)['Trig_set_spawn_variables_Actions'])
source={33:5,17:3,44:3,51:17,52:4,53:1,54:16,55:10}
def bounty(s):
    def fix(m):
        f,i=m[2],int(m[3]);v=normal[f,source.get(i,i)]
        if f=='base' and i in (17,44,54):v-=2
        return m[1]+str(v)
    return pattern.sub(fix,s)
if __name__=='__main__' and 'info' in sys.argv:
    print('W stomp',[(u,i,v)for (u,f,i),v in damage.items()if war(u) and f=='Wrs1'])
    for k,path in parents.items():
        with ar(path) as a:
            s=hp.decode(a.read('war3map.j'));f=funcs(s); print(k,len(s),len(f),[x for x in f if x.startswith('AX')][:35]);print('eligible',f.get('FFGS_PlayerEligible','')[:1200]);print('spawn',f.get('FFGS_SpawnForPlayer','')[:1700]);print('wct',a.read('war3map.wct')[:14]);print('stats',[(i,normal['base',i])for i in (1,3,10,16,17,40)])

# For actual War Stomp variants, the explicit 799W instruction includes their
# cooldown, area, costs and durations. Other spells can use the same engine
# ability under a different name and keep their own tuning.
stomps={u for u in wt.by_id if war(u) and not any(m[0]==b'anam' for n,(_,ms) in wt.by_id[u] for m in ms)}
for (n,u,f,i),(_,v) in wr.items():
    if u in stomps and f in ('Wrs1','acdn','aare','ahdu','adur','amcs','aran'):damage[u,f,i]=v
ranks('ANfl','Ocl2',[6,6,7,8,8,12]);ranks('ANfl','amcs',[120,120,125]);ranks('A05X','Ucs3',[800,800],4)
def object_gold(T):
    for n in ('war3map.w3u','war3mapSkin.w3u'):
        for u,(_,(_,ms)) in T.entries[n].items():
            if u not in wt.entries[n]:continue
            old=wt.entries[n][u][1][1];fields={b'ubba',b'ubdi',b'ubsi'}
            ms[:]=[m for m in ms if m[0] not in fields]+[copy.deepcopy(m) for m in old if m[0] in fields]
    units={int(i):u for i,u in re.findall(r"set udg_spawn_unit\[(\d+)\]\s*=\s*'(....)'",funcs(ds)['Trig_set_spawn_variables_Actions']+'\n'+funcs(ds)['FFGS_SchedulerStart'])}
    for i,u in units.items():
        if u not in T.entries['war3map.w3u']:continue
        ms=T.entries['war3map.w3u'][u][1][1]
        for f,key in zip(goldfields,(b'ubba',b'ubdi',b'ubsi')):
            v=normal[f,source.get(i,i)]-int(f=='base' and i in (17,44,54))*2
            m=next((m for m in ms if m[0]==key),None)
            if m is None:ms.append([key,0,struct.pack('<i',v),bytes(4)])
            else:m[2]=struct.pack('<i',v)
def patch_damage(T):
    result=[]
    for (n,u,f,i),(m,prev) in damage_rows(T).items():
        if (u,f,i) not in damage:continue
        v=damage[u,f,i]
        if prev==v:continue
        m[2]=m[2][:8]+struct.pack('<i' if m[1]==0 else '<f',int(v) if m[1]==0 else v)
        result.append([n,u,f,i,prev,v])
    for u,f,i in damage:
        if not any((n,u,f,i) in dr for n in ('war3map.w3a','war3mapSkin.w3a')):
            n='war3map.w3a';ms=T.entries[n][u][1][1];m=copy.deepcopy(next((x for x in ms if x[0]==f.encode()),wr.get((n,u,f,i),(None,))[0]));assert m,(u,f,i)
            m[2]=struct.pack('<i',i)+m[2][4:8]+struct.pack('<i' if m[1]==0 else '<f',int(damage[u,f,i]) if m[1]==0 else damage[u,f,i]);ms.append(m)
            result.append([n,u,f,i,None,damage[u,f,i]])
    return result
def retain_hiring(u):return u[0].isupper()
def translate_ids(s,mp):
    return re.sub(r'(?<![A-Za-z0-9_])('+'|'.join(mp)+r')(?![A-Za-z0-9_])',lambda m:mp[m[1]],s)
def alias_tables(T,mp):
    old=T.by_id;T.by_id=collections.defaultdict(list)
    for n,rows in T.entries.items():
        for u,(i,e) in list(rows.items()):
            new=mp.get(u,u)
            if new!=u:
                assert new not in rows
                e[0]=e[0][:4]+new.encode()+e[0][8:];rows[new]=rows.pop(u)
            for m in e[1]:
                if m[1]==3:
                    p,v=parts(n,m);m[2]=p+translate_ids(v.decode('utf8'),mp).encode()
            T.by_id[new].append((n,e))
def replacef(s,rep):
    return FN.sub(lambda m:rep.get(m[1],m[0]) if m[1] in rep else m[0],s)
def resort(s):
    bodies=funcs(s);idx={n:i for i,n in enumerate(bodies)};seen=set();pending=set()
    def emit(n):
        if n in seen:return ''
        assert n not in pending,n
        pending.add(n)
        out=[emit(v) for v in sorted((refs(bodies[n])&bodies.keys())-{n},key=idx.get) if v not in seen]
        pending.remove(n);seen.add(n)
        return '\n\n'.join(x for x in out+[bodies[n]] if x)
    return FN.sub(lambda m:emit(m[1]),s)
def army(d,t,k):
    df,tf=funcs(d),funcs(t);rep={};new={}
    for n in ('AXCount','AXSlot','AXUnlockProduction','AXSwitch','MGApply','MGSync','AXOwner','AXStimReady','AXStimEnd','AXStim','AXFood','AXInit','FF_RacialTier','FFGS_InitBehaviourTables','FFGS_ComputeStats'):
        new[n]=df[n]
    # Keep recipient-specific Mass orders and map geometry. Apply the same combat math after spawning.
    app=df['FFGS_ApplyUnit'];a=app.index('    // stats');z=app.index('    call FFR7_ApplyMassSpeed')
    new['BalanceStats']='function BalanceStats takes unit u, integer idx, integer pn returns nothing\n'+app[a:z]+'''    call GroupAddUnit(AXArmy[pn],u)
    if idx==52 then
        call MGApply(u)
    elseif idx==51 then
        call IssueImmediateOrder(u,"flamingarrows")
    endif
endfunction'''
    if 'MF_SetAttackRange' not in tf:new['MF_SetAttackRange']=df['MF_SetAttackRange']
    new['BalanceTicks']='''function BalanceTicks takes integer idx,integer pn returns integer
    local integer slot=AXSlot(idx,pn)
    if slot==51 then
        return 25
    elseif slot==52 then
        return 48
    elseif slot==54 then
        return 24
    endif
    return SyncTicks[idx]
endfunction'''
    sched=df['FFGS_SchedulerStart'];ext=sched[sched.index('    call FFGS_InitBehaviourTables()'):sched.index('    call AXInit()')+len('    call AXInit()')]
    primary=df['Trig_set_spawn_variables_Actions']
    # Preserve non-combat state, starting seats and clocks owned by each variant.
    keys=re.compile(r'(?m)^[ \t]*set (udg_(?:unit_\w+|spawn_unit|base_type)\[\d+\])\s*=\s*([^\n]+)')
    rows=dict(keys.findall(primary));n='Trig_set_spawn_variables_Actions';seen=set()
    def upd(m):
        key=m[1];seen.add(key);return m[0].split('=')[0]+'='+rows.get(key,m[2])
    s=keys.sub(upd,tf[n]);s=s.replace('endfunction','\n'.join('    set '+key+'='+val for key,val in rows.items() if key not in seen)+'\n'+ext+'\nendfunction')
    rates={int(i):round(float(v)*4) for i,v in re.findall(r'set ffgs_spawn_interval\[(\d+)\]\s*=\s*([\d.]+)',df['FFGS_InitSettings'])}
    s=re.sub(r'(set SyncTicks\[(\d+)\]=)\d+',lambda m:m[1]+str(rates[int(m[2])]),s)
    rep[n]=s
    if 'SoloFootsSpawnForIndex' in tf:
        n='SoloFootsSpawnForIndex';s=tf[n].replace('local integer spawnType=','local integer stat=AXSlot(spawnIndex,playerNumber)\n    local integer spawnType=')
        s=s.replace('FFOD_SpawnType(spawnIndex, playerNumber)','udg_spawn_unit[stat]').replace('    if count < 1 then','    set count=IMinBJ(count,60-AXCount(playerNumber))\n    if stat==52 then\n        set count=IMinBJ(1,count)\n    endif\n    if count < 1 then')
        s=s.replace('call SoloFootsSpawnPrepareStats(playerNumber, spawnIndex)','call FFGS_ComputeStats(stat,playerNumber)').replace('call SoloFootsSpawnApplyStats(spawned, playerNumber, spawnIndex)','call SoloFootsSpawnApplyStats(spawned, playerNumber, stat)\n        call BalanceStats(spawned,stat,playerNumber)')
        rep[n]=s
        n='SoloFootsSpawnTick';rep[n]=tf[n].replace('SyncTicks[idx]','BalanceTicks(idx,playerNumber)')
    else:
        for n in ('Trig_eight_Actions','Trig_five_Actions','Trig_ten_Actions','Trig_eight_mass_bonus_Actions'):
            s=tf[n].replace('SyncTicks[udg_X_base]','BalanceTicks(udg_X_base,udg_X_playernumber)')
            s=s.replace('udg_spawn_unit[udg_X_base]','udg_spawn_unit[AXSlot(udg_X_base,udg_X_playernumber)]')
            # These GUI wave bodies configure each troop, then increase the base index.
            # Apply canonical stats once each wave is complete, before leaving its successful branch.
            lines=s.splitlines();out=[];active=None;seen=0;tag=''
            for l in lines:
                if active is None and re.search(r'if (?:SyncNext|\( Trig_eight_mass_bonus_Func00[78]Func003C)',l):
                    active=len(l)-len(l.lstrip());tag='';seen+=1
                if active is not None and 'set udg_spawned_unit[' in l:tag='list'
                if active is not None and l.strip() in ('endif','else') and len(l)-len(l.lstrip())==active:
                    assert tag,(n,l)
                    fixed='udg_spawnCount' if n in ('Trig_eight_Actions','Trig_eight_mass_bonus_Actions') else '1'
                    out+=[' '*active+'    call BalanceFinishWave(udg_X_base,udg_X_playernumber,'+fixed+')']
                    active=None
                if 'set udg_spawned_unit[2]=GetLastCreatedUnit()' in l:
                    # Second unit is optional. Apply it after the legacy stat loop using a counted batch.
                    pass
                out.append(l)
            assert seen>=1,n
            s='\n'.join(out)
            if n in ('Trig_five_Actions','Trig_ten_Actions'):
                s=s.replace('    local integer key','    local integer waveN=1\n    local integer key')
                s=re.sub(r'(?m)^(\s*)set udg_spawned_unit\[([12])\]=GetLastCreatedUnit\(\)',lambda m:m[0]+'\n'+m[1]+'set waveN='+m[2],s)
                s=s.replace('udg_X_playernumber,1)','udg_X_playernumber,waveN)')
            rep[n]=s
        new['BalanceFinishWave']='''function BalanceFinishWave takes integer idx,integer pn,integer count returns nothing
    local integer stat=AXSlot(idx,pn)
    local integer i=1
    call FFGS_ComputeStats(stat,pn)
    loop
        exitwhen i>count
        if AXCount(pn)>=60 or (stat==52 and i>1) then
            call RemoveUnit(udg_spawned_unit[i])
        else
            call BalanceStats(udg_spawned_unit[i],stat,pn)
        endif
        set i=i+1
    endloop
endfunction'''
    # Local opening mass and absolute hero limits remain mode-owned.
    for n,s in tf.items():
        if 'SetPlayerMaxHeroesAllowed(3,' in s:rep[n]=rep.get(n,s).replace('SetPlayerMaxHeroesAllowed(3,','SetPlayerMaxHeroesAllowed(1,')
    # Add private copies of the donor's shared helpers and state to avoid disturbing legacy scheduler calls.
    mapping={n:'Balance'+n for n in new if n in tf};mapping.update({n:'Balance'+n for n in global_defs(d) if n.startswith('ffgs_') and n in '\n'.join(list(new.values())+[ext])})
    remap=lambda s:re.sub(r'\b(?:'+'|'.join(map(re.escape,mapping))+r')\b',lambda m:mapping[m[0]],s)
    for n in rep:
        if n=='Trig_set_spawn_variables_Actions':rep[n]=rep[n].replace(ext,remap(ext))
        elif n=='SoloFootsSpawnForIndex':rep[n]=rep[n].replace('call FFGS_ComputeStats(', 'call '+mapping.get('FFGS_ComputeStats','FFGS_ComputeStats')+'(')
    additions='\n\n'.join(remap(s) for s in new.values())
    used=set(re.findall(r'\b\w+\b','\n'.join(new.values())+ext));tg=global_defs(t)
    add=[remap(v) for n,v in global_defs(d).items() if n in used and mapping.get(n,n) not in tg]
    t=t.replace('\nendglobals','\n'+'\n'.join(add)+'\nendglobals',1)
    t=replacef(t,rep).replace('\nfunction main takes','\n'+additions+'\n\nfunction main takes',1)
    return resort(bounty(t))
def build_payload(k):
    folder=stage/'projects'/k;src=folder/'src';src.mkdir(parents=True,exist_ok=True)
    title=families[k]+' Shared Balance';p=parents[k]
    with ar(parents['799x']) as don,ar(p) as tar:
        def old(n):
            try:return tar.read(n)
            except KeyError:return None
        D,T=Tables(don),Tables(tar);delta=patch_damage(D);s0=tar.read('war3map.j');t=hp.decode(s0);rep={};changes={};g=funcs(ds)
        if k=='799x':
            T=D;script=bounty(t);ids=set();roster=set(hp.reg(t).values());changed=[]
        else:
            mp={a:b for a,b in hp.ALIAS.items() if k=='solo' or a in ('A0DT','A0DU','A0E5')}
            d=translate_ids(ds,mp);Wm=StringMap(translate_ids(don.read('war3map.wts').decode('utf-8-sig'),mp).encode(),tar.read('war3map.wts'))
            def translate(s):return Wm.translate(s.encode()).decode() if 'TRIGSTR_' in s else s
            script,sel,changed,_,_=hp.runtime(d,t,translate)
            ids,roster,spells=hp.dependencies(D,T,ds,t,sel)
            roster=set(hp.reg(ds).values()) & set(hp.reg(t).values())
            ids|={u for u,f,i in damage}|roster|set(re.findall(r"set udg_spawn_unit\[\d+\]\s*=\s*'(....)'",ds))|set('AXT0 AXT1 AXT2 AXT3 AXT4 AXMr AXMh AXMm AXSp AXSt AKfz'.split())
            # Include every hero and troop ability reference, summons and buffs.
            q=list(ids)
            while q:
                u=q.pop()
                for n,(_,ms) in D.by_id.get(u,[]):
                    for m in ms:
                        if m[1]!=3 or (n.endswith('w3u') and m[0] not in (b'uabi',b'uhab',b'udaa')):continue
                        for x in parts(n,m)[1][:-1].split(b','):
                            if re.fullmatch(b'[A-Za-z0-9]{4}',x) and x.decode() in D.by_id and x.decode() not in ids:ids.add(x.decode());q.append(x.decode())
            alias_tables(D,mp);ids={mp.get(u,u)for u in ids};paths=merge_tables(D,T,ids,Wm)
            # Add only production switches and research to the recipient's own base loadouts.
            for n in ('war3map.w3u','war3mapSkin.w3u'):
                for u,(_,(_,ms)) in D.entries[n].items():
                    if u not in T.entries[n]:continue
                    target=T.entries[n][u][1][1]
                    for m in ms:
                        if m[0] not in (b'uabi',b'uabs',b'upgr',b'ures',b'upgr'):continue
                        add=[x for x in m[2][:-1].split(b',') if x.startswith(b'AXT') or x==b'RXMg']
                        if not add:continue
                        tm=next((x for x in target if x[0]==m[0]),None)
                        if tm is None:target.append([m[0],3,b','.join(add)+b'\0',m[3]])
                        else:
                            vals=tm[2][:-1].split(b',');tm[2]=b','.join(v for v in vals+ [v for v in add if v not in vals] if v)+b'\0'
            rep.update(asset_payloads(don,tar,paths))
            for name in ('war3mapImported/Marine-SC2.mdx','war3mapImported/Marine-SC2_Portrait.mdx','MarineNew.blp','ReplaceableTextures/CommandButtons/BTNSC2-Marine.blp','ReplaceableTextures/CommandButtonsDisabled/DISBTNSC2-Marine.blp'):
                if 'marine' in name.lower():rep[name.replace('/','\\')]=don.read(name.replace('/','\\'))
            # Add newly introduced assets to the receiver's import manifest.
            imp=tar.read('war3map.imp');ver,cnt=struct.unpack_from('<II',imp);more=[n for n in rep if n.encode().lower()+b'\0' not in imp.lower() and old(n) is None]
            if more:rep['war3map.imp']=struct.pack('<II',ver,cnt+len(more))+imp[8:]+b''.join(b'\r'+n.encode()+b'\0' for n in more)
            qfile='war3map.w3q'
            q=parse(don.read(qfile),True);q2=parse(tar.read(qfile),True)
            for tab,grp in enumerate(q[1]):
                for e in grp:
                    key=(e[0][4:8] if e[0][4:8]!=bytes(4) else e[0][:4])
                    if key not in [b'RXMg',b'R004',b'Rhan',b'Robs',b'Rhme',b'Rhar']:continue
                    entry=copy.deepcopy(e)
                    for m in entry[1]:
                        if m[1]==3:m[2]=m[2][:8]+Wm.translate(m[2][8:])
                    rows=q2[1][tab];at=next((i for i,x in enumerate(rows) if x[0][:8]==e[0][:8]),None)
                    if at is None:rows.append(entry)
                    else:rows[at]=entry
            rep[qfile]=dump(q2);rep['war3map.wts']=Wm.finish()
            script=army(ds,script,k)
        wts=hp.strings(rep.get('war3map.wts',tar.read('war3map.wts')))
        for n in ('war3map.w3a','war3mapSkin.w3a'):
            for u,(_,(_,ms)) in T.entries[n].items():
                if u not in {x[0] for x in damage}:continue
                for m in ms:
                    if m[0] not in (b'aub1',b'arut'):continue
                    oldtip=m[2][8:-1];txt=wts[int(oldtip[8:])] if oldtip.startswith(b'TRIGSTR_') else oldtip
                    tip=balance_tip(u,struct.unpack_from('<i',m[2])[0],m[0].decode(),txt.decode())
                    if tip!=txt.decode():m[2]=m[2][:8]+tip.encode()+b'\0'
        object_gold(T)
        for n in TABLES:rep[n]=dump(T.data[n])
        script=re.sub(r'call SetMapName\("[^"]*"\)',lambda m:'call SetMapName("'+title+'")',script)
        rep['war3map.j']=hp.encode(script,s0);info=tar.read('war3map.w3i');rep['war3map.w3i']=info[:28]+title.encode()+info[info.index(0,28):]
        # The 799X editor has one authoritative custom-text trigger plus globals.
        if k=='799x':
            wct=tar.read('war3map.wct');note,rows=ed.unpack(wct)
            rows=[bounty(r) for r in rows]
            rep['war3map.wct']=ed.pack(rows).replace(ed.NOTE.encode()+b'\0',note+b'\0',1)
        else:
            # Legacy GUI versions use a mixed WCT. Synchronize existing editable functions
            # without replacing the map's trigger tree or its native preplaced handles.
            wct=tar.read('war3map.wct');v=struct.unpack_from('<I',wct)[0];pos=wct.index(0,8 if v==0x80000004 else 4)+1
            new=bytearray(wct[:pos]);sf=funcs(script);before=funcs(t)
            while pos<len(wct):
                if k=='ffa' and len(new)>1000 and pos< len(wct)-4 and struct.unpack_from('<I',wct,pos)[0]==1 and wct[pos+4:pos+5]!=b'\0':new+=wct[pos:pos+4];pos+=4
                le=struct.unpack_from('<I',wct,pos)[0];pos+=4;raw=wct[pos:pos+le];pos+=le
                if le and raw.endswith(b'\0'):
                    ss=hp.decode(raw[:-1]);ss=bounty(ss)
                    # Only standalone copies identical to the runtime can be safely rewritten.
                    diff={n:sf[n] for n,b in funcs(ss).items()if n in before and n in sf and normalized(b)==normalized(before[n]) and normalized(sf[n])!=normalized(b)}
                    if k=='ffa' and ss.startswith('globals'):
                        # This WCT owns the entire editor runtime, with editor-prefixed handles.
                        ss=army(ds,ss,k)
                        for name in changed:
                            if name in funcs(ss) and name in sf:
                                ss=replacef(ss,{name:re.sub(r'\bgg_(unit|snd)_',r'sf_\1_',sf[name])})
                        diff={}
                    elif k=='solo':
                        # Legacy GUI records have no runtime scheduler. Avoid adding references
                        # to standalone-script helpers that do not exist in this trigger tree.
                        diff={n:b for n,b in diff.items() if not (refs(b)-refs(before[n]))}
                    if diff:
                        ss=replacef(ss,diff)
                    raw=hp.encode(ss,raw[:-1])+b'\0'
                new+=struct.pack('<I',len(raw))+raw
            assert pos==len(wct);rep['war3map.wct']=bytes(new)
        for n,data in rep.items():
            if data==old(n):continue
            path=src/n;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data);changes[n]=hp.sha(data)
        meta=json.loads((ROOT/'projects'/k/'project.json').read_bytes());meta.update(release=p.name,sha256=hp.sha(p.read_bytes()))
        (folder/'project.json').write_text(json.dumps(meta,indent=2));(folder/'release').mkdir(exist_ok=True);shutil.copyfile(p,folder/'release'/p.name) if p.resolve()!=(folder/'release'/p.name).resolve() else None
        (folder/'balance-audit.json').write_text(json.dumps(dict(damage=delta,heroes=sorted(roster),objects=sorted(ids),runtime_changes=changed,changed=changes),indent=1))
        print(k,len(ids),len(changes),len(changed),flush=True)
    for n in ('Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1'):
        (stage/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/n,stage/n)
# Build plain player-facing spell text from the same values written to the object data.
def balance_tip(uid,level,field,old):
    if uid not in {u for u,f,i in damage} or field not in ('aub1','arut'):return old
    def value(f,i):
        if (uid,f,i) in damage:return damage[uid,f,i]
        for n in ('war3mapSkin.w3a','war3map.w3a'):
            if (n,uid,f,i) in dr:return dr[n,uid,f,i][1]
        return None
    maxrank=int(value('alev',0) or 1)
    if field=='aub1' and (level>maxrank or level<1):return old
    if field=='arut' and not old:return old
    ranks=list(range(1,maxrank+1)) if field=='arut' else [level]
    num=lambda v:format(v,'.6g')
    def vs(f):
        vals=[value(f,i) for i in ranks]
        if any(v is None for v in vals):return None
        return '/'.join(map(num,vals)) if len(set(vals))>1 else num(vals[0])
    # Preserve non-damage mechanics and replace numeric groups only where their role is explicit.
    ans=old
    atom=r'(?:[0-9]+(?:\.[0-9]+)?(?:/[0-9]+(?:\.[0-9]+)?)*|<[^>]+>)'
    def sub(pre,post,f):
        nonlocal ans
        v=vs(f)
        if v is not None:ans=re.sub('('+pre+')'+atom+'(?='+post+')',lambda m:m[1]+v,ans,flags=re.I)
    damagefield=next((f for f in ('Wrs1','Hbz2','Ocl1','Ucs1') if any((uid,f,i) in damage for i in ranks)),None)
    if damagefield:
        sub(r'\b(?:deal(?:s|ing)? |for |each wave deals )',r' (?:initial )?damage(?! per second)',damagefield)
        sub(r'\b',r' initial damage',damagefield)
    sub(r'\b(?:burn for |burns for )',r' damage per second','Nbf5')
    sub(r'\b(?:up to )',r' (?:eligible enemies|targets)','Ocl2');sub(r'\b(?:up to )',r' total damage','Ucs2')
    sub(r'\b(?:travels )',r'(?:\.|\||\s|$)','Ucs3')
    for label,f in [(r'Mana ','amcs'),(r'Cooldown \(s\) ','acdn'),(r'Cast range ','aran'),(r'enemies within ','aare'),(r'heroes for ','ahdu'),(r'Stuns units for ','adur')]:sub(label,r'',f)
    return ans

if __name__=='__main__' and 'stage' in sys.argv:
    for k in sys.argv[2:] or families:build_payload(k)






