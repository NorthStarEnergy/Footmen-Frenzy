from pathlib import Path
import sys,json,hashlib,math
root=Path.cwd();sys.path[:0]=['tools','projects/shared/hero-balance-set-5']
from map_archive import Archive
from build import Objects
cfg=json.loads(Path('tools.local.json').read_bytes());inputs=json.loads(Path('projects/shared/hero-review-v2/inputs.json').read_bytes())
for key,m in inputs.items():
 path=root/'build/hero-review-v2/build'/key/m['output']
 with Archive(cfg['stormlib'],path) as a:
  o=Objects(a.read('war3map.w3a'),True)
  for id,f,r,v in m['edits']:
   z=o.find(id,f,r);assert z,(key,id,f,r)
   raw=z[2][8:]
   actual=raw[:-1].decode() if z[1]==3 else __import__('struct').unpack('<i' if z[1]==0 else '<f',raw)[0]
   assert actual==v if isinstance(v,str) else math.isclose(actual,v,abs_tol=1e-5),(key,id,f,r,actual,v)
  u=Objects(a.read('war3map.w3u'),False)
  for id,f,v in [('N01D','ustr',17),('N01D','uint',16),('E011','ufoo',5)]:assert int.from_bytes(u.find(id,f,0)[2],'little')==v
  assert 'Arv2' in u.string('O000','uhab')
  assert 'Asnf' in u.string('H036','uhab')
  assert "udg_SovietSniper_DB_Duration[udg_SovietSniper_CV] != 75" in a.read('war3map.j').decode()
  assert int.from_bytes(Objects(a.read('war3map.w3t'),False).find('hval','igol',0)[2],'little')==400
  assert 'O00G' not in u.idx
 print(key,'all assigned fields verified in packed map; Sniper, mask and roster preserved')
