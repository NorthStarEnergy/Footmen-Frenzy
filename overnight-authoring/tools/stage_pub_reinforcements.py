"""Stage the Pub reinforcement wave from the verified Mass Tuning build."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Pub Reinforcements'
base=root/'build/pub-mass-tuning/build/799x/799X Pub Mass Tuning.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='c103b3635824a515ceb325bd481ff746d8e898611348f05001fbc0d618b8f4a0'
stage=root/'build/pub-reinforcements'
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

def replace(old,new):
    global j
    assert j.count(old)==1,old
    j=j.replace(old,new)
replace('hashtable FFR7_MassSpeedHash= null','boolean FF_LateMassBatch=false\nhashtable FFR7_MassSpeedHash= null')
replace('    call TimerStart(t, 6.00, false, function FFR7_MassSpeedExpire)','''    if FF_LateMassBatch then
        call TimerStart(t, 10.00, false, function FFR7_MassSpeedExpire)
    else
        call TimerStart(t, 6.00, false, function FFR7_MassSpeedExpire)
    endif''')
replace('function Trig_Mass_START_Actions takes','''function FF_LateMassSpawn takes nothing returns nothing
    local integer pn=1
    call DestroyTimer(GetExpiredTimer())
    if not udg_mass_active or not P67_Enabled() then
        return
    endif
    set FF_LateMassBatch=true
    loop
        exitwhen pn > 12
        if udg_player_active[pn] and FFGS_PlayerEligible(0,pn,5) then
            call FFGS_SpawnForPlayer(0,pn,5)
        endif
        set pn=pn+1
    endloop
    set FF_LateMassBatch=false
endfunction

function Trig_Mass_START_Actions takes''')
replace('        set udg_t_mass=ffgs_mass_duration_normal','''        set udg_t_mass=ffgs_mass_duration_normal
        if P67_Enabled() then
            set udg_t_mass=udg_t_mass+30.00
            call TimerStart(CreateTimer(), udg_t_mass-45.00, false, function FF_LateMassSpawn)
        endif''')
replace('    set udg_t_colossal_initial=290.00','''    set udg_t_colossal_initial=290.00
    if P67_Enabled() then
        set udg_t_colossal_initial=udg_t_colossal_initial+30.00
    endif''')
j=j.replace('799X Pub Mass Tuning',name)
assert j.count('function FF_LateMassSpawn)')==1 and j.count('set FF_LateMassBatch=true')==1
(src/'war3map.j').write_bytes(j.encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
