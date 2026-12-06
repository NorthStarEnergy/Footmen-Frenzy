"""Limit Ghoul structure damage while preserving attack speed."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Ghoul Siege 40'
base=root/'build/ghoul-siege/build/799x/799X Ghoul Siege.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='c1cc03752b6036121793b48a38c27d7b19f36b459f7c892e28fcde51bca28be6'
stage=root/'build/ghoul-siege-40'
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

for k,old,new in [(b'ua2b',2,10),(b'ua2s',3,2)]:
    assert struct.unpack('<i',field(k)[2])[0]==old
    field(k)[2]=struct.pack('<i',new)
def dps(w):
    def n(s,fmt='i'):return struct.unpack('<'+fmt,field(b'ua'+w+s)[2])[0]
    return (n(b'b')+n(b'd')*(n(b's')+1)/2)/n(b'c','f')
fort=float(re.search(rb'(?m)^DamageBonusNormal=([^\r\n]+)',a.read('war3mapMisc.txt'))[1].split(b',')[3])
assert abs(dps(b'2')*fort/dps(b'1')-.40)<.005
print(dps(b'1'),dps(b'2')*fort)
payload=dump(u)
assert len(payload)==len(units) and sum(x!=y for x,y in zip(payload,units))==2
(src/'war3map.w3u').write_bytes(payload)
(src/'war3map.j').write_bytes(j.replace('799X Ghoul Siege',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
