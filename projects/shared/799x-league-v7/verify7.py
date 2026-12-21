import sys,struct,re,hashlib
from pathlib import Path
sys.path.insert(0,'tools/ff')
import lookup
src=Path('.github/scripts/check_799x.py').read_text().split('def check(')[0]
src=src.replace("for name in ('war3map.j', 'war3map.w3t', 'war3map.w3u', 'war3map.w3a'):","for name in names:")
src=src.split('                if ids[table]')[0]+"""
                v=value.decode('utf8','replace') if kind==3 else struct.unpack('<i' if kind==0 else '<f',value)[0]
                out[ids[table].decode('latin1'),name.decode('latin1'),(rank or (0,0))[0]]=v
    assert pos==len(data)
"""
exec(src)
out={}
raw=Path('build/799x/799X League v7.w3x').read_bytes()
for sfx in ['.j','.wts','.w3a','Skin.w3a','.w3u','Skin.w3u','.w3t','Skin.w3t']:
 names=['war3map'+sfx]
 data=next(entries(raw,lookup))
 if sfx=='.j':
  assert data==Path('build/799x/war3map.j').read_bytes()
  j=data.decode('utf-8-sig')
 elif sfx=='.wts':w=data.decode('utf-8-sig')
 else:field(data,None,None,1 if sfx.endswith('w3a') else None)
print(len(out),hashlib.sha256(raw).hexdigest())
for c,f,v in [('earc','udp1',.115),('esen','udp1',.2),('esen','ua1z',1200),('ngh2','ua1z',1800),('hmil','udef',3),('hmil','ua1c',1.1),('ucry','umvs',340),('ucry','ua1z',1100),('e00H','ua1z',1800),('nskf','umpi',150),('nskf','umpm',150),('nskf','umpr',1),('otbk','ua1c',1.15),('n00U','ulev',20),('n01P','ulev',50),('I002','igol',40000)]:
 assert abs(out[c,f,0]-v)<.00001,(c,f,out[c,f,0])
for c in ['uabo','u009']:assert 'AcAb' in out[c,'uabi',0]
for c in ['A0D5','A0LZ','AEbl']:assert out[c,'Ebl2',6]==0
for i in (5,6):
 for c,fs in dict(A0OE='Ucs1 Ucs2 Ucs3 Ucs4 aare',A0OF='Htb1 amcs acdn',ANcr='adur amcs',AUdp='amcs',ADEC='Ncs1 Ncs4',A03B='Oeq2 Oeq3').items():
  for f in fs.split():assert out[c,f,i]==0,(c,f,i)
for i in range(1,7):
 assert out['ADEC','Ncs1',i]==0
 assert w.count(f'Impact {25*i} / Explosion')==2
assert ('ADEV','Had1',1) not in out
assert 'miRaculix' in w
assert not re.search(r'(?m)^\s*call (BTM|BUT)_Init',j)
assert not any('XT0' in str(v) or 'XT1' in str(v) for (c,f,i),v in out.items() if f=='uabi')
print('Verified',re.findall(r"set udg_spawn_unit\[\d+\]='(....)'",j))
print('Fort',[(k,v) for k,v in out.items() if k[0]=='ADEV' and k[1]=='aare' and k[2]==1])
