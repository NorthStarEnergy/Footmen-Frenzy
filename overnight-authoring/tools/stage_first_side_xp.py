"""Stage the Pub reinforcement wave from the verified Mass Tuning build."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X First Side XP'
base=root/'build/base-reinforcements/build/799x/799X Base Reinforcements.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='bdb14b1f45a4445bcdb461e2236a18e15769d4133f7acf615ce926d8b7649275'
stage=root/'build/first-side-xp'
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


replace('boolean FF_LateMassBatch=false','group FF_FirstSideOgres=null\nboolean FF_LateMassBatch=false')
replace('        set P80_Rewards = InitHashtable()','        set P80_Rewards = InitHashtable()\n        set FF_FirstSideOgres=CreateGroup()')
needle='                        set udg_spawned_colo=GetLastCreatedUnit()'
start=j.index('            set udg_X_colo=3',j.index('function Trig_colossal_spawn_Actions '))
pos=j.index(needle,start)+len(needle)
assert 'udg_colossal_number_of_units[udg_X_colo]' in j[start:pos]
j=j[:pos]+"""
                        if udg_colossal_wave == 1 and udg_X_colo == 3 and P67_Enabled() then
                            call GroupAddUnit(FF_FirstSideOgres, udg_spawned_colo)
                        endif"""+j[pos:]
line='    set baseXP = I2R(P80_BaseXP(GetUnitLevel(victim), IsUnitType(victim, UNIT_TYPE_HERO)))'
replace(line,line+'\n    if IsUnitInGroup(victim, FF_FirstSideOgres) then\n        set baseXP=baseXP+7.00\n    endif')
replace('    call P80_OnDeath()','    call P80_OnDeath()\n    if IsUnitInGroup(GetTriggerUnit(), FF_FirstSideOgres) then\n        call GroupRemoveUnit(FF_FirstSideOgres, GetTriggerUnit())\n    endif')
for token in ["set udg_colossal_unit_type[1]='n04I'",'set udg_colossal_unit_id[3]=1','set udg_colossal_number_of_units[3]=5']:
    assert token in j
assert j.count('call GroupAddUnit(FF_FirstSideOgres')==1
assert 1752+(1390+5*7)*2//3==2702
(src/'war3map.j').write_bytes(j.replace('799X Base Reinforcements',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
