"""Restrict racial research to upper tiers and increase Marine base attack rate."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Tier Research'
base=root/'build/marine-stim/build/799x/799X Marine Stim.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='0cd121c07e256c1f4b199632f38efaf43472412406224090f5b44659e0a437df'
stage=root/'build/tier-research'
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




# Derive eligibility from the named tier of both regular and alternate barracks.
U=table(a,'u'); skin=rows(table(a,'u',True))
def val(row,key):
    m,=[m for m in row if m[0]==key]
    return m[2][:-1].decode()
wts=dict(re.findall(rb'STRING (\d+)\n(?:[^\n]*\n)?\{\n(.*?)\n\}',a.read('war3map.wts').replace(b'\r',b''),re.S))
tier={}
for idx,id in re.findall(r"set udg_base_type\[(\d+)\]='(....)'",j):
    label=val(skin[id][1],b'unam')
    if label.startswith('TRIGSTR_'):label=wts[str(int(label[8:])).encode()].decode()
    tier[int(idx)]=0 if label=='Tier Zero' else int(re.search(r'Tier (\d+)',label)[1])
assert len(tier)==51
tier.update({51:1,52:4,53:4,54:2,55:3})
allowed=[i for i,t in tier.items() if t>=3]
gate='function FF_RacialTier takes integer idx returns boolean\n    return '+' or '.join('idx == '+str(i) for i in allowed)+'\nendfunction\n\n'
replace('function FFGS_ComputeStats takes',gate+'function FFGS_ComputeStats takes')
for flag in ('obs','han','r004'):
    replace(f'if ffgs_{flag}_enabled[idx] and',f'if FF_RacialTier(idx) and ffgs_{flag}_enabled[idx] and')
replace('set ffgs_r004_enabled[3]=true','set ffgs_r004_enabled[3]=false')
# Recruit and legacy producer branches obtain the slot from udg_X_base.
pattern=r"(?m)^(    if \( not \( GetPlayerTechCountSimple\('(Rhan|Robs|R004|R00O)', (?:casterPlayer|ConvertedPlayer\(udg_X_playernumber\))\) > 0 \) \) then)"
j,n=re.subn(pattern,lambda m:'    if not FF_RacialTier(udg_X_base) then\n        return false\n    endif\n'+m[1],j)
assert n==24,n
allrows=rows(U)
racial={'Rhan','Robs','R004','R00O','Rugf','RXMg'}
for idx,t in tier.items():
    if t>=3:continue
    ids=re.findall(r"set udg_spawn_unit\["+str(idx)+r"\]='(....)'",j)
    assert ids
    for id in set(ids):
        m=allrows[id][1]
        ups=val(m,b'upgr').split(',')
        if set(ups)&racial:
            row,=[r for r in m if r[0]==b'upgr']
            row[2]=','.join(x for x in ups if x not in racial).encode()+b'\0'
        assert not set(val(m,b'upgr').split(','))&racial
        assert {'Rhar','Rhme'}<=set(val(m,b'upgr').split(','))
cd=1.35/1.10
replace('set udg_unit_att_CD[53]=1.35',f'set udg_unit_att_CD[53]={cd:.9f}')
m,=[r for r in allrows['hXMr'][1] if r[0]==b'ua1c']
assert abs(struct.unpack('<f',m[2])[0]-1.35)<1e-5
m[2]=struct.pack('<f',cd)
assert set(allowed)==set(i for i,t in tier.items() if t in (3,4,5)) and 'Rhan' in val(allrows['hXMr'][1],b'upgr')
(src/'war3map.w3u').write_bytes(dump(U))
(src/'war3map.j').write_bytes(j.replace('799X Marine Stim',name).encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])

