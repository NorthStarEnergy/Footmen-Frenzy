"""Stage Night Elf Mountain Giants from the verified Army Choices build."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Giant Damage'
base=root/'build/mountain-giants/build/799x/799X Mountain Giants.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='2d4d27391aae6a608248c0b2c786be161d744af35a6478109829d960331acb17'
stage=root/'build/giant-damage'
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

replace('MGCountdown[pn]>=R2I(12.00/', 'MGCountdown[pn]>=R2I(15.00/')
replace('set udg_unit_att_base[52]=26','set udg_unit_att_base[52]=100')
u=table(a,'u')
mod,=[r for r in rows(u)['eXMg'][1] if r[0]==b'ua1b']
assert struct.unpack('<i',mod[2])==(26,)
mod[2]=struct.pack('<i',100)
(src/'war3map.w3u').write_bytes(dump(u))
for ext,n in [('u',2),('a',1)]:
    key='war3mapSkin.w3'+ext
    data=a.read(key)
    assert data.count(b'every 12 seconds. Both share the army cap.')==(1 if ext=='a' else 0)
    text=b'Mountain Giants for one Giant every 12 seconds.' if ext=='u' else b'One Giant every 12 seconds. Both share the army cap.'
    assert data.count(text)==n
    (src/key).write_bytes(data.replace(text,text.replace(b'12',b'15')))
assert round((45/1.2*60/6.5)*0.5*2.5/(60/15))==108
(src/'war3map.j').write_bytes(j.replace('799X Mountain Giants',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
