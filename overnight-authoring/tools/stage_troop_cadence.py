"""Limit Ghoul structure damage while preserving attack speed."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Troop Cadence'
base=root/'build/ghoul-siege-40/build/799x/799X Ghoul Siege 40.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='36e2486016440d6ead1077a2fb015deb30d22b7dfd56715fbdd1c9f249fdd9aa'
stage=root/'build/troop-cadence'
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




for idx in (1,34,4,32,10,40):
    old='6.25' if idx in (10,40) else '6.50'
    new='6.50' if idx in (10,40) else '7.00'
    replace(f'ffgs_spawn_interval[{idx}]={old}',f'ffgs_spawn_interval[{idx}]={new}')
mg=j[j.index('function MGTicks takes'):].split('endfunction')[0]+'endfunction'
ba=mg.replace('MGTicks','BATicks').replace('MGCountdown','BACountdown').replace('idx=4','idx=17').replace('[32]','[44]').replace('idx=32','idx=44').replace('==52','==51').replace('15.00','6.00').replace('idx,pn,1','idx,pn,udg_number_of_spawned_units[pn]')
replace(mg,mg+'\n'+ba)
replace('integer array MGCountdown','integer array BACountdown\ninteger array MGCountdown')
replace('call MGTicks()','call MGTicks()\n    call BATicks()')
replace('if AXSlot(idx,pn)!=52 and','if AXSlot(idx,pn)!=52 and AXSlot(idx,pn)!=51 and')
replace('set msg="Ghoul"','set BACountdown[GetPlayerId(GetOwningPlayer(b))+1]=0\n        set msg="Ghoul"')
(src/'war3map.j').write_bytes(j.replace(base.stem,name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
