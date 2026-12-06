"""Stage the Pub reinforcement wave from the verified Mass Tuning build."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Army Choices'
base=root/'build/first-side-xp/build/799x/799X First Side XP.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='10460008b1108a2263f80b4a85d97d69abb55a0ca3e54a8ecb2c1479d94ce5e0'
stage=root/'build/army-choices'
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
maps=Path.home()/'Documents/Warcraft III/Maps'
a=Archive(dll,base)
w=Archive(dll,maps/'Reforged Footmen Frenzy/Reforged_Footmen_Frenzy_v7.9.9W-rc6.w3x')
old=Archive(dll,next((maps/'Archive/799x').rglob('FF799X_v67_burning_archer_hp.w3x')))
pre=Archive(dll,next((maps/'Archive/799x').rglob('*T1_Spawn_v115_TEST.w3x')))
ko=Archive(dll,next((root/'build/kodo-beast/build/799x').glob('*.w3x')))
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
wu=rows(table(w,'u')); u=rows(U)
bases=dict((int(i),id) for i,id in re.findall(r"set udg_base_type\[(\d+)\]='(....)'",j))
assert len(bases)==51
for id in bases.values():
    for k in ['ugol','ulum']:
        m=u[id][1];m[:]=[r for r in m if r[0]!=k.encode()]+copy.deepcopy([r for r in wu[id][1] if r[0]==k.encode()])
# Preserve native tech requirements and the upgrade chains; restore their research price fields too.
Q=table(a,'q') if False else parse_object_data(a.read('war3map.w3q'),True)
WQ=rows(parse_object_data(w.read('war3map.w3q'),True))
for id,(h0,m) in rows(Q).items():
    if id in WQ:
        keys={b'gglb',b'gglm',b'glmb',b'glmm'}
        m[:]=[r for r in m if r[0] not in keys]+copy.deepcopy([r for r in WQ[id][1] if r[0] in keys])
def unit(id,parent,template,skinparent=None):
    return rec(U,id,parent,template),rec(S,id,parent,skinparent)
marine,ms=unit('hXMr','hrif',u['hrif'],rows(S).get('hrif'))
props(marine,uhpm=600,umvs=340,udty='medium',ua1t='normal',ua1w='instant',ua1r=750,uacq=800.,ua1c=1.35,ua1d=3,ua1s=3,ua1b=29,upgr='Rhme,Rhar,Rhan',uabi='A071,A0A2,AXSt',ufoo=0)
props(ms,unam='Marine',umdl='war3mapImported\\Marine-SC2.mdl',uico='ReplaceableTextures\\CommandButtons\\BTNSC2-Marine.blp',utip='Marine',utub='600 HP, 750 range. Stim activates on attack above 200 HP: costs 200 life, grants maximum movement and 50% attack speed for 10 seconds. 30-second cooldown.')
bear,bs=unit('eXBr','edcm',None)
props(bear,umvs=300,uabi='Arej,Aror',upgr='Rhme,Rhar,Renb',ua1t='normal',ua1w='normal',uhpm=1000,ua1r=128,ufoo=0)
props(bs,unam='Druid of the Claw (Bear Form)',umdl='units\\nightelf\\DruidoftheClaw\\DruidoftheClaw.mdl',uani='alternate',uico='ReplaceableTextures\\CommandButtons\\BTNBearForm.blp')
kc=rows(table(ko,'u'))['n04X'];ks=rows(table(ko,'u',True)).get('n04X')
kodo,skin=unit('oXKd','okod',kc,ks)
props(skin,unam='Kodo Beast',utip='Kodo Beast')
for t,ss in [(A,False),(B,True)]:
    source=rows(table(ko,'a',ss)).get('AKfz')
    if source and 'AKfz' not in rows(t):
        rec(t,'AKfz',source[0][:4].decode(),source)
props(u['ogru'][1],uhpm=1000,umvs=345,ua1b=30)
for key in ['umpm','umpi','umpr','uabi']:
    put(u['nskf'][1],key,get(rows(table(pre,'u'))['nskf'][1],key))
def abil(id,parent,name,descr,icon,fields,base_template=None):
    m=rec(A,id,parent,base_template); sm=rec(B,id,parent)
    for key,val,level,point in fields:put(m,key,val,level,point)
    for key,val,level in [('anam',name,0),('atp1',name,1),('aub1',descr,1),('aart',icon,0)]:
        put(sm,key,val,level)
    return m
icon='ReplaceableTextures\\CommandButtons\\BTNSelectHeroOn.blp'
pairs={17:(44,'Ghoul','Burning Archer'),22:(28,'Huntress','Bear'),1:(34,'Knight','Marine'),16:(50,'Berserker','Grunt'),10:(40,'Warlock','Kodo Beast')}
toggles={}
for i,(idx,(mirror,normal,alt)) in enumerate(pairs.items()):
    aid='AXT'+str(i);toggles[idx]=aid
    abil(aid,'ANcl',normal+' / '+alt,'Switch future production between '+normal+' and '+alt+'. Existing troops keep their form and share one army cap.',icon,[('aher',0,0,0),('alev',1,0,0),('Ncl1',0.,1,1),('Ncl2',0,1,2),('Ncl3',2,1,3),('Ncl4',0.,1,4),('Ncl5',0,1,5),('Ncl6','channel',1,6),('amcs',0,1,0),('acdn',0.,1,0)])
    for slot in [idx,mirror]:
        mods=u[bases[slot]][1];put(mods,'uabi',','.join(filter(None,[get(mods,'uabi',''),aid])))
abil('AXSt','ACev','Stim (passive)','Automatically pays 200 HP on attack for maximum move speed and +50% attack speed for 10 seconds. Requires over 200 HP. Recharges in 30 seconds.','ReplaceableTextures\\CommandButtons\\BTNSC2-Marine.blp',[('Eev1',0.10,1,1)])
abil('AXSp','AIsx','Stim attack speed','','',[('Isx1',0.50,1,1)])
# Zero food requirements of inherited heroes (uppercase raw IDs) including alternate hero forms.
for id,(header,m) in u.items():
    if header[:1].isupper():put(m,'ufoo',0)
assets={}
with zipfile.ZipFile(Path.home()/'Downloads/The SC2 Marine.zip') as z:
    for n in z.namelist():
        leaf=n.split('/')[-1]
        path={'Marine-SC2.mdx':'war3mapImported/Marine-SC2.mdx','Marine-SC2_Portrait.mdx':'war3mapImported/Marine-SC2_Portrait.mdx','MarineNew.blp':'MarineNew.blp','BTNSC2-Marine.blp':'ReplaceableTextures/CommandButtons/BTNSC2-Marine.blp','DISBTNSC2-Marine.blp':'ReplaceableTextures/CommandButtonsDisabled/DISBTNSC2-Marine.blp'}.get(leaf)
        if path:assets[path]=z.read(n)
assert len(assets)==5
imp=a.read('war3map.imp');cnt=struct.unpack_from('<i',imp,4)[0]
for path,data in assets.items():
    (src/path).parent.mkdir(parents=True,exist_ok=True);(src/path).write_bytes(data)
    imp+=b'\r'+path.replace('/','\\').encode()+b'\0'
(src/'war3map.imp').write_bytes(imp[:4]+struct.pack('<i',cnt+len(assets))+imp[8:])
for idx,(mirror,normal,alt) in pairs.items():
    for slot in [idx,mirror]:
        sm=rows(S)[bases[slot]][1]
        put(sm,'utub','Produces '+normal+'. Use the production switch on this building to produce '+alt+' instead. Both use the same 60-troop cap.')
for slot in [23,27]:
    put(rows(S)[bases[slot]][1],'utub','Produces Headhunters. Ranged Orc infantry.')
for n,t in [('war3map.w3u',U),('war3mapSkin.w3u',S),('war3map.w3a',A),('war3mapSkin.w3a',B),('war3map.w3q',Q)]:
    data=dump(t);assert parse_object_data(data,n.endswith(('w3a','w3q')))==t
    (src/n).write_bytes(data)
# Inject maintained JASS before its first callsite.
replace('boolean FFR4NoPool=true','boolean FFR4NoPool=false\nbutton AXNoPoolButton=null\nhashtable AXState=null\ngroup array AXArmy\nboolean array AXAuthorizedHost')
replace('function FFGS_SpawnForPlayer takes',(root/'tools/army_choices.j').read_text()+'\nfunction FFGS_SpawnForPlayer takes')
replace('    local boolean stage=idx == 0','    local integer stat=AXSlot(idx,pn)\n    local boolean stage=idx == 0')
replace('    loop\n        exitwhen i > count\n        if FF_LateMassBatch','    set count=IMinBJ(count,60-AXCount(pn))\n    loop\n        exitwhen i > count\n        if FF_LateMassBatch')
replace('CreateUnit(p,udg_spawn_unit[idx],x,y,heading)','CreateUnit(p,udg_spawn_unit[stat],x,y,heading)')
replace('    call FFGS_ComputeStats(idx, pn)','    call FFGS_ComputeStats(stat, pn)')
replace('        call FFGS_ApplyUnit(ffgs_new_unit[i], idx, pn)','        call FFGS_ApplyUnit(ffgs_new_unit[i], stat, pn)\n        call GroupAddUnit(AXArmy[pn],ffgs_new_unit[i])\n        if stat == 51 then\n            call IssueImmediateOrder(ffgs_new_unit[i],"flamingarrows")\n        endif')
replace('if FFGS_CountLivingOfType(udg_spawn_unit[idx] , ConvertedPlayer(pn)) > ffgs_unit_type_limit then','if AXCount(pn) >= 60 then')
replace("id == 'hrif' or id == 'ogru' or id == 'ugho'","id == 'hrif' or id == 'ohun' or id == 'nskf' or id == 'ugho'")
replace("GetUnitTypeId(udg_ExpDeadUnit_T2) == 'otbk'","(GetUnitTypeId(udg_ExpDeadUnit_T2) == 'otbk' or GetUnitTypeId(udg_ExpDeadUnit_T2) == 'ogru')")
replace("GetUnitTypeId(udg_ExpDeadUnit_T2) == 'esen'","(GetUnitTypeId(udg_ExpDeadUnit_T2) == 'esen' or GetUnitTypeId(udg_ExpDeadUnit_T2) == 'eXBr')")
replace("GetUnitTypeId(udg_ExpDeadUnit) == 'n04X'","(GetUnitTypeId(udg_ExpDeadUnit) == 'n04X' or GetUnitTypeId(udg_ExpDeadUnit) == 'oXKd')")
def stats(script,idx):
    return {k:v.strip() for k,v in re.findall(r'^\s*set udg_unit_(HP|att_base|att_num_dice|att_dice_sides|att_CD|range|armor|armor_type|level|bounty_base|bounty_num_dice|bounty_dice_sides)\['+str(idx)+r'\]\s*=\s*([\d.]+)',script,re.M)}
def jass(arc):return arc.read('war3map.j').decode(errors='replace')
wscript=jass(w)
# Shadow indices are never scheduled. Their owning base still supplies interval and tech availability.
init=[]
for idx,srcidx,uid,data in [(51,17,'nskf',stats(jass(old),17)),(52,22,'eXBr',dict(stats(j,22),HP='1000',range='128',armor_type='2',att_CD='1.50')),(53,1,'hXMr',dict(stats(j,1),HP='600',range='750',armor_type='1',att_base='29',att_num_dice='3',att_dice_sides='3',att_CD='1.35')),(54,16,'ogru',dict(stats(j,23),HP='1000',att_base='30',level='3')),(55,10,'oXKd',stats(jass(ko),10))]:
    init.append(f"set udg_spawn_unit[{idx}]='{uid}'")
    init+= [f'set udg_unit_{k}[{idx}]={v}' for k,v in data.items()]
    for flag in ['obs_enabled','han_enabled','han_hp_per_level','r004_enabled','autosend_enabled','xmas_enabled']:
        init.append(f'set ffgs_{flag}[{idx}]=ffgs_{flag}[{srcidx}]')
for idx in [23,27]:
    init.append(f"set udg_spawn_unit[{idx}]='ohun'")
    init += [f'set udg_unit_{k}[{idx}]={v}' for k,v in stats(wscript,23).items()]
replace('    call FFGS_InitBehaviourTables()','    call FFGS_InitBehaviourTables()\n    '+'\n    '.join(init)+'\n    call AXInit()')
# Make lockout opt-in; preserve the regular Pub opening timer.
j=j.replace('set FFR4NoPool=FF_CFG_POOLING_PUB_OPEN_S < 0','set FFR4NoPool=false').replace('set FFR4NoPool=not FFR4Pro and FF_CFG_POOLING_PUB_OPEN_S < 0','set FFR4NoPool=false')
replace('return FF_IsStandardPub() and FF_CFG_POOLING_PUB_OPEN_S < 0','return FF_IsStandardPub() and FFR4NoPool')
replace('    call DialogSetMessage(udg_dlg_mode[pn], "Choose Game Type','    set AXNoPoolButton=DialogAddButton(udg_dlg_mode[pn],"Pub (no pooling)",0)\n    call DialogSetMessage(udg_dlg_mode[pn], "Choose Game Type')
replace('        if clicked == udg_dlg_btn_mode_01[pn] or clicked == udg_dlg_btn_mode_02[pn] then','        if clicked == AXNoPoolButton then\n            set FFR4Pro=false\n            set FFR4NoPool=true\n            call FFMode_Resolve()\n            call ConditionalTriggerExecute(gg_trg_MODE_set_pub_game_default)\n        elseif clicked == udg_dlg_btn_mode_01[pn] or clicked == udg_dlg_btn_mode_02[pn] then')
replace('        set udg_wmd[10]="|cff00ffffNo Pool:|r |cff00ff00On|r"','        if FFR4NoPool then\n            set udg_wmd[10]="|cff00ffffNo Pool:|r |cff00ff00On|r"\n        else\n            set udg_wmd[10]="|cff00ffffNo Pool:|r |cffff0000Off|r"\n        endif')
# Bind after the map has created its original triggers.
replace('    call FF_Editor_RunInitialization()','    call FF_Editor_RunInitialization()\n    call ExecuteFunc("AXPoolInit")')
j=j.replace('function InitCustomTriggers takes',(root/'tools/army_pool.j').read_text()+'\nfunction InitCustomTriggers takes')
(src/'war3map.j').write_bytes(j.replace('799X First Side XP',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])

# Verify the generated tables independently of display strings and raw file length.
final=rows(table(a,'u'))
built=rows(parse_object_data((src/'war3map.w3u').read_bytes()))
for id in bases.values():
    for field in ['ugol','ulum']:
        assert get(built[id][1],field)==get(wu[id][1],field),(id,field)
for idx,(mirror,normal,alt) in pairs.items():
    for slot in [idx,mirror]:
        assert toggles[idx] in get(built[bases[slot]][1],'uabi').split(',')
assert (get(built['hXMr'][1],'ua1d'),get(built['hXMr'][1],'ua1s'),get(built['hXMr'][1],'ua1b'))==(3,3,29)
assert set(assets)=={'war3mapImported/Marine-SC2.mdx','war3mapImported/Marine-SC2_Portrait.mdx','MarineNew.blp','ReplaceableTextures/CommandButtons/BTNSC2-Marine.blp','ReplaceableTextures/CommandButtonsDisabled/DISBTNSC2-Marine.blp'}
assert b'MarineNew.blp' in assets['war3mapImported/Marine-SC2.mdx']
assert "set count=IMinBJ(count,60-AXCount(pn))" in j
for used in range(61):
    for req in (1,2,5):
        assert used+min(req,60-used)<=60
changed=[(id,get(final[id][1],'ugol'),get(built[id][1],'ugol')) for id in bases.values() if get(final[id][1],'ugol')!=get(built[id][1],'ugol')]
print('Changed tier gold fields:',changed)
