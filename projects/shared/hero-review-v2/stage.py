from pathlib import Path
import sys,json,hashlib,shutil,copy,struct,re
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'projects/shared/hero-balance-set-5')]
from build import Objects,change_function
from map_archive import Archive
HERE=Path(__file__).parent;DEST=ROOT/'build/hero-review-v2'
CFG=json.loads((ROOT/'tools.local.json').read_bytes())
RC=json.loads(next((ROOT/'reports/every-hero-spell').glob('RC6-*.json')).read_bytes())
OLD=json.loads(next((ROOT/'reports/every-hero-spell').glob('Current-3c*.json')).read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
def value(index,group,id,field,rank):
 o=index['objects'][group+'/'+id]
 raw=[f[3] for f in o['fields'] if f[0]==field and f[1]==rank]
 if raw:return raw[-1]
 vals=[f['value'] for f in o['stats'] if f['field']==field and f['level']==rank]
 assert vals,(id,field,rank)
 return float(vals[-1])
assert not (DEST/'build').exists()
for f in ['Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1']:
 p=DEST/f;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/f,p)
manifest={}
for key,family in [('799x','799X'),('solo','Solo Foots'),('ffa','FFA Foots')]:
 src,=(Path.home()/'Documents/Warcraft III/Maps'/family).glob('*.w3x')
 p=DEST/'projects'/key;(p/'src').mkdir(parents=True,exist_ok=True);(p/'release').mkdir(exist_ok=True)
 shutil.copyfile(src,p/'release'/src.name)
 (p/'project.json').write_text(json.dumps(dict(map_type=family,release=src.name,sha256=sha(src.read_bytes()))))
 with Archive(CFG['stormlib'],src) as a:
  data={n:a.read(n) for n in ['war3map.j','war3map.w3i','war3map.w3a','war3mapSkin.w3a','war3map.w3u','war3mapSkin.w3u']}
 obj={n:Objects(b,n.endswith('w3a')) for n,b in data.items() if n.endswith(('w3a','w3u'))}
 game=obj['war3map.w3a'];skin=obj['war3mapSkin.w3a'];units=obj['war3map.w3u']
 edits=[]
 def setv(id,f,r,t,v,ptr=0):
  if t==0:v=int(v)
  for ob in [game,skin]:
   if ob is game or ob.find(id,f,r):ob.set(id,f,r,t,v,ptr)
  edits.append([id,f,r,v])
 # Jaina's cast range only; retain her other spell changes.
 for i,v in enumerate([500,525,550,575,600,650],1):setv('A046','aran',i,2,v)
 for i,v in enumerate([1300,1400,1500],1):setv('ANvc','aran',i,2,v)
 units.set('E011','ufoo',0,0,5)
 units.set('N01D','ustr',0,0,17);units.set('N01D','uint',0,0,16)
 # Isolate Ravage's reversion from other users of Entangling Roots.
 for ob in [game,skin]:ob.clone('AEer','Arv2')
 for ob in [units,obj['war3mapSkin.w3u']]:
  if ob.find('O000','uhab',0):ob.set('O000','uhab',0,3,ob.string('O000','uhab').replace('AEer','Arv2'))
 for i in range(1,7):
  for f in ['aran','acdn']:setv('Arv2',f,i,2,value(RC,'abilities','AEer',f,i))
  setv('AChz','aare',i,2,value(OLD,'abilities','ANdh','aare',i))
  setv('AUdp','amcs',i,0,0)
  setv('ANcr','amcs',i,0,0);setv('ANcr','adur',i,2,0)
 for id in ['AEbl','A0D5','A0LZ']:setv(id,'Ebl2',6,2,0,2)
 # Full RC6 numeric/link definitions on Ratling's spells; retain isolated final two IDs.
 for source,target in [('A0KE','A0KE'),('ADEC','ADEC'),('A0BI','Ar5u'),('A00X','Ar5b')]:
  o=RC['objects']['abilities/'+source]
  for f in o['stats']:
   try:v=float(f['value'])
   except (TypeError,ValueError):continue
   spec=RC['metadata']['abilities'].get(f['field'],{})
   typ=0 if spec.get('type') in ['int','bool'] else 2
   m=game.find(target,f['field'],f['level'])
   if m:typ=m[1]
   if typ not in [0,1,2]:continue
   setv(target,f['field'],f['level'],typ,v,f['pointer'])
  for f in o['fields']:
   field,rank,ptr,v=f[:4]
   if field in ['aub1','arut','atp1','aret']:
    for ob in [game,skin]:ob.set(target,field,rank,3,str(v).replace('<'+source+',','<'+target+','))
 # Same actual spawned unit IDs as Tinker: exact stats/abilities by construction.
 factory=['ncgb','ncgb','ncg1','ncg1','ncg2','ncg2']
 for i,uid in enumerate(factory,1):
  setv('A0AH','Hwe1',i,3,uid,0)
  if i==1 and 'A0KJ' in game.idx:setv('A0KJ','Hwe1',i,3,uid,0)
 j=data['war3map.j'].decode('utf8')
 n='Trig_SovietSniper_Decoy_Bomb_Loop_Func002Func005Func003C'
 j=change_function(j,n,lambda _:RC['functions'][n]['body'])
 # Refresh affected tooltips without duplicating inaccurate old numeric summaries.
 descriptions={
 'A046':('Breath of Frost','Breath of frost.','Cast range',[500,525,550,575,600,650]),
 'ANvc':('Volcano','Creates a volcano.','Cast range',[1300,1400,1500]),
 'Arv2':('Entangling Roots','Roots an enemy, preventing movement and dealing damage over time.','Cast range',[600,625,650,700,750,800]),
 'AChz':('Drunken Haze','Drenches enemies, slowing them and causing attacks to miss.','Radius',[250,350,400,450,500,550])}
 for id,(name,desc,label,vals) in descriptions.items():
  for ob in [game,skin]:
   # Keep the descriptive text and show complete authoritative range values.
   rows=[]
   for i,v in enumerate(vals,1):
    baseline=OLD['objects']['abilities/'+('AEer' if id=='Arv2' else id)]
    text=next((f[3] for f in baseline['fields'] if f[0]=='aub1' and f[1]==i),desc)
    text=re.sub(r'\|nMana.*','',text)
    text=re.sub(r'\|n\|nMana.*','',text)
    text+=f'|n|n|cffffff00{label}:|r {v}'
    if id=='Arv2':text+=f' | |cffffff00Cooldown:|r {value(RC,"abilities","AEer","acdn",i):g}s'
    ob.set(id,'aub1',i,3,text);rows.append(f'|cff808080Level {i} -|r {label}: {v}')
   ob.set(id,'arut',0,3,desc+'|n|n'+'|n'.join(rows))
 for id in ['AUdp','ANcr','AEbl','A0D5','A0LZ']:
  old=RC['objects']['abilities/'+id]
  for field,rank,ptr,v,*_ in old['fields']:
   if field in ['aub1','arut']:
    for ob in [game,skin]:ob.set(id,field,rank,3,v)
 for id,levels in [('A0AH',6),('A0KJ',1)]:
  if id not in game.idx:continue
  for ob in [game,skin]:
   rows=[]
   for rank in range(1,levels+1):
    text=f'Summons Clockwerk Goblins of the same unit type as Tinker\'s level {rank} Pocket Factory. Summon count, spell cost and lifetime are unchanged.'
    ob.set(id,'aub1',rank,3,text);rows.append(f'|cff808080Level {rank} -|r '+text)
   ob.set(id,'arut',0,3,'|n'.join(rows))
 title=family+' Hero Review v2'
 info=data['war3map.w3i'];data['war3map.w3i']=info[:28]+title.encode()+info[info.index(0,28):]
 data['war3map.j']=j.encode()
 data.update({n:o.encode() for n,o in obj.items()})
 for n,b in data.items():(p/'src'/n).write_bytes(b)
 manifest[key]=dict(source=str(src),sha256=sha(src.read_bytes()),output=title+'.w3x',edits=edits)
 print(key,'staged',len(edits),'field assignments')
(HERE/'inputs.json').write_text(json.dumps(manifest,indent=2))
