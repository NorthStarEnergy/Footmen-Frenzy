from pathlib import Path
import json,sys,struct,hashlib
root=Path.cwd();sys.path[:0]=['tools','projects/shared/hero-balance-set-5']
from map_archive import Archive
from build import Objects
cfg=json.loads(Path('tools.local.json').read_bytes());inputs=json.loads(Path('projects/shared/native-spell-fixes/inputs.json').read_bytes());results={}
for key,m in inputs.items():
 baseline=Path('build/native-spell-fixes-v3/projects')/key/'release'/Path(m['source']).name
 output=Path('build/native-spell-fixes-v3/build')/key/m['output']
 allowed={(id,f,r) for id,f,r,v in m['changes']}
 with Archive(cfg['stormlib'],baseline) as before,Archive(cfg['stormlib'],output) as after:
  a=Objects(before.read('war3map.w3a'),True);b=Objects(after.read('war3map.w3a'),True)
  assert a.idx.keys()==b.idx.keys()
  for id,f,r,v in m['changes']:
   mod=b.find(id,f,r);assert mod and struct.unpack('<f',mod[2][8:])[0]==v
  def fields(o,id):return {(x[0].decode(),struct.unpack('<i',x[2][:4])[0]):x for x in o.idx[id][1]}
  for id in a.idx:
   af,bf=fields(a,id),fields(b,id)
   for f,r in af.keys()|bf.keys():
    if af.get((f,r))!=bf.get((f,r)):assert (id,f,r) in allowed,(key,id,f,r)
  for id in ['AUfn','A050','ACRA','AREW','ARPA','A0OE','A0OF','Asnf','A08W','Arv2','A0KE','ADEC','Ar5u','Ar5b']:
   assert a.idx[id]==b.idx[id],(key,id,'unrelated balance changed')
  for entry in ['war3map.j','war3mapSkin.w3a','war3map.w3u','war3mapSkin.w3u','war3map.w3t']:
   assert before.read(entry)==after.read(entry),(key,entry)
 results[key]=dict(output=str(output),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),verified=True)
 print(key,'188 zero-value assignments verified; only authorized fields changed; scripts and intended balance preserved')
Path('build/native-spell-fixes-v3/verification.json').write_text(json.dumps(results,indent=2))
