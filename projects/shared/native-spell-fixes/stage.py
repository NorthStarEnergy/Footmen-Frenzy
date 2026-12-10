from pathlib import Path
import sys,json,hashlib,shutil,struct
ROOT=Path(__file__).resolve().parents[3];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'projects/shared/hero-balance-set-5')]
from build import Objects
from map_archive import Archive
HERE=Path(__file__).parent;DEST=ROOT/'build/native-spell-fixes-v3'
CFG=json.loads((ROOT/'tools.local.json').read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest()
issues=json.loads((ROOT/'reports/Hero Review v2/Rank 5-6 investigation.json').read_bytes())
# Only reviewed scripted spells. Native Frost Nova, self-only armor, and untraced records stay intact.
allowed=set('A04S A06T A08G A0AP A0B1 A0CK A0EC A0FD A0G8 A0GU A0HB AHES AREA ANSP A0JO A0L0 A0L3 A0M9 ATOR A0Q4 A0R7 A0LO A0ST A006 A0NN A09D A03B'.split())
patches=[(x['id'],field,rank,0.,0 if field=='aare' else int(field[-1])) for x in issues if x['id'] in allowed for label,field,rank,before,after in x['changes']]
patches += [(id,f,r,0.,0) for id in ['A06T','A0CK'] for f in ['adur','ahdu'] for r in [5,6]]
patches += [('A09D','Roa1',r,0.,1) for r in [5,6]]
assert not DEST.exists()
for f in ['Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1']:
 p=DEST/f;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/f,p)
manifest={}
for key,family in [('799x','799X'),('solo','Solo Foots'),('ffa','FFA Foots')]:
 source,=(Path.home()/'Documents/Warcraft III/Maps'/family).glob('*.w3x')
 assert 'Hero Review v2' in source.name
 p=DEST/'projects'/key;(p/'release').mkdir(parents=True);(p/'src').mkdir()
 shutil.copyfile(source,p/'release'/source.name)
 meta=dict(map_type=family,release=source.name,sha256=sha(source.read_bytes()));(p/'project.json').write_text(json.dumps(meta))
 with Archive(CFG['stormlib'],source) as a:
  data={n:a.read(n) for n in ['war3map.w3a','war3mapSkin.w3a','war3map.j','war3map.w3i']}
 objects={n:Objects(data[n],True) for n in ['war3map.w3a','war3mapSkin.w3a']};changes=[]
 for id,f,r,v,ptr in patches:
  assert id in objects['war3map.w3a'].idx,(key,id)
  for n,o in objects.items():
   if n=='war3map.w3a' or o.find(id,f,r):o.set(id,f,r,2,v,ptr)
  changes.append([id,f,r,v])
 title=family+' Spell Fixes v3'
 info=data['war3map.w3i'];data['war3map.w3i']=info[:28]+title.encode()+info[info.index(0,28):]
 data.update({n:o.encode() for n,o in objects.items()})
 for n,b in data.items():(p/'src'/n).write_bytes(b)
 manifest[key]=dict(source=str(source),sha256=meta['sha256'],output=title+'.w3x',changes=changes)
 print(key,len(changes),'reviewed field fixes; JASS unchanged')
(HERE/'inputs.json').write_text(json.dumps(manifest,indent=2))
