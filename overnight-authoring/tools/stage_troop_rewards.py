"""Rebalance 799X production and restore W RC6 base bounty rolls."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Troop Rewards'
base=root/'build/troop-cadence/build/799x/799X Troop Cadence.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='2eb8fb3614764b4cb47d2c9754f5c31f87eb97609660988ba547443dce32e476'
stage=root/'build/troop-rewards'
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





import struct
from map_archive import parse_object_data
from restore_rc6_item_text import dump
wpath=Path.home()/'Documents/Warcraft III/Maps/Reforged Footmen Frenzy/Reforged_Footmen_Frenzy_v7.9.9W-rc6.w3x'
with Archive(json.load(open(root/'tools.local.json'))['stormlib'],wpath) as arc:
    w=arc.read('war3map.j').decode()
def pattern(key,i):
    return rf'(?m)(set {key}\[{i}\]=)[\d.]+(?=\s*$)'
def setval(key,i,v):
    global j
    j,n=re.subn(pattern(key,i),lambda m:m[1]+str(v),j)
    assert n>=1,(key,i)
pairs=[21,23,22,24,25,3,4,5,1,2,13,7,8,9,10,11,12,6,17,19,15,20,18,14,16]
def slots(i):return [i]+([26+pairs.index(i)] if i in pairs else [])
for i,rate in {21:6.75,23:6.75,16:6.25,6:6.75,24:8,25:8.5,3:6.25,22:6.75,17:5.75,13:6.5,19:6.25,7:7,8:7.5,9:6.25,20:6.25,10:6.75,11:7}.items():
    for idx in slots(i):setval('ffgs_spawn_interval',idx,rate)
replace('R2I(15.00/ffgs_tick_seconds','R2I(12.00/ffgs_tick_seconds')
ba=j[j.index('function BATicks takes'):].split('endfunction')[0]+'endfunction'
gr=ba.replace('BATicks','GruntTicks').replace('BACountdown','GruntCountdown').replace('idx=17','idx=16').replace('[44]','[50]').replace('idx=44','idx=50').replace('==51','==54')
replace(ba,ba.replace('6.00/','6.25/')+'\n'+gr)
replace('integer array BACountdown','integer array GruntCountdown\ninteger array BACountdown')
replace('call BATicks()','call BATicks()\n    call GruntTicks()')
replace('AXSlot(idx,pn)!=51 and','AXSlot(idx,pn)!=51 and AXSlot(idx,pn)!=54 and')
replace('set msg="Berserker"','set GruntCountdown[GetPlayerId(GetOwningPlayer(b))+1]=0\n        set msg="Berserker"')
mods={17:{'att_CD':0.9,'range':125},18:{'att_CD':1.1},51:{'HP':540},52:{'range':140},53:{'att_CD':1.25},54:{'range':115,'att_CD':1.1,'armor':2}}
for i,dd in mods.items():
    for idx in slots(i):
        for k,v in dd.items():setval('udg_unit_'+k,idx,v)
for idx in range(56):
    srcidx={17:3,44:3,51:17,52:4,53:1,54:16,55:10}.get(idx,idx)
    for k in ['base','num_dice','dice_sides']:
        key='udg_unit_bounty_'+k
        v=int(re.search(pattern(key,srcidx).replace(r'[\d.]+',r'(\d+)'),w)[2])
        if k=='base':v+={17:-2,44:-2,54:-2,52:5}.get(idx,0)
        setval(key,idx,v)
replace("    if IsUnitInGroup(victim, FF_FirstSideOgres) then","    if GetUnitTypeId(victim)=='ugho' then\n        set baseXP=baseXP-1.00\n    elseif GetUnitTypeId(victim)=='eXMg' then\n        set baseXP=baseXP+5.00\n    endif\n    if IsUnitInGroup(victim, FF_FirstSideOgres) then")
u=parse_object_data(units,False)
rows={(h[4:8] if h[4] else h[:4]).decode():m for tab in u[1] for h,m in tab}
def obj(uid,k,val):
    ms=rows[uid];key=k.encode();t=int(isinstance(val,float));b=struct.pack('<f' if t else '<i',val)
    for m in ms:
        if m[0]==key:
            assert (t and m[1] in (1,2)) or (not t and m[1]==0), (uid,k,m[1],t)
            m[2]=b
            return
    ms.append([key,t,b,bytes(4)])
for uid,fields in {'ugho':{'umvs':370,'ua1c':0.9,'ua2c':0.82,'ua1r':125,'ua2r':125},'eXMg':{'ua1r':140},'ogru':{'ua1r':115,'ua1c':1.1,'udef':2},'hmil':{'ua1c':1.1},'hXMr':{'ua1c':1.25},'nskf':{'uhpm':540}}.items():
    for k,v in fields.items():obj(uid,k,v)
payload=dump(u)
assert dump(parse_object_data(payload,False))==payload
(src/'war3map.w3u').write_bytes(payload)
(src/'war3map.j').write_bytes(j.replace(base.stem,name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])

with Archive(json.load(open(root/'tools.local.json'))['stormlib'],base) as arc:
    for n in ['war3map.w3a','war3mapSkin.w3a','war3map.wts','war3mapSkin.w3u','war3map.w3u']:
        raw=(src/n).read_bytes() if (src/n).exists() else arc.read(n)
        updated=raw.replace(b'One Giant every 15 seconds',b'One Giant every 12 seconds')
        if updated!=raw:(src/n).write_bytes(updated)
