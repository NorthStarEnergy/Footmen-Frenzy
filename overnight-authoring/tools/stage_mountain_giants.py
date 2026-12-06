"""Stage Night Elf Mountain Giants from the verified Army Choices build."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Mountain Giants'
base=root/'build/army-choices/build/799x/799X Army Choices.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='b3b802e85f6854648e97bcb6a63448150fda882c4c8dd869bb80a24468da46fd'
stage=root/'build/mountain-giants'
project=stage/'projects/799x'
src=project/'src'
src.mkdir(parents=True,exist_ok=True)
(project/'release').mkdir(exist_ok=True)
shutil.copy2(base,project/'release'/base.name)
for n in ['Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1']:
    (stage/n).parent.mkdir(exist_ok=True)
    shutil.copy2(root/n,stage/n)
(project/'project.json').write_text(json.dumps(dict(map_type='799X',release=base.name,sha256=sha)))
with Archive(json.loads((stage/'tools.local.json').read_text())['stormlib'],base) as a:
    j=a.read('war3map.j').decode()
    h=a.read('war3map.w3i')
    units=a.read('war3map.w3u')

def replace(old,new):
    global j
    assert j.count(old)==1,old
    j=j.replace(old,new)



import copy,struct,zipfile
from map_archive import parse_object_data
from restore_rc6_item_text import dump
dll=json.loads((stage/'tools.local.json').read_text())['stormlib']
a=Archive(dll,base)
def table(arc,ext,skin=False):
    return parse_object_data(arc.read('war3map'+('Skin' if skin else '')+'.w3'+ext),ext=='a')
def rows(t):
    return {(h[4:8] if h[4] else h[:4]).decode():(h,m) for tab in t[1] for h,m in tab}
def rec(t,id,parent,template=None):
    if id in rows(t):return rows(t)[id][1]
    head,mods=template or (b'00000000'+struct.pack('<ii',1,0),[])
    h=parent.encode()+id.encode()+head[8:]
    mods=copy.deepcopy(mods)
    for m in mods:m[3]=id.encode()
    t[1][1].append([h,mods])
    return mods
def put(mods,field,v,lev=None,point=0):
    k=field.encode(); head=b'' if lev is None else struct.pack('<ii',lev,point)
    kind=3 if isinstance(v,str) else 0 if isinstance(v,int) else 1
    val=(v.encode()+b'\0') if kind==3 else struct.pack('<i' if kind==0 else '<f',v)
    for row in mods:
        if row[0]==k and (lev is None or row[2][:8]==head):
            row[1:3]=[kind,head+val];return
    mods.append([k,kind,head+val,bytes(4)])
def props(m,**kw):
    for k,v in kw.items():put(m,k,v)
def get(m,k,default=None):
    for field,kind,val,_ in m:
        if field.decode()==k:return val[:-1].decode() if kind==3 else struct.unpack('<i' if kind==0 else '<f',val)[0]
    return default
U,S,A,B=table(a,'u'),table(a,'u',True),table(a,'a'),table(a,'a',True)

icon=r'ReplaceableTextures\CommandButtons\BTNHardenedSkin.blp'
passive=r'ReplaceableTextures\PassiveButtons\PASBTNHardenedSkin.blp'
def ext(m,k,v,level=0,point=0):
    put(m,k,v,level,point)
    if k in ('Ssk1','Ssk2','Ssk3','isr2'):
        for r in m:
            if r[0]==k.encode() and r[2][:8]==struct.pack('<ii',level,point):r[1]=2
def extended(id,parent,t):return rec(t,id,parent)
for id in ['h00D','h027','h00L','h02K']:
    m=rows(U)[id][1]; names=list(filter(None,get(m,'uabi','').split(',')))
    if id in ('h00D','h027'):
        names.remove('AXT1')
        desc='Produces Huntresses.'
    else:
        assert 'AXT1' not in names
        names.append('AXT1')
        desc='Produces Dryads. Switch this building to Mountain Giants for one Giant every 12 seconds.'
    put(m,'uabi',','.join(names));put(rows(S)[id][1],'utub',desc)
button=rows(B)['AXT1'][1]
for key,txt,level in [('anam','Dryad / Mountain Giant',0),('atp1','Dryad / Mountain Giant',1),('aub1','Switch future production between Dryads and Mountain Giants. One Giant every 12 seconds. Both share the army cap.',1),('aart',r'ReplaceableTextures\CommandButtons\BTNMountainGiant.blp',0)]:ext(button,key,txt,level)
for t in (U,S):
    for tab in t[1]:tab[:]=[(h,m) for h,m in tab if h[4:8]!=b'eXBr']
m=rec(U,'eXMg','emtg')
props(m,uhpm=2000,udef=0,udty='medium',ua1t='normal',ua1w='normal',ua1b=26,ua1d=2,ua1s=7,ua1c=2.5,ua1r=128,uaen=1,umvs=270,ufoo=0,uabi='Atau,AXMh,AXMr,AXMm',upgr='Rhme,Rhar,RXMg',ureq='')
sm=rec(S,'eXMg','emtg')
tips=[f'Blocks {8+2*i} damage per attack (minimum 3 damage taken). {5*i}% bonus magic resistance.' for i in range(7)]
props(sm,unam='Mountain Giant',utip='Mountain Giant',utub='2000 HP. Medium armor. Normal melee attack. Taunt, Hardened Skin and Resistant Skin. Night Elf research improves Stone Skin.',ucua=icon,ucun=','.join('Stone Skin '+str(i)+'/6' for i in range(7)),ucut=','.join(tips))
# A display-only caster upgrade mirrors R004 without inheriting its range bonus.
Q=parse_object_data(a.read('war3map.w3q'),True)
q=rec(Q,'RXMg','Rers')
for k,v in [('glvl',6),('gcls','caster'),('grac','nightelf'),('gef1','_'),('gef2','_'),('gef3','_'),('gef4','_')]:ext(q,k,v)
for aid,parent in [('AXMh','Assk'),('AXMr','Arsk'),('AXMm','AIsr')]:
    m=rec(A,aid,parent)
    ext(m,'areq','');ext(m,'arqa','');ext(m,'aher',0);ext(m,'aite',0)
    ext(m,'alev',1 if aid=='AXMr' else 7)
    art=rec(B,aid,parent)
    if aid=='AXMh':
        ext(art,'anam','Stone Skin');ext(art,'aart',passive)
    for rank in range(7):
        lv=rank+1
        if aid=='AXMh':
            for p,val in enumerate((100.,3.,float(8+2*rank),1,1),1):ext(m,'Ssk'+str(p),val,lv,p)
            ext(art,'atp1','Stone Skin '+str(rank)+'/6',lv);ext(art,'aub1',tips[rank],lv)
        if aid=='AXMm':ext(m,'isr2',0.05*rank,lv,2)
# Ability level and HUD refresh for a newly spawned or transferred giant, and existing army on a research change.
replace('boolean array AXAuthorizedHost','integer array MGCountdown\nboolean array AXAuthorizedHost')
replace('elseif idx==22 or idx==28 then\n            return 52','elseif idx==4 or idx==32 then\n            return 52')
replace('        set msg="Huntress"\n        if alt then\n            set msg="Druid of the Claw (Bear Form)"','        set msg="Dryad"\n        set MGCountdown[GetPlayerId(GetOwningPlayer(b))+1]=0\n        if alt then\n            set msg="Mountain Giant"')
replace("set udg_spawn_unit[52]='eXBr'","set udg_spawn_unit[52]='eXMg'")
replace(" or GetUnitTypeId(udg_ExpDeadUnit_T2) == 'eXBr'",'')
for field,value in dict(HP=2000,armor_type=1,armor=0,att_base=26,att_num_dice=2,att_dice_sides=7,att_CD=2.5,range=128,level=4,bounty_base=57,bounty_num_dice=1,bounty_dice_sides=5).items():
    j,n=re.subn(r'(set udg_unit_'+field+r'\[52\]=)[\d.]+',lambda m:m[1]+str(value),j);assert n==1
j=re.sub(r'(set ffgs_(\w+)\[52\]=ffgs_\2)\[22\]',r'\1[4]',j)
replace('set ffgs_r004_enabled[52]=ffgs_r004_enabled[4]','set ffgs_r004_enabled[52]=false')
replace('function AXFood takes','''function MGApply takes unit u returns nothing
    local integer lv=IMinBJ(6,GetPlayerTechCount(GetOwningPlayer(u),'R004',true))+1
    call SetUnitAbilityLevel(u,'AXMh',lv)
    call SetUnitAbilityLevel(u,'AXMm',lv)
endfunction
function MGSync takes integer pn, player p returns nothing
    local integer rank=IMinBJ(6,GetPlayerTechCount(p,'R004',true))
    local integer i=0
    local unit u
    if rank!=GetPlayerTechCount(p,'RXMg',true) then
        call SetPlayerTechResearched(p,'RXMg',rank)
        loop
            exitwhen i>=BlzGroupGetSize(AXArmy[pn])
            set u=BlzGroupUnitAt(AXArmy[pn],i)
            if GetUnitTypeId(u)=='eXMg' then
                call MGApply(u)
            endif
            set i=i+1
        endloop
        set u=null
    endif
endfunction
function AXFood takes''')
replace('            set n=AXCount(i)','            set n=AXCount(i)\n            call MGSync(i,p)')
replace('            call GroupAddUnit(AXArmy[dest],u)','            call GroupAddUnit(AXArmy[dest],u)\n            if GetUnitTypeId(u)==\'eXMg\' then\n                call MGApply(u)\n            endif')
replace('        if stat == 51 then','        if stat == 52 then\n            call MGApply(ffgs_new_unit[i])\n        elseif stat == 51 then')
replace('        if FFGS_PlayerEligible(idx , pn , udg_number_of_spawned_units[pn]) then','        if AXSlot(idx,pn)!=52 and FFGS_PlayerEligible(idx , pn , udg_number_of_spawned_units[pn]) then')
replace('function FFGS_Tick takes nothing returns nothing\n    local integer idx= 0','''function MGTicks takes nothing returns nothing
    local integer pn=1
    local integer typ
    local integer idx
    loop
        exitwhen pn>12
        set typ=GetUnitTypeId(udg_base[pn])
        set idx=4
        if typ==udg_base_type[32] then
            set idx=32
        endif
        if typ==udg_base_type[idx] and AXSlot(idx,pn)==52 and not udg_balanced and ffgs_spawn_enabled[idx] and ffgs_spawn_unlocked[idx] then
            set MGCountdown[pn]=MGCountdown[pn]+1
            if MGCountdown[pn]>=R2I(12.00/ffgs_tick_seconds+0.5) then
                set MGCountdown[pn]=0
                if FFGS_PlayerEligible(idx,pn,1) then
                    call FFGS_SpawnForPlayer(idx,pn,1)
                endif
            endif
        else
            set MGCountdown[pn]=0
        endif
        set pn=pn+1
    endloop
endfunction
function FFGS_Tick takes nothing returns nothing
    local integer idx= 0
    call MGTicks()''')
assert 'eXBr' not in j and j.count('call MGTicks()')==1
for n,t in [('war3map.w3u',U),('war3mapSkin.w3u',S),('war3map.w3a',A),('war3mapSkin.w3a',B),('war3map.w3q',Q)]:
    data=dump(t);check=parse_object_data(data,n.endswith(('w3a','w3q')))
    assert dump(check)==data
    (src/n).write_bytes(data)
(src/'war3map.j').write_bytes(j.replace('799X Army Choices',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
# Check the staged binary values and both tier paths, including all seven defensive states.
def readext(table,id,k,lv,p,fmt):
    found=[r[2][8:] for r in rows(table)[id][1] if r[0]==k.encode() and r[2][:8]==struct.pack('<ii',lv,p)]
    assert len(found)==1
    return struct.unpack(fmt,found[0])[0]
for tier in ('h00D','h027','h00L','h02K'):
    assert ('AXT1' in get(rows(U)[tier][1],'uabi','').split(','))==(tier in ('h00L','h02K'))
for level in range(7):
    assert readext(A,'AXMh','Ssk3',level+1,3,'<f')==8+level*2
    assert abs(readext(A,'AXMm','isr2',level+1,2,'<f')-.05*level)<1e-6
assert readext(Q,'RXMg','glvl',0,0,'<i')==6
assert 'set ffgs_spawn_interval[4]=6.50' in j and 'set ffgs_spawn_interval[32]=6.50' in j and 'set ffgs_tick_seconds=0.25' in j
assert 'call FFGS_SpawnForPlayer(idx,pn,1)' in j and 'AXSlot(idx,pn)!=52 and FFGS_PlayerEligible' in j
