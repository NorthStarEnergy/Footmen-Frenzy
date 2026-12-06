"""Increase Ghoul attack frequency and mean damage."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Ghoul Attack'
base=root/'build/hero-trigger-fixes/build/799x/799X Hero Trigger Fixes.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='655e18ddbcd3e414270a05178dc5d37973f9ab821f6b8477b940c4ade62fdae7'
stage=root/'build/ghoul-attack'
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
mods=rows(u)['ugho'][1]
for weapon,base_dmg,interval in [('1',16,1.047619048),('2',6,0.952380952)]:
    def field(k):return next(r for r in mods if r[0]==('ua'+weapon+k).encode())
    assert struct.unpack('<i',field('d')[2])[0]==2 and struct.unpack('<i',field('s')[2])[0]==3
    assert abs(struct.unpack('<f',field('c')[2])[0]-interval)<1e-6
    assert struct.unpack('<i',field('b')[2])[0]==base_dmg
    average=base_dmg+4
    assert average%10==0
    field('b')[2]=struct.pack('<i',base_dmg+average//10)
    field('c')[2]=struct.pack('<f',interval/1.2)
for idx in [17,44]:
    assert f"set udg_spawn_unit[{idx}]='ugho'" in j
    replace(f'set udg_unit_att_base[{idx}]=16',f'set udg_unit_att_base[{idx}]=18')
    replace(f'set udg_unit_att_CD[{idx}]=1.047619048',f'set udg_unit_att_CD[{idx}]=0.873015873')
(src/'war3map.w3u').write_bytes(dump(u))
(src/'war3map.j').write_bytes(j.replace('799X Hero Trigger Fixes',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
