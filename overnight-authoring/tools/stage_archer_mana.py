"""Lower the Burning Archer starting and maximum mana."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Archer Mana'
base=root/'build/roster-checked/build/799x/799X Hero Tooltips.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='4dd4c60db1be3da1fa2d56abc56c42b9d79ae3680d12654e97539faae2d2ea2a'
stage=root/'build/archer-mana'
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








u=table(a,'u')
mods=rows(u)['nskf'][1]
for field in [b'umpi',b'umpm']:
    row,=[r for r in mods if r[0]==field]
    assert struct.unpack('<i',row[2])==(150,)
    row[2]=struct.pack('<i',125)
assert any(r[0]==b'umpr' and struct.unpack('<f',r[2])==(2.,) for r in mods)
assert any(r[0]==b'amcs' and struct.unpack('<iii',r[2])==(1,0,7) for r in rows(table(a,'a'))['A0GM'][1])
assert 'set udg_unit_att_CD[51]=1.1' in j
payload=dump(u)
assert len(payload)==len(units) and sum(x!=y for x,y in zip(payload,units))==2
(src/'war3map.w3u').write_bytes(payload)
(src/'war3map.j').write_bytes(j.replace('799X Hero Tooltips',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
