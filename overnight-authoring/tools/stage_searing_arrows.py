"""Shift Burning Archer damage toward its mana-consuming arrows."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Searing Arrows'
base=root/'build/production-switches/build/799x/799X Production Switches.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='5ca0527ec8a3e0f79ef6a0c30ef8b55c9f9eabecc2f4a27c5e893ad8c8351013'
stage=root/'build/searing-arrows'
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







replace('set udg_unit_att_base[51]=36','set udg_unit_att_base[51]=28')
u=table(a,'u'); archer=rows(u)['nskf'][1]
assert not any(r[0]==b'ua1b' for r in archer)
archer.append([b'ua1b',0,struct.pack('<i',28),bytes(4)])
A=table(a,'a');S=table(a,'a',True)
mods=rows(A)['A0GM'][1]
d,=[r for r in mods if r[0]==b'Hfa1' and struct.unpack('<i',r[2][:4])==(1,)]
assert struct.unpack('<f',d[2][-4:])==(5.,)
d[2]=d[2][:-4]+struct.pack('<f',10.)
assert any(r[0]==b'amcs' and struct.unpack('<iii',r[2])==(1,0,7) for r in mods)
for r in rows(S)['A0GM'][1]:
    if r[0] in [b'aub1',b'arut']:r[2]=r[2][:8]+b'Adds 10 damage per arrow for 7 mana per shot.\0'
    if r[0]==b'atp1':r[2]=r[2][:8]+b'Searing Arrows\0'
for n,t,ext in [('war3map.w3u',u,False),('war3map.w3a',A,True),('war3mapSkin.w3a',S,True)]:
    data=dump(t);assert dump(parse_object_data(data,ext))==data
    (src/n).write_bytes(data)
(src/'war3map.j').write_bytes(j.replace('799X Production Switches',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])

