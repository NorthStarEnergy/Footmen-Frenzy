"""Limit Ghoul structure damage while preserving attack speed."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Ghoul Siege'
base=root/'build/ghoul-attack/build/799x/799X Ghoul Attack.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='c5e7839f911af5248897724682658154a3555142049ccf0306dd494361f592b0'
stage=root/'build/ghoul-siege'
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










u=table(a,'u');mods=rows(u)['ugho'][1]
def field(key):return next(r for r in mods if r[0]==key)
assert field(b'ua2g')[2]==b'structure\0' and b'structure' not in field(b'ua1g')[2]
assert struct.unpack('<i',field(b'ua2b')[2])==(7,)
# Preserve the attack cadence but use a separate, low-damage 1d3+2 structure weapon.
field(b'ua2b')[2]=struct.pack('<i',2)
assert struct.unpack('<i',field(b'ua2d')[2])==(2,)
field(b'ua2d')[2]=struct.pack('<i',1)
assert struct.unpack('<i',field(b'ua2s')[2])==(3,)
payload=dump(u)
assert len(payload)==len(units) and sum(x!=y for x,y in zip(payload,units))==2
(src/'war3map.w3u').write_bytes(payload)
(src/'war3map.j').write_bytes(j.replace('799X Ghoul Attack',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
