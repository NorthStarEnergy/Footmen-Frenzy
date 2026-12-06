"""Stage Night Elf Mountain Giants from the verified Army Choices build."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Giant Melee'
base=root/'build/giant-damage/build/799x/799X Giant Damage.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='ed6af6244b713716d4d49efb19eae61a01fec7c29afe3e6ef12b15c22f0391d0'
stage=root/'build/giant-melee'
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


replace('set udg_unit_att_base[52]=100','set udg_unit_att_base[52]=51')
replace('set udg_unit_att_CD[52]=2.5','set udg_unit_att_CD[52]=1.5')
u=table(a,'u')
for field,fmt,old,new in [(b'ua1b','<i',100,51),(b'ua1c','<f',2.5,1.5)]:
    mod,=[r for r in rows(u)['eXMg'][1] if r[0]==field]
    assert struct.unpack(fmt,mod[2])==(old,)
    mod[2]=struct.pack(fmt,new)
assert 'MGCountdown[pn]>=R2I(15.00/' in j and 'set udg_unit_att_num_dice[52]=2' in j and 'set udg_unit_att_dice_sides[52]=7' in j
(src/'war3map.w3u').write_bytes(dump(u))
(src/'war3map.j').write_bytes(j.replace('799X Giant Damage',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
