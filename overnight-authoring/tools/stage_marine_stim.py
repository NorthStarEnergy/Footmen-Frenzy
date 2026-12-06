"""Tune Marine damage and Stim from the verified Akama Update build."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Marine Stim'
base=root/'build/akama-cleanup/build/799x/799X Akama Update.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='f39e7b658d2c0c8fb1ba2944f2b14278699eb68f90825ea0d4912c6adc6c34d6'
stage=root/'build/marine-stim'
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



replace('set udg_unit_att_base[53]=29','set udg_unit_att_base[53]=39')
replace('GetWidgetLife(u)>200.405','GetWidgetLife(u)>100.405')
replace('GetWidgetLife(u)-200.','GetWidgetLife(u)-100.')
u=table(a,'u')
mod,=[r for r in rows(u)['hXMr'][1] if r[0]==b'ua1b']
assert struct.unpack('<i',mod[2])==(29,)
mod[2]=struct.pack('<i',39)
(src/'war3map.w3u').write_bytes(dump(u))
for ext,id in [('a','AXSt'),('u','hXMr')]:
    obj=table(a,ext,True)
    changed=0
    for r in rows(obj)[id][1]:
        if r[1]==3 and (b'200 HP' in r[2] or b'200 life' in r[2]):
            r[2]=r[2].replace(b'200 HP',b'100 HP').replace(b'200 life',b'100 life')
            changed+=1
    assert changed>=1
    (src/('war3mapSkin.w3'+ext)).write_bytes(dump(obj))
for i in [1,34]:assert f'set ffgs_spawn_interval[{i}]=6.50' in j
for bonus in [0,.25]:
    knight=58*(1+bonus)/1.15
    assert .92<45*(1.5+bonus)/1.35/knight<1 and 45*(1+bonus)/1.35/knight<.67
(src/'war3map.j').write_bytes(j.replace('799X Akama Update',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
