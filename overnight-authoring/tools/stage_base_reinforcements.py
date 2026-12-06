"""Stage the Pub reinforcement wave from the verified Mass Tuning build."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Base Reinforcements'
base=root/'build/pub-reinforcements/build/799x/799X Pub Reinforcements.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='8564e523a03bf948b52cda47b857c833b6946a17135348740d069eb1d55a8758'
stage=root/'build/base-reinforcements'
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

# Spawn just in front of the owner's barracks, spread across its exit.
replace('        if idx == 0 then\n            set sequence=', '''        if FF_LateMassBatch and idx == 0 then
            set heading=Atan2(ffgs_center_y-GetUnitY(udg_base[pn]),ffgs_center_x-GetUnitX(udg_base[pn]))
            set x=GetUnitX(udg_base[pn])+208.00*Cos(heading)-I2R(i-3)*48.00*Sin(heading)
            set y=GetUnitY(udg_base[pn])+208.00*Sin(heading)+I2R(i-3)*48.00*Cos(heading)
            set heading=heading*bj_RADTODEG
        elseif idx == 0 then
            set sequence=''')
line='    set baseXP = I2R(P80_BaseXP(GetUnitLevel(victim), IsUnitType(victim, UNIT_TYPE_HERO)))'
replace(line,line+"\n    if GetUnitTypeId(victim) == 'h060' or GetUnitTypeId(victim) == 'hfoo' then\n        set baseXP = baseXP - 1.00\n    endif")
import struct
from map_archive import parse_object_data
ver,tabs=parse_object_data(units)
out=bytearray(ver)
seen=[]
for tab in tabs:
    out.extend(struct.pack('<i',len(tab)))
    for ids,mods in tab:
        out.extend(ids+struct.pack('<i',len(mods)))
        uid=ids[4:8] if ids[4:8]!=bytes(4) else ids[:4]
        for key,kind,val,end in mods:
            if uid in (b'h060',b'hfoo') and key==b'umvs':
                assert kind==0 and struct.unpack('<i',val)==(310,)
                seen.append(uid)
                val=struct.pack('<i',320)
            out.extend(key+struct.pack('<i',kind)+val+end)
assert sorted(seen)==[b'h060',b'hfoo'] and sum(a!=b for a,b in zip(out,units))==2 and len(out)==len(units)
(src/'war3map.w3u').write_bytes(out)
(src/'war3map.j').write_bytes(j.replace('799X Pub Reinforcements',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
