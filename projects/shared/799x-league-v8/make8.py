from pathlib import Path as P
import json,re,csv
base=P('../league799-v7/projects/799x')
dst=P('projects/799x')
donor=P('../fix32/balance/projects/799x')
def text(p):return p.read_text(encoding='utf8')
def write(p,t):p.write_bytes(t.encode())
def tokenmap(p):return dict(re.findall(r'(?ms)^STRING (\d+)[^{]*\{\n(.*?)\n\}',text(p/'src/war3map.wts')))
dt=tokenmap(donor)
def inline(s):
 return re.sub(r'"TRIGSTR_(\d+)"',lambda m:json.dumps(dt[m[1]],ensure_ascii=False),s)
def split(s):
 return {m[1]:m[0].rstrip() for m in re.finditer(r'(?ms)^\[(\w{4}).*?(?=^\[|\Z)',s)}
db={};hd={};D={}
for e in ['.w3u','.w3a','.w3h','Skin.w3u','Skin.w3a','Skin.w3h']:
 f='objects/war3map'+e+'.txt'
 t=text(base/f);hd[e]=t[:t.index('[')] if '[' in t else t
 db[e]=split(t);D[e]=split(text(donor/f))
 for c,s in D[e].items():
  if re.fullmatch('AChz|AkSv|AkSi|BkSv|hkRv|Aw7[hzx]|Ah7[1-6]|ow7[1-4e]|oh7[1-6]|Arv2|Ar5[ub]|Asnf|Agh4|Ad5f|Af5b|Ak5t|As5p|n5[bpt][1-6]',c):
   assert c not in db[e],c
   db[e][c]=inline(s)
def field(c,k,v,typ='unreal',ext='.w3a'):
 val=json.dumps(v,ensure_ascii=False)
 if typ=='string':assert isinstance(v,str)
 pattern=r'(?m)^'+re.escape(k)+r' \w+ = .*'
 line=k+' '+typ+' = '+val
 for e in [ext,'Skin'+ext]:
  if c not in db[e]:continue
  s,n=re.subn(pattern,lambda _:line,db[e][c]);assert n<2
  if not n and e==ext:s+='\n'+line
  db[e][c]=s
def unit(c,k,v):field(c,k,v,'string' if isinstance(v,str) else 'int','.w3u')
def spell(c,f,vs,p=0,kind='unreal'):
 for i,v in enumerate(vs,1):
  if v!=None:field(c,f'{f}.{i}.{p}',v,kind)
def tip(c,k,t):
 for e in ['.w3a','Skin.w3a']:
  if c not in db[e]:continue
  db[e][c],n=re.subn(r'(?m)^'+re.escape(k)+r' string = .*',lambda _:k+' string = '+json.dumps(t,ensure_ascii=False),db[e][c])
  if not n and e.startswith('Skin'):db[e][c]+='\n'+k+' string = '+json.dumps(t,ensure_ascii=False)
def tips(c,rows):
 for i,x in enumerate(rows,1):tip(c,f'aub1.{i}.0',x)
 tip(c,'arut.0.0','|n'.join(f'|cffffcc00{i}|r  '+x for i,x in enumerate(rows,1)))
def get(c,k,ext='.w3a'):
 for e in ['Skin'+ext,ext]:
  s=re.search(r'(?m)^'+re.escape(k)+r' string = (".*?")(?: @\w+)? *(?:#.*)?$',D[e].get(c,''))
  if s:return json.loads(inline(s[1]))
 raise ValueError((c,k))
for row in list(csv.DictReader(open('../../reports/799x-v7-history/tech.csv',encoding='utf-8-sig')))[1:]:
 unit(row['Base ID'],'ugol',([800,1500,2500,4000,13500] if row['Type']=='Upgrade' else [200,250,300,500,1000])[int(row['Name'][-1])-1])
kits='E00U E00Z H04Y E002 O00D E00E O000 H02E H036 E010 E011'.split()
for c in kits:unit(c,'uhab',get(c,'uhab','.w3u') if c!='H04Y' else 'Aw7z,Aw7x,Aw7h,ANtm')
for c in ['E00U','E00Z','H04Y','O00X','N01D']:
 val=get(c,'utub','.w3u')
 if c=='O00X':val='Shere-Khan|nMoon Walk, Tiger Strike and Tiger Swipe.|nStarting STR 19 / AGI 19 / INT 16.'
 if c=='N01D':val='Firelord|nSoul Burn, Lava Spawn, Incinerate and Volcano.|nStarting STR 17 / AGI 21 / INT 16.'
 for e in ['.w3u','Skin.w3u']:
  if c in db[e]:db[e][c]=re.sub('(?m)^utub .*',lambda _:'utub string = '+json.dumps(val,ensure_ascii=False),db[e][c])
for c,stats in [('O00X',[19,19,16]),('N01D',[17,21,16])]:
 for f,num in zip(['ustr','uagi','uint'],stats):unit(c,f,num)
for c in ['ASHS','ALDR','ABLI']:
 for i in range(1,7 if c!='ABLI' else 2):tip(c,f'aub1.{i}.0',get(c,f'aub1.{i}.0'))
 if c!='ABLI':tip(c,'arut.0.0',get(c,'arut.0.0'))
for i,hp in enumerate([50,100,125,175,200,250],1):
 code='v8e'+str(i)
 for e in ['.w3u','Skin.w3u']:
  if 'ow7e' in db[e]:
   assert code not in db[e]
   db[e][code]=db[e]['ow7e'].replace('[ow7e','['+code)
 unit(code,'uhpm',hp)
 field('Aw7x',f'hwdu.{i}.0',code,'string')
tips('Aw7x',[f'Invisible Sentry Ward with True Sight, 600 day and night vision and {hp} HP. Lasts {sec}s.' for hp,sec in zip([50,100,125,175,200,250],[10,12,15,20,25,30])])
for f,vals in [('aran',[600,625,650,700,750,800]),('acdn',[8,8.5,9,9.5,9.5,9.5]),('ahdu',[2,3,4,5,6,7]),('adur',[7,10,12,15,20,25])]:spell('Arv2',f,vals)
spell('Arv2','Eer1',[35,45,60,75,90,105],1)
tips('Arv2',[f'Roots an enemy for {du}s ({hero}s on heroes), dealing {dps} damage per second. Range {r}. Cooldown {cd}s.' for du,hero,dps,r,cd in zip([7,10,12,15,20,25],range(2,8),[35,45,60,75,90,105],[600,625,650,700,750,800],[8,8.5,9,9.5,9.5,9.5])])
for c,rs in [('A046',[500,525,550,575,600,650]),('ANvc',[1300,1400,1500])]:
 spell(c,'aran',rs)
 tips(c,[re.sub(r'Cast range:\|r \d+',f'Cast range:|r {r}',get(c,f'aub1.{i}.0')) for i,r in enumerate(rs,1)])
spell('A0U6','Hbz2',[50,75,85],2)
spell('AOcl','Ocl1',[115,155,220,275,350,580],1)
spell('AOcl','Ocl2',[6],2,'int')
spell('A0CT','Ocr2',[2,2.5,3,4,5,6],2)
spell('A0CT','Ocr4',[.1,.2,.25,.3,.4,.5],4)
spell('A0DG','amcs',[100,110,125,135,150,150],0,'int')
spell('A08W','amcs',[200,225,250],0,'int')
spell('A08W','acdn',[300]*3)
for c in ['A08W','A0DG','A0CT','AOcl','A0U6']:
 rows=[]
 for i in range(3 if c in ('A08W','A0U6') else 6):
  t=get(c,f'aub1.{i+1}.0')
  if c=='A08W':t=t.split('|cffffff00Mana:')[0]+f'Mana {200+25*i}. Cooldown 300 seconds.'
  if c=='A0DG':t=re.sub('Mana [0-9]+','Mana '+str([100,110,125,135,150,150][i]),t)
  if c=='A0CT':t=f'Attacks have a {10+2*i}% chance to critically strike for ×{[2,2.5,3,4,5,6][i]} damage plus {[5,7.5,10,12.5,15,20][i]}. Evades {[10,20,25,30,40,50][i]}% of attacks.'
  if c=='AOcl':t=re.sub(r'Strike up to \d+ enemies. The first hit deals \d+',f'Strike up to {[6,8,9,11,13,15][i]} enemies. The first hit deals {[115,155,220,275,350,580][i]}',t)
  if c=='A0U6':t=re.sub('Each wave deals [0-9]+',f'Each wave deals {[50,75,85][i]}',t)
  rows.append(t)
 tips(c,rows)
tip('AOcl','arut.0.0','Lightning jumps between up to 6/8/9/11/13/15 enemies. The first hit deals 115/155/220/275/350/580 damage. Each bounce loses 10/10/10/9/7/1% damage.')
tip('A08W','arut.0.0','Fire through enemies in a line, dealing 450/600/900 damage. Slows attack and movement speed by 100% for 1 second.|nMana 200/225/250. Cooldown 300 seconds.')
tip('A0CT','arut.0.0','Critical chance 10/12/14/16/18/20%. Damage multiplier 2/2.5/3/4/5/6. Bonus damage 5/7.5/10/12.5/15/20.|nEvasion 10/20/25/30/40/50%.')
tip('A0DG','arut.0.0','Strike nearby non-mechanical enemies within 300/300/350/350/375/400 range.|nMana 100/110/125/135/150/150.')
tip('Arv2','arut.0.0','Roots an enemy in place and deals 35/45/60/75/90/105 damage per second.|nRange 600/625/650/700/750/800. Cooldown 8/8.5/9/9.5/9.5/9.5 seconds.')
tip('A046','arut.0.0','Breathes frost in a cone, dealing 85/135/200/275/350/575 initial damage.|nRange 500/525/550/575/600/650.')
tip('ANvc','arut.0.0','Create a volcano that hurls damaging projectiles and stuns nearby enemies.|nCast range 1300/1400/1500.')
tip('A0U6','arut.0.0','Channel a storm over the target area. Each wave deals 50/75/85 damage.')
for e in db:write(dst/'objects'/('war3map'+e+'.txt'),hd[e]+'\n\n'.join(db[e].values())+'\n')
j=text(base/'src/war3map.j')
for k,stats in [(34,[17,21,16]),(71,[19,19,16])]:
 for a,num in zip(['STR','AGI','INT'],stats):
  j,n=re.subn(rf'set udg_hero_{a}_base\[{k}\]=\d+',f'set udg_hero_{a}_base[{k}]={num}',j)
  assert n==1
addon=donor.parents[1]/'shared/overnight-hero-spells'
gs='\n'.join(x for x in text(donor/'src/war3map.j').splitlines() if re.match(r'^\w+ (?:array )?(?:AkamaDrain|AKV_Data)',x))
assert len(gs.splitlines())==5
j=j.replace('globals\n','globals\n'+gs+'\n',1)
funcs='AKV_EndTimer AKV_FogEnd AKV_Landed AKV_Pulse AKV_Tick AKV_Cast AKV_Init AkamaDrainClear AkamaDrainDamage AkamaDrainCast InitAkamaDrain'.split()
idx=j.index('function InitTrig_Akama_Shadow_Clone_Cast takes')
j=j[:idx]+'\n'.join(text(addon/(f+'.j')) for f in funcs)+'\n'+j[idx:]
j,n=re.subn(r'(?m)^    call InitTrig_Akama_Shadow_Clone_\w+\(\)\n','',j);assert n==6
j=j.replace('    call InitTrig_Akama_Learn_Blink()','    call InitAkamaDrain()\n    call AKV_Init()\n    call InitTrig_Akama_Learn_Blink()')
write(dst/'src/war3map.j',j)
