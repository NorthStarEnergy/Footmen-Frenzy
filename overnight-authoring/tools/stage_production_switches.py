"""Add a free 60-second lock to each production switch."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Production Switches'
base=root/'build/marine-pace/build/799x/799X Marine Pace.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='444e4064546dcd51a2cd6f51fa61978f0fa9f88b0945a341b64f9e0da977ad09'
stage=root/'build/production-switches'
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






A=table(a,'a');S=table(a,'a',True)
for i in range(5):
    aid=f'AXT{i}'
    mods=rows(A)[aid][1]
    cd,=[m for m in mods if m[0]==b'acdn'];mana,=[m for m in mods if m[0]==b'amcs']
    assert cd[2][-4:]==bytes(4) and mana[2][-4:]==bytes(4)
    cd[2]=cd[2][:-4]+struct.pack('<f',60.)
    tip,=[m for m in rows(S)[aid][1] if m[0]==b'aub1']
    tip[2]=tip[2][:-1]+b' Free to switch. This building must keep the new selection for 60 seconds.\0'
for n,obj in [('war3map.w3a',A),('war3mapSkin.w3a',S)]:
    payload=dump(obj)
    assert dump(parse_object_data(payload,True))==payload
    (src/n).write_bytes(payload)
replace('function AXSwitch takes','''function AXUnlockProduction takes nothing returns nothing
    local timer t=GetExpiredTimer()
    local integer k=GetHandleId(t)
    local unit b=LoadUnitHandle(AXState,k,0)
    call RemoveSavedHandle(AXState,GetHandleId(b),-60)
    call FlushChildHashtable(AXState,k)
    call DestroyTimer(t)
    set b=null
    set t=null
endfunction
function AXSwitch takes''')
replace("    if id=='AXT0' then","""    local timer lock
    if id!='AXT0' and id!='AXT1' and id!='AXT2' and id!='AXT3' and id!='AXT4' then
        set b=null
        return
    endif
    if HaveSavedHandle(AXState,key,-60) then
        set b=null
        return
    endif
    if id=='AXT0' then""")
replace('    call SaveBoolean(AXState,key,typ,alt)','''    call SaveBoolean(AXState,key,typ,alt)
    set lock=CreateTimer()
    call SaveTimerHandle(AXState,key,-60,lock)
    call SaveUnitHandle(AXState,GetHandleId(lock),0,b)
    call TimerStart(lock,60.,false,function AXUnlockProduction)
    set lock=null''')
(src/'war3map.j').write_bytes(j.replace('799X Marine Pace',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
