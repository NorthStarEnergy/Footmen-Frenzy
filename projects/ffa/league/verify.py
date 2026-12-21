import sys,hashlib,struct,json,re,csv
from pathlib import Path
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive,parse_object_data
cfg=json.loads((root/'tools.local.json').read_bytes())
src=Path(__file__).parent/'src'
name='FFA Foots Shared Balance v9'
def check(read):
 def rows(ext):
  raw=read('war3map'+ext)
  ex=ext.endswith(('w3a','w3q','w3d'))
  version,groups=parse_object_data(raw,ex)
  decoded={}
  result=bytearray(version)
  for group in groups:
   result+=struct.pack('<I',len(group))
   for header,mods in group:
    result+=header+struct.pack('<I',len(mods))
    u=(header[4:8] if header[4:8]!=bytes(4) else header[:4]).decode('latin1')
    d=decoded.setdefault(u,{})
    for f,t,v,end in mods:
     result+=f+struct.pack('<I',t)+v+end
     i=struct.unpack('<i',v[:4])[0] if ex else 0
     x=v[8:]if ex else v
     d[f.decode('latin1')+('.'+str(i)if i else '')]=x[:-1].decode('utf8','replace') if t==3 else round(struct.unpack('<i'if t==0 else '<f',x)[0],4)
  assert bytes(result)==raw
  return decoded
 tables={e+suffix:rows(e+suffix)for suffix in ['w3u','w3a','w3t','w3q','w3h','w3b','w3d']for e in ('.','Skin.')}
 u=tables['.w3u'];a=tables['.w3a'];t=tables['.w3t']
 j=read('war3map.j').decode('utf-8-sig')
 from shop_checks import verify_shops
 verify_shops(read,tables,j)
 assert read('war3map.w3i')[28:].split(b'\0')[0]==name.encode()
 assert 'call SetMapName("'+name+'")' in j
 assert j.count('call NS_DecoyImpact(')==1 and 'set udg_unit_armor_type[32]=2' not in j
 assert 'set udg_colossal_unit_armor_type[32]=2' in j
 assert j.count('set udg_startgold=100')==2
 assert 'set udg_t_trading=230.00' in j
 for timer,s in [('tech_delay_t1',210),('tech_delay_t2',480),('unit_ugrades',630)]:
  assert f'call StartTimerBJ(udg_timer_{timer}, false, {s}.00)' in j
 for c,kit in {'H04Y':'Aw7z,Aw7x,Aw7h,ANtm','E00Z':'ASHS,A0LH,ALDR,AkSv','H043':'A0DL,AFg1,ATfd,AZd1','HGr1':'AGr1,AGr2,AGr3,AGr4','HOr1':'AOz1,AOz2,AOz3,AOz4','O000':'Arv2,A0AC,A0HF,AHre','E00U':'A019,AHtc,AChz,A0TN'}.items():
  assert u[c]['uhab']==kit and re.search(r"set udg_hero_type\[\d+\]='"+c+"'",j),c
  for spell in kit.split(','):assert spell in a,(c,spell)
 for call in ['AKV_Init','InitAkamaDrain','GD_Init','GTW_Init','GPS_Init','DPS_Init','SpellKeysInit','FS_Init','OM_Init','SKInit']:
  assert 'call '+call+'(' in j,call
 for c,f,v in [('earc','ua1z',1900),('earc','ubs1',.15),('earc','udp1',.15),('esen','ua1z',1150),('esen','ubs1',.2),('ngh2','ua1z',1800),('ngh2','ubs1',.15),('hmil','udef',3),('hmil','ua1c',1.1),('ucry','umvs',340),('ucry','ua1z',1100),('e00H','ua1z',1800),('nskf','umpi',150),('nskf','umpm',150),('nskf','umpr',1),('otbk','ua1c',1.15)]:assert u[c][f]==v,(c,f)
 for c in ['uban','ngh2','hmil']:
  assert u[c]['udty']=='medium' and u[c]['uaen']==1 and u[c]['ua2g']==''
  if c!='hmil':assert u[c]['ua1t']=='magic'
 for c in ['uabo','u009']:assert 'AcAb' in u[c]['uabi']
 assert t['I002']['igol']==40000 and 'AFv1' in t['I00W']['iabi'] and a['AFv1']['Uav1.1']==.5
 for c,f,vs in [('A046','Ucs1',[85,135,200,275,350,575]),('A046','aran',[500,525,550,575,600,650]),('A0CT','Ocr2',[2,2.5,3,4,5,6]),('A0DG','amcs',[100,110,125,135,150,150]),('A08W','amcs',[200,225,250]),('A08W','acdn',[300]*3),('ANvc','aran',[1300,1400,1500]),('A0U6','Hbz2',[50,75,85]),('AOcl','Ocl1',[115,155,220,275,350,580]),('AChz','Nsi2',[.1,.2,.3,.4,.5,.6])]:
  for i,v in enumerate(vs,1):assert a[c][f+'.'+str(i)]==v,(c,f,i,a[c][f+'.'+str(i)],v)
 for i in range(1,7):
  ward=a['Aw7x']['hwdu.'+str(i)]
  assert ward=='v8e'+str(i)and u[ward]['usid']==u[ward]['usin']==600
  assert a['ADEC']['Ncs1.'+str(i)]==0
  assert 'Impact '+str(25*i)+' / Explosion' in tables['Skin.w3a']['ADEC']['aub1.'+str(i)]
 assert a['A0HF']['Ebl2.6']==a['A0IS']['Wrs1.5']==a['A0IS']['Wrs1.6']==0
 rank=list(csv.reader(open(root/'projects/shared/799x-league-v13-part1/rank-review.csv',encoding='utf-8-sig')))[1:]
 assert sum(c in a for n,c,*_ in rank)==107
 for n,c,f,i,*_ in rank:
  if c in a:assert a[c][f+'.'+i]==0,(n,c,f,i)
  else:assert c not in j
 tech=list(csv.DictReader(open(src.parent/'tech.csv',encoding='utf-8-sig')))
 assert len(tech)==50
 for r in tech:
  d=u[r['Base ID']]
  assert d['ugol']==int(r['Gold']) and d['ubld']==5,r
  tier=int(r['Name'][-1])
  if tier<=3:assert d['ureq']==['R00D','R00G','R00E'][tier-1],(r,d.get('ureq'))
 rates=list(csv.DictReader(open(src.parent/'rates.csv',encoding='utf-8-sig')))
 assert len(rates)==51
 for r in rates:
  i=r['Slot']
  assert 'set SyncTicks['+i+']='+str(round(4*float(r['Seconds'])))+'\n' in j
  assert "set udg_spawn_unit["+i+"]='"+r['Unit']+"'" in j
 print('PASS 14 object round trips, hero kits, Part 2 registration, spell and unit checks, 107 upper-rank zeros, 50 buildings and 51 production slots')
if len(sys.argv)==1:check(lambda n:(src/n).read_bytes())
else:
 p=Path(sys.argv[1])
 with Archive(cfg['stormlib'],p) as a:
  check(a.read)
  for f in src.rglob('*'):
   if f.is_file():assert a.read(str(f.relative_to(src)))==f.read_bytes(),f
  assert len(a.names())==1625,len(a.names())
  header=p.open('rb').read(512)
  assert header.startswith(b'HM3W') and header[8:].split(b'\0')[0]==name.encode()
  assert struct.unpack_from('<I',header,header.index(b'\0',8)+5)[0]==8
 print('PASS packed FFA',hashlib.sha256(p.read_bytes()).hexdigest())
