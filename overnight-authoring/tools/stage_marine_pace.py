"""Reduce Marine attack frequency five percent."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Marine Pace'
base=root/'build/tier-research/build/799x/799X Tier Research.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='4b4c43c484fc1a650f0f5a7f7735519ba929a8b0dfb0c1da6bf6033fc408e9ba'
stage=root/'build/marine-pace'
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





old=1.227272727
new=old/0.95
replace(f'set udg_unit_att_CD[53]={old}',f'set udg_unit_att_CD[53]={new:.9f}')
u=table(a,'u')
m,=[r for r in rows(u)['hXMr'][1] if r[0]==b'ua1c']
assert abs(struct.unpack('<f',m[2])[0]-old)<1e-6
m[2]=struct.pack('<f',new)
(src/'war3map.w3u').write_bytes(dump(u))
(src/'war3map.j').write_bytes(j.replace('799X Tier Research',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
