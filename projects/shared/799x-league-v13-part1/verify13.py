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
raw=Path('build/799x/799X League v13.w3x').read_bytes()
for sfx in ['.j','.wts','.w3a','Skin.w3a','.w3u','Skin.w3u','.w3t','Skin.w3t']:
 names=['war3map'+sfx]
 data=next(entries(raw,lookup))
 if sfx=='.j':
  assert data==Path('build/799x/war3map.j').read_bytes()
  j=data.decode('utf-8-sig')
 elif sfx=='.wts':w=data.decode('utf-8-sig')
 else:field(data,None,None,1 if sfx.endswith('w3a') else None)
print(len(out),hashlib.sha256(raw).hexdigest())
for c,f,v in [('earc','udp1',.15),('esen','udp1',.2),('esen','ua1z',1150),('ngh2','ua1z',1800),('hmil','udef',3),('hmil','ua1c',1.1),('ucry','umvs',340),('ucry','ua1z',1100),('e00H','ua1z',1800),('nskf','umpi',150),('nskf','umpm',150),('nskf','umpr',1),('otbk','ua1c',1.15),('n00U','ulev',20),('n01P','ulev',50),('I002','igol',40000)]:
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

import csv
tech=list(csv.DictReader(open('../../reports/799x-v7-history/tech.csv',encoding='utf-8-sig')))[1:]
assert len(tech)==50
for row in tech:
 c=row['Base ID']
 want=([800,1500,2500,4000,13500] if row['Type']=='Upgrade' else [200,250,300,500,1000])[int(row['Name'][-1])-1]
 assert out[c,'ugol',0]==want and out[c,'ubld',0]==5,(c,want)
 row['Gold']=want
with open('tech13.csv','w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(tech[0]));writer.writeheader();writer.writerows(tech)
def levels(c,f,vs):
 for i,v in enumerate(vs,1):
  a=out[c,f,i]
  assert a==v or abs(a-v)<.00001,(c,f,i,a,v)
for c,k in dict(E00U='A019,AHtc,AChz,A0TN',E00Z='ASHS,A0LH,ALDR,A00Q',H04Y='Aw7z,Aw7x,Aw7h,ANtm',O000='Arv2,A0AC,A0HF,AHre',E002='AEer,AEah,Ak5t,AEtq',E011='A0KE,ADEC,Ar5u,Ar5b',O00D='A005,A0IB,Ad5f,A00Y',E00E='Af5b,AOhx,AHab,ANtm',E010='A0GU,Agh4,A0H8,A0GL',H02E='AEer,A0IJ,As5p,A039',H036='AREW,A0OE,Asnf,A08W').items():
 assert out[c,'uhab',0]==k
for c,f,vs in [('AChz','Nsi2',[.1,.2,.3,.4,.5,.6]),('AChz','Nsi3',[.1,.2,.3,.4,.5,.6]),('AChz','aare',[250,350,400,450,500,550]),('A046','aran',[500,525,550,575,600,650]),('ANvc','aran',[1300,1400,1500]),('A0U6','Hbz2',[50,75,85]),('AOcl','Ocl2',[6]),('AOcl','Ocl1',[115,155,220,275,350,580]),('A0CT','Ocr2',[2,2.5,3,4,5,6]),('A0CT','Ocr4',[.1,.2,.25,.3,.4,.5]),('A0DG','amcs',[100,110,125,135,150,150]),('A08W','amcs',[200,225,250]),('A08W','acdn',[300]*3),('Arv2','aran',[600,625,650,700,750,800]),('Arv2','acdn',[8,8.5,9,9.5,9.5,9.5]),('AEer','aran',[650,700,750,800,850,875])]:levels(c,f,vs)
assert out['A046','Ucs1',6]==575
for i,hp in enumerate([50,100,125,175,200,250],1):
 c=out['Aw7x','hwdu',i]
 assert out[c,'uhpm',0]==hp and out[c,'usin',0]==out[c,'usid',0]==600
 h=out['Aw7h','hwdu',i]
 assert out[h,'uhpm',0]==50
 a=out[h,'uabi',0]
 assert out[a,'aare',1]==500
 levels(a,'Oar1',[[.01,.015,.03,.038,.045,.05][i-1]])
for slot,c,vs in [(34,'N01D',(17,21,16)),(71,'O00X',(19,19,16))]:
 for f,v in zip(['STR','AGI','INT'],vs):
  assert out[c,'u'+f.lower(),0]==v
  assert f'set udg_hero_{f}_base[{slot}]={v}' in j
assert j.count('call InitTrig_Akama_Shadow_Clone_')==6 and 'AKV_Init' not in j and 'InitAkamaDrain' not in j
print('Verified v13 hero kits, balance and all 50 tech targets')


assert 'FF_CFG_HEROES_GUARDIAN = false' in j
for ui in ['HOTKEYS','STATS']:assert 'FF_CFG_UI_'+ui+'_PANEL = false' in j
for i in [5,6]:
 for c,f,v in [('A046','Nbf5',0),('AEst','acdn',20),('A0CA','adur',4)]:assert out[c,f,i]==v,(c,f,i,out.get((c,f,i)))
assert out['ANs2','Nsy1',3]==3
assert [out['ANs2','Nsyu',i] for i in [1,4,5,6]]==['n038','n013','n016','n016']
assert 'udg_KOTH_Player != Player(PLAYER_NEUTRAL_PASSIVE) and udg_teamnumber' in j
assert j.count("CreateNUnitsAtLoc(1, 'koth', udg_KOTH_Player,")==2
assert 'call InitTrig_Camera_Zoom(' not in j
assert j.count('call zoom_Init() // INLINED!!')==1
print('CPT fixes verified')
for i in ['GD_Init','GPS_Init','GTW_Init']:
 assert 'call '+i+'()' not in j
for c in ['uban','ngh2','hmil']:
 assert out[c,'udty',0]=='medium' and out[c,'uaen',0]==1 and out[c,'ua2g',0]==''
 if c!='hmil':assert out[c,'ua1t',0]=='magic'
for i in [9,18,20,39,47,48]:assert f'set udg_unit_armor_type[{i}]=1' in j
for c,f,v in [('earc','ua1z',1900),('earc','ubs1',.15),('esen','ubs1',.2),('ngh2','ubs1',.15),('AFv1','Uav1',.5)]:
 assert abs(out[c,f,1 if c=='AFv1' else 0]-v)<.00001
assert 'AFv1' in out['I00W','iabi',0]
rows=list(csv.reader(open('../../reports/cpt-rc3-v12/rank-review.csv',encoding='utf-8-sig')))[1:]
assert len(rows)==127
for _,c,f,l,*rest in rows:assert out[c,f,int(l)]==0,(c,f,l,out[c,f,int(l)])
assert out['A0HF','Ebl2',6]==0 and out['A0IS','Wrs1',5]==out['A0IS','Wrs1',6]==0
assert 'call NS_DecoyImpact(' in j and '25.00 * I2R(GetUnitAbilityLevel(caster' in j
assert 'LeagueSpawnRewards' not in j
v12=Path('../league799-v12-spawns/build/799x/war3map.j').read_text()
for line in ['set udg_unit_bounty_', 'set udg_hero_bounty_', 'set ffgs_spawn_interval[','set udg_unit_level[','set udg_spawn_unit[']:
 assert [l.strip() for l in j.splitlines() if line in l]==[l.strip() for l in v12.splitlines() if line in l],line
print('Verified all 127 native zeros, attack settings, hero scope, interval and bounty tables')
